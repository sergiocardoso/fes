"""Verificações L1 (estrutura) e L2 (coerência) definidas no SDD-0001."""

import datetime
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

import yaml

from fes_doctor.markdown import anchors, blank_fenced, citations, iter_links

REQUIRED_FILES = ("AGENTS.md", "PROJECT_STATE.md", "docs/decisions/README.md")
IGNORED_DIRS = {
    ".git",
    ".fes",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
}
FOLDERS = {"DEC": "docs/decisions", "ICE": "docs/ice", "SDD": "docs/sdd", "EVAL": "docs/evals"}
FIELDS = {
    "DEC": (
        "id title type status created owners supersedes superseded_by related_ice "
        "related_sdds related_issues related_prs sources"
    ),
    "ICE": (
        "id title type status created owners related_decisions related_sdds related_issues sources"
    ),
    "SDD": (
        "id title status created owners related_ice related_decisions related_issues "
        "components sources"
    ),
    "EVAL": "id title type status created owners target related_sdds related_decisions sources",
}
OPTIONAL_FIELDS = {"related_decisions", "related_ice", "related_sdds", "related_evals"}
STATUSES = {
    "DEC": {"proposed", "accepted", "rejected", "deprecated", "superseded"},
    "ICE": {"active", "concluded", "abandoned"},
    "SDD": {"proposed", "accepted", "implemented", "superseded"},
    "EVAL": {"proposed", "ready", "executed", "superseded"},
}
TYPES = {
    "DEC": {"architecture", "product", "ux", "data", "security", "operation", "business", "ai"},
    "ICE": {"investigation"},
    "EVAL": {"evaluation"},
}
EXTERNAL_RELATIONS = {"related_issues", "related_prs"}
SCALAR_FIELDS = {"id", "title", "status", "type", "target"}
ID_RE = re.compile(r"(DEC|ICE|SDD|EVAL)-\d{4}")
FILE_ID_RE = re.compile(r"((DEC|ICE|SDD|EVAL)-\d{4})?")
PREFIX_RE = re.compile(r"(DEC|ICE|SDD|EVAL)-")
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)
SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:")
INDEX_ROW = re.compile(
    r"\|\s*\[(DEC-\d{4})\]\(([^)]+)\)\s*\|.*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*"
)

CRITERIA = (
    "L1-REQUIRED",
    "L2-FRONTMATTER",
    "L2-FIELDS",
    "L2-UNKNOWN-FIELD",
    "L2-SHAPE",
    "L2-ID",
    "L2-STATUS",
    "L2-TYPE",
    "L2-SOURCES",
    "L2-CONTAINMENT",
    "L2-LINK",
    "L2-ANCHOR",
    "L2-DEC-INDEX",
    "RL1",
    "RL2",
    "RL3",
    "RL5",
    "RL6",
    "RL7",
)


class _TextDatesLoader(yaml.SafeLoader):
    """SafeLoader that keeps dates as text, so RL7 judges them instead of PyYAML."""


_TextDatesLoader.yaml_implicit_resolvers = {
    first: [(tag, regex) for tag, regex in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}

MANUAL_CRITERIA = {
    "RL6": "Revisão humana (SDD-0001, RL6): components cobre a tabela de componentes do SDD",
}


@dataclass
class Document:
    file: str
    kind: str
    meta: dict
    body: list[str]
    body_offset: int

    @property
    def id(self) -> str | None:
        value = self.meta.get("id")
        return value if isinstance(value, str) else None

    def relations(self) -> dict[str, list]:
        result = {}
        for name, value in self.meta.items():
            internal = name.startswith("related_") and name not in EXTERNAL_RELATIONS
            if (internal or name == "supersedes") and isinstance(value, list):
                result[name] = [item for item in value if isinstance(item, str)]
        successor = self.meta.get("superseded_by")
        if isinstance(successor, str):
            result["superseded_by"] = [successor]
        return result


@dataclass
class Findings:
    items: list[dict] = field(default_factory=list)
    inspected: set[str] = field(default_factory=set)

    def add(self, rule, file, message, evidence, line=None, severity="error"):
        finding = {
            "rule": rule,
            "level": "L1" if rule.startswith("L1") else "L2",
            "severity": severity,
            "file": file,
        }
        if line is not None:
            finding["line"] = line
        finding.update(message=message, evidence=str(evidence))
        self.items.append(finding)


def run_checks(root: Path) -> tuple[list[dict], list[dict], list[str]]:
    """Findings, criteria and the paths whose content or existence was inspected."""
    root = Path(root)
    findings = Findings()
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            findings.add("L1-REQUIRED", rel, "Artefato obrigatório ausente", rel)
        elif _inside(root, root / rel):
            findings.inspected.add(_real_rel(root, root / rel))
    documents, known_ids = _load_documents(root, findings)
    for doc in documents:
        _check_fields(root, doc, findings)
    _check_relations(documents, known_ids, findings)
    _check_links(root, findings)
    _check_decision_index(root, documents, findings)
    unique = {tuple(f.items()): f for f in findings.items}.values()
    items = sorted(unique, key=lambda f: (f["file"], f.get("line", 0), f["rule"], f["message"]))
    return items, _criteria(items), sorted(findings.inspected)


def _inside(root: Path, path: Path) -> bool:
    return path.resolve().is_relative_to(root.resolve())


def _real_rel(root: Path, path: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def _report_outside(findings: Findings, rel: str, path: Path):
    findings.add(
        "L2-CONTAINMENT",
        rel,
        "Arquivo resolve para fora do repositório (link simbólico); conteúdo não lido",
        path.resolve(),
    )


def _criteria(findings: list[dict]) -> list[dict]:
    result = []
    for rule in CRITERIA:
        if rule in MANUAL_CRITERIA:
            result.append({"id": rule, "verdict": "NOT_RUN", "evidence": MANUAL_CRITERIA[rule]})
            continue
        errors = sum(1 for f in findings if f["rule"] == rule and f["severity"] == "error")
        warnings = sum(1 for f in findings if f["rule"] == rule and f["severity"] == "warning")
        evidence = f"{errors} erro(s), {warnings} aviso(s)"
        result.append({"id": rule, "verdict": "FAIL" if errors else "PASS", "evidence": evidence})
    return result


def _load_documents(root: Path, findings: Findings):
    documents, known_ids = [], set()
    seen: dict[str, str] = {}
    for kind, folder in FOLDERS.items():
        directory = root / folder
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            prefix = PREFIX_RE.match(path.name)
            if not prefix:
                continue
            rel = path.relative_to(root).as_posix()
            if prefix.group(1) != kind:
                message = f"Documento {prefix.group(1)} fora de {folder}"
                findings.add("L2-ID", rel, message, path.name)
                continue
            if not _inside(root, path):
                _report_outside(findings, rel, path)
                continue
            findings.inspected.add(_real_rel(root, path))
            file_id = FILE_ID_RE.match(path.name).group(1)
            if file_id:
                known_ids.add(file_id)
            doc = _parse(path, rel, kind, findings)
            if doc is None:
                continue
            doc_id = doc.id
            if not isinstance(doc_id, str) or not ID_RE.fullmatch(doc_id):
                findings.add("L2-ID", rel, "ID ausente ou fora do formato PREFIXO-####", doc_id)
            elif not doc_id.startswith(kind) or not path.name.startswith(f"{doc_id}-"):
                findings.add("L2-ID", rel, "ID difere do nome do arquivo ou da pasta", doc_id)
            elif doc_id in seen:
                findings.add("L2-ID", rel, f"ID duplicado; já usado em {seen[doc_id]}", doc_id)
            else:
                seen[doc_id] = rel
                known_ids.add(doc_id)
            documents.append(doc)
    return documents, known_ids


def _parse(path: Path, rel: str, kind: str, findings: Findings):
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER.match(text)
    if not match:
        findings.add("L2-FRONTMATTER", rel, "Cabeçalho YAML ausente no início do arquivo", "---", 1)
        return None
    try:
        meta = yaml.load(match.group(1), Loader=_TextDatesLoader)
    except yaml.YAMLError as exc:
        findings.add("L2-FRONTMATTER", rel, "Cabeçalho YAML inválido", str(exc).splitlines()[0], 1)
        return None
    if not isinstance(meta, dict):
        findings.add("L2-FRONTMATTER", rel, "Cabeçalho YAML não é um mapeamento", type(meta), 1)
        return None
    for key in [key for key in meta if not isinstance(key, str)]:
        findings.add("L2-SHAPE", rel, "Chave do cabeçalho deve ser texto", key)
        del meta[key]
    body = blank_fenced(text[match.end() :])
    return Document(rel, kind, meta, body, match.group(0).count("\n"))


def _check_fields(root: Path, doc: Document, findings: Findings):
    required = FIELDS[doc.kind].split()
    meta, rel = doc.meta, doc.file
    missing = [name for name in required if name not in meta]
    if missing:
        findings.add("L2-FIELDS", rel, "Campos obrigatórios ausentes", ", ".join(missing))
    for name in meta:
        if name not in required and name not in OPTIONAL_FIELDS:
            findings.add(
                "L2-UNKNOWN-FIELD", rel, "Campo não previsto no SDD-0001", name, severity="warning"
            )
    for name, value in meta.items():
        is_list = name in {"owners", "supersedes", "sources", "components"} or name.startswith(
            "related_"
        )
        if is_list and not isinstance(value, list):
            findings.add("L2-SHAPE", rel, f"'{name}' deve ser uma lista", value)
        elif is_list and not all(isinstance(item, str) for item in value):
            findings.add("L2-SHAPE", rel, f"Elementos de '{name}' devem ser texto", value)
        elif name == "superseded_by" and value is not None and not isinstance(value, str):
            findings.add("L2-SHAPE", rel, "'superseded_by' deve ser nulo ou um ID", value)
        elif name in SCALAR_FIELDS and not isinstance(value, str):
            findings.add("L2-SHAPE", rel, f"'{name}' deve ser texto", value)
    status, doc_type = meta.get("status"), meta.get("type")
    if isinstance(status, str) and status not in STATUSES[doc.kind]:
        findings.add("L2-STATUS", rel, f"Status não permitido para {doc.kind}", status)
    if doc.kind in TYPES and isinstance(doc_type, str) and doc_type not in TYPES[doc.kind]:
        findings.add("L2-TYPE", rel, f"Tipo não permitido para {doc.kind}", doc_type)
    if "created" in meta and not _is_iso_date(meta["created"]):
        findings.add("RL7", rel, "'created' deve estar em YYYY-MM-DD", meta["created"])
    sources = meta.get("sources")
    for source in sources if isinstance(sources, list) else []:
        if not isinstance(source, str):
            continue
        problem = _local_reference_problem(root, root, source, findings.inspected)
        if problem:
            findings.add("L2-SOURCES", rel, f"Fonte local não verificável: {problem}", source)


def _is_iso_date(value) -> bool:
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            datetime.date.fromisoformat(value)
        except ValueError:
            return False
        return True
    return False


def _check_relations(documents: list[Document], known_ids: set[str], findings: Findings):
    by_id = {doc.id: doc for doc in documents if isinstance(doc.id, str)}
    components = set()
    for doc in documents:
        if doc.kind == "SDD" and isinstance(doc.meta.get("components"), list):
            components.update(map(str, doc.meta["components"]))
    for doc in documents:
        relations = doc.relations()
        for name, refs in relations.items():
            for ref in refs:
                if ref not in known_ids:
                    message = f"Referência a documento inexistente em '{name}'"
                    findings.add("RL1", doc.file, message, ref)
        _check_supersession(doc, by_id, findings)
        declared = {ref for refs in relations.values() for ref in refs} | {doc.id}
        for cited, line in citations(doc.body).items():
            if cited not in declared:
                findings.add(
                    "RL3",
                    doc.file,
                    "ID citado no corpo sem constar nos metadados de relação",
                    cited,
                    doc.body_offset + line,
                )
        target = doc.meta.get("target")
        if doc.kind == "EVAL" and isinstance(target, str) and target not in components:
            findings.add("RL5", doc.file, "'target' não consta em components de nenhum SDD", target)


def _check_supersession(doc: Document, by_id: dict, findings: Findings):
    for old in doc.relations().get("supersedes", []):
        if old in by_id and by_id[old].meta.get("superseded_by") != doc.id:
            findings.add("RL2", doc.file, f"{old} não aponta de volta em 'superseded_by'", old)
    successor = doc.meta.get("superseded_by")
    if isinstance(successor, str) and successor in by_id:
        if doc.id not in by_id[successor].relations().get("supersedes", []):
            findings.add(
                "RL2", doc.file, f"{successor} não lista este documento em 'supersedes'", successor
            )
    if (doc.meta.get("status") == "superseded") != bool(successor):
        findings.add(
            "RL2",
            doc.file,
            "Status 'superseded' e 'superseded_by' preenchido devem andar juntos",
            f"status={doc.meta.get('status')}, superseded_by={successor}",
        )


def _markdown_files(root: Path):
    for directory, subdirs, files in os.walk(root):
        subdirs[:] = sorted(d for d in subdirs if d not in IGNORED_DIRS)
        for name in sorted(files):
            if name.endswith(".md"):
                yield Path(directory) / name


def _check_links(root: Path, findings: Findings):
    anchor_cache: dict[Path, set[str]] = {}
    for path in _markdown_files(root):
        rel = path.relative_to(root).as_posix()
        if not _inside(root, path):
            _report_outside(findings, rel, path)
            continue
        findings.inspected.add(_real_rel(root, path))
        for line, target in iter_links(path.read_text(encoding="utf-8")):
            if SCHEME.match(target):
                continue
            problem = _local_reference_problem(
                root, path.parent, target, findings.inspected, anchor_cache, path
            )
            if problem:
                rule = "L2-ANCHOR" if problem == "âncora inexistente" else "L2-LINK"
                findings.add(rule, rel, f"Link interno inválido: {problem}", target, line)


def _local_reference_problem(root, base, reference, inspected, cache=None, current=None):
    if SCHEME.match(reference):
        return None
    cache = {} if cache is None else cache
    path_part, _, anchor = reference.partition("#")
    path_part, anchor = unquote(path_part), unquote(anchor)
    if not path_part:
        destination = current or base
    elif path_part.startswith("/"):
        destination = root / path_part.lstrip("/")
    else:
        destination = base / path_part
    destination = destination.resolve()
    if not destination.is_relative_to(root.resolve()):
        return "aponta para fora do repositório"
    if not destination.exists():
        return "destino inexistente"
    inspected.add(_real_rel(root, destination))
    if anchor and destination.is_file() and destination.suffix == ".md":
        if destination not in cache:
            cache[destination] = anchors(destination.read_text(encoding="utf-8"))
        if anchor not in cache[destination]:
            return "âncora inexistente"
    return None


def _check_decision_index(root: Path, documents: list[Document], findings: Findings):
    index_path = root / "docs/decisions/README.md"
    if not index_path.is_file():
        return
    index_rel = "docs/decisions/README.md"
    if not _inside(root, index_path):
        _report_outside(findings, index_rel, index_path)
        return
    findings.inspected.add(_real_rel(root, index_path))
    rows = {}
    for line, text in enumerate(index_path.read_text(encoding="utf-8").splitlines(), start=1):
        match = INDEX_ROW.fullmatch(text)
        if match:
            rows[match.group(1)] = (match.group(2), match.group(3), match.group(4), line)
    decisions = {doc.id: doc for doc in documents if doc.kind == "DEC" and isinstance(doc.id, str)}
    for doc_id, doc in decisions.items():
        if doc_id not in rows:
            findings.add("L2-DEC-INDEX", doc.file, "Decisão ausente do índice", doc_id)
            continue
        link, doc_type, status, line = rows[doc_id]
        expected = (Path(doc.file).name, doc.meta.get("type"), doc.meta.get("status"))
        if (Path(link).name, doc_type, status) != expected:
            findings.add(
                "L2-DEC-INDEX",
                doc.file,
                f"Índice diverge dos metadados (linha {line} de {index_rel})",
                f"índice={Path(link).name}, {doc_type}, {status}; "
                f"documento={', '.join(map(str, expected))}",
            )
    for doc_id, (_, _, _, line) in rows.items():
        if doc_id not in decisions:
            findings.add("L2-DEC-INDEX", index_rel, "Índice cita decisão inexistente", doc_id, line)
