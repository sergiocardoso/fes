"""Resultado estruturado (fonte única) e relatório Markdown derivado (SDD-0001)."""

import datetime
import subprocess
import uuid
from pathlib import Path

from fes_doctor import __version__
from fes_doctor import capabilities as l4
from fes_doctor import commands as l3
from fes_doctor.checks import run_checks

L4_NOT_AUTHORIZED = (
    "Capacidades: execução exige `--capabilities`; roda a verificação atual do FES Bootstrap "
    "(cópia temporária fora do alvo)"
)


def build_result(
    root, run_id=None, generated_at=None, *, commands=None, capabilities=False
) -> dict:
    """`commands`: the authorization fingerprint presented for this target, or None."""
    root = Path(root)
    findings, criteria, inspected = run_checks(root)
    levels = {"L1": {"status": "run"}, "L2": {"status": "run"}}
    commit, worktree = read_git(root, inspected)
    # One read per operation: presentation, fingerprint, validation and execution
    # all use this snapshot; AGENTS.md is never read again before running.
    declared = l3.declared(root)
    denied = l3.authorization_problem(root, declared, commands) if commands else None
    if commands and declared and denied:
        reason = f"{denied}. {l3.not_run_reason(root, declared)}"
        levels["L3"] = {"status": "not_run", "reason": reason}
        findings = findings + [
            {
                "rule": "L3-AUTHORIZATION",
                "level": "L3",
                "severity": "error",
                "file": "AGENTS.md",
                "message": "Execução recusada: " + denied,
                "evidence": f"autorização recebida `{commands}`",
            }
        ]
    elif commands and declared:
        found, extra = l3.run(root, declared)
        findings, criteria = findings + found, criteria + extra
        levels["L3"] = {"status": "run"}
    else:
        levels["L3"] = {"status": "not_run", "reason": l3.not_run_reason(root, declared)}
    evaluated = []
    reason = l4.not_run_reason(root) if capabilities else L4_NOT_AUTHORIZED
    if reason:
        levels["L4"] = {"status": "not_run", "reason": reason}
    else:
        found, evaluated, extra = l4.evaluate(root)
        findings, criteria = findings + found, criteria + extra
        levels["L4"] = {"status": "run"}
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {
        "schema_version": 1,
        "run_id": run_id or str(uuid.uuid4()),
        "generated_at": generated_at
        or datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "doctor_version": __version__,
        "target": {"path": str(root), "commit": commit, "worktree": worktree},
        "levels": levels,
        "findings": findings,
        "capabilities": evaluated,
        "criteria": criteria,
        "summary": {"error": errors, "warning": warnings, "verdict": "FAIL" if errors else "PASS"},
    }


def read_git(root, inspected=()) -> tuple[str | None, dict]:
    """Reference commit and working tree state from one read-only `git status`.

    Never bypasses Git's safe.directory protection: if Git refuses, both are unknown.
    The commit is None either when the repository has no commit or when the state is unknown.
    """
    if not (Path(root) / ".git").exists():
        return None, {"state": "unknown", "reason": "alvo não é a raiz de um repositório Git"}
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
        "--ignored=traditional",
        "--",
        ".",
    ]
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, {"state": "unknown", "reason": f"git indisponível: {exc}"}
    if proc.returncode != 0:
        detail = (proc.stderr.strip().splitlines() or ["sem mensagem"])[0]
        return None, {"state": "unknown", "reason": f"git status falhou: {detail}"}
    commit, changes, ignored = None, 0, []
    entries = iter(proc.stdout.split("\0"))
    for entry in entries:
        if entry.startswith("# branch.oid "):
            oid = entry.removeprefix("# branch.oid ")
            commit = None if oid == "(initial)" else oid
        elif entry.startswith("! "):
            ignored.append(entry[2:])
        elif entry.startswith(("1 ", "u ", "? ")):
            changes += 1
        elif entry.startswith("2 "):
            changes += 1
            next(entries, None)
    worktree = {"state": "modified", "changes": changes} if changes else {"state": "clean"}
    hits = [
        path
        for path in inspected
        if any(path == item or (item.endswith("/") and path.startswith(item)) for item in ignored)
    ]
    if hits:
        worktree["ignored_inspected"] = sorted(hits)
    return commit, worktree


def _worktree_text(worktree: dict) -> str:
    ignored = worktree.get("ignored_inspected", [])
    if worktree["state"] == "clean" and not ignored:
        return "limpa: o conteúdo inspecionado corresponde ao commit de referência"
    if worktree["state"] == "unknown":
        return (
            f"desconhecida ({worktree.get('reason', 'sem motivo registrado')}): não se sabe se o "
            "conteúdo inspecionado corresponde ao commit de referência"
        )
    if worktree["state"] == "clean":
        text = "limpa para o Git"
    else:
        text = f"modificada ({worktree['changes']} alteração(ões))"
    if ignored:
        text += f"; {len(ignored)} arquivo(s) ignorado(s) pelo Git foram inspecionados"
    return text + ": o conteúdo inspecionado não é só o do commit de referência"


def _commit_text(target: dict) -> str:
    if target["commit"]:
        return f"`{target['commit']}`"
    if target["worktree"]["state"] == "unknown":
        return "desconhecido (Git não consultado com sucesso)"
    return "sem commit"


def _cell(value) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_markdown(result: dict) -> str:
    summary = result["summary"]
    target = result["target"]
    lines = [
        "# FES Doctor — relatório",
        "",
        f"- Execução: `{result['run_id']}`",
        f"- Gerado em: {result['generated_at']}",
        f"- Doctor: {result['doctor_version']}",
        f"- Alvo: `{target['path']}`",
        f"- Commit de referência: {_commit_text(target)}",
        f"- Árvore de trabalho: {_worktree_text(target['worktree'])}",
        f"- Veredito: **{summary['verdict']}** nos níveis executados "
        f"({summary['error']} erro(s), {summary['warning']} aviso(s))",
        "",
        "## Níveis",
        "",
        "| Nível | Situação | Motivo |",
        "|---|---|---|",
    ]
    for level, info in result["levels"].items():
        status = "executado" if info["status"] == "run" else "não executado"
        lines.append(f"| {level} | {status} | {_cell(info.get('reason', '—'))} |")
    lines += ["", "## Critérios", "", "| Critério | Veredito | Evidência |", "|---|---|---|"]
    for criterion in result["criteria"]:
        lines.append(
            f"| {criterion['id']} | {criterion['verdict']} | {_cell(criterion['evidence'])} |"
        )
    lines += ["", "## Achados", ""]
    if not result["findings"]:
        lines.append("Nenhum.")
    else:
        lines += [
            "| Severidade | Regra | Local | Mensagem | Evidência |",
            "|---|---|---|---|---|",
        ]
        for f in result["findings"]:
            where = f["file"] + (f":{f['line']}" if "line" in f else "")
            lines.append(
                f"| {f['severity']} | {f['rule']} | `{_cell(where)}` | {_cell(f['message'])} "
                f"| `{_cell(f['evidence'])}` |"
            )
    lines += ["", "## Capacidades", ""]
    if not result["capabilities"]:
        lines.append(
            "Nenhuma capacidade avaliada: L1–L2 comprovam no máximo `configurada`; "
            "estados acima exigem L3–L4, não executados."
        )
    else:
        lines += [
            "| Paradigma | Capacidade | Declarado | Comprovado |",
            "|---|---|---|---|",
        ]
        for c in result["capabilities"]:
            lines.append(
                f"| {_cell(c['paradigm'])} | {_cell(c['capability'])} "
                f"| {_cell(c['declared_state'])} | {_cell(c['proven_state'])} |"
            )
    return "\n".join(lines) + "\n"
