"""FES Return: retorno único do agente ao orquestrador (SDD-0001, DEC-0019).

Somente biblioteca padrão. O agente executa `write`; a cópia para a área de
transferência é feita pelo responsável com ferramentas do sistema (SKILL.md),
nunca por este script.
"""

import argparse
import datetime
import hashlib
import os
import re
import stat
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

REQUIRED_SECTIONS = (
    "Objetivo",
    "Entregas",
    "Decisões",
    "Testes",
    "Evidências",
    "Limitações",
    "Próximo passo",
)
GENERATED_SECTIONS = ("Estado Git",)
STATUSES = ("verificado", "reportado", "não executado")
RETURN_PATH = Path(".fes/return/latest.md")
# Owner and project group (which includes the human reader) only.
FILE_MODE = 0o640
DIR_MODE = 0o750
RETURN_ID = re.compile(r"\| Retorno \| `([0-9a-f-]{36})` \|")
SECTION = re.compile(r"^## (.+?)\s*$", re.M)
SECRET_PATTERNS = {
    "chave privada": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "token do GitHub": r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})",
    "chave de acesso AWS": r"\bAKIA[0-9A-Z]{16}\b",
    "chave de API sk-": r"\bsk-[A-Za-z0-9_-]{20,}",
    "token do Slack": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "chave de API do Google": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "JWT": r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    "credencial Bearer": r"(?i)\bbearer\s+[A-Za-z0-9._~+/-]{20,}",
    "atribuição de segredo": (
        r"(?i)\b(?:password|passwd|senha|secret|token|api[_-]?key)\b\s*[:=]\s*['\"]?[^\s'\"]{8,}"
    ),
}


class ContainmentError(Exception):
    pass


def _sections(body: str) -> dict[str, str]:
    matches = list(SECTION.finditer(body))
    result = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(body)
        result[match.group(1)] = body[match.end() : end]
    return result


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _status_problems(tests: str) -> list[str]:
    lines = [line for line in tests.splitlines() if line.strip().startswith("|")]
    header = next((line for line in lines if "Situação" in _cells(line)), None)
    if header is None:
        return ["## Testes precisa de uma tabela com a coluna 'Situação'"]
    column = _cells(header).index("Situação")
    rows = [line for line in lines[lines.index(header) + 1 :] if not set(line) <= set("|-: ")]
    if not rows:
        return ["## Testes não tem nenhuma linha de resultado"]
    problems = []
    for row in rows:
        cells = _cells(row)
        value = cells[column] if column < len(cells) else ""
        if value.lower() not in STATUSES:
            problems.append(
                f"Situação inválida em ## Testes: '{value}' (use {', '.join(STATUSES)})"
            )
    return problems


def validate(body: str) -> list[str]:
    """Problems that prevent the body from becoming a return; empty when valid."""
    problems = []
    if re.search(r"^# ", body, re.M):
        problems.append("O corpo não deve ter título de nível 1; o cabeçalho é gerado")
    sections = _sections(body)
    for name in GENERATED_SECTIONS:
        if name in sections:
            problems.append(f"## {name} é gerada pelo fes-return e não pode vir no corpo")
    for name in REQUIRED_SECTIONS:
        if name not in sections:
            problems.append(f"Seção obrigatória ausente: ## {name}")
        elif not sections[name].strip():
            problems.append(f"Seção vazia: ## {name}")
    if sections.get("Testes", "").strip():
        problems += _status_problems(sections["Testes"])
    return problems


def find_secrets(text: str) -> list[tuple[int, str]]:
    """Line and kind of each probable secret; the secret itself is never returned."""
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        for name, pattern in SECRET_PATTERNS.items():
            if re.search(pattern, line):
                found.append((number, name))
    return found


def read_git(root) -> dict:
    """Branch, HEAD, local upstream refs and worktree state from a read-only `git status`.

    Never bypasses safe.directory and never contacts the remote.
    """
    if not (Path(root) / ".git").exists():
        return {"state": "unknown", "reason": "alvo não é a raiz de um repositório Git"}
    command = [
        "git",
        "-C",
        str(root),
        "--no-optional-locks",
        "-c",
        "core.fsmonitor=false",
        "status",
        "--porcelain=v2",
        "-z",
        "--branch",
        "--untracked-files=normal",
    ]
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"state": "unknown", "reason": f"git indisponível: {exc}"}
    if proc.returncode != 0:
        detail = (proc.stderr.strip().splitlines() or ["sem mensagem"])[0]
        return {"state": "unknown", "reason": f"git status falhou: {detail}"}
    info = {"branch": None, "head": None, "upstream": None, "ahead": None, "behind": None}
    changes = 0
    entries = iter(proc.stdout.split("\0"))
    for entry in entries:
        if entry.startswith("# branch.oid "):
            value = entry.removeprefix("# branch.oid ")
            info["head"] = None if value == "(initial)" else value
        elif entry.startswith("# branch.head "):
            value = entry.removeprefix("# branch.head ")
            info["branch"] = None if value == "(detached)" else value
        elif entry.startswith("# branch.upstream "):
            info["upstream"] = entry.removeprefix("# branch.upstream ")
        elif entry.startswith("# branch.ab "):
            ahead, behind = entry.removeprefix("# branch.ab ").split()
            info["ahead"], info["behind"] = int(ahead), -int(behind)
        elif entry.startswith(("1 ", "u ", "? ")):
            changes += 1
        elif entry.startswith("2 "):
            changes += 1
            next(entries, None)
    state = {"state": "modified", "changes": changes} if changes else {"state": "clean"}
    return state | info


def _cell(value) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_git(git: dict) -> str:
    if git["state"] == "unknown":
        tree = f"desconhecida ({git['reason']})"
        branch = head = upstream = "desconhecido"
    else:
        if git["state"] == "clean":
            tree = "limpa"
        else:
            tree = f"modificada ({git['changes']} alteração(ões))"
        branch = git["branch"] or "HEAD destacado"
        head = f"`{git['head']}`" if git["head"] else "sem commit"
        if git["upstream"] is None:
            upstream = "sem upstream configurado"
        elif git["ahead"] is None:
            upstream = f"{git['upstream']}: divergência indisponível"
        else:
            upstream = f"{git['upstream']}: à frente {git['ahead']}, atrás {git['behind']}"
    return "\n".join(
        [
            "## Estado Git",
            "",
            "Gerado pelo fes-return com `git status` somente leitura. Upstream e divergência "
            "vêm das referências locais do último fetch: remoto não consultado.",
            "",
            "| Campo | Valor |",
            "|---|---|",
            f"| Árvore de trabalho | {_cell(tree)} |",
            f"| Branch | {_cell(branch)} |",
            f"| HEAD | {head} |",
            f"| Upstream (referência local) | {_cell(upstream)} |",
        ]
    )


def render(body, *, root, mission, increment, agent, generated_at, return_id, git) -> str:
    path = Path(root).resolve()
    header = [
        f"# Retorno FES — {_cell(path.name)} · {_cell(mission)} · incremento {_cell(increment)}",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Projeto | {_cell(path.name)} |",
        f"| Caminho | `{_cell(path)}` |",
        f"| Missão | {_cell(mission)} |",
        f"| Incremento | {_cell(increment)} |",
        f"| Gerado em | {generated_at} |",
        f"| Agente | {_cell(agent or 'não informado')} |",
        f"| Retorno | `{return_id}` |",
    ]
    parts = ["\n".join(header), body.strip(), render_git(git), f"— Fim do retorno {return_id} —"]
    return "\n\n".join(parts) + "\n"


def _restrict(directory: Path) -> None:
    """Remove access by other users; refuse if that is needed but impossible.

    The kernel clears setgid on chmod by a non-member of the directory group; new
    directories are created by mkdir instead, which inherits setgid from the parent.
    """
    info = directory.stat()
    setgid = info.st_mode & stat.S_ISGID
    member = info.st_gid in (*os.getgroups(), os.getegid())
    if info.st_uid == os.getuid() and (member or not setgid):
        os.chmod(directory, setgid | DIR_MODE)
    elif stat.S_IMODE(info.st_mode) & 0o007:
        raise ContainmentError(
            f"diretório do retorno acessível a outros usuários e sem correção possível pelo "
            f"agente: {directory} ({oct(stat.S_IMODE(info.st_mode))})"
        )


def write_return(root, text: str) -> Path:
    """Atomically replace .fes/return/latest.md inside root; refuse paths leaving it."""
    real_root = Path(root).resolve()
    directory = real_root / RETURN_PATH.parent
    for part in (real_root / ".fes", directory):
        if part.is_symlink():
            raise ContainmentError(f"link simbólico no caminho do retorno: {part}")
        if part.exists():
            _restrict(part)
        else:
            part.mkdir(mode=DIR_MODE)
    if directory.resolve() != directory:
        raise ContainmentError(f"caminho do retorno sai do projeto: {directory}")
    fd, temporary = tempfile.mkstemp(dir=directory, prefix=".latest-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, FILE_MODE)
        os.replace(temporary, directory / RETURN_PATH.name)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
    return directory / RETURN_PATH.name


def _refuse_secrets(text: str, where: str) -> bool:
    secrets = find_secrets(text)
    if secrets:
        print(f"fes-return: provável segredo no {where}; nada foi gravado.", file=sys.stderr)
        for line, kind in secrets:
            print(f"- linha {line} do {where}: {kind}", file=sys.stderr)
    return bool(secrets)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="fes-return", description="Retorno único ao orquestrador."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    write = commands.add_parser("write", help="lê o corpo do retorno na entrada padrão e o grava")
    write.add_argument("root", nargs="?", default=".", help="raiz do projeto (padrão: .)")
    write.add_argument("--mission", required=True)
    write.add_argument("--increment", required=True)
    write.add_argument("--agent", help="agente, ferramenta e modelo que produziram o retorno")
    args = parser.parse_args(argv)
    root = Path(args.root)
    if not root.is_dir():
        print(f"fes-return: projeto não é um diretório: {root}", file=sys.stderr)
        return 2
    body = sys.stdin.read()
    # Before validation: its messages quote values taken from the body.
    if _refuse_secrets(body, "corpo"):
        return 1
    problems = validate(body)
    if problems:
        print("fes-return: retorno inválido; nada foi gravado.", file=sys.stderr)
        for problem in problems:
            print(f"- {problem}", file=sys.stderr)
        return 1
    return_id = str(uuid.uuid4())
    text = render(
        body,
        root=root,
        mission=args.mission,
        increment=args.increment,
        agent=args.agent,
        generated_at=datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        return_id=return_id,
        git=read_git(root),
    )
    if _refuse_secrets(text, "retorno"):
        return 1
    try:
        path = write_return(root, text)
    except (ContainmentError, OSError) as exc:
        print(f"fes-return: não foi possível gravar: {exc}", file=sys.stderr)
        return 2
    data = text.encode("utf-8")
    print(f"Retorno gravado: {path}")
    print(f"Retorno: {return_id}")
    print(f"Bytes: {len(data)}")
    print(f"SHA-256: {hashlib.sha256(data).hexdigest()}")
    print("Cópia: não feita por este comando; o responsável copia (ver SKILL.md).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
