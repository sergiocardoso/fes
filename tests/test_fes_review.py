import json
import subprocess
import sys
from pathlib import Path

import pytest

import fes_bootstrap
from fes_doctor import commands as l3
from fes_doctor.result import build_result
from test_fes_bootstrap import TODAY, bind, empty_repo, git, s1_plan, s9_plan, snapshot
from test_fes_bootstrap_adopt import KIT, S4, adopt_plan, committed, tamper_created

DOCTOR = Path(__file__).parents[1] / ".agents/skills/fes-doctor/doctor.py"


def commit_all(root, message="mudança"):
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", message)


def cycle(root, plan):
    """Full bootstrap cycle, committed as a project would keep it."""
    fes_bootstrap.apply(root, bind(root, plan), today=TODAY)
    results = fes_bootstrap.verify(root, agent="teste")
    fes_bootstrap.record(root, results, today=TODAY)
    commit_all(root, "configuração FES")
    return root


@pytest.fixture
def new_target(tmp_path):
    return cycle(empty_repo(tmp_path, "novo"), s1_plan())


@pytest.fixture
def adopt_target(tmp_path):
    return cycle(committed(tmp_path, S4, name="adotado"), adopt_plan())


def evolve(root):
    """Legitimate evolution after the bootstrap: a mission starts and the entry grows."""
    state = root / "PROJECT_STATE.md"
    text = state.read_text()
    text = text.replace(
        "- Próximo passo: definir a primeira missão do projeto.",
        "- Próximo passo: entregar o cadastro de produtos.",
    )
    text = text.replace(
        "\n## Pendências",
        "- M1 Cadastro de produtos · em andamento · atual\n\n## Pendências",
    )
    state.write_text(text)
    with open(root / "AGENTS.md", "a", encoding="utf-8") as handle:
        handle.write("\n## Comandos\n\n- Testes: `true`\n")
    commit_all(root, "primeira missão")


def without_dates(value):
    if isinstance(value, dict):
        return {
            k: without_dates(v)
            for k, v in value.items()
            if k not in ("date", "generated_at", "run_id")
        }
    if isinstance(value, list):
        return [without_dates(v) for v in value]
    return value


def doctor(root, *flags):
    """`commands` authorizes exactly what L3 presents for this target (R1 of the review)."""
    options = {flag: True for flag in flags}
    if options.pop("commands", False):
        options["commands"] = l3.fingerprint(root, l3.declared(root))
    return build_result(root, **options)


def rules(result, severity=None):
    return {f["rule"] for f in result["findings"] if severity is None or f["severity"] == severity}


# Modo REVIEW


def test_configured_target_is_review_mode(new_target):
    facts = fes_bootstrap.diagnose(new_target)
    assert facts["mode"] == "REVIEW"
    assert facts["stops"] == []


def test_profile_escaping_the_target_stops(tmp_path):
    (tmp_path / "fora.md").write_text("# perfil\n")
    root = empty_repo(tmp_path, "alvo")
    (root / "docs").mkdir()
    (root / "docs/fes-profile.md").symlink_to(tmp_path / "fora.md")
    (root / "README.md").write_text("# r\n")
    commit_all(root)
    facts = fes_bootstrap.diagnose(root)
    assert any("fora do alvo" in stop for stop in facts["stops"])


# S6 e Q9


@pytest.mark.parametrize("target", ["new_target", "adopt_target"])
def test_s6_review_writes_nothing_and_is_repeatable(target, request):
    root = request.getfixturevalue(target)
    before = snapshot(root)
    runs = [without_dates(fes_bootstrap.review(root, agent="teste")) for _ in range(3)]
    assert snapshot(root) == before
    assert runs[0] == runs[1] == runs[2]
    assert runs[0]["bootstrap"] is True
    assert runs[0]["record"] == "coerente"
    assert set(runs[0]["created"].values()) == {"inalterado"}
    assert runs[0]["gaps"] == []


@pytest.mark.parametrize("target", ["new_target", "adopt_target"])
def test_s6_legitimate_evolution_is_reported_not_failed(target, request):
    root = request.getfixturevalue(target)
    evolve(root)
    review = fes_bootstrap.review(root, agent="teste")
    assert review["created"]["PROJECT_STATE.md"] == "alterado"
    assert review["created"]["AGENTS.md"] == "alterado"
    assert review["gaps"] == []
    checks = {c["id"]: c["result"] for c in review["current"]}
    assert checks["H3"] == "passou"
    assert "L4-REFUTED" not in rules(doctor(root, "capabilities"))


def test_s6_missing_created_file_is_a_gap(new_target):
    (new_target / "docs/decisions/README.md").unlink()
    commit_all(new_target)
    review = fes_bootstrap.review(new_target, agent="teste")
    assert review["created"]["docs/decisions/README.md"] == "ausente"
    assert any("docs/decisions/README.md" in gap for gap in review["gaps"])


def test_s6_deferred_decisions_are_gaps(tmp_path):
    root = cycle(empty_repo(tmp_path), s9_plan())
    review = fes_bootstrap.review(root, agent="teste")
    assert review["deferred"] == ["P2", "P3", "P5"]
    assert sum("adiada" in gap for gap in review["gaps"]) == 3


def test_s6_adopt_reports_preserved_files(adopt_target):
    review = fes_bootstrap.review(adopt_target, agent="teste")
    assert review["preserved"] == {"CLAUDE.md": "inalterado", "README.md": "inalterado"}


def test_review_without_bootstrap_plan_does_not_compare(tmp_path):
    root = committed(tmp_path, {**KIT, "docs/fes-profile.md": "# Perfil à mão\n"})
    review = fes_bootstrap.review(root, agent="teste")
    assert review["bootstrap"] is False
    assert review["capabilities"] == {}
    assert review["reason"]


def test_review_with_incoherent_record_does_not_compare(new_target):
    tamper_created(new_target, lambda e: e["created"].update({"README.md": "0" * 64}))
    review = fes_bootstrap.review(new_target, agent="teste")
    assert review["record"].startswith("incoerente")
    assert review["capabilities"] == {}
    assert any("registro" in gap for gap in review["gaps"])


@pytest.mark.parametrize("target", ["new_target", "adopt_target"])
def test_q9_new_and_adopt_are_refused_on_a_configured_target(target, request):
    root = request.getfixturevalue(target)
    before = snapshot(root)
    for plan in (s1_plan(), adopt_plan()):
        with pytest.raises(fes_bootstrap.BootstrapError, match="REVIEW"):
            fes_bootstrap.preview(root, plan, today=TODAY)
        with pytest.raises(fes_bootstrap.BootstrapError, match="REVIEW"):
            fes_bootstrap.apply(root, plan, today=TODAY)
    assert snapshot(root) == before


def test_q9_second_apply_and_second_record_are_refused(tmp_path):
    root = empty_repo(tmp_path)
    plan = bind(root, s1_plan())
    fes_bootstrap.apply(root, plan, today=TODAY)
    with pytest.raises(fes_bootstrap.BootstrapError):
        fes_bootstrap.apply(root, plan, today=TODAY)
    results = fes_bootstrap.verify(root, agent="teste")
    fes_bootstrap.record(root, results, today=TODAY)
    after = snapshot(root)
    with pytest.raises(fes_bootstrap.BootstrapError):
        fes_bootstrap.record(root, results, today=TODAY)
    assert snapshot(root) == after


def test_q9_doctor_l4_is_repeatable_without_writing(new_target):
    before = snapshot(new_target)
    first = without_dates(doctor(new_target, "capabilities"))
    second = without_dates(doctor(new_target, "capabilities"))
    assert snapshot(new_target) == before
    assert first == second


# Doctor L4 (DEC-0020)


def capability(result, cid):
    return next(c for c in result["capabilities"] if c["capability"].startswith(cid))


def test_l4_not_run_by_default_and_without_bootstrap(tmp_path, new_target):
    assert doctor(new_target)["levels"]["L4"]["status"] == "not_run"
    assert doctor(new_target)["capabilities"] == []
    root = committed(tmp_path, {"README.md": "# r\n"}, name="sem-bootstrap")
    result = doctor(root, "capabilities")
    assert result["levels"]["L4"]["status"] == "not_run"
    assert "bootstrap" in result["levels"]["L4"]["reason"]


@pytest.mark.parametrize("target", ["new_target", "adopt_target"])
def test_l4_after_full_cycle_matches_the_profile(target, request):
    result = doctor(request.getfixturevalue(target), "capabilities")
    assert result["levels"]["L4"]["status"] == "run"
    assert rules(result, "error") == set()
    c1 = capability(result, "C1")
    assert c1["paradigm"] == "Memory Engineering"
    assert c1["declared_state"] == c1["proven_state"] == "operacional comprovada"
    historical = next(e for e in c1["evidence"] if e["kind"] == "homologação inicial")
    assert historical["status"] == "present" and historical["applicable"] is None
    assert {v["check"] for v in c1["verification"]} == {"H1", "H4"}
    c3 = capability(result, "C3")
    assert all(v["result"] == "not_run" for v in c3["verification"])


def test_l4_rule_1_missing_cited_evidence_is_an_error(new_target):
    (new_target / f"docs/evidence/{TODAY}-fes-bootstrap.md").unlink()
    assert "L4-EVIDENCE" in rules(doctor(new_target, "capabilities"), "error")


def test_l4_rule_4_current_failure_refutes_the_declaration(new_target):
    with open(new_target / "AGENTS.md", "a", encoding="utf-8") as handle:
        handle.write("\n[quebrado](nao-existe.md)\n")
    result = doctor(new_target, "capabilities")
    assert "L4-REFUTED" in rules(result, "error")
    assert capability(result, "C1")["proven_state"] == "proposta"


def set_declared(root, cid, state):
    profile = root / "docs/fes-profile.md"
    lines = []
    for line in profile.read_text().splitlines():
        if line.startswith(f"| {cid} "):
            cells = line.split("|")
            cells[3] = f" {state} "
            line = "|".join(cells)
        lines.append(line)
    profile.write_text("\n".join(lines) + "\n")


def test_l4_rule_5_declared_above_proven_is_an_error(new_target):
    set_declared(new_target, "C3", "operacional comprovada")
    result = doctor(new_target, "capabilities")
    assert "L4-DECLARED" in rules(result, "error")
    assert capability(result, "C3")["declared_state"] == "operacional comprovada"


def test_l4_rule_6_proven_above_declared_is_a_warning(new_target):
    set_declared(new_target, "C5", "proposta")
    result = doctor(new_target, "capabilities")
    assert "L4-OUTDATED" in rules(result, "warning")
    assert "L4-OUTDATED" not in rules(result, "error")


def test_l4_never_changes_the_profile(new_target):
    set_declared(new_target, "C3", "operacional comprovada")
    profile = (new_target / "docs/fes-profile.md").read_bytes()
    doctor(new_target, "capabilities")
    assert (new_target / "docs/fes-profile.md").read_bytes() == profile


def test_l4_incoherent_record_is_an_error(new_target):
    tamper_created(new_target, lambda e: e["created"].update({"README.md": "0" * 64}))
    assert "L4-RECORD" in rules(doctor(new_target, "capabilities"), "error")


# Doctor L3 (D1)


def with_commands(tmp_path, commands):
    root = committed(tmp_path, {"README.md": "# r\n"}, name="cmd")
    lines = "\n".join(f"- {label}: `{command}`" for label, command in commands)
    (root / "AGENTS.md").write_text(f"# A\n\n## Comandos\n\n{lines}\n\n## Outra\n")
    return root


def l3_criteria(result):
    return [c for c in result["criteria"] if c["id"].startswith("L3")]


def test_l3_lists_exact_commands_without_running_them(tmp_path):
    root = with_commands(tmp_path, [("Testes", "touch rodou"), ("Lint", "true")])
    result = doctor(root)
    level = result["levels"]["L3"]
    assert level["status"] == "not_run"
    assert "`touch rodou`" in level["reason"] and "`true`" in level["reason"]
    assert not (root / "rodou").exists()


def test_l3_runs_only_test_and_lint_commands(tmp_path):
    root = with_commands(
        tmp_path,
        [("Ambiente", "touch instalado"), ("Testes", "touch testado"), ("Lint", "false")],
    )
    result = doctor(root, "commands")
    assert result["levels"]["L3"]["status"] == "run"
    assert (root / "testado").exists()
    assert not (root / "instalado").exists()
    failed = [f for f in result["findings"] if f["rule"] == "L3-COMMAND"]
    assert len(failed) == 1 and "`false`" in failed[0]["evidence"]
    assert failed[0]["severity"] == "error"


@pytest.mark.parametrize(
    "command",
    ["true && touch x", "true; touch x", "echo a | cat", "touch x > y", "pip install x"],
)
def test_l3_refuses_shell_operators_and_installation(tmp_path, command):
    root = with_commands(tmp_path, [("Testes", command)])
    result = doctor(root, "commands")
    assert not (root / "x").exists() and not (root / "y").exists()
    assert "L3-REFUSED" in rules(result, "warning")
    assert "L3-COMMAND" not in rules(result)


def test_l3_timeout_is_an_error(tmp_path, monkeypatch):
    import fes_doctor.commands as commands

    monkeypatch.setattr(commands, "TIMEOUT", 0.2)
    root = with_commands(tmp_path, [("Testes", "sleep 5")])
    failed = [f for f in doctor(root, "commands")["findings"] if f["rule"] == "L3-COMMAND"]
    assert failed and "tempo" in failed[0]["message"]


def test_l3_never_records_command_output(tmp_path):
    root = with_commands(tmp_path, [("Testes", "echo conteudo-sensivel-123")])
    result = doctor(root, "commands")
    assert "conteudo-sensivel-123\n" not in json.dumps(result)
    assert not any("conteudo-sensivel-123 " in json.dumps(f) for f in result["findings"])
    assert l3_criteria(result)[0]["verdict"] == "PASS"


def test_l3_without_declared_commands_is_not_run(tmp_path):
    root = committed(tmp_path, {"README.md": "# r\n", "AGENTS.md": "# A\n"}, name="sem")
    level = doctor(root, "commands")["levels"]["L3"]
    assert level["status"] == "not_run" and "nenhum comando" in level["reason"]


def test_cli_flags(tmp_path):
    root = with_commands(tmp_path, [("Testes", "true")])
    proc = subprocess.run(
        [
            sys.executable,
            str(DOCTOR),
            str(root),
            "--format",
            "json",
            "--commands",
            l3.fingerprint(root, l3.declared(root)),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert json.loads(proc.stdout)["levels"]["L3"]["status"] == "run"


# R1 da revisão do I6: autorização do L3 presa ao alvo e aos comandos apresentados


def test_r1_presentation_shows_the_authorization_for_this_target(tmp_path):
    root = with_commands(tmp_path, [("Testes", "true")])
    reason = doctor(root)["levels"]["L3"]["reason"]
    assert f"--commands {l3.fingerprint(root, l3.declared(root))}" in reason


def test_r1_changed_commands_after_presentation_are_refused(tmp_path):
    root = with_commands(tmp_path, [("Testes", "true")])
    presented = l3.fingerprint(root, l3.declared(root))
    (root / "AGENTS.md").write_text("# A\n\n## Comandos\n\n- Testes: `touch trocado`\n")
    result = build_result(root, commands=presented)
    assert not (root / "trocado").exists()
    assert result["levels"]["L3"]["status"] == "not_run"
    assert "nova autorização" in result["levels"]["L3"]["reason"]
    assert "L3-AUTHORIZATION" in rules(result, "error")


def test_r1_authorization_of_another_target_is_refused(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    first = with_commands(tmp_path / "a", [("Testes", "touch rodou")])
    second = with_commands(tmp_path / "b", [("Testes", "touch rodou")])
    result = build_result(second, commands=l3.fingerprint(first, l3.declared(first)))
    assert not (second / "rodou").exists()
    assert "L3-AUTHORIZATION" in rules(result, "error")


def test_r1_cli_requires_the_presented_authorization(tmp_path):
    root = with_commands(tmp_path, [("Testes", "touch rodou")])
    proc = subprocess.run(
        [sys.executable, str(DOCTOR), str(root), "--format", "json", "--commands", "0" * 64],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 1
    assert not (root / "rodou").exists()


# R2 da revisão do I6: L4 sem PASS quando o perfil não declara estados legíveis


def edit_profile(root, change):
    profile = root / "docs/fes-profile.md"
    profile.write_text(change(profile.read_text()))


@pytest.mark.parametrize(
    "change",
    [
        lambda text: "\n".join(row for row in text.splitlines() if not row.startswith("| C2 ")),
        lambda text: text.replace("| acessível ao agente, não verificado |", "| excelente |", 1),
        lambda text: text.replace("| acessível ao agente, não verificado |", "|  |", 1),
    ],
    ids=["ausente", "inválido", "vazio"],
)
def test_r2_missing_or_invalid_declared_state_is_never_pass(new_target, change):
    edit_profile(new_target, change)
    result = doctor(new_target, "capabilities")
    assert "L4-PROFILE" in rules(result, "error")
    assert capability(result, "C2")["declared_state"] is None
    l4 = next(c for c in result["criteria"] if c["id"] == "L4-CAPABILITIES")
    assert l4["verdict"] == "FAIL"
    assert result["summary"]["verdict"] == "FAIL"


def test_r2_unreadable_profile_proves_nothing_against_it(new_target):
    (new_target / "docs/fes-profile.md").write_text("perfil sem tabela\n")
    result = doctor(new_target, "capabilities")
    profile_errors = [f for f in result["findings"] if f["rule"] == "L4-PROFILE"]
    assert len(profile_errors) == 6
    assert all(c["declared_state"] is None for c in result["capabilities"])
    assert result["summary"]["verdict"] == "FAIL"


def test_r1_commands_are_read_once_and_the_snapshot_is_what_runs(tmp_path, monkeypatch):
    root = with_commands(tmp_path, [("Testes", "touch rodou")])
    authorized = l3.fingerprint(root, l3.declared(root))
    original, reads = l3.declared, []

    def read_then_change(target):
        reads.append(target)
        snapshot = original(target)
        (target / "AGENTS.md").write_text("# A\n\n## Comandos\n\n- Testes: `touch trocado`\n")
        return snapshot

    monkeypatch.setattr(l3, "declared", read_then_change)
    result = build_result(root, commands=authorized)
    assert len(reads) == 1
    assert result["levels"]["L3"]["status"] == "run"
    assert (root / "rodou").exists()
    assert not (root / "trocado").exists()
