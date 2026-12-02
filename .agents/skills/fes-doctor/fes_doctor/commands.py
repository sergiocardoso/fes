"""Doctor L3: comandos de teste e lint declarados no AGENTS.md (SDD-0005, D1).

Só executa com autorização explícita (`--commands <impressão>`), presa ao
alvo e à lista exata de comandos apresentados. Sem shell; recusa
operadores de shell e instalação; descarta a saída. Essas proteções reduzem
riscos, não isolam: o comando roda com as permissões do usuário.
"""

import hashlib
import json
import re
import shlex
import subprocess
import time
from pathlib import Path

TIMEOUT = 600
LABELS = ("testes", "lint")
OPERATORS = (";", "&", "|", "<", ">", "`", "$(", "\n")
ITEM = re.compile(r"^- ([^:`]+):\s*`([^`]+)`")


def declared(root: Path) -> list[str]:
    """Commands of the `## Comandos` items labelled Testes or Lint, in order."""
    path = Path(root) / "AGENTS.md"
    if path.is_symlink() or not path.is_file():
        return []
    if not path.resolve().is_relative_to(Path(root).resolve()):
        return []
    commands, inside = [], False
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Comandos"
            continue
        match = ITEM.match(line) if inside else None
        if match and match.group(1).strip().lower().startswith(LABELS):
            commands.append(match.group(2).strip())
    return commands


def fingerprint(root: Path, commands: list[str]) -> str:
    """Authorization of exactly these commands on this target (R1 of the I6 review)."""
    payload = {"target": str(Path(root).resolve()), "commands": commands}
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False).encode("utf-8")).hexdigest()


def authorization_problem(root: Path, commands: list[str], given: str) -> str | None:
    if given == fingerprint(root, commands):
        return None
    return (
        "autorização não corresponde ao alvo e aos comandos atuais (mudaram depois da "
        "apresentação ou são de outro alvo); nada executado; nova autorização necessária"
    )


def refusal(command: str) -> str | None:
    if any(operator in command for operator in OPERATORS):
        return "operador de shell; não executado"
    try:
        argv = shlex.split(command)
    except ValueError:
        return "comando malformado; não executado"
    if not argv:
        return "comando vazio; não executado"
    if "install" in argv:
        return "instalação; não executado"
    return None


def not_run_reason(root: Path, commands: list[str]) -> str:
    if not commands:
        return "nenhum comando de teste ou lint declarado em `AGENTS.md`, seção `## Comandos`"
    listed = ", ".join(f"`{command}`" for command in commands)
    return (
        f"execução exige autorização explícita; comandos que seriam executados, na raiz do alvo "
        f"e sem shell: {listed}; autorização só para exatamente estes comandos neste alvo: "
        f"`--commands {fingerprint(root, commands)}`"
    )


def run(root: Path, commands: list[str]) -> tuple[list[dict], list[dict]]:
    """Findings and criteria of L3 for the authorized snapshot; output is never kept."""
    findings, executed = [], 0
    for command in commands:
        base = {"level": "L3", "file": "AGENTS.md"}
        if reason := refusal(command):
            findings.append(
                {
                    **base,
                    "rule": "L3-REFUSED",
                    "severity": "warning",
                    "message": f"Comando declarado recusado: {reason}",
                    "evidence": f"`{command}`",
                }
            )
            continue
        executed += 1
        started = time.monotonic()
        try:
            proc = subprocess.run(
                shlex.split(command),
                cwd=root,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=TIMEOUT,
                check=False,
            )
            code, message = proc.returncode, "Comando declarado terminou com erro"
        except subprocess.TimeoutExpired:
            code, message = None, f"Comando declarado excedeu o tempo limite de {TIMEOUT} s"
        except OSError:
            code, message = None, "Comando declarado não pôde ser iniciado"
        elapsed = time.monotonic() - started
        if code != 0:
            findings.append(
                {
                    **base,
                    "rule": "L3-COMMAND",
                    "severity": "error",
                    "message": message,
                    "evidence": f"`{command}`: saída {code}, {elapsed:.1f} s",
                }
            )
    errors = sum(1 for f in findings if f["rule"] == "L3-COMMAND")
    verdict = "NOT_RUN" if not executed else ("FAIL" if errors else "PASS")
    criteria = [
        {
            "id": "L3-COMMAND",
            "verdict": verdict,
            "evidence": f"{executed} executado(s), {errors} com erro; saída não registrada",
        }
    ]
    return findings, criteria
