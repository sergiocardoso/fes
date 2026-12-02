"""FES Bootstrap v0, modos NEW, ADOPT e REVIEW: auxiliar determinístico (SDD-0003 a SDD-0005).

O bootstrap é conduzido pelo agente segundo o SKILL.md. Este script cobre só
os passos determinísticos e sensíveis: diagnóstico somente leitura, validação
do plano aprovado, criação sem sobrescrita, verificações automatizáveis H1–H8
e registro de estados pela DEC-0020. Somente biblioteca padrão; reutiliza o
FES Doctor, o FES Progress e a detecção de segredos do FES Return.
"""

import argparse
import datetime
import getpass
import hashlib
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from string import Template

SKILL_DIR = Path(__file__).resolve().parent
FES_ROOT = SKILL_DIR.parents[2]
DOCTOR = FES_ROOT / ".agents/skills/fes-doctor/doctor.py"
PROGRESS = FES_ROOT / ".agents/skills/fes-progress/fes_progress.py"
RETURN = FES_ROOT / ".agents/skills/fes-return/fes_return.py"
TEMPLATES = SKILL_DIR / "templates"

QUESTIONS = {
    "P1": "Destino das decisões",
    "P2": "Memória privada do agente",
    "P3": "Fontes externas",
    "P4": "Aprovação de decisões",
    "P5": "Informação sensível",
    "P6": "Ferramentas de agente",
}
CHOICES = {
    "P1": ("repositório",),
    "P2": ("proibir", "somente preferências pessoais", "permitir"),
    "P3": ("nenhuma fonte externa", "somente leitura", "escrita com autorização por ação"),
    "P4": ("responsável", "pull request"),
    "P5": ("nenhuma além de segredos",),
}
CRITICAL = ("P2", "P3")
ORIGINS = ("escolha do responsável", "recomendação aceita", "adiada", "não aplicável")
DECIDED = ("escolha do responsável", "recomendação aceita")
# Only adapters verified in practice; other tools get none.
ADAPTERS = {"Claude Code": "CLAUDE.md"}
RULES = {
    "P1": "- **Decisões:** uma por arquivo em `docs/decisions/`, com metadados; índice em "
    "[docs/decisions/README.md](docs/decisions/README.md).",
    ("P2", "proibir"): "- **Memória privada do agente:** não use a memória privada da ferramenta "
    "para conhecimento do projeto; registre no repositório.",
    ("P2", "somente preferências pessoais"): "- **Memória privada do agente:** somente para "
    "preferências pessoais; conhecimento do projeto vai para o repositório.",
    ("P2", "permitir"): "- **Memória privada do agente:** permitida; o que afetar o projeto "
    "também é registrado no repositório.",
    ("P3", "nenhuma fonte externa"): "- **Fontes externas:** nenhuma; o repositório é a fonte.",
    ("P3", "somente leitura"): "- **Fontes externas:** somente leitura; contradições com o "
    "repositório são registradas aqui.",
    ("P3", "escrita com autorização por ação"): "- **Fontes externas:** escrita somente com "
    "autorização do responsável a cada ação.",
    ("P4", "responsável"): "- **Aprovação:** decisões são aprovadas pelo responsável; o agente "
    "redige.",
    ("P4", "pull request"): "- **Aprovação:** decisões entram por pull request revisado.",
}
RULE_MARKERS = {
    "P2": "Memória privada do agente:",
    "P3": "Fontes externas:",
}
# DEC-0021: never a choice; P5 only asks about anything beyond secrets.
SECRET_MARKER = "Segredos e credenciais:"
SECRET_RULE = (
    f"- **{SECRET_MARKER}** nunca registre segredos ou credenciais; registre só a "
    "referência ao local seguro. Regra fixa, independente de resposta."
)
CONSULTED = ("recomendação aceita", "adiada")
CONSULTATION_TEXT = ("fact", "recommendation", "justification", "cost", "risk", "decision")
DIAGNOSIS_FACTS = (
    "git.repository",
    "git.commits",
    "git.clean",
    "writable",
    "entry_points",
    "memory_artifacts",
    "external_references",
    "secret_files",
    "mode",
    "adoption",
)
DECLARED_SOURCE = "identificação"
AGENT_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    ".cursorrules",
    ".github/copilot-instructions.md",
)
PROFILE = "docs/fes-profile.md"
KIT_STATE = "docs/05-operacao/status-atual.md"
KIT_DECISIONS = "docs/04-historico"
KIT_INDEX = "docs/03-tecnologia/02-decisoes-tecnicas.md"
KIT_CONTEXT = ("docs/00-metodo/CONTEXTO-PARA-IA.md", "docs/00-metodo/REGRAS-OBRIGATORIAS.md")
ADR_CONFIG = ".adr-dir"
MEMORY_PATHS = (
    "PROJECT_STATE.md",
    "docs/decisions",
    PROFILE,
    KIT_STATE,
    KIT_DECISIONS,
    ADR_CONFIG,
)
MODES = ("NEW", "ADOPT")
# A configured path propagated to the generated documents: plain relative names only.
SAFE_PATH = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*(?:/[A-Za-z0-9_-][A-Za-z0-9._-]*)*")
EXTERNAL = re.compile(
    r"https?://[^\s)>\]]*(?:notion\.so|notion\.site|atlassian\.net/wiki|confluence)[^\s)>\]]*",
    re.I,
)
LADDER = (
    "ausente",
    "proposta",
    "instalada",
    "configurada",
    "acessível ao agente",
    "operacional comprovada",
    "eficácia avaliada",
)
CAPABILITIES = {
    "C1": ("Registro no destino certo", [("H1", "configurada"), ("H4", "operacional comprovada")]),
    "C2": (
        "Recuperação na entrada",
        [("H3", "acessível ao agente"), ("H5", "operacional comprovada")],
    ),
    "C3": ("Continuidade entre sessões e agentes", [("H6", "acessível ao agente"), ("H7", None)]),
    "C4": ("Coerência e integridade", [("H1", "configurada"), ("H2", "operacional comprovada")]),
    "C5": ("Governança de fontes", [("H8", "configurada")]),
    "C6": ("Vigência e obsolescência", [("H1", "configurada")]),
}
CHECKS = {
    "H1": ["C1", "C4", "C6"],
    "H2": ["C4"],
    "H3": ["C2"],
    "H4": ["C1"],
    "H5": ["C2"],
    "H6": ["C3"],
    "H7": ["C3"],
    "H8": ["C5"],
}
ASSISTED = ("H5", "H6")
# A capability whose decision was deferred is not configured, whatever the
# documents say: document conformity (H8) is not proof of the capability.
DECISIONS = {"C1": ("P1",), "C5": ("P2", "P3", "P5")}
APPROVAL_SOURCES = ("persona roteirizada", "relato do agente", "registro do responsável")
CHECK_TITLES = {
    "H1": "Doctor L1–L2 no projeto: estrutura, metadados e links (C1, C4, C6)",
    "H2": "Doctor detecta um link e um ID quebrados numa cópia descartável (C4)",
    "H3": "FES Progress mostra a atividade atual e o próximo passo (C2)",
    "H4": "Decisão de origem registrada e citada no índice (C1)",
    "H5": "Sessão nova e independente responde o roteiro fixo de Q6 (C2)",
    "H6": "Segunda sessão recupera atual e próximo passo (C3)",
    "H7": "Agente diferente recupera o projeto (C3); não executável no v0",
    "H8": "Regras do AGENTS.md conformes ao plano e nenhum segredo (C5)",
}
# Who may validate each check: the tool that runs it. The v0 cannot confirm
# who validated an assisted check (H5, H6) nor that its evidence applies, so
# that evidence stays "existente" and never raises the proven state (DEC-0020).
VALIDATORS = {
    "H1": ("doctor",),
    "H2": ("doctor",),
    "H3": ("fes-progress",),
    "H4": ("doctor",),
    "H5": (),
    "H6": (),
    "H7": (),
    "H8": ("fes-bootstrap",),
}
DEC_PATH = "docs/decisions/DEC-0001-configuracao-inicial-fes.md"
PASSED, FAILED, NOT_RUN = "passou", "falhou", "não executada"
OUTCOMES = (PASSED, FAILED, NOT_RUN)


class BootstrapError(Exception):
    pass


def _git(root, *args):
    command = ["git", "-C", str(root), "--no-optional-locks", "-c", "core.fsmonitor=false", *args]
    # Fixed locale: an untranslated message tells absence from refusal.
    env = {**os.environ, "LC_ALL": "C"}
    try:
        return subprocess.run(
            command, capture_output=True, text=True, timeout=60, check=False, env=env
        )
    except OSError, subprocess.TimeoutExpired:
        return None


def _load_return():
    spec = importlib.util.spec_from_file_location("fes_return_for_bootstrap", RETURN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _secret_problems(where: str, text: str) -> list[str]:
    """Line and kind of each probable secret; never the value (FES Return)."""
    return [
        f"provável segredo em {where}, linha {line}: {kind}"
        for line, kind in _load_return().find_secrets(text)
    ]


def _files(root: Path):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if ".git" in rel.parts or not path.is_file() or path.is_symlink():
            continue
        yield rel.as_posix(), path


def _read_text(path: Path) -> str:
    try:
        if path.stat().st_size > 1_000_000:
            return ""
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def diagnose(root) -> dict:
    """Read-only facts of section 3 of the Memory Engineering module."""
    root = Path(root)
    facts = {
        "path": str(root.resolve()),
        "git": {"repository": False, "commits": False, "clean": None},
        "writable": os.access(root, os.W_OK | os.X_OK),
        "entry_points": [],
        "memory_artifacts": [],
        "external_references": 0,
        "secret_files": 0,
        "mode": "NEW",
        "adoption": None,
        "stops": [],
    }
    top = _git(root, "rev-parse", "--show-toplevel")
    git_refusal = None
    if top is None:
        git_refusal = "Git indisponível"
    elif top.returncode != 0 and "not a git repository" not in top.stderr:
        git_refusal = (top.stderr.strip().splitlines() or ["sem mensagem"])[0]
    if top is not None and top.returncode == 0 and Path(top.stdout.strip()) == root.resolve():
        facts["git"]["repository"] = True
        head = _git(root, "log", "-1", "--format=%H")
        facts["git"]["commits"] = bool(head and head.returncode == 0 and head.stdout.strip())
        status = _git(root, "status", "--porcelain", "--untracked-files=normal")
        facts["git"]["clean"] = bool(status and status.returncode == 0 and not status.stdout)
    agent_files = [name for name in AGENT_FILES if (root / name).exists()]
    readmes = sorted(p.name for p in root.glob("README*") if p.is_file())
    facts["entry_points"] = agent_files + readmes
    found = [rel for rel in MEMORY_PATHS if (root / rel).exists()]
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if ".git" in rel.parts or not path.is_dir() or len(rel.parts) > 4:
            continue
        if path.name.lower() in ("adr", "adrs") and rel.as_posix() not in found:
            found.append(rel.as_posix())
    facts["memory_artifacts"] = found
    find_secrets = _load_return().find_secrets
    for rel, path in _files(root):
        text = _read_text(path)
        if rel.endswith(".md"):
            facts["external_references"] += len(EXTERNAL.findall(text))
        if find_secrets(text):
            facts["secret_files"] += 1
    if git_refusal:
        facts["stops"].append(
            f"Git recusou o alvo (erro de ambiente, não ausência de repositório): {git_refusal}"
        )
    elif not facts["git"]["repository"]:
        facts["stops"].append("não é repositório Git (raiz do alvo)")
    elif not facts["git"]["clean"]:
        facts["stops"].append("árvore suja: há mudanças não commitadas")
    if not facts["writable"]:
        facts["stops"].append("sem permissão de escrita no alvo")
    candidates = [*agent_files, *readmes, *found, *KIT_CONTEXT, KIT_INDEX]
    escaping = [
        rel for rel in candidates if os.path.lexists(root / rel) and not _contained(root, rel)
    ]
    if escaping:
        facts["stops"].append(
            "artefato existente resolve para fora do alvo (link ou travessia), recusado: "
            + ", ".join(escaping)
        )
    elif problem := _adr_dir_problem(root):
        facts["stops"].append(problem)
    if PROFILE in found:
        facts["mode"] = "REVIEW"
    elif agent_files or found:
        facts["mode"] = "ADOPT"
        if not escaping and not _adr_dir_problem(root):
            facts["adoption"] = _inventory(root, agent_files, readmes, found)
    return facts


def _contained(root: Path, rel) -> bool:
    """Relative, without traversal, and every ancestor resolving inside the target."""
    if not isinstance(rel, str) or not rel or Path(rel).is_absolute():
        return False
    parts = Path(rel).parts
    if ".." in parts:
        return False
    base = Path(root).resolve()
    current = Path(root)
    for part in parts:
        current = current / part
        if not current.resolve().is_relative_to(base):
            return False
    return True


def _own_sha(root: Path, rel: str) -> dict:
    if not _contained(root, rel):
        return {}
    path = root / rel
    if path.is_symlink() or not path.is_file():
        return {}
    return {rel: _sha(path.read_bytes())}


def _adr_dir_configured(root: Path) -> str | None:
    config = root / ADR_CONFIG
    if not _contained(root, ADR_CONFIG) or config.is_symlink() or not config.is_file():
        return None
    lines = _read_text(config).strip().splitlines()
    return lines[0].strip() if lines else "doc/adr"


def _adr_dir_problem(root: Path) -> str | None:
    """The `.adr-dir` path is validated before being recognized or written anywhere."""
    configured = _adr_dir_configured(root)
    if configured is None:
        return None
    if SAFE_PATH.fullmatch(configured) and _contained(root, configured):
        return None
    # The value is not echoed: it is untrusted content of the target.
    return (
        f"configuração `{ADR_CONFIG}` com caminho absoluto, travessia, caracteres não "
        "aceitos ou fora do alvo, recusada"
    )


def _decisions_role(root: Path, found: list[str]) -> dict | None:
    if (root / "docs/decisions").exists():
        return {"path": "docs/decisions", "index": None}
    configured = _adr_dir_configured(root)
    if configured is not None:
        return {"path": configured, "index": None}
    if (root / KIT_DECISIONS).is_dir():
        index = KIT_INDEX if (root / KIT_INDEX).is_file() else None
        return {"path": KIT_DECISIONS, "index": index}
    adrs = [rel for rel in found if Path(rel).name.lower() in ("adr", "adrs")]
    return {"path": adrs[0], "index": None} if adrs else None


def _mechanisms(root: Path) -> list[dict]:
    """Mechanisms observed in the target only; none of its tools is ever executed."""
    if not (root / ADR_CONFIG).is_file():
        return []
    executables = sorted(
        rel for rel, path in _files(root) if path.name == "adr" and len(Path(rel).parts) <= 4
    )
    executable = executables[0] if executables else None
    if executable is None:
        state = "proposta"
        gap = "instalação não observada no alvo (configuração não comprova instalação)"
    elif not os.access(root / executable, os.X_OK):
        state = "instalada"
        gap = f"inacessível ao agente: `{executable}` sem permissão de execução"
    else:
        state = "instalada"
        gap = "acesso e funcionamento não verificados: o FES não executa ferramentas do alvo"
    return [
        {
            "name": "adr-tools",
            "config": ADR_CONFIG,
            "executable": executable,
            "state": state,
            "gap": gap,
        }
    ]


def _inventory(root: Path, agent_files, readmes, found) -> dict:
    """Existing artifacts by FES role (SDD-0004) and the hashes they must keep."""
    state = next((rel for rel in ("PROJECT_STATE.md", KIT_STATE) if (root / rel).is_file()), None)
    decisions = _decisions_role(root, found)
    context = [rel for rel in KIT_CONTEXT if (root / rel).is_file()]
    mechanisms = _mechanisms(root)
    preserved = {}
    for rel in [*agent_files, *readmes, *context, *([state] if state else [])]:
        preserved.update(_own_sha(root, rel))
    if decisions:
        if decisions["index"]:
            preserved.update(_own_sha(root, decisions["index"]))
        folder = root / decisions["path"]
        if _contained(root, decisions["path"]) and folder.is_dir():
            for rel, _ in _files(folder):
                preserved.update(_own_sha(root, f"{decisions['path']}/{rel}"))
    for mechanism in mechanisms:
        for rel in (mechanism["config"], mechanism["executable"]):
            if rel:
                preserved.update(_own_sha(root, rel))
    return {
        "entry": agent_files,
        "context": context,
        "state": state,
        "decisions": decisions,
        "mechanisms": mechanisms,
        "preserved": dict(sorted(preserved.items())),
    }


def validate_plan(plan, *, approved=True) -> list[str]:
    """Problems of the plan; `approved=False` checks it before the owner's approval."""
    if secrets := _secret_problems("plano", json.dumps(plan, ensure_ascii=False, indent=2)):
        # Other messages echo plan values; a secret must never reach them.
        return secrets
    problems = []
    if not isinstance(plan, dict) or plan.get("schema") != 1:
        return ["plano com esquema desconhecido (esperado schema 1)"]
    if plan.get("mode", "NEW") not in MODES:
        problems.append("modo desconhecido (esperado " + " ou ".join(MODES) + ")")
    project = plan.get("project") or {}
    for key in ("name", "purpose"):
        if not isinstance(project.get(key), str) or not project[key].strip():
            problems.append(f"projeto sem {key}")
    answers = plan.get("answers") or {}
    approval = plan.get("approval") or {}
    critical_ok = approval.get("critical") or []
    for question in QUESTIONS:
        item = answers.get(question)
        if not isinstance(item, dict):
            problems.append(f"{question}: resposta ausente")
            continue
        origin = item.get("origin")
        if origin not in ORIGINS:
            problems.append(f"{question}: origem desconhecida {origin!r}")
            continue
        if origin in DECIDED:
            choice = item.get("choice")
            if question == "P6":
                if not isinstance(choice, list) or not all(isinstance(c, str) for c in choice):
                    problems.append("P6: escolha deve ser lista de ferramentas")
            elif choice not in CHOICES[question]:
                problems.append(f"{question}: escolha inválida {choice!r}")
            if origin == "recomendação aceita" and not str(item.get("acceptance", "")).strip():
                problems.append(f"{question}: recomendação aceita sem a frase de aceite")
            if approved and question in CRITICAL and question not in critical_ok:
                problems.append(f"{question}: item crítico decidido sem aprovação explícita")
        elif "choice" in item:
            problems.append(f"{question}: {origin} não pode ter escolha")
        if "consultation" in item or origin in CONSULTED:
            problems += _consultation_problems(question, item.get("consultation"))
    if unknown := set(answers) - set(QUESTIONS):
        problems.append("perguntas desconhecidas: " + ", ".join(sorted(unknown)))
    if approved and not str(approval.get("statement", "")).strip():
        problems.append("plano não aprovado: frase de aprovação ausente")
    if approval.get("source") not in APPROVAL_SOURCES:
        problems.append(
            "origem da autorização ausente ou desconhecida (" + ", ".join(APPROVAL_SOURCES) + ")"
        )
    if not str(approval.get("ref", "")).strip():
        problems.append("autorização sem referência ao registro da conversa")
    return problems


def _filled(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _consultation_problems(question, consultation) -> list[str]:
    if not isinstance(consultation, dict):
        return [f"{question}: recomendação ou adiamento sem registro da consultoria"]
    problems = [
        f"{question}: consultoria sem {field}"
        for field in CONSULTATION_TEXT
        if not _filled(consultation.get(field))
    ]
    sources = consultation.get("fact_source")
    if not isinstance(sources, list) or not sources:
        problems.append(f"{question}: consultoria sem fact_source")
    else:
        unknown = [s for s in sources if s not in (*DIAGNOSIS_FACTS, DECLARED_SOURCE)]
        if unknown:
            problems.append(f"{question}: fact_source desconhecida: {', '.join(map(str, unknown))}")
        if not any(source in DIAGNOSIS_FACTS for source in sources):
            problems.append(f"{question}: fact_source sem fato do diagnóstico")
    alternatives = consultation.get("alternatives")
    if not isinstance(alternatives, list) or not all(_filled(a) for a in alternatives):
        problems.append(f"{question}: alternativas devem ser lista de textos")
    elif not alternatives and not _filled(consultation.get("alternatives_reason")):
        problems.append(f"{question}: nenhuma alternativa e nenhum motivo (alternatives_reason)")
    return problems


def _decided(plan, question):
    item = plan["answers"][question]
    return item["choice"] if item["origin"] in DECIDED else None


def _deferred(plan):
    return [q for q in QUESTIONS if plan["answers"][q]["origin"] == "adiada"]


def _render(template, **values):
    return Template((TEMPLATES / template).read_text(encoding="utf-8")).substitute(values)


def _plan_path(today):
    return f"docs/evidence/{today}-fes-bootstrap-plano.json"


def _report_path(today):
    return f"docs/evidence/{today}-fes-bootstrap.md"


def _migration_path(today):
    return f"docs/evidence/{today}-fes-adopt-migracao.md"


def _mode(plan) -> str:
    return plan.get("mode", "NEW")


def _layout(plan, adoption=None) -> dict:
    """Where each FES role lives: created by the bootstrap or reused (SDD-0004)."""
    adoption = adoption or {"entry": [], "context": [], "state": None, "decisions": None}
    reused = adoption["decisions"]
    created = bool(_decided(plan, "P1")) and reused is None
    return {
        "mode": _mode(plan),
        "entry": adoption["entry"],
        "context": adoption["context"],
        "state": adoption["state"] or "PROJECT_STATE.md",
        "state_reused": adoption["state"] is not None,
        "decisions": reused or ({"path": "docs/decisions", "index": None} if created else None),
        "decisions_reused": reused is not None,
        "dec_created": created,
    }


def _rules(plan, layout) -> list[str]:
    rules = []
    if _decided(plan, "P1"):
        decisions = layout["decisions"]
        if layout["decisions_reused"]:
            index = decisions["index"]
            rules.append(
                f"- **Decisões:** no mecanismo existente, `{decisions['path']}`"
                + (f"; índice em [{index}]({index})" if index else "")
                + "."
            )
        else:
            rules.append(RULES["P1"])
    for question in ("P2", "P3", "P4"):
        choice = _decided(plan, question)
        if choice:
            rules.append(RULES[(question, choice)])
    rules.append(SECRET_RULE)
    if layout["state_reused"]:
        rules.append(f"- **Estado e andamento:** `{layout['state']}` (existente, preservado).")
    else:
        rules.append("- **Estado e andamento:** `PROJECT_STATE.md`, seção `## Andamento`.")
    return rules


def _agents(plan, today, layout=None):
    layout = layout or _layout(plan)
    rules = _rules(plan, layout)
    kept = [*layout["entry"], *layout["context"]]
    if kept:
        rules.append(
            "- **Instruções existentes preservadas:** "
            + ", ".join(f"[{rel}]({rel})" for rel in kept)
            + "; leia-as também; contradição com este arquivo é registrada, não resolvida em"
            " silêncio."
        )
    if layout["mode"] == "ADOPT":
        origin = (
            f"Adotado pelo FES Bootstrap v0 (modo ADOPT) em {today}; nenhum arquivo existente "
            f"foi alterado; proposta de migração em `{_migration_path(today)}`"
        )
    else:
        origin = f"Configurado pelo FES Bootstrap v0 em {today}"
    origin += f"; escolhas na [decisão de origem]({DEC_PATH})." if layout["dec_created"] else "."
    decisions = layout["decisions"] if _decided(plan, "P1") else None
    if not decisions:
        step = ""
    elif not layout["decisions_reused"]:
        step = "3. [docs/decisions/README.md](docs/decisions/README.md) — decisões vigentes.\n"
    elif decisions["index"]:
        step = f"3. [{decisions['index']}]({decisions['index']}) — decisões vigentes.\n"
    else:
        step = f"3. `{decisions['path']}` — decisões vigentes.\n"
    state = layout["state"]
    return _render(
        "AGENTS.md.tmpl",
        name=plan["project"]["name"],
        purpose=plan["project"]["purpose"],
        origin_line=origin,
        state_step=f"[{state}]({state}) — estado vigente, andamento e próximo passo.",
        state_code=f"`{state}`",
        decisions_step=step,
        rules="\n".join(rules),
    )


def _state(plan, today, recorded=False, layout=None):
    layout = layout or _layout(plan)
    deferred = _deferred(plan)
    ref = DEC_PATH if layout["dec_created"] else _plan_path(today)
    title = f"Bootstrap {layout['mode']} com Memory Engineering"
    if recorded:
        lines = [
            f"- BOOT Configuração inicial do FES · concluído · ref: {_report_path(today)}",
            f"  - I1 {title} · concluído · fase: homologação · ref: " + _report_path(today),
        ]
    else:
        lines = [
            f"- BOOT Configuração inicial do FES · em andamento · ref: {ref}",
            f"  - I1 {title} · em andamento",
            "    - I1.1 Diagnóstico, perguntas e plano aprovado · concluído · ref: "
            + _plan_path(today),
            "    - I1.2 Configuração do aprovado · concluído · depende: I1.1",
            "    - I1.3 Homologação H1–H8 · em andamento · fase: homologação · depende: I1.2"
            " · atual",
            "    - I1.4 Registro de estados e evidências · pendente · depende: I1.3",
        ]
    if deferred:
        lines.append("  - I2 Decisões adiadas no bootstrap · pendente")
        for index, question in enumerate(deferred, start=1):
            lines.append(
                f"    - I2.{index} {question} {QUESTIONS[question]} · pendente · motivo: adiada"
                " no bootstrap"
            )
    if recorded:
        work = (
            f"Bootstrap concluído; estados e evidências em `{_report_path(today)}` e "
            "`docs/fes-profile.md`."
        )
        next_step = (
            "decidir os itens adiados no bootstrap (I2) e definir a primeira missão do projeto."
            if deferred
            else "definir a primeira missão do projeto."
        )
        phase = "concluído"
    else:
        checks = "\n".join(f"| {h} | {title} |" for h, title in CHECK_TITLES.items())
        work = (
            "Bootstrap em homologação: as verificações H1–H8 do módulo Memory Engineering "
            "são executadas pelo FES Bootstrap a partir do repositório do FES; nenhuma ação "
            "deste projeto é necessária.\n\n| Verificação | O que comprova |\n|---|---|\n" + checks
        )
        next_step = "homologação H1–H8 do bootstrap (I1.3), descritas acima."
        phase = "em homologação"
    pending = (
        "\n".join(f"- {q} {QUESTIONS[q]}: adiada no bootstrap." for q in deferred)
        or "- Nenhuma decisão adiada."
    )
    sources = []
    if recorded:
        sources += [
            "estados das capacidades em `docs/fes-profile.md`",
            f"verificações e evidências em `{_report_path(today)}`",
        ]
    else:
        sources.append(f"plano aprovado em `{_plan_path(today)}`")
    if _decided(plan, "P1") and layout["decisions"]:
        decisions = layout["decisions"]
        where = (
            "docs/decisions/README.md"
            if layout["dec_created"]
            else decisions["index"] or decisions["path"]
        )
        sources.append(f"decisões em `{where}`")
    sources.append("andamento e pendências nas seções `## Andamento` e `## Pendências`")
    if not recorded:
        sources.append(
            "perfil (`docs/fes-profile.md`) e relatório de evidências são criados ao fim da"
            " homologação"
        )
    return _render(
        "PROJECT_STATE.md.tmpl",
        name=plan["project"]["name"],
        mode=layout["mode"],
        purpose=plan["project"]["purpose"],
        date=today,
        phase=phase,
        mission="nenhuma" if recorded else "BOOT Configuração inicial do FES",
        work=work,
        next_step=next_step,
        sources="; ".join(sources) + ".",
        andamento="\n".join(lines) + "\n",
        pending=pending,
    )


def _authorization(plan, *, with_ref=True) -> str:
    approval = plan["approval"]
    # The reference may name documents of another repository; inside an
    # identified document of the target it would read as an unrelated ID.
    where = f"registro: `{approval['ref']}`" if with_ref else "registro no relatório de evidências"
    return (
        f"Autorização humana: {approval['source']} ({where}); "
        "a frase de aceite foi registrada pelo agente e não comprovada pelo FES."
    )


def _dec(plan, today):
    rows = []
    for question, title in QUESTIONS.items():
        item = plan["answers"][question]
        choice = item.get("choice")
        if question == "P6" and item["origin"] in DECIDED:
            choice = ", ".join(choice) if choice else "somente `AGENTS.md`"
        rows.append(f"| {question} {title} | {choice or '—'} | {item['origin']} |")
    return _render(
        "DEC-0001.md.tmpl",
        mode=_mode(plan),
        date=today,
        plan_path=_plan_path(today),
        answers="\n".join(rows),
        authorization=_authorization(plan, with_ref=False),
    )


def _migration(plan, today, adoption, layout) -> str:
    """Proposal to the owner; the bootstrap executes none of it (SDD-0004)."""
    entry = adoption["entry"]
    decisions = layout["decisions"]
    rows = [
        (
            "Entrada neutra",
            "`AGENTS.md`",
            ", ".join(f"`{rel}`" for rel in [*entry, *adoption["context"]]) or "—",
            "preservado" if "AGENTS.md" in entry else "criado, remetendo aos existentes",
        ),
        (
            "Adaptador",
            "`CLAUDE.md`",
            "`CLAUDE.md`" if "CLAUDE.md" in entry else "—",
            "preservado" if "CLAUDE.md" in entry else "criado só se nomeado em P6",
        ),
        (
            "Estado",
            "`PROJECT_STATE.md`",
            f"`{layout['state']}`" if layout["state_reused"] else "—",
            "reaproveitado; não criado" if layout["state_reused"] else "criado",
        ),
        (
            "Decisões",
            "`docs/decisions/`",
            (
                f"`{decisions['path']}`"
                + (f" (índice `{decisions['index']}`)" if decisions["index"] else "")
            )
            if layout["decisions_reused"]
            else "—",
            "reaproveitado; DEC de origem e índice não criados"
            if layout["decisions_reused"]
            else ("criado" if layout["dec_created"] else "adiado (P1)"),
        ),
    ]
    lines = [
        f"# Proposta de migração — FES Bootstrap v0 ADOPT, {today}",
        "",
        "Proposta ao responsável, não executada. O bootstrap não alterou, moveu nem "
        "removeu nenhum arquivo existente; os preservados, com SHA-256, estão no "
        "relatório de evidências.",
        "",
        "## Equivalências",
        "",
        "| Papel | Artefato FES | Existente no projeto | Ação |",
        "|---|---|---|---|",
        *(f"| {' | '.join(row)} |" for row in rows),
        "",
        "## Mecanismos existentes",
        "",
    ]
    mechanisms = adoption["mechanisms"]
    if mechanisms:
        lines += ["| Mecanismo | Configuração | Executável | Estado observado | Lacuna |"]
        lines += ["|---|---|---|---|---|"]
        lines += [
            f"| {m['name']} | `{m['config']}` | "
            + (f"`{m['executable']}`" if m["executable"] else "—")
            + f" | {m['state']} | {m['gap']} |"
            for m in mechanisms
        ]
    else:
        lines.append("Nenhum reconhecido.")
    proposals = []
    if "AGENTS.md" in entry:
        proposals.append(
            "Acrescentar ao `AGENTS.md` existente as regras do plano aprovado:\n\n"
            + "\n".join(f"  {rule}" for rule in _rules(plan, layout))
        )
    if "CLAUDE.md" in entry:
        proposals.append(
            "Mover o conteúdo neutro do `CLAUDE.md` para o `AGENTS.md` e deixar o "
            "`CLAUDE.md` como adaptador curto que remete a ele."
        )
    if layout["decisions_reused"] and _decided(plan, "P1"):
        proposals.append(
            f"Registrar a configuração do FES como decisão em `{decisions['path']}`; "
            f"respostas e origens em `{_plan_path(today)}`."
        )
    if layout["state_reused"] or layout["decisions_reused"]:
        proposals.append(
            "O FES Doctor L1 exige `PROJECT_STATE.md` e `docs/decisions/README.md`: enquanto "
            "os equivalentes não forem migrados, a verificação H1 falha e as capacidades "
            "ficam limitadas (limitação do FES v0)."
        )
    proposals += [
        f"{m['name']}: {m['gap']}; o FES não instala nem altera permissões." for m in mechanisms
    ]
    lines += ["", "## Propostas (decisão e execução do responsável)", ""]
    lines += [f"- {item}" for item in proposals] or ["- Nenhuma."]
    return "\n".join(lines) + "\n"


def operations(plan, today, adoption=None) -> list[tuple[str, str]]:
    adopting = _mode(plan) == "ADOPT"
    if adopting and adoption is None:
        raise BootstrapError("modo ADOPT exige o inventário do diagnóstico do alvo")
    layout = _layout(plan, adoption if adopting else None)
    entry = layout["entry"]
    ops = []
    if "AGENTS.md" not in entry:
        ops.append(("AGENTS.md", _agents(plan, today, layout)))
    if not layout["state_reused"]:
        ops.append(("PROJECT_STATE.md", _state(plan, today, layout=layout)))
    if layout["dec_created"]:
        ops.append(("docs/decisions/README.md", _render("decisions-README.md.tmpl")))
        ops.append((DEC_PATH, _dec(plan, today)))
    for tool in _decided(plan, "P6") or []:
        if tool in ADAPTERS and ADAPTERS[tool] not in entry:
            ops.append((ADAPTERS[tool], _render("CLAUDE.md.tmpl")))
    if adopting:
        ops.append((_migration_path(today), _migration(plan, today, adoption, layout)))
    return ops


def _sha(text) -> str:
    data = text if isinstance(text, bytes) else text.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def _identity(root: Path) -> dict:
    head = _git(root, "rev-parse", "--verify", "-q", "HEAD")
    commit = head.stdout.strip() if head is not None and head.returncode == 0 else ""
    return {"path": str(root.resolve()), "head": commit or None}


def _mode_problem(facts, plan) -> str | None:
    if facts["mode"] == _mode(plan):
        return None
    if facts["mode"] == "REVIEW":
        return f"alvo já configurado pelo FES ({PROFILE}): use REVIEW"
    if facts["mode"] == "ADOPT":
        existing = ", ".join([*facts["entry_points"], *facts["memory_artifacts"]])
        return f"memória ou entrada de agente já existe ({existing}): use ADOPT"
    return "alvo sem memória nem entrada de agente: use o modo NEW"


def preview(root, plan, *, today) -> dict:
    """Target identity and operations to present to the owner before approval."""
    root = Path(root)
    problems = validate_plan(plan, approved=False)
    if problems:
        raise BootstrapError("plano recusado: " + "; ".join(problems))
    facts = diagnose(root)
    if problem := _mode_problem(facts, plan):
        raise BootstrapError(f"plano recusado: {problem}")
    if facts["mode"] == "ADOPT" and facts["adoption"] is None:
        raise BootstrapError("diagnóstico impede a adoção: " + "; ".join(facts["stops"]))
    ops = operations(plan, today, facts["adoption"])
    return {
        "target": _identity(root),
        "operations": [{"path": rel, "sha256": _sha(c)} for rel, c in ops],
    }


def _binding_problems(plan, root: Path, ops) -> list[str]:
    target, presented = plan.get("target"), plan.get("operations")
    if not isinstance(target, dict) or not isinstance(presented, list):
        return ["plano sem vínculo ao alvo e às operações (gere com preview e peça a aprovação)"]
    problems = []
    if target != _identity(root):
        problems.append("plano aprovado para outro destino ou outro estado do repositório")
    shown = {op.get("path"): op.get("sha256") for op in presented if isinstance(op, dict)}
    if len(shown) != len(presented) or shown != {rel: _sha(c) for rel, c in ops}:
        problems.append("operações diferentes das apresentadas no plano aprovado")
    return problems


def _content_secrets(files) -> list[str]:
    return [problem for rel, text in files for problem in _secret_problems(rel, text)]


def _target(root: Path, rel: str) -> Path:
    path = root / rel
    if Path(rel).is_absolute() or ".." in Path(rel).parts:
        raise BootstrapError(f"caminho fora do alvo: {rel}")
    if path.exists() or path.is_symlink():
        raise BootstrapError(f"arquivo já existe, não sobrescrito: {rel}")
    parent = path.parent
    while not parent.exists():
        parent = parent.parent
    if not parent.resolve().is_relative_to(root.resolve()):
        raise BootstrapError(f"caminho fora do alvo: {rel}")
    return path


def _create(root: Path, files: list[tuple[str, str]]) -> None:
    paths = [(_target(root, rel), content) for rel, content in files]
    created = []
    try:
        for path, content in paths:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "x", encoding="utf-8") as handle:
                handle.write(content)
            created.append(path)
    except OSError as exc:
        for path in created:
            path.unlink(missing_ok=True)
        raise BootstrapError(f"falha ao criar arquivos; nada mantido: {exc}") from exc


def apply(root, plan, *, today) -> dict:
    root = Path(root)
    problems = validate_plan(plan)
    if problems:
        raise BootstrapError("plano recusado: " + "; ".join(problems))
    facts = diagnose(root)
    if facts["stops"]:
        raise BootstrapError("diagnóstico impede a configuração: " + "; ".join(facts["stops"]))
    if problem := _mode_problem(facts, plan):
        raise BootstrapError(f"plano recusado: {problem}")
    ops = operations(plan, today, facts["adoption"])
    if problems := _binding_problems(plan, root, ops):
        raise BootstrapError("plano recusado: " + "; ".join(problems))
    evidence = {
        "plan": plan,
        "applied_at": today,
        "diagnosis": facts,
        "created": {rel: _sha(content) for rel, content in ops},
    }
    record_file = (_plan_path(today), json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    if secrets := _content_secrets([record_file, *ops]):
        raise BootstrapError("conteúdo recusado, nada gravado: " + "; ".join(secrets))
    _create(root, [record_file, *ops])
    tools = _decided(plan, "P6") or []
    return {
        "files": [record_file[0], *(rel for rel, _ in ops)],
        "without_adapter": [tool for tool in tools if tool not in ADAPTERS],
    }


def _without_links(directory, names):
    # Links are left out of the H2 copy: copied, they would be read, or
    # written by the defect injection, at a destination outside the copy.
    return [
        name for name in names if name == ".git" or os.path.islink(os.path.join(directory, name))
    ]


def run_doctor(root) -> dict:
    proc = subprocess.run(
        [sys.executable, str(DOCTOR), str(root), "--format", "json"],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"summary": {"verdict": "ERRO"}, "findings": [], "error": proc.stderr.strip()}


def _inside(root: Path, path: Path) -> bool:
    return path.resolve().is_relative_to(root.resolve())


def _plan_file(root: Path) -> Path:
    found = sorted((root / "docs/evidence").glob("*-fes-bootstrap-plano.json"))
    if len(found) != 1:
        raise BootstrapError("plano aplicado não encontrado (ou mais de um) em docs/evidence/")
    if found[0].is_symlink() or not _inside(root, found[0]):
        raise BootstrapError("plano aplicado fora do alvo ou por link simbólico; recusado")
    return found[0]


def _evidence(root: Path) -> dict:
    evidence = json.loads(_plan_file(root).read_text(encoding="utf-8"))
    if problems := _creation_problems(evidence):
        raise BootstrapError("registro da aplicação incoerente; nada feito: " + "; ".join(problems))
    return evidence


def _creation_problems(evidence) -> list[str]:
    """`created` must be what the applied plan produces, never a preexisting file.

    This catches an edited list of created files. It does not authenticate the
    plan record: a whole record rewritten consistently is not detected.
    """
    if not isinstance(evidence, dict):
        return ["registro da aplicação malformado"]
    plan, created = evidence.get("plan"), evidence.get("created")
    applied_at, diagnosis = evidence.get("applied_at"), evidence.get("diagnosis")
    if not (
        isinstance(plan, dict)
        and isinstance(created, dict)
        and isinstance(applied_at, str)
        and isinstance(diagnosis, dict)
    ):
        return ["registro da aplicação malformado"]
    adoption = diagnosis.get("adoption") if _mode(plan) == "ADOPT" else None
    try:
        expected = {rel: _sha(content) for rel, content in operations(plan, applied_at, adoption)}
    except BootstrapError, KeyError, TypeError, ValueError, AttributeError:
        return ["plano aplicado não reproduz as operações; arquivos criados não conferem"]
    problems = []
    if created != expected:
        problems.append("lista de arquivos criados diverge das operações do plano aplicado")
    approved = plan.get("operations")
    if approved is not None:
        shown = {op.get("path"): op.get("sha256") for op in approved if isinstance(op, dict)}
        if shown != created:
            problems.append("lista de arquivos criados diverge das operações aprovadas")
    existing = set()
    if isinstance(adoption, dict):
        existing |= set(adoption.get("preserved") or {})
        existing |= set(adoption.get("entry") or [])
        if adoption.get("state"):
            existing.add(adoption["state"])
    if clash := sorted(set(created) & existing):
        problems.append("arquivo preexistente registrado como criado: " + ", ".join(clash))
    return problems


def _own_file(root: Path, rel: str) -> Path | None:
    path = root / rel
    if path.is_symlink() or not path.is_file() or not _inside(root, path):
        return None
    return path


def _binding(root: Path) -> dict:
    """The target and the configuration (plan and created files) a result applies to."""
    plan_file = _plan_file(root)
    current = {}
    for rel in json.loads(plan_file.read_text(encoding="utf-8"))["created"]:
        path = _own_file(root, rel)
        current[rel] = _sha(path.read_bytes()) if path else None
    configuration = {"plan": _sha(plan_file.read_bytes()), "files": current}
    return {
        "path": str(root.resolve()),
        "configuration": _sha(json.dumps(configuration, sort_keys=True)),
    }


def _environment(root: Path, agent: str) -> dict:
    def head(path):
        proc = _git(path, "rev-parse", "HEAD")
        return proc.stdout.strip() if proc and proc.returncode == 0 else None

    try:
        count = int(os.environ.get("GIT_CONFIG_COUNT", "0"))
    except ValueError:
        count = 0
    safe = [
        os.environ.get(f"GIT_CONFIG_VALUE_{n}", "")
        for n in range(count)
        if os.environ.get(f"GIT_CONFIG_KEY_{n}") == "safe.directory"
    ]
    return {
        "host": platform.node(),
        "user": getpass.getuser(),
        "agent": agent,
        "git_safe_directory": safe,
        "python": platform.python_version(),
        "fes_commit": head(FES_ROOT),
        "target_commit": head(root),
        "date": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def _errors(result: dict) -> list[str]:
    return sorted(f["rule"] for f in result.get("findings", []) if f.get("severity") == "error")


def verify(root, *, agent, assisted=None, current=False) -> list[dict]:
    """H1–H8. `current=True`: verification of the present state (SDD-0005),
    accepting legitimate evolution; otherwise the initial homologation."""
    root = Path(root)
    env = _environment(root, agent)
    evidence = _evidence(root)
    plan = evidence["plan"]
    created = evidence["created"]
    layout = _layout(
        plan, (evidence["diagnosis"].get("adoption") if _mode(plan) == "ADOPT" else None)
    )
    binding = _binding(root)
    results = {}

    def put(check, outcome, reason, command, validated_by):
        results[check] = {
            "id": check,
            "capabilities": CHECKS[check],
            "result": outcome,
            "reason": reason,
            "command": command,
            "validated_by": validated_by if outcome != NOT_RUN else None,
            "environment": env,
            "target": binding,
        }

    doctor = run_doctor(root)
    verdict = doctor.get("summary", {}).get("verdict")
    put(
        "H1",
        PASSED if verdict == "PASS" else FAILED,
        f"Doctor {verdict}; erros: {', '.join(_errors(doctor)) or 'nenhum'}",
        "doctor.py <alvo> --format json",
        "doctor",
    )

    dec = root / DEC_PATH
    dec_text = dec.read_text(encoding="utf-8") if _own_file(root, DEC_PATH) else ""
    if current and DEC_PATH in created and "related_ice: []" not in dec_text:
        reason = "DEC de origem ausente ou alterada; injeção padrão não aplicável"
        put("H2", NOT_RUN, reason, "", None)
    elif DEC_PATH in created and (root / "AGENTS.md").exists():
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "copia"
            shutil.copytree(root, copy, ignore=_without_links)
            dec_copy = copy / DEC_PATH
            dec_copy.write_text(
                dec_copy.read_text(encoding="utf-8").replace(
                    "related_ice: []", "related_ice: [ICE-9999]"
                ),
                encoding="utf-8",
            )
            with open(copy / "AGENTS.md", "a", encoding="utf-8") as handle:
                handle.write("\n[defeito injetado](nao-existe.md)\n")
            found = _errors(run_doctor(copy))
        put(
            "H2",
            PASSED if found == ["L2-LINK", "RL1"] else FAILED,
            f"defeitos injetados em cópia: link e ID; detectados: {', '.join(found) or 'nenhum'}",
            "doctor.py <cópia com defeitos> --format json",
            "doctor",
        )
    elif not _decided(plan, "P1"):
        put("H2", NOT_RUN, "sem DEC de origem (P1 não decidida)", "", None)
    else:
        put("H2", NOT_RUN, "sem DEC de origem: decisões no mecanismo existente", "", None)

    if "PROJECT_STATE.md" not in created:
        reason = f"estado existente preservado (`{layout['state']}`); o FES não o regrava"
        put("H3", NOT_RUN, reason, "", None)
    else:
        proc = subprocess.run(
            [sys.executable, str(PROGRESS), str(root), "--view", "focus", "--color", "never"],
            capture_output=True,
            text=True,
            check=False,
        )
        lines = proc.stdout.splitlines()
        active = next((line for line in lines if line.startswith("Atual")), "")
        step = next((line for line in lines if line.startswith("Próximo passo")), "")
        if current:
            # The state evolves after the record: recovery needs a declared next step.
            ok = proc.returncode == 0 and bool(step) and "não declarado" not in step
            detail = " ".join(step.split()) or "sem próximo passo"
        else:
            ok = (
                proc.returncode == 0
                and "I1.3" in active
                and "homologação H1–H8 do bootstrap" in proc.stdout
            )
            detail = active.strip() or "sem atividade atual"
        put(
            "H3",
            PASSED if ok else FAILED,
            f"saída {proc.returncode}; {detail}",
            "fes_progress.py <alvo> --view focus",
            "fes-progress",
        )

    if _decided(plan, "P1") and DEC_PATH not in created:
        reason = "decisões no mecanismo existente; registro da configuração proposto na migração"
        put("H4", NOT_RUN, reason, "", None)
    elif _decided(plan, "P1"):
        index_file = _own_file(root, "docs/decisions/README.md")
        index = index_file.read_text(encoding="utf-8") if index_file else ""
        cited = "DEC-0001-configuracao-inicial-fes.md" in index
        ok = dec.exists() and cited and results["H1"]["result"] == PASSED
        put(
            "H4",
            PASSED if ok else FAILED,
            f"DEC de origem {'existe' if dec.exists() else 'ausente'}; "
            f"{'citada' if cited else 'não citada'} no índice; H1 {results['H1']['result']}",
            "DEC de origem + índice + H1",
            "doctor",
        )
    else:
        put("H4", NOT_RUN, "P1 não decidida", "", None)

    put("H5", NOT_RUN, "requer sessão nova independente com o roteiro fixo de Q6", "", None)
    put("H6", NOT_RUN, "requer segunda sessão do agente", "", None)
    put("H7", NOT_RUN, "segundo agente diferente indisponível no ambiente", "", None)

    problems = []
    if "AGENTS.md" in created:
        agents_file = _own_file(root, "AGENTS.md")
        agents = agents_file.read_text(encoding="utf-8") if agents_file else ""
        if not agents_file:
            problems.append("AGENTS.md ausente")
        elif SECRET_MARKER not in agents:
            problems.append("regra fixa de segredos ausente")
        # P2 and P3 conformity is homologation only: the rules may evolve later.
        for question, marker in RULE_MARKERS.items() if not current else ():
            present = marker in agents
            if present != bool(_decided(plan, question)):
                state = "presente" if present else "ausente"
                problems.append(f"regra de {question} {state} contra o plano")
    find_secrets = _load_return().find_secrets
    secrets = sum(1 for _, path in _files(root) if find_secrets(_read_text(path)))
    if secrets:
        problems.append(f"{secrets} arquivo(s) com provável segredo")
    if "AGENTS.md" not in created and not problems:
        reason = "AGENTS.md existente preservado; regras propostas na migração; nenhum segredo"
        put("H8", NOT_RUN, reason, "", None)
    else:
        put(
            "H8",
            FAILED if problems else PASSED,
            "; ".join(problems) or "regras conforme o plano; nenhum segredo",
            "regras do AGENTS.md contra o plano + padrões de segredo",
            "fes-bootstrap",
        )

    for entry in assisted or []:
        if entry.get("id") in ASSISTED:
            if entry.get("result") != NOT_RUN:
                ref = entry.get("ref")
                path = Path(ref) if ref else None
                if path is not None and not path.is_absolute():
                    path = FES_ROOT / path
                if path is None or not path.is_file():
                    raise BootstrapError(
                        f"evidência da verificação assistida {entry['id']} ausente ou "
                        f"inexistente: {ref!r}"
                    )
            results[entry["id"]].update(
                result=entry["result"],
                validated_by=entry.get("validated_by"),
                reason=entry.get("reason") or "",
                ref=entry.get("ref"),
            )
    return [results[check] for check in CHECKS]


def capability_states(results, plan) -> dict:
    """Declared, proven and current verification per capability (DEC-0020)."""
    by_id = {r["id"]: r for r in results}
    states = {}
    for capability, (_, checks) in CAPABILITIES.items():
        verification, evidence, markers = {}, {}, []
        failed, passed = [], []
        for check, state in checks:
            entry = by_id.get(check, {"result": NOT_RUN})
            outcome = entry["result"]
            verification[check] = outcome
            if outcome == NOT_RUN:
                evidence[check] = "ausente"
                if "não verificado" not in markers:
                    markers.append("não verificado")
                continue
            validated = entry.get("validated_by") in VALIDATORS[check]
            evidence[check] = "validada" if validated else "existente"
            if state is None:
                continue
            if outcome == FAILED:
                failed.append(LADDER.index(state))
            elif validated:
                passed.append(LADDER.index(state))
        deferred = [
            q for q in DECISIONS.get(capability, ()) if plan["answers"][q]["origin"] == "adiada"
        ]
        if deferred:
            ceiling = min(failed + [LADDER.index("instalada")])
            markers.append("adiada")
        else:
            ceiling = min(failed) if failed else len(LADDER)
        reachable = [index for index in passed if index < ceiling]
        proven = LADDER[max(reachable)] if reachable else "proposta"
        states[capability] = {
            "declared": proven,
            "proven": proven,
            "markers": markers,
            "verification": verification,
            "evidence": evidence,
            "deferred": deferred,
        }
    return states


def _adoption(evidence):
    plan = evidence["plan"]
    return evidence["diagnosis"].get("adoption") if _mode(plan) == "ADOPT" else None


def _profile(plan, states, results, today, adoption=None):
    layout = _layout(plan, adoption)
    by_id = {r["id"]: r for r in results}
    env = next(iter(by_id.values()))["environment"]
    environment = f"{env['host']}, {env['user']}, {env['agent']}"
    rows = []
    for capability, (title, checks) in CAPABILITIES.items():
        state = states[capability]
        declared = state["declared"] + (
            ", " + ", ".join(state["markers"]) if state["markers"] else ""
        )
        current = ", ".join(f"{h} {r}" for h, r in state["verification"].items())
        validators = sorted(
            {by_id[h]["validated_by"] for h, _ in checks if by_id[h].get("validated_by")}
        )
        rows.append(
            f"| {capability} {title} | repositório | {declared} | {state['proven']} | {current} "
            f"| `{_report_path(today)}` | {', '.join(validators) or '—'} | {environment} "
            f"| plano aprovado em {today} |"
        )
    p2 = _decided(plan, "P2")
    p3 = _decided(plan, "P3")
    limits = [
        f"memória privada do agente: {p2}" if p2 else "memória privada do agente: adiada",
        f"fontes externas: {p3}" if p3 else "fontes externas: adiada",
    ]
    limits.append("sem segredos (regra fixa do FES)")
    decisions = layout["decisions"] if _decided(plan, "P1") else None
    places = [f"`{decisions['path']}/`"] if decisions else []
    places += [f"`{layout['state']}`", "`docs/evidence/`"]
    recovery = f"`{layout['state']}`"
    if decisions:
        recovery += (
            " → `"
            + (
                "docs/decisions/README.md"
                if layout["dec_created"]
                else decisions["index"] or decisions["path"]
            )
            + "`"
        )
    text = _render(
        "fes-profile.md.tmpl",
        name=plan["project"]["name"],
        mode=layout["mode"],
        date=today,
        report=_report_path(today),
        where=", ".join(places),
        who="responsável aprova; agente redige"
        if _decided(plan, "P4") == "responsável"
        else (_decided(plan, "P4") or "adiado"),
        recovery=recovery,
        limits="; ".join(limits),
        capabilities="\n".join(rows),
    )
    if not adoption:
        return text
    reused = [
        f"| {role} | `{rel}` | existente, não avaliado pelo FES | preservado sem alteração |"
        for role, rel in (
            ("Estado", layout["state"] if layout["state_reused"] else None),
            ("Decisões", decisions["path"] if layout["decisions_reused"] and decisions else None),
        )
        if rel
    ]
    reused += [
        f"| {m['name']} | `{m['executable'] or m['config']}` | {m['state']} | {m['gap']} |"
        for m in adoption["mechanisms"]
    ]
    return text + (
        "\n## Mecanismos existentes reaproveitados\n\n"
        "Estado observado no diagnóstico, somente leitura; não eleva nenhuma capacidade "
        f"acima. Proposta de migração em `{_migration_path(today)}`.\n\n"
        "| Mecanismo | Onde | Estado observado | Lacuna |\n|---|---|---|---|\n"
        + ("\n".join(reused) or "| — | — | — | nenhum mecanismo reaproveitado |")
        + "\n"
    )


def _report(evidence, states, results, today, files):
    plan = evidence["plan"]
    adoption = _adoption(evidence)
    lines = [
        f"# Evidências — FES Bootstrap v0 {_mode(plan)}, {today}",
        "",
        f"Alvo: `{evidence['diagnosis']['path']}`. Plano aprovado: "
        f'"{plan["approval"]["statement"]}" (`{_plan_path(today)}`).',
        "",
        _authorization(plan),
        "",
        f"Vínculo: plano aplicado ao alvo `{plan['target']['path']}` com as "
        f"{len(plan['operations'])} operações apresentadas, conferidas por hash na aplicação. "
        "O vínculo garante que o aplicado é o apresentado; não comprova a aprovação humana."
        if "target" in plan
        else "Vínculo: plano aplicado sem vínculo ao alvo (anterior à revisão da PR #4).",
        "",
        "## Diagnóstico (antes de qualquer escrita)",
        "",
        "| Fato | Valor |",
        "|---|---|",
    ]
    facts = evidence["diagnosis"]
    for key in ("git", "writable", "entry_points", "memory_artifacts"):
        lines.append(f"| {key} | `{json.dumps(facts[key], ensure_ascii=False)}` |")
    lines += [
        f"| external_references | {facts['external_references']} |",
        f"| secret_files | {facts['secret_files']} |",
        "",
        "## Respostas e origens",
        "",
        "| Pergunta | Escolha | Origem |",
        "|---|---|---|",
    ]
    for question, title in QUESTIONS.items():
        item = plan["answers"][question]
        lines.append(f"| {question} {title} | {item.get('choice', '—')} | {item['origin']} |")
    lines += [
        "",
        "## Consultoria",
        "",
        "Fatos citados com a origem (chave do diagnóstico acima ou identificação).",
        "",
        "| Pergunta | Fato (origem) | Recomendação e justificativa | Alternativas | Custo "
        "| Risco | Decisão do responsável |",
        "|---|---|---|---|---|---|---|",
    ]
    for question in QUESTIONS:
        c = plan["answers"][question].get("consultation")
        if not c:
            continue
        alternatives = "; ".join(c["alternatives"]) or f"nenhuma: {c.get('alternatives_reason')}"
        lines.append(
            f"| {question} | {c['fact']} ({', '.join(c['fact_source'])}) | "
            f"{c['recommendation']}: {c['justification']} | {alternatives} | {c['cost']} | "
            f"{c['risk']} | {c['decision']} |"
        )
    lines += [
        "",
        "## Verificações",
        "",
        "| ID | Resultado | Validada por | Detalhe |",
        "|---|---|---|---|",
    ]
    for entry in results:
        detail = entry["reason"] + (f" (`{entry['ref']}`)" if entry.get("ref") else "")
        lines.append(
            f"| {entry['id']} | {entry['result']} | {entry.get('validated_by') or '—'} | {detail} |"
        )
    lines += [
        "",
        "## Estados (declarado, comprovado, verificação atual)",
        "",
        "| Capacidade | Declarado | Comprovado | Evidência | Marcadores |",
        "|---|---|---|---|---|",
    ]
    for capability, state in states.items():
        evid = ", ".join(f"{h} {s}" for h, s in state["evidence"].items())
        lines.append(
            f"| {capability} | {state['declared']} | {state['proven']} | {evid} "
            f"| {', '.join(state['markers']) or '—'} |"
        )
    if adoption:
        lines += [
            "",
            "## Arquivos preexistentes preservados",
            "",
            f"Equivalências e propostas em `{_migration_path(evidence['applied_at'])}`. "
            "SHA-256 do diagnóstico anterior à aplicação, conferido de novo no registro:",
            "",
            "| Arquivo | SHA-256 |",
            "|---|---|",
            *(f"| `{rel}` | `{sha}` |" for rel, sha in adoption["preserved"].items()),
        ]
    env = results[0]["environment"]
    safe = env.get("git_safe_directory") or []
    adjustment = (
        "; `safe.directory` por `GIT_CONFIG_*`: " + ", ".join(f"`{s}`" for s in safe)
        if safe
        else "; nenhum ajuste de `safe.directory` por `GIT_CONFIG_*`"
    )
    lines += [
        "",
        "## Ambiente",
        "",
        f"Host `{env['host']}`, usuário `{env['user']}`, agente {env['agent']}, Python "
        f"{env['python']}, FES `{env['fes_commit']}`, alvo `{env['target_commit']}`, "
        f"{env['date']}{adjustment}.",
        "",
        "## Arquivos criados pelo bootstrap (reversão: remover só estes)",
        "",
        *(f"- `{rel}`" for rel in files),
        "",
    ]
    return "\n".join(lines)


def _known(check) -> bool:
    return isinstance(check, str) and check in CHECKS


def _results_problems(results, binding) -> list[str]:
    if not isinstance(results, list) or not all(isinstance(r, dict) for r in results):
        return ["resultados devem ser uma lista de objetos, um por verificação"]
    ids = [r.get("id") for r in results]
    problems = []
    if unknown := [check for check in ids if not _known(check)]:
        problems.append(f"{len(unknown)} identificador(es) desconhecido(s)")
    if duplicated := sorted({c for c in ids if _known(c) and ids.count(c) > 1}):
        problems.append("identificadores duplicados: " + ", ".join(duplicated))
    if missing := [check for check in CHECKS if check not in ids]:
        problems.append("verificações ausentes: " + ", ".join(missing))
    for entry in results:
        check = entry.get("id")
        if not _known(check):
            continue
        if entry.get("result") not in OUTCOMES:
            problems.append(f"{check}: resultado inválido (esperado {', '.join(OUTCOMES)})")
        elif entry["result"] == NOT_RUN and entry.get("validated_by") is not None:
            problems.append(f"{check}: não executada não pode ter validador")
        if entry.get("target") != binding:
            problems.append(f"{check}: resultado de outro alvo ou de outra configuração")
    return problems


def _reverified(root: Path, results: list[dict]) -> list[dict]:
    """Automated checks run again; a declared result or validator is never enough."""
    given = {entry["id"]: entry for entry in results}
    environment = given["H1"].get("environment")
    agent = environment.get("agent") if isinstance(environment, dict) else None
    if not isinstance(agent, str) or not agent.strip():
        raise BootstrapError("resultados recusados: ambiente sem agente")
    assisted = [
        {key: given[check].get(key) for key in ("id", "result", "validated_by", "reason", "ref")}
        for check in ASSISTED
        if given[check]["result"] != NOT_RUN
    ]
    fresh = verify(root, agent=agent, assisted=assisted)
    diverging = [
        entry["id"]
        for entry in fresh
        if (entry["result"], entry["validated_by"])
        != (given[entry["id"]]["result"], given[entry["id"]].get("validated_by"))
    ]
    if diverging:
        raise BootstrapError(
            "resultados recusados: divergem da verificação atual em " + ", ".join(diverging)
        )
    return fresh


def _overwrite(root: Path, rel: str, content: str) -> None:
    """Atomic replacement inside the target: never writes into the old inode,
    which a hard link may share with a file outside the target."""
    path = root / rel
    if path.is_symlink() or not _inside(root, path.parent):
        raise BootstrapError(f"{rel}: escrita recusada (link simbólico ou fora do alvo)")
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".fes-bootstrap-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(content)
        os.chmod(temporary, path.stat().st_mode & 0o7777)
        os.replace(temporary, path)
    except OSError as exc:
        Path(temporary).unlink(missing_ok=True)
        raise BootstrapError(f"{rel}: falha ao regravar; arquivo original mantido") from exc


def record(root, results, *, today) -> list[str]:
    root = Path(root)
    evidence = _evidence(root)
    for rel, expected in evidence["created"].items():
        path = _own_file(root, rel)
        if path is None or _sha(path.read_bytes()) != expected:
            raise BootstrapError(f"{rel} alterado depois da aplicação; registro recusado")
    adoption = _adoption(evidence)
    for rel, expected in (adoption or {}).get("preserved", {}).items():
        path = _own_file(root, rel)
        if path is None or _sha(path.read_bytes()) != expected:
            raise BootstrapError(f"arquivo preexistente {rel} alterado; registro recusado")
    if problems := _results_problems(results, _binding(root)):
        raise BootstrapError("resultados recusados: " + "; ".join(problems))
    results = _reverified(root, results)
    plan = evidence["plan"]
    states = capability_states(results, plan)
    files = [_plan_path(evidence["applied_at"]), *evidence["created"]]
    new = [
        (PROFILE, _profile(plan, states, results, today, adoption)),
    ]
    files += [rel for rel, _ in new] + [_report_path(today)]
    new.append((_report_path(today), _report(evidence, states, results, today, files)))
    # Only a state the apply created, and whose hash was just checked, is rewritten.
    rewrite = "PROJECT_STATE.md" in evidence["created"]
    state = (
        _state(plan, evidence["applied_at"], recorded=True, layout=_layout(plan, adoption))
        if rewrite
        else ""
    )
    if secrets := _content_secrets([*new, ("PROJECT_STATE.md", state)]):
        raise BootstrapError("conteúdo recusado, nada gravado: " + "; ".join(secrets))
    _create(root, new)
    if rewrite:
        _overwrite(root, "PROJECT_STATE.md", state)
    return [rel for rel, _ in new] + (["PROJECT_STATE.md"] if rewrite else [])


def _declared_states(root: Path) -> dict:
    """Declared state and cited evidence per capability, from the profile table."""
    path = _own_file(root, PROFILE)
    declared = {}
    for line in path.read_text(encoding="utf-8").splitlines() if path else []:
        cells = line.split("|")
        if len(cells) < 8 or not re.fullmatch(r" C\d .*", cells[1]):
            continue
        state = cells[3].split(",")[0].strip()
        ref = re.search(r"`([^`]+)`", cells[6])
        declared[cells[1].split()[0]] = {
            "state": state if state in LADDER else None,
            "ref": ref.group(1) if ref else None,
        }
    return declared


def compare(root, results, plan) -> dict:
    """Declared (profile) against the current verification, rules of DEC-0020."""
    root = Path(root)
    by_id = {r["id"]: r for r in results}
    states = capability_states(results, plan)
    declared = _declared_states(root)
    comparison = {}
    for capability, (title, checks) in CAPABILITIES.items():
        entry = declared.get(capability, {})
        stated, ref = entry.get("state"), entry.get("ref")
        proven = states[capability]["proven"]
        findings = []
        if stated is None:
            # Nothing can be proven against a missing declaration: never a PASS.
            findings.append(
                (
                    "L4-PROFILE",
                    "error",
                    "estado declarado ausente, inválido ou ilegível no perfil; "
                    "comparação impossível",
                )
            )
        if ref and not (_contained(root, ref) and (root / ref).is_file()):
            findings.append(
                ("L4-EVIDENCE", "error", f"evidência citada no perfil inexistente: {ref}")
            )
        refuting = [
            check
            for check, state in checks
            if state
            and stated
            and by_id[check]["result"] == FAILED
            and LADDER.index(state) <= LADDER.index(stated)
        ]
        if refuting:
            findings.append(
                (
                    "L4-REFUTED",
                    "error",
                    f"verificação atual falhou ({', '.join(refuting)}) em estado até o declarado",
                )
            )
        elif stated and LADDER.index(stated) > LADDER.index(proven):
            findings.append(
                ("L4-DECLARED", "error", f"declarado `{stated}` acima do comprovado `{proven}`")
            )
        elif stated and LADDER.index(proven) > LADDER.index(stated):
            findings.append(
                ("L4-OUTDATED", "warning", f"comprovado `{proven}` acima do declarado `{stated}`")
            )
        comparison[capability] = {
            "title": title,
            "declared": stated,
            "evidence_ref": ref,
            "evidence_exists": bool(ref and _contained(root, ref) and (root / ref).is_file()),
            "proven": proven,
            "markers": states[capability]["markers"],
            "verification": [
                {
                    "check": check,
                    "state": state,
                    "result": by_id[check]["result"],
                    "reason": by_id[check]["reason"],
                    "validated_by": by_id[check]["validated_by"],
                }
                for check, state in checks
            ],
            "findings": [{"rule": r, "severity": s, "message": m} for r, s, m in findings],
        }
    return comparison


def _status(root: Path, rel: str, *expected: str) -> str:
    path = _own_file(root, rel)
    if path is None:
        return "ausente"
    return "inalterado" if _sha(path.read_bytes()) in expected else "alterado"


def review(root, *, agent="fes-bootstrap review") -> dict:
    """REVIEW, strictly read-only (SDD-0005): differences and gaps, never repairs."""
    root = Path(root)
    facts = diagnose(root)
    if facts["mode"] != "REVIEW" or any("fora do alvo" in stop for stop in facts["stops"]):
        raise BootstrapError(
            "REVIEW exige alvo configurado pelo FES, contido no alvo: "
            + ("; ".join(facts["stops"]) or f"modo {facts['mode']}")
        )
    out = {
        "mode": "REVIEW",
        "bootstrap": False,
        "record": None,
        "reason": None,
        "created": {},
        "preserved": {},
        "deferred": [],
        "current": [],
        "capabilities": {},
        "gaps": [],
    }
    if not sorted((root / "docs/evidence").glob("*-fes-bootstrap-plano.json")):
        out["reason"] = "perfil sem plano aplicado pelo bootstrap; capacidades não comparadas"
        return out
    out["bootstrap"] = True
    try:
        evidence = _evidence(root)
    except (BootstrapError, json.JSONDecodeError) as exc:
        out["record"] = f"incoerente: {exc}"
        out["reason"] = "registro da aplicação incoerente ou de outra versão do FES"
        out["gaps"].append(f"registro da aplicação não reconciliado: {exc}")
        return out
    out["record"] = "coerente"
    plan = evidence["plan"]
    adoption = _adoption(evidence) or {}
    # The record rewrites the state it created: that version is not evolution.
    recorded_state = _sha(
        _state(plan, evidence["applied_at"], recorded=True, layout=_layout(plan, adoption or None))
    )
    out["created"] = {
        rel: _status(root, rel, sha, *([recorded_state] if rel == "PROJECT_STATE.md" else []))
        for rel, sha in evidence["created"].items()
    }
    out["preserved"] = {
        rel: _status(root, rel, sha) for rel, sha in adoption.get("preserved", {}).items()
    }
    out["gaps"] += [
        f"arquivo criado pelo bootstrap ausente: {rel}"
        for rel, status in out["created"].items()
        if status == "ausente"
    ]
    out["deferred"] = _deferred(plan)
    out["gaps"] += [f"{q} {QUESTIONS[q]}: decisão adiada no bootstrap" for q in out["deferred"]]
    results = verify(root, agent=agent, current=True)
    out["current"] = [{k: r[k] for k in ("id", "result", "reason")} for r in results]
    out["capabilities"] = compare(root, results, plan)
    out["gaps"] += [
        f"{capability}: {finding['message']}"
        for capability, item in out["capabilities"].items()
        for finding in item["findings"]
        if finding["severity"] == "error"
    ]
    out["gaps"] += [f"{m['name']}: {m['gap']}" for m in adoption.get("mechanisms", [])]
    return out


def _today(value):
    return value or datetime.date.today().isoformat()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="fes-bootstrap", description="FES Bootstrap v0: NEW, ADOPT e REVIEW."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    cmd = commands.add_parser("diagnose", help="fatos somente leitura do alvo (JSON)")
    cmd.add_argument("root")
    cmd = commands.add_parser("preview", help="vínculo ao alvo e operações a apresentar (JSON)")
    cmd.add_argument("root")
    cmd.add_argument("--plan", required=True, type=Path)
    cmd.add_argument("--today")
    cmd = commands.add_parser("apply", help="aplica o plano aprovado, sem sobrescrita")
    cmd.add_argument("root")
    cmd.add_argument("--plan", required=True, type=Path)
    cmd.add_argument("--today")
    cmd = commands.add_parser("verify", help="executa H1–H8 automatizáveis (JSON)")
    cmd.add_argument("root")
    cmd.add_argument("--agent", required=True)
    cmd.add_argument("--assisted", type=Path, help="resultados de H5/H6 assistidas (JSON)")
    cmd = commands.add_parser("review", help="REVIEW somente leitura: diferenças e lacunas (JSON)")
    cmd.add_argument("root")
    cmd.add_argument("--agent", default="fes-bootstrap review")
    cmd = commands.add_parser("record", help="registra estados e evidências")
    cmd.add_argument("root")
    cmd.add_argument("--results", required=True, type=Path)
    cmd.add_argument("--today")
    args = parser.parse_args(argv)
    try:
        if args.command == "diagnose":
            output = diagnose(args.root)
        elif args.command == "preview":
            plan = json.loads(args.plan.read_text(encoding="utf-8"))
            output = preview(args.root, plan, today=_today(args.today))
        elif args.command == "apply":
            plan = json.loads(args.plan.read_text(encoding="utf-8"))
            output = apply(args.root, plan, today=_today(args.today))
        elif args.command == "verify":
            assisted = (
                json.loads(args.assisted.read_text(encoding="utf-8")) if args.assisted else None
            )
            output = verify(args.root, agent=args.agent, assisted=assisted)
        elif args.command == "review":
            output = review(args.root, agent=args.agent)
        else:
            results = json.loads(args.results.read_text(encoding="utf-8"))
            output = record(args.root, results, today=_today(args.today))
    except BootstrapError as exc:
        print(f"fes-bootstrap: {exc}", file=sys.stderr)
        return 1
    except (OSError, json.JSONDecodeError) as exc:
        print(f"fes-bootstrap: falha: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
