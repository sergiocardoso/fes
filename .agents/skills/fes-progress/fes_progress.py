"""FES Progress: panorama hierárquico do andamento (SDD-0001, DEC-0019).

Somente leitura e somente biblioteca padrão. Lê a seção `## Andamento` e o
parágrafo `Próximo passo:` do PROJECT_STATE.md e o Git local. Nunca altera
estados, nunca corrige documentos e nunca infere o que não está declarado.
"""

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

STATES = ("concluído", "em andamento", "pendente", "bloqueado", "aguardando aprovação")
PHASES = ("implementação", "homologação", "revisão", "publicação", "integração")
STARTED = ("concluído", "em andamento", "aguardando aprovação")
CURRENT_STATES = ("em andamento", "aguardando aprovação", "bloqueado")
LEVELS = {1: "missão", 2: "incremento", 3: "tarefa", 4: "subtarefa"}
KEYS = ("fase", "depende", "ref", "motivo")
SEPARATOR = " · "
STATE_FILE = "PROJECT_STATE.md"
SECTION = "## Andamento"
NEXT_STEP = "Próximo passo:"

ID = re.compile(r"[A-Z][A-Z0-9-]*(?:/[A-Z][A-Z0-9-]*)?(?:\.\d+)*")
ITEM = re.compile(r"^(?P<indent>[ \t]*)- (?P<body>.*\S)\s*$")
HEADING = re.compile(r"^#{1,2} ")
FENCE = re.compile(r"^\s*(```|~~~)")
LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")

SYMBOLS = {
    "concluído": "✔",
    "em andamento": "▶",
    "pendente": "○",
    "bloqueado": "✖",
    "aguardando aprovação": "⏸",
}
COLORS = {
    "concluído": "32",
    "em andamento": "1;33",
    "pendente": "90",
    "bloqueado": "1;31",
    "aguardando aprovação": "35",
}
VIEWS = {"summary": "resumo", "detail": "detalhado", "focus": "foco"}


@dataclass(eq=False)
class Item:
    id: str
    title: str
    state: str
    level: int
    line: int
    phase: str | None = None
    depends: list[str] = field(default_factory=list)
    ref: str | None = None
    reason: str | None = None
    current: bool = False
    parent: Item | None = None
    children: list[Item] = field(default_factory=list)

    def ancestors(self) -> list[Item]:
        chain, node = [], self.parent
        while node is not None:
            chain.append(node)
            node = node.parent
        return chain[::-1]


@dataclass
class Problem:
    kind: str
    line: int | None
    message: str


@dataclass
class Analysis:
    items: list[Item]
    problems: list[Problem]
    next_step: str | None

    @property
    def by_id(self) -> dict[str, Item]:
        result = {}
        for item in self.items:
            result.setdefault(item.id, item)
        return result

    @property
    def current(self) -> Item | None:
        marked = [item for item in self.items if item.current]
        return marked[0] if len(marked) == 1 else None

    @property
    def roots(self) -> list[Item]:
        return [item for item in self.items if item.parent is None]


def analyze(text: str) -> Analysis:
    lines = text.splitlines()
    problems: list[Problem] = []
    next_step = _next_step(lines, problems)
    section = _section(lines)
    if section is None:
        problems.append(Problem("erro", None, f"seção {SECTION} ausente em {STATE_FILE}"))
        return Analysis([], problems, next_step)
    header_line, body = section
    items = _parse(body, problems)
    if not any(p.kind == "erro" for p in problems):
        if items:
            _validate(items, problems)
        else:
            problems.append(Problem("erro", header_line, f"seção {SECTION} sem itens"))
    problems.sort(key=lambda p: (p.kind != "erro", p.line or 0))
    return Analysis(items, problems, next_step)


def _outside_fences(lines):
    fenced = False
    for number, line in enumerate(lines, start=1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            yield number, line


def _next_step(lines: list[str], problems: list[Problem]) -> str | None:
    found = []
    for number, line in _outside_fences(lines):
        if line.startswith(NEXT_STEP):
            parts = [line.removeprefix(NEXT_STEP).strip()]
            for following in lines[number:]:
                if not following.strip() or HEADING.match(following):
                    break
                parts.append(following.strip())
            found.append((number, " ".join(p for p in parts if p)))
    if not found or not found[0][1]:
        problems.append(Problem("aviso", None, f"próximo passo não declarado em {STATE_FILE}"))
        return None
    if len(found) > 1:
        problems.append(
            Problem(
                "aviso",
                found[1][0],
                f"mais de um próximo passo em {STATE_FILE}; usado o da linha {found[0][0]}",
            )
        )
    return found[0][1]


def _section(lines: list[str]) -> tuple[int, list[tuple[int, str]]] | None:
    header = None
    body: list[tuple[int, str]] = []
    fenced = False
    for number, line in enumerate(lines, start=1):
        if FENCE.match(line):
            fenced = not fenced
        if header is None:
            if not fenced and line.rstrip() == SECTION:
                header = number
            continue
        if not fenced and HEADING.match(line):
            break
        body.append((number, line))
    return None if header is None else (header, body)


def _parse(body: list[tuple[int, str]], problems: list[Problem]) -> list[Item]:
    items: list[Item] = []
    stack: list[Item | None] = []
    seen_item = False
    fenced = False

    def error(line, message):
        problems.append(Problem("erro", line, message))

    for number, raw in body:
        if FENCE.match(raw):
            fenced = not fenced
            continue
        if fenced or not raw.strip():
            continue
        match = ITEM.match(raw)
        if match is None:
            if seen_item:
                error(number, "linha fora do formato de item: " + raw.strip())
            continue
        seen_item = True
        indent = match["indent"]
        if "\t" in indent:
            error(number, "indentação com tabulação; use 2 espaços por nível")
            continue
        if len(indent) % 2:
            error(number, "indentação deve ser múltipla de 2 espaços")
            continue
        level = len(indent) // 2 + 1
        if level > len(LEVELS):
            error(number, "nível acima de 4; subtarefa é o último nível")
            continue
        if level > len(stack) + 1:
            error(number, f"nível pulado: {LEVELS[level]} sem {LEVELS[level - 1]} acima")
            continue
        del stack[level - 1 :]
        parent = stack[-1] if stack else None
        item = _parse_item(match["body"], number, level, error)
        stack.append(item)
        if item is None:
            continue
        if parent is not None:
            if level >= 3 and not re.fullmatch(re.escape(parent.id) + r"\.\d+", item.id):
                error(
                    number,
                    f"identificador {item.id} de {LEVELS[level]} deve ser {parent.id}.<n>",
                )
            item.parent = parent
            parent.children.append(item)
        items.append(item)
    return items


def _parse_item(body: str, line: int, level: int, error) -> Item | None:
    parts = [part.strip() for part in body.split(SEPARATOR)]
    item_id, _, title = parts[0].partition(" ")
    if not ID.fullmatch(item_id):
        error(line, f"identificador inválido: {item_id!r} (exemplos: FES-001, I3, I3.2)")
        return None
    title = title.strip()
    if not title:
        error(line, f"título ausente em {item_id}")
        return None
    if len(parts) < 2 or not parts[1]:
        error(line, f"estado ausente em {item_id}")
        return None
    state = parts[1]
    if state not in STATES:
        if state in PHASES:
            error(line, f"{state!r} é fase, não estado, em {item_id}; use '· fase: {state}'")
        else:
            error(line, f"estado desconhecido em {item_id}: {state!r} ({', '.join(STATES)})")
        return None
    fields: dict[str, str] = {}
    current = False
    valid = True
    for segment in parts[2:]:
        if segment == "atual":
            if current:
                error(line, f"campo repetido em {item_id}: atual")
                valid = False
            current = True
            continue
        key, colon, value = (piece.strip() for piece in segment.partition(":"))
        if not colon or key not in KEYS:
            error(line, f"campo desconhecido em {item_id}: {segment!r} ({', '.join(KEYS)}, atual)")
            valid = False
        elif key in fields:
            error(line, f"campo repetido em {item_id}: {key}")
            valid = False
        elif not value:
            error(line, f"{key} vazio em {item_id}")
            valid = False
        else:
            fields[key] = value
    phase = fields.get("fase")
    if phase is not None and phase not in PHASES:
        if phase in STATES:
            error(line, f"{phase!r} é estado, não fase, em {item_id}")
        else:
            error(line, f"fase desconhecida em {item_id}: {phase!r} ({', '.join(PHASES)})")
        valid = False
    depends = []
    if "depende" in fields:
        depends = [token.strip() for token in fields["depende"].split(",")]
        bad = [token for token in depends if not ID.fullmatch(token)]
        if bad:
            error(line, f"dependência inválida em {item_id}: {', '.join(map(repr, bad))}")
            valid = False
    if not valid:
        return None
    return Item(
        id=item_id,
        title=title,
        state=state,
        level=level,
        line=line,
        phase=phase,
        depends=depends,
        ref=fields.get("ref"),
        reason=fields.get("motivo"),
        current=current,
    )


def _validate(items: list[Item], problems: list[Problem]) -> None:
    def error(item, message):
        problems.append(Problem("erro", item.line, message))

    def warn(item, message):
        problems.append(Problem("aviso", item.line, message))

    by_id: dict[str, Item] = {}
    for item in items:
        if item.id in by_id:
            first = by_id[item.id].line
            error(item, f"identificador duplicado: {item.id} (também na linha {first})")
        else:
            by_id[item.id] = item

    graph: dict[str, list[str]] = {}
    for item in items:
        edges = graph.setdefault(item.id, [])
        lineage = {node.id for node in item.ancestors()}
        for dep in item.depends:
            target = by_id.get(dep)
            if target is None:
                error(item, f"dependência inexistente: {dep} (em {item.id})")
            elif dep != item.id and (dep in lineage or item in target.ancestors()):
                error(item, f"{item.id} depende de {dep}: a hierarquia já expressa a relação")
            else:
                edges.append(dep)
                if item.state in STARTED and dep != item.id and target.state != "concluído":
                    error(
                        item,
                        f"contradição: {item.id} está {item.state}, mas depende de {dep}, "
                        f"que está {target.state}",
                    )
    for cycle in _cycles(graph, [item.id for item in items]):
        error(by_id[cycle[0]], "dependência circular: " + " → ".join(cycle))

    for item in items:
        if not item.children:
            continue
        if item.state == "pendente":
            started = [c for c in item.children if c.state in STARTED]
            if started:
                listed = ", ".join(f"{c.id} {c.state}" for c in started)
                error(item, f"contradição: {item.id} pendente com filho iniciado ({listed})")
        elif item.state == "concluído":
            open_children = [c.id for c in item.children if c.state != "concluído"]
            if open_children:
                count = len(open_children)
                noun = "pendência" if count == 1 else "pendências"
                warn(item, f"{item.id} concluído com {count} {noun}: {', '.join(open_children)}")

    marked = [item for item in items if item.current]
    if len(marked) > 1:
        error(marked[1], "mais de uma atividade atual: " + ", ".join(i.id for i in marked))
    for item in marked:
        if item.state not in CURRENT_STATES:
            error(
                item,
                f"atividade atual {item.id} está {item.state}; atual exige "
                + ", ".join(CURRENT_STATES),
            )
    if not marked and any(item.state in CURRENT_STATES for item in items):
        warn(items[0], "atividade atual não marcada (campo '· atual')")

    for item in items:
        if item.state == "bloqueado" and not item.depends and not item.reason:
            warn(item, f"{item.id} bloqueado sem motivo nem dependência")


def _cycles(graph: dict[str, list[str]], order: list[str]) -> list[list[str]]:
    found, reported = [], set()
    color = dict.fromkeys(graph, 0)

    def visit(node, path):
        color[node] = 1
        path.append(node)
        for dep in graph.get(node, []):
            if color.get(dep) == 1:
                cycle = path[path.index(dep) :] + [dep]
                key = frozenset(cycle)
                if key not in reported:
                    reported.add(key)
                    found.append(cycle)
            elif color.get(dep) == 0:
                visit(dep, path)
        path.pop()
        color[node] = 2

    for node in order:
        if color.get(node) == 0:
            visit(node, [])
    return found


def read_git(root) -> dict:
    """Branch, HEAD and worktree state from one read-only `git status`.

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
    info = {"branch": None, "head": None}
    changes = 0
    for entry in proc.stdout.split("\0"):
        if entry.startswith("# branch.oid "):
            value = entry.removeprefix("# branch.oid ")
            info["head"] = None if value == "(initial)" else value
        elif entry.startswith("# branch.head "):
            value = entry.removeprefix("# branch.head ")
            info["branch"] = None if value == "(detached)" else value
        elif entry[:2] in ("1 ", "2 ", "u ", "? "):
            changes += 1
    return {"state": "modified" if changes else "clean"} | info


class _Style:
    def __init__(self, name: str):
        self.name = name

    def paint(self, text: str, code: str) -> str:
        return f"\x1b[{code}m{text}\x1b[0m" if self.name == "color" else text

    def symbol(self, item: Item) -> str:
        return self.paint(SYMBOLS[item.state], COLORS[item.state])

    def text(self, value: str) -> str:
        return value if self.name == "markdown" else LINK.sub(r"\1", value)


def _label(item: Item, by_id: dict[str, Item], style: _Style, detail: bool) -> str:
    parts = [f"{style.symbol(item)} {item.id} {item.title}"]
    if item.phase:
        parts.append(style.paint(f"[{item.phase}]", "36"))
    waiting = [by_id[d] for d in item.depends if d in by_id and by_id[d].state != "concluído"]
    if waiting:
        parts.append("aguarda " + ", ".join(f"{d.id} {style.symbol(d)}" for d in waiting))
    if item.state == "concluído":
        count = sum(1 for c in item.children if c.state != "concluído")
        if count:
            noun = "pendência" if count == 1 else "pendências"
            parts.append(style.paint(f"⚠ {count} {noun}", "33"))
    if detail and item.reason:
        parts.append(f"motivo: {item.reason}")
    if detail and item.ref:
        parts.append(f"ref: {style.text(item.ref)}")
    if item.current:
        parts.append(style.paint("◀ ATUAL", "1;7"))
    return "  ".join(parts)


def _tree(analysis: Analysis, style: _Style, visible, detail: bool) -> list[str]:
    by_id = analysis.by_id
    lines: list[str] = []

    def walk(nodes, prefix):
        shown = [node for node in nodes if visible(node)]
        for index, node in enumerate(shown):
            last = index == len(shown) - 1
            lines.append(prefix + ("└─ " if last else "├─ ") + _label(node, by_id, style, detail))
            walk(node.children, prefix + ("   " if last else "│  "))

    for root in analysis.roots:
        if visible(root):
            lines.append(_label(root, by_id, style, detail))
            walk(root.children, "")
    return lines


def _brief(item: Item, style: _Style) -> str:
    phase = f" · {item.phase}" if item.phase else ""
    return f"{style.symbol(item)} {item.id} {item.title} · {item.state}{phase}"


def _blocked(analysis: Analysis, style: _Style) -> str:
    by_id = analysis.by_id
    entries = []
    for item in analysis.items:
        if item.state != "bloqueado":
            continue
        notes = []
        if item.reason:
            notes.append(f"motivo: {item.reason}")
        waiting = [d for d in item.depends if d in by_id and by_id[d].state != "concluído"]
        if waiting:
            notes.append("aguarda " + ", ".join(f"{d} {style.symbol(by_id[d])}" for d in waiting))
        suffix = f" ({'; '.join(notes)})" if notes else ""
        entries.append(f"{item.id} {item.title}{suffix}")
    return "; ".join(entries) or "nenhum"


def _waiting_approval(analysis: Analysis) -> str:
    items = [i for i in analysis.items if i.state == "aguardando aprovação"]
    return "; ".join(f"{i.id} {i.title}" for i in items) or "nenhum"


def _open_under_concluded(analysis: Analysis) -> str:
    entries = [
        f"{child.id} {child.title} (de {item.id})"
        for item in analysis.items
        if item.state == "concluído"
        for child in item.children
        if child.state != "concluído"
    ]
    return "; ".join(entries) or "nenhuma"


def _counts(analysis: Analysis) -> str:
    entries = []
    current = analysis.current
    if current is not None and current.level >= 2:
        increment = ([*current.ancestors(), current])[1]
        done = sum(1 for c in increment.children if c.state == "concluído")
        entries.append(f"{increment.id}: {done} de {len(increment.children)} tarefas concluídas")
    for mission in analysis.roots:
        done = sum(1 for c in mission.children if c.state == "concluído")
        entries.append(f"{mission.id}: {done} de {len(mission.children)} incrementos concluídos")
    return " · ".join(entries)


def render(analysis: Analysis, view: str, git: dict, project: str, style_name: str) -> str:
    style = _Style(style_name)
    current = analysis.current
    branch = set()
    if current is not None:
        branch = {current, *current.ancestors()}
    next_step = style.text(analysis.next_step) if analysis.next_step else "não declarado"
    current_text = _brief(current, style) if current else "atividade atual não marcada"

    if view == "detail":
        tree = _tree(analysis, style, lambda item: True, detail=True)
        facts = [("Atual", current_text), ("Próximo passo", next_step)]
    elif view == "focus":

        def visible(item):
            return item in branch or (current is not None and item.parent is current)

        tree = _tree(analysis, style, visible, detail=True)
        by_id = analysis.by_id
        facts = [("Atual", current_text)]
        if current is not None:
            deps = [by_id[d] for d in current.depends if d in by_id]
            unblocks = [i for i in analysis.items if current.id in i.depends]
            facts.append(("Depende de", "; ".join(_brief(d, style) for d in deps) or "nada"))
            facts.append(("Libera", "; ".join(_brief(i, style) for i in unblocks) or "nada"))
        facts += [
            ("Aguardando aprovação", _waiting_approval(analysis)),
            ("Bloqueados", _blocked(analysis, style)),
            ("Próximo passo", next_step),
        ]
    else:
        tree = _tree(analysis, style, lambda item: item.level <= 2 or item in branch, False)
        facts = [
            ("Atual", current_text),
            ("Aguardando aprovação", _waiting_approval(analysis)),
            ("Bloqueados", _blocked(analysis, style)),
            ("Pendências", _open_under_concluded(analysis)),
            ("Próximo passo", next_step),
            ("Contagem", _counts(analysis)),
        ]
    warnings = [p.message for p in analysis.problems if p.kind == "aviso"]
    return _compose(project, VIEWS[view], _git_text(git), tree, facts, warnings, style)


def _git_text(git: dict) -> str:
    if git.get("state") == "unknown":
        return f"Git desconhecido ({git.get('reason', 'sem motivo')})"
    branch = git.get("branch") or "HEAD destacado"
    head = git["head"][:7] if git.get("head") else "sem commit"
    tree = "árvore limpa" if git.get("state") == "clean" else "árvore modificada"
    return f"{branch} · HEAD {head} · {tree}"


def _compose(project, view, git_text, tree, facts, warnings, style) -> str:
    sources = f"Fonte: {STATE_FILE} (declarado) · Git local (observado)"
    if style.name == "markdown":
        out = [f"### Panorama FES — {project} ({view})", "", f"- Git: {git_text}", f"- {sources}"]
        out += ["", "```text", *tree, "```", ""]
        out += [f"- **{key}:** {value}" for key, value in facts]
        out += [f"- ⚠ {message}" for message in warnings]
        return "\n".join(out) + "\n"
    width = max(len(key) for key, _ in facts) + 2
    out = [style.paint(f"Panorama FES — {project} — {view}", "1"), f"{git_text}", sources, ""]
    out += tree
    out.append("")
    out += [f"{style.paint(key.ljust(width), '1')}{value}" for key, value in facts]
    if warnings:
        out.append("")
        out += [style.paint(f"⚠ {message}", "33") for message in warnings]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="fes-progress", description="Panorama do andamento a partir do PROJECT_STATE.md."
    )
    parser.add_argument("root", nargs="?", default=".", help="raiz do projeto (padrão: .)")
    parser.add_argument("--view", choices=tuple(VIEWS), default="summary")
    parser.add_argument("--markdown", action="store_true", help="saída Markdown, sem cores")
    parser.add_argument("--color", choices=("auto", "always", "never"), default="auto")
    args = parser.parse_args(argv)
    root = Path(args.root)
    if not root.is_dir():
        print(f"fes-progress: projeto não é um diretório: {root}", file=sys.stderr)
        return 2
    try:
        text = (root / STATE_FILE).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"fes-progress: não foi possível ler {STATE_FILE}: {exc}", file=sys.stderr)
        return 2
    analysis = analyze(text)
    found = [p for p in analysis.problems if p.kind == "erro"]
    if found:
        print(f"fes-progress: {STATE_FILE} inválido; panorama não gerado.", file=sys.stderr)
        for problem in found:
            where = f"{STATE_FILE}:{problem.line}" if problem.line else STATE_FILE
            print(f"- {where}: {problem.message}", file=sys.stderr)
        return 1
    if args.markdown:
        style = "markdown"
    elif args.color == "always" or (
        args.color == "auto" and sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    ):
        style = "color"
    else:
        style = "plain"
    print(render(analysis, args.view, read_git(root), root.resolve().name, style), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
