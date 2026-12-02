import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import fes_progress

SCRIPT = Path(__file__).parents[1] / ".agents/skills/fes-progress/fes_progress.py"
needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="git indisponível")

TREE = """\
- M-1 Missão exemplo · em andamento · ref: ICE-0001
  - I1 Primeiro incremento · concluído · fase: integração · ref: PR #1
    - I1.1 Conferir cópia · pendente · fase: homologação
  - I2 Segundo incremento · em andamento
    - I2.1 Proposta · concluído
    - I2.2 Aprovação · aguardando aprovação · fase: revisão · depende: I2.1 · atual
    - I2.3 Implementação · pendente · fase: implementação · depende: I2.2
      - I2.3.1 Testes · pendente
    - I2.4 Integração · bloqueado · fase: integração · depende: I2.3 · motivo: sem revisor
  - I3 Terceiro incremento · pendente · depende: I2
"""

STATE = f"""# Project State

## Trabalho em andamento

Texto livre.

Próximo passo: aprovação da proposta pelo
[responsável](docs/x.md).

## Andamento

Legenda livre antes dos itens.

{TREE}
## Riscos

- Não é item de andamento · qualquer
"""


def state_with(tree: str, next_step: str = "Próximo passo: seguir.") -> str:
    return f"# Estado\n\n{next_step}\n\n## Andamento\n\n{tree}"


def errors(analysis):
    return [p for p in analysis.problems if p.kind == "erro"]


def warnings(analysis):
    return [p for p in analysis.problems if p.kind == "aviso"]


def messages(problems):
    return "\n".join(f"{p.line}: {p.message}" for p in problems)


def project(tmp_path, text=STATE):
    (tmp_path / "PROJECT_STATE.md").write_text(text, encoding="utf-8")
    return tmp_path


def run(root, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(root), *args],
        capture_output=True,
        text=True,
        check=False,
        env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"},
    )


# Contrato: estrutura e campos


def test_valid_tree_is_parsed_into_hierarchy():
    analysis = fes_progress.analyze(STATE)
    assert errors(analysis) == []
    ids = [item.id for item in analysis.items]
    assert ids == ["M-1", "I1", "I1.1", "I2", "I2.1", "I2.2", "I2.3", "I2.3.1", "I2.4", "I3"]
    by_id = {item.id: item for item in analysis.items}
    assert [by_id[i].level for i in ("M-1", "I2", "I2.3", "I2.3.1")] == [1, 2, 3, 4]
    assert by_id["I2.2"].parent is by_id["I2"]
    assert by_id["I2.2"].state == "aguardando aprovação"
    assert by_id["I2.2"].phase == "revisão"
    assert by_id["I2.2"].depends == ["I2.1"]
    assert by_id["I2.2"].current is True
    assert by_id["I2.4"].reason == "sem revisor"
    assert by_id["M-1"].ref == "ICE-0001"
    assert by_id["I2.3"].title == "Implementação"


def test_section_ends_at_next_level_two_heading():
    analysis = fes_progress.analyze(STATE)
    assert all("qualquer" not in item.title for item in analysis.items)


def test_missing_section_is_an_error_and_nothing_is_inferred():
    analysis = fes_progress.analyze("# Estado\n\nPróximo passo: algo.\n")
    assert analysis.items == []
    assert "seção ## Andamento ausente" in messages(errors(analysis))


def test_section_without_items_is_an_error():
    analysis = fes_progress.analyze(state_with("Só texto.\n"))
    assert "sem itens" in messages(errors(analysis))


def test_fenced_block_inside_section_is_ignored():
    tree = "```text\n- X1 Exemplo · inválido\n```\n\n- M-1 Missão · pendente\n"
    analysis = fes_progress.analyze(state_with(tree))
    assert errors(analysis) == []
    assert [item.id for item in analysis.items] == ["M-1"]


def test_prose_after_first_item_is_an_error():
    analysis = fes_progress.analyze(state_with("- M-1 Missão · pendente\nTexto solto.\n"))
    assert "fora do formato" in messages(errors(analysis))


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("- M-1 Missão · desconhecido", "estado desconhecido"),
        ("- M-1 Missão · homologação", "é fase, não estado"),
        ("- M-1 Missão · pendente · fase: concluído", "é estado, não fase"),
        ("- M-1 Missão · pendente · fase: deploy", "fase desconhecida"),
        ("- M-1 Missão · pendente · dono: x", "campo desconhecido"),
        ("- M-1 Missão · pendente · fase: revisão · fase: revisão", "campo repetido"),
        ("- M-1 Missão", "estado ausente"),
        ("- M-1 · pendente", "título ausente"),
        ("- m1 Missão · pendente", "identificador inválido"),
        ("- M-1 Missão · pendente · atual · atual", "campo repetido"),
        ("- M-1 Missão · pendente · depende:", "depende vazio"),
    ],
)
def test_invalid_item_line_reports_line_and_reason(line, expected):
    analysis = fes_progress.analyze(state_with(line + "\n"))
    found = errors(analysis)
    assert expected in messages(found)
    assert found[0].line == 7


def test_tab_and_odd_indentation_are_errors():
    tree = "- M-1 Missão · pendente\n\t- I1 Inc · pendente\n   - I2 Inc · pendente\n"
    text = messages(errors(fes_progress.analyze(state_with(tree))))
    assert "tabulação" in text
    assert "indentação" in text


def test_level_jump_and_depth_beyond_four_are_errors():
    jump = "- M-1 Missão · pendente\n    - I1.1 Tarefa · pendente\n"
    assert "nível pulado" in messages(errors(fes_progress.analyze(state_with(jump))))
    deep = (
        "- M-1 Missão · pendente\n"
        "  - I1 Inc · pendente\n"
        "    - I1.1 Tarefa · pendente\n"
        "      - I1.1.1 Sub · pendente\n"
        "        - I1.1.1.1 Demais · pendente\n"
    )
    assert "acima de 4" in messages(errors(fes_progress.analyze(state_with(deep))))


def test_task_and_subtask_ids_extend_parent_id():
    tree = "- M-1 Missão · pendente\n  - I1 Inc · pendente\n    - I2.1 Tarefa · pendente\n"
    text = messages(errors(fes_progress.analyze(state_with(tree))))
    assert "I2.1" in text and "I1.<n>" in text


def test_duplicate_id_is_an_error():
    tree = "- M-1 Missão · pendente\n  - I1 Inc · pendente\n  - I1 Outro · pendente\n"
    analysis = fes_progress.analyze(state_with(tree))
    assert "identificador duplicado: I1" in messages(errors(analysis))


# Dependências


def test_unknown_dependency_is_an_error():
    tree = "- M-1 Missão · pendente\n  - I1 Inc · pendente · depende: I9\n"
    assert "dependência inexistente: I9" in messages(errors(fes_progress.analyze(state_with(tree))))


def test_self_and_circular_dependencies_are_errors():
    self_dep = "- M-1 Missão · pendente\n  - I1 Inc · pendente · depende: I1\n"
    assert "circular" in messages(errors(fes_progress.analyze(state_with(self_dep))))
    cycle = (
        "- M-1 Missão · pendente\n"
        "  - I1 A · pendente · depende: I3\n"
        "  - I2 B · pendente · depende: I1\n"
        "  - I3 C · pendente · depende: I2\n"
    )
    text = messages(errors(fes_progress.analyze(state_with(cycle))))
    assert "dependência circular: I1 → I3 → I2 → I1" in text


def test_dependency_on_ancestor_or_descendant_is_an_error():
    tree = (
        "- M-1 Missão · pendente\n"
        "  - I1 Inc · pendente · depende: I1.1\n"
        "    - I1.1 Tarefa · pendente\n"
        "    - I1.2 Tarefa · pendente · depende: I1\n"
    )
    text = messages(errors(fes_progress.analyze(state_with(tree))))
    assert text.count("hierarquia já expressa") == 2


@pytest.mark.parametrize("state", ["concluído", "em andamento", "aguardando aprovação"])
def test_started_item_with_unfinished_dependency_is_contradictory(state):
    tree = f"- M-1 Missão · em andamento\n  - I1 A · pendente\n  - I2 B · {state} · depende: I1\n"
    text = messages(errors(fes_progress.analyze(state_with(tree))))
    assert "contradição" in text and "I1" in text


@pytest.mark.parametrize("state", ["pendente", "bloqueado"])
def test_waiting_item_may_have_unfinished_dependency(state):
    tree = f"- M-1 Missão · pendente\n  - I1 A · pendente\n  - I2 B · {state} · depende: I1\n"
    assert errors(fes_progress.analyze(state_with(tree))) == []


def test_dependency_order_is_never_inferred_from_position():
    tree = "- M-1 Missão · em andamento\n  - I1 A · pendente\n  - I2 B · concluído\n"
    analysis = fes_progress.analyze(state_with(tree))
    assert errors(analysis) == []
    assert analysis.by_id["I2"].depends == []


# Consistência entre pais e filhos


@pytest.mark.parametrize("child", ["concluído", "em andamento", "aguardando aprovação"])
def test_pending_parent_with_started_child_is_contradictory(child):
    tree = f"- M-1 Missão · pendente\n  - I1 Inc · {child}\n"
    text = messages(errors(fes_progress.analyze(state_with(tree))))
    assert "contradição" in text and "M-1" in text


def test_concluded_parent_with_open_children_is_a_visible_warning():
    analysis = fes_progress.analyze(STATE)
    assert errors(analysis) == []
    assert "I1 concluído com 1 pendência" in messages(warnings(analysis))


# Marcador da atividade atual


@pytest.mark.parametrize("state", ["concluído", "pendente"])
def test_current_marker_on_finished_or_unstarted_item_is_an_error(state):
    tree = f"- M-1 Missão · em andamento\n  - I1 Inc · {state} · atual\n"
    assert "atual" in messages(errors(fes_progress.analyze(state_with(tree))))


@pytest.mark.parametrize("state", ["em andamento", "aguardando aprovação", "bloqueado"])
def test_current_marker_accepts_active_states(state):
    tree = f"- M-1 Missão · em andamento\n  - I1 Inc · {state} · atual · motivo: x\n"
    analysis = fes_progress.analyze(state_with(tree))
    assert errors(analysis) == []
    assert analysis.current.id == "I1"


def test_more_than_one_current_marker_is_an_error():
    tree = (
        "- M-1 Missão · em andamento\n"
        "  - I1 A · em andamento · atual\n"
        "  - I2 B · em andamento · atual\n"
    )
    assert "mais de uma atividade atual" in messages(errors(fes_progress.analyze(state_with(tree))))


def test_missing_current_marker_with_active_work_is_a_warning():
    tree = "- M-1 Missão · em andamento\n  - I1 A · em andamento\n"
    analysis = fes_progress.analyze(state_with(tree))
    assert errors(analysis) == []
    assert "atividade atual não marcada" in messages(warnings(analysis))
    assert analysis.current is None


def test_blocked_item_without_reason_or_dependency_is_a_warning():
    tree = "- M-1 Missão · em andamento\n  - I1 A · bloqueado\n"
    analysis = fes_progress.analyze(state_with(tree))
    assert "I1 bloqueado sem motivo" in messages(warnings(analysis))


# Próximo passo


def test_next_step_is_copied_from_project_state_without_rewriting():
    analysis = fes_progress.analyze(STATE)
    assert analysis.next_step == "aprovação da proposta pelo [responsável](docs/x.md)."


def test_missing_next_step_is_declared_as_such():
    analysis = fes_progress.analyze(state_with("- M-1 Missão · pendente\n", next_step=""))
    assert analysis.next_step is None
    assert "próximo passo não declarado" in messages(warnings(analysis))


def test_more_than_one_next_step_is_a_warning_and_the_first_is_used():
    text = state_with("- M-1 Missão · pendente\n", "Próximo passo: A.\n\nPróximo passo: B.")
    analysis = fes_progress.analyze(text)
    assert analysis.next_step == "A."
    assert "mais de um próximo passo" in messages(warnings(analysis))


# Visões


def render(view, style="plain", text=STATE):
    git = {"state": "clean", "branch": "main", "head": "abc1234def"}
    return fes_progress.render(fes_progress.analyze(text), view, git, "exemplo", style)


def test_summary_shows_increments_and_expands_only_the_current_branch():
    out = render("summary")
    assert "M-1 Missão exemplo" in out
    assert "I3 Terceiro incremento" in out
    assert "I2.2 Aprovação" in out and "◀ ATUAL" in out
    assert "I2.1 Proposta" not in out
    assert "1 pendência" in out
    assert "Pendências" in out and "I1.1 Conferir cópia" in out
    assert "Próximo passo" in out and "aprovação da proposta" in out
    assert "%" not in out


def test_summary_lists_waiting_blocked_and_counts():
    out = render("summary")
    assert "Aguardando aprovação" in out and "I2.2" in out
    assert "Bloqueados" in out and "I2.4" in out and "sem revisor" in out
    assert "I2: 1 de 4 tarefas concluídas" in out
    assert "M-1: 1 de 3 incrementos concluídos" in out


def test_detail_shows_every_item_with_phase_dependency_and_ref():
    out = render("detail")
    for item_id in ("M-1", "I1", "I1.1", "I2.1", "I2.2", "I2.3", "I2.3.1", "I2.4", "I3"):
        assert f" {item_id} " in out
    assert "[integração]" in out
    assert "aguarda I2.2 ⏸" in out
    assert "ref: PR #1" in out


def test_focus_shows_branch_dependencies_unblocks_blocks_and_next_step():
    out = render("focus")
    assert "M-1 Missão exemplo" in out and "I2 Segundo incremento" in out
    assert "I2.2 Aprovação" in out
    assert "I2.1 Proposta" in out
    assert "Libera" in out and "I2.3" in out
    assert "Bloqueados" in out and "I2.4" in out
    assert "Próximo passo" in out
    assert "I1 Primeiro" not in out


def test_focus_without_current_marker_says_so():
    tree = "- M-1 Missão · em andamento\n  - I1 A · em andamento\n"
    out = render("focus", text=state_with(tree))
    assert "atividade atual não marcada" in out


def test_header_declares_sources_and_git_state():
    out = render("summary")
    assert "exemplo" in out and "main" in out and "abc1234" in out and "limpa" in out
    assert "declarado" in out and "observado" in out


def test_unknown_git_is_reported_not_guessed():
    analysis = fes_progress.analyze(STATE)
    git = {"state": "unknown", "reason": "git recusou"}
    out = fes_progress.render(analysis, "summary", git, "exemplo", "plain")
    assert "Git desconhecido (git recusou)" in out


def test_plain_and_markdown_have_no_ansi_and_color_has():
    assert "\x1b[" not in render("detail", "plain")
    assert "\x1b[" in render("detail", "color")
    markdown = render("summary", "markdown")
    assert "\x1b[" not in markdown
    assert markdown.startswith("### Panorama FES")
    assert "```text" in markdown


def test_warnings_are_shown_with_the_panorama():
    assert "I1 concluído com 1 pendência" in render("detail")


# Linha de comando


def test_cli_prints_panorama_and_exits_zero(tmp_path):
    proc = run(project(tmp_path), "--view", "summary")
    assert proc.returncode == 0, proc.stderr
    assert "◀ ATUAL" in proc.stdout
    assert "\x1b[" not in proc.stdout


def test_cli_color_follows_flag_and_no_color(tmp_path):
    root = project(tmp_path)
    assert "\x1b[" in run(root, "--color", "always").stdout
    env = {"PATH": "/usr/bin:/bin", "NO_COLOR": "1"}
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(root), "--color", "auto"],
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )
    assert "\x1b[" not in proc.stdout


def test_cli_invalid_section_exits_one_without_panorama(tmp_path):
    root = project(tmp_path, state_with("- M-1 Missão · talvez\n"))
    proc = run(root)
    assert proc.returncode == 1
    assert "estado desconhecido" in proc.stderr
    assert "PROJECT_STATE.md:7" in proc.stderr
    assert proc.stdout == ""


def test_cli_missing_project_state_exits_two(tmp_path):
    proc = run(tmp_path)
    assert proc.returncode == 2
    assert "PROJECT_STATE.md" in proc.stderr


def test_cli_is_read_only(tmp_path):
    root = project(tmp_path)

    def snapshot():
        return {
            str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*")
            if p.is_file()
        }

    before = snapshot()
    for view in ("summary", "detail", "focus"):
        assert run(root, "--view", view).returncode == 0
    assert run(root, "--markdown").returncode == 0
    assert snapshot() == before


def test_cli_markdown_output(tmp_path):
    proc = run(project(tmp_path), "--view", "focus", "--markdown")
    assert proc.returncode == 0
    assert proc.stdout.startswith("### Panorama FES")


@needs_git
def test_git_state_is_read_locally(tmp_path):
    root = project(tmp_path)
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run([*git, "init", "-q", "-b", "trabalho"], check=True)
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "x"], check=True)
    info = fes_progress.read_git(root)
    assert info["state"] == "clean"
    assert info["branch"] == "trabalho"
    (root / "novo.txt").write_text("x")
    assert fes_progress.read_git(root)["state"] == "modified"


def test_git_outside_repository_is_unknown(tmp_path):
    assert fes_progress.read_git(tmp_path)["state"] == "unknown"


def test_d4_repository_without_commits_is_not_truncated():
    git = {"state": "modified", "branch": "master", "head": None}
    out = fes_progress.render(fes_progress.analyze(STATE), "summary", git, "exemplo", "plain")
    assert "HEAD sem commit" in out
    assert "HEAD sem com " not in out
