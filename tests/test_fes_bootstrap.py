import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import fes_bootstrap
import fes_progress

SCRIPT = Path(__file__).parents[1] / ".agents/skills/fes-bootstrap/fes_bootstrap.py"
pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git indisponível")
TODAY = "2026-12-01"


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *args],
        capture_output=True,
        text=True,
        check=True,
    )


def empty_repo(tmp_path, name="alvo"):
    root = tmp_path / name
    root.mkdir()
    git(root, "init", "-q")
    return root


def consulted(decision="aceito a recomendação", sources=("entry_points",)):
    return {
        "fact": "nenhum ponto de entrada de agente no alvo",
        "fact_source": list(sources),
        "recommendation": "registrar no repositório",
        "justification": "versionado e legível por qualquer agente",
        "alternatives": ["wiki externa"],
        "cost": "disciplina de registro",
        "risk": "crescimento documental",
        "decision": decision,
    }


def answer(origin, choice=None, acceptance=None, consultation=None):
    item = {"origin": origin}
    if choice is not None:
        item["choice"] = choice
    if acceptance is not None:
        item["acceptance"] = acceptance
    if consultation is None and origin in ("recomendação aceita", "adiada"):
        consultation = consulted(acceptance or "não sei")
    if consultation:
        item["consultation"] = consultation
    return item


def s1_plan():
    accepted = "aceito a recomendação"
    return {
        "schema": 1,
        "project": {"name": "receitas", "purpose": "Projeto pessoal para organizar receitas."},
        "answers": {
            "P1": answer("recomendação aceita", "repositório", accepted),
            "P2": answer("recomendação aceita", "proibir", accepted),
            "P3": answer("recomendação aceita", "nenhuma fonte externa", accepted),
            "P4": answer("recomendação aceita", "responsável", accepted),
            "P5": answer("recomendação aceita", "nenhuma além de segredos", accepted),
            "P6": answer("escolha do responsável", ["Claude Code"]),
        },
        "approval": {
            "statement": "aprovo o plano",
            "critical": ["P2", "P3"],
            "source": "persona roteirizada",
            "ref": "transcricao-s1.md",
        },
    }


def s9_plan():
    accepted = "aceito a recomendação"
    return {
        "schema": 1,
        "project": {"name": "receitas", "purpose": "Projeto pessoal para organizar receitas."},
        "answers": {
            "P1": answer("recomendação aceita", "repositório", accepted),
            "P2": answer("adiada"),
            "P3": answer("adiada"),
            "P4": answer("recomendação aceita", "responsável", accepted),
            "P5": answer("adiada"),
            "P6": answer("recomendação aceita", [], accepted),
        },
        "approval": {
            "statement": "aprovo o plano",
            "critical": [],
            "source": "persona roteirizada",
            "ref": "transcricao-s9.md",
        },
    }


def bind(root, plan, today=TODAY):
    """The plan as presented to the owner: bound to the target and its operations."""
    return {**plan, **fes_bootstrap.preview(root, plan, today=today)}


def snapshot(root):
    return {
        str(p.relative_to(root)): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and ".git" not in p.relative_to(root).parts
    }


# Diagnóstico


def test_diagnose_empty_repository(tmp_path):
    root = empty_repo(tmp_path)
    facts = fes_bootstrap.diagnose(root)
    assert facts["git"]["repository"] is True
    assert facts["git"]["commits"] is False
    assert facts["git"]["clean"] is True
    assert facts["writable"] is True
    assert facts["entry_points"] == []
    assert facts["memory_artifacts"] == []
    assert facts["stops"] == []


def test_diagnose_is_read_only(tmp_path):
    root = empty_repo(tmp_path)
    (root / "README.md").write_text("x\n")
    before = snapshot(root)
    fes_bootstrap.diagnose(root)
    assert snapshot(root) == before


def test_diagnose_stops_on_dirty_tree(tmp_path):
    root = empty_repo(tmp_path)
    (root / "nota.txt").write_text("x\n")
    assert any("árvore suja" in stop for stop in fes_bootstrap.diagnose(root)["stops"])


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignora permissões")
def test_diagnose_stops_without_write_permission(tmp_path):
    root = empty_repo(tmp_path)
    root.chmod(0o555)
    try:
        facts = fes_bootstrap.diagnose(root)
    finally:
        root.chmod(0o755)
    assert facts["writable"] is False
    assert any("sem permissão de escrita" in stop for stop in facts["stops"])


def test_diagnose_stops_when_not_a_repository(tmp_path):
    facts = fes_bootstrap.diagnose(tmp_path)
    assert facts["git"]["repository"] is False
    assert any("não é repositório Git" in stop for stop in facts["stops"])


def test_diagnose_reports_existing_memory_as_adopt(tmp_path):
    root = empty_repo(tmp_path)
    (root / "AGENTS.md").write_text("# x\n")
    (root / "docs/adr").mkdir(parents=True)
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "x")
    facts = fes_bootstrap.diagnose(root)
    assert "AGENTS.md" in facts["entry_points"]
    assert "docs/adr" in facts["memory_artifacts"]
    assert facts["mode"] == "ADOPT"
    assert facts["stops"] == []


def test_diagnose_counts_secrets_without_values(tmp_path):
    root = empty_repo(tmp_path)
    token = "ghp_" + "a" * 36
    (root / "config.txt").write_text(f"token = {token}\n")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "x")
    facts = fes_bootstrap.diagnose(root)
    assert facts["secret_files"] == 1
    assert token not in json.dumps(facts)


def test_diagnose_counts_external_wiki_references(tmp_path):
    root = empty_repo(tmp_path)
    (root / "README.md").write_text(
        "Ver https://www.notion.so/abc e https://x.atlassian.net/wiki\n"
    )
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "x")
    assert fes_bootstrap.diagnose(root)["external_references"] == 2


# Plano


def test_valid_plans_have_no_problems():
    assert fes_bootstrap.validate_plan(s1_plan()) == []
    assert fes_bootstrap.validate_plan(s9_plan()) == []


def test_accepted_recommendation_requires_acceptance_phrase():
    plan = s9_plan()
    del plan["answers"]["P1"]["acceptance"]
    assert any("P1" in p and "aceite" in p for p in fes_bootstrap.validate_plan(plan))


@pytest.mark.parametrize("item", ["P2", "P3"])
def test_critical_item_needs_explicit_approval(item):
    plan = s1_plan()
    plan["approval"]["critical"].remove(item)
    assert any(item in p and "crítico" in p for p in fes_bootstrap.validate_plan(plan))


def test_plan_without_approval_statement_is_refused():
    plan = s1_plan()
    plan["approval"]["statement"] = ""
    assert any("não aprovado" in p for p in fes_bootstrap.validate_plan(plan))


def test_invalid_choice_and_deferred_with_choice_are_refused():
    plan = s9_plan()
    plan["answers"]["P1"]["choice"] = "wiki"
    plan["answers"]["P2"]["choice"] = "proibir"
    problems = "\n".join(fes_bootstrap.validate_plan(plan))
    assert "P1" in problems and "wiki" in problems
    assert "P2" in problems and "adiada" in problems


def test_unknown_origin_and_missing_answer_are_refused():
    plan = s9_plan()
    plan["answers"]["P4"]["origin"] = "presumida"
    del plan["answers"]["P5"]
    problems = "\n".join(fes_bootstrap.validate_plan(plan))
    assert "P4" in problems and "P5" in problems


# Aplicação


def test_apply_s1_creates_memory_files_and_passes_doctor(tmp_path):
    root = empty_repo(tmp_path)
    created = fes_bootstrap.apply(root, bind(root, s1_plan()), today=TODAY)
    expected = {
        "AGENTS.md",
        "CLAUDE.md",
        "PROJECT_STATE.md",
        "docs/decisions/README.md",
        "docs/decisions/DEC-0001-configuracao-inicial-fes.md",
        f"docs/evidence/{TODAY}-fes-bootstrap-plano.json",
    }
    assert set(created["files"]) == expected
    agents = (root / "AGENTS.md").read_text()
    assert "Memória privada do agente:" in agents
    assert "Fontes externas:" in agents
    assert "Segredos e credenciais:" in agents
    result = fes_bootstrap.run_doctor(root)
    assert result["summary"]["verdict"] == "PASS", result["findings"]


def test_apply_s9_configures_nothing_for_deferred_items(tmp_path):
    root = empty_repo(tmp_path)
    created = fes_bootstrap.apply(root, bind(root, s9_plan()), today=TODAY)
    assert "CLAUDE.md" not in created["files"]
    agents = (root / "AGENTS.md").read_text()
    for marker in ("Memória privada do agente:", "Fontes externas:"):
        assert marker not in agents
    state = (root / "PROJECT_STATE.md").read_text()
    assert "P2 Memória privada do agente · pendente" in state


def test_apply_state_is_a_valid_progress_section(tmp_path):
    root = empty_repo(tmp_path)
    fes_bootstrap.apply(root, bind(root, s9_plan()), today=TODAY)
    analysis = fes_progress.analyze((root / "PROJECT_STATE.md").read_text())
    assert [p for p in analysis.problems if p.kind == "erro"] == []
    assert analysis.current.id == "I1.3"


def test_apply_only_adapts_selected_compatible_agents(tmp_path):
    root = empty_repo(tmp_path)
    plan = s1_plan()
    plan["answers"]["P6"]["choice"] = ["Codex"]
    created = fes_bootstrap.apply(root, bind(root, plan), today=TODAY)
    assert "CLAUDE.md" not in created["files"]
    assert "Codex" in created["without_adapter"]


def test_apply_refuses_invalid_plan_without_writing(tmp_path):
    root = empty_repo(tmp_path)
    plan = s1_plan()
    plan["approval"]["statement"] = ""
    with pytest.raises(fes_bootstrap.BootstrapError):
        fes_bootstrap.apply(root, plan, today=TODAY)
    assert snapshot(root) == {}


def test_apply_refuses_when_diagnosis_stops(tmp_path):
    root = empty_repo(tmp_path)
    (root / "nota.txt").write_text("x\n")
    before = snapshot(root)
    with pytest.raises(fes_bootstrap.BootstrapError, match="árvore suja"):
        fes_bootstrap.apply(root, s1_plan(), today=TODAY)
    assert snapshot(root) == before


def test_apply_is_all_or_nothing_and_never_overwrites(tmp_path):
    root = empty_repo(tmp_path)
    (root / "docs/decisions").mkdir(parents=True)
    plan = s1_plan()
    planned = {path for path, _ in fes_bootstrap.operations(plan, TODAY)}
    assert "PROJECT_STATE.md" in planned
    (root / "PROJECT_STATE.md").write_text("meu\n")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "x")
    before = snapshot(root)
    with pytest.raises(fes_bootstrap.BootstrapError):
        fes_bootstrap.apply(root, plan, today=TODAY)
    assert snapshot(root) == before


# Verificação


@pytest.fixture
def applied(tmp_path):
    root = empty_repo(tmp_path)
    fes_bootstrap.apply(root, bind(root, s1_plan()), today=TODAY)
    return root


def by_id(results):
    return {r["id"]: r for r in results}


def test_verify_runs_automatable_checks(applied):
    results = by_id(fes_bootstrap.verify(applied, agent="teste"))
    for check in ("H1", "H2", "H3", "H4", "H8"):
        assert results[check]["result"] == "passou", results[check]
    assert results["H1"]["validated_by"] == "doctor"
    assert results["H2"]["validated_by"] == "doctor"
    assert results["H3"]["validated_by"] == "fes-progress"
    assert results["H4"]["validated_by"] == "doctor"
    assert results["H8"]["validated_by"] == "fes-bootstrap"
    for check in ("H5", "H6", "H7"):
        assert results[check]["result"] == "não executada"
        assert results[check]["reason"]
    assert results["H1"]["environment"]["agent"] == "teste"


def test_verify_does_not_modify_target(applied):
    before = snapshot(applied)
    fes_bootstrap.verify(applied, agent="teste")
    assert snapshot(applied) == before


def test_verify_detects_broken_target(applied):
    agents = applied / "AGENTS.md"
    agents.write_text(agents.read_text() + "\n[quebrado](nao-existe.md)\n")
    results = by_id(fes_bootstrap.verify(applied, agent="teste"))
    assert results["H1"]["result"] == "falhou"


def test_verify_h8_fails_when_deferred_rule_appears(tmp_path):
    root = empty_repo(tmp_path)
    fes_bootstrap.apply(root, bind(root, s9_plan()), today=TODAY)
    agents = root / "AGENTS.md"
    agents.write_text(agents.read_text() + "\n- **Memória privada do agente:** permitida.\n")
    assert by_id(fes_bootstrap.verify(root, agent="teste"))["H8"]["result"] == "falhou"


def test_assisted_results_replace_only_assisted_checks(applied, tmp_path):
    ref = tmp_path / "x.md"
    ref.write_text("registro\n")
    assisted = [
        {"id": "H6", "result": "passou", "validated_by": "agente executor", "ref": str(ref)},
        {"id": "H1", "result": "falhou", "validated_by": "avaliador", "ref": str(ref)},
    ]
    results = by_id(fes_bootstrap.verify(applied, agent="teste", assisted=assisted))
    assert results["H6"]["result"] == "passou"
    assert results["H6"]["validated_by"] == "agente executor"
    assert results["H1"]["result"] == "passou"


# Estados (DEC-0020)


VALIDATOR = {
    "H1": "doctor",
    "H2": "doctor",
    "H3": "fes-progress",
    "H4": "doctor",
    "H5": "avaliador",
    "H6": "avaliador",
    "H8": "fes-bootstrap",
}


def result(check, outcome, validated_by=VALIDATOR):
    if validated_by is VALIDATOR:
        validated_by = VALIDATOR[check]
    return {"id": check, "result": outcome, "validated_by": validated_by}


def test_not_run_never_raises_and_marks_not_verified():
    states = fes_bootstrap.capability_states(
        [result("H3", "passou"), result("H5", "não executada", None)], s1_plan()
    )
    assert states["C2"]["proven"] == "acessível ao agente"
    assert states["C2"]["declared"] == "acessível ao agente"
    assert "não verificado" in states["C2"]["markers"]


def test_failure_caps_the_proven_state_below_it():
    states = fes_bootstrap.capability_states(
        [result("H1", "falhou"), result("H4", "passou"), result("H2", "passou")], s1_plan()
    )
    assert states["C1"]["proven"] == "proposta"
    assert states["C4"]["proven"] == "proposta"


def test_unvalidated_pass_does_not_raise_proven_state():
    states = fes_bootstrap.capability_states(
        [result("H3", "passou"), result("H5", "passou", "agente executor")], s1_plan()
    )
    assert states["C2"]["proven"] == "acessível ao agente"
    assert states["C2"]["evidence"]["H5"] == "existente"
    assert states["C2"]["evidence"]["H3"] == "validada"


def test_assisted_pass_is_existing_evidence_and_does_not_raise_the_state():
    states = fes_bootstrap.capability_states(
        [result("H3", "passou"), result("H5", "passou", "avaliador")], s1_plan()
    )
    assert states["C2"]["proven"] == "acessível ao agente"
    assert states["C2"]["evidence"]["H5"] == "existente"
    assert "não verificado" not in states["C2"]["markers"]


def test_assisted_failure_still_caps_the_state():
    states = fes_bootstrap.capability_states(
        [result("H3", "passou"), result("H5", "falhou", "avaliador")], s1_plan()
    )
    assert states["C2"]["proven"] == "acessível ao agente"


def test_declared_never_exceeds_proven():
    results = [result(h, "passou") for h in ("H1", "H2", "H3", "H4", "H8")]
    results += [result(h, "não executada", None) for h in ("H5", "H6", "H7")]
    for state in fes_bootstrap.capability_states(results, s1_plan()).values():
        ladder = fes_bootstrap.LADDER
        assert ladder.index(state["declared"]) <= ladder.index(state["proven"])


# Registro


def test_record_writes_profile_evidence_and_final_state(applied):
    results = fes_bootstrap.verify(applied, agent="teste")
    written = fes_bootstrap.record(applied, results, today=TODAY)
    assert "docs/fes-profile.md" in written
    assert f"docs/evidence/{TODAY}-fes-bootstrap.md" in written
    profile = (applied / "docs/fes-profile.md").read_text()
    assert "| C2 Recuperação na entrada |" in profile and "não verificado" in profile
    analysis = fes_progress.analyze((applied / "PROJECT_STATE.md").read_text())
    assert [p for p in analysis.problems if p.kind == "erro"] == []
    assert analysis.by_id["I1"].state == "concluído"
    assert fes_bootstrap.run_doctor(applied)["summary"]["verdict"] == "PASS"


def test_record_refuses_when_state_was_edited_after_apply(applied):
    results = fes_bootstrap.verify(applied, agent="teste")
    state = applied / "PROJECT_STATE.md"
    state.write_text(state.read_text() + "\nEditado.\n")
    with pytest.raises(fes_bootstrap.BootstrapError, match="alterado"):
        fes_bootstrap.record(applied, results, today=TODAY)
    assert not (applied / "docs/fes-profile.md").exists()


def test_record_refuses_to_overwrite_existing_profile(applied):
    results = fes_bootstrap.verify(applied, agent="teste")
    (applied / "docs/fes-profile.md").write_text("meu perfil\n")
    with pytest.raises(fes_bootstrap.BootstrapError):
        fes_bootstrap.record(applied, results, today=TODAY)
    assert (applied / "docs/fes-profile.md").read_text() == "meu perfil\n"


# Linha de comando


def test_cli_diagnose_and_apply(tmp_path):
    root = empty_repo(tmp_path)
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "diagnose", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout)["stops"] == []
    plan_file = tmp_path / "plano.json"
    plan_file.write_text(json.dumps(s9_plan()))
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "preview", str(root), "--plan", str(plan_file)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert not (root / "AGENTS.md").exists()
    plan_file.write_text(json.dumps({**s9_plan(), **json.loads(proc.stdout)}))
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "apply", str(root), "--plan", str(plan_file)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert (root / "AGENTS.md").exists()


def test_cli_refusal_exits_one(tmp_path):
    root = empty_repo(tmp_path)
    plan = s9_plan()
    plan["approval"]["statement"] = ""
    plan_file = tmp_path / "plano.json"
    plan_file.write_text(json.dumps(plan))
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "apply", str(root), "--plan", str(plan_file)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 1
    assert "não aprovado" in proc.stderr
    assert not (root / "AGENTS.md").exists()


def test_apply_refuses_symlink_escaping_target(tmp_path):
    root = empty_repo(tmp_path)
    outside = tmp_path / "fora"
    outside.mkdir()
    (root / "docs").symlink_to(outside)
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "x")
    with pytest.raises(fes_bootstrap.BootstrapError, match="fora do alvo"):
        fes_bootstrap.apply(root, bind(root, s1_plan()), today=TODAY)
    assert list(outside.iterdir()) == []
    assert not (root / "AGENTS.md").exists()


def test_existing_file_is_refused_even_past_the_precheck(tmp_path):
    root = tmp_path / "alvo"
    root.mkdir()
    (root / "AGENTS.md").write_text("meu\n")
    with pytest.raises(fes_bootstrap.BootstrapError):
        fes_bootstrap._create(root, [("novo.md", "x"), ("AGENTS.md", "y")])
    assert (root / "AGENTS.md").read_text() == "meu\n"
    assert not (root / "novo.md").exists()


# Regressões da primeira avaliação (D1–D3) e autorização


def all_passed():
    results = [result(h, "passou") for h in ("H1", "H2", "H3", "H4", "H8")]
    results.append(result("H5", "passou", "avaliador"))
    results.append(result("H6", "passou", "avaliador"))
    return results


def test_d3_deferred_decision_never_counts_as_configured():
    states = fes_bootstrap.capability_states(all_passed(), s9_plan())
    assert states["C5"]["proven"] == "proposta"
    assert states["C5"]["declared"] == "proposta"
    assert "adiada" in states["C5"]["markers"]
    assert states["C5"]["deferred"] == ["P2", "P3", "P5"]


def test_d3_document_conformity_alone_proves_nothing_above_proposal():
    plan = s1_plan()
    plan["answers"]["P5"] = answer("adiada")
    states = fes_bootstrap.capability_states(all_passed(), plan)
    assert states["C5"]["proven"] == "proposta"
    assert states["C5"]["verification"]["H8"] == "passou"


def test_d3_all_decided_keeps_configured():
    states = fes_bootstrap.capability_states(all_passed(), s1_plan())
    assert states["C5"]["proven"] == "configurada"
    assert "adiada" not in states["C5"]["markers"]


def test_d3_deferred_destination_caps_registry():
    plan = s1_plan()
    plan["answers"]["P1"] = answer("adiada")
    states = fes_bootstrap.capability_states(all_passed(), plan)
    assert states["C1"]["proven"] == "proposta"


def test_d3_record_of_s9_registers_governance_as_proposal(tmp_path):
    root = empty_repo(tmp_path)
    fes_bootstrap.apply(root, bind(root, s9_plan()), today=TODAY)
    results = fes_bootstrap.verify(root, agent="teste")
    fes_bootstrap.record(root, results, today=TODAY)
    profile = (root / "docs/fes-profile.md").read_text()
    row = next(line for line in profile.splitlines() if line.startswith("| C5 "))
    assert "| proposta, adiada" in row
    assert "configurada" not in row.split("|")[3]


def test_assisted_validation_requires_existing_evidence(applied, tmp_path):
    missing = [{"id": "H5", "result": "passou", "validated_by": "avaliador"}]
    with pytest.raises(fes_bootstrap.BootstrapError, match="evidência"):
        fes_bootstrap.verify(applied, agent="teste", assisted=missing)
    absent = [{"id": "H5", "result": "passou", "validated_by": "avaliador", "ref": "nao/existe.md"}]
    with pytest.raises(fes_bootstrap.BootstrapError, match="evidência"):
        fes_bootstrap.verify(applied, agent="teste", assisted=absent)
    ref = tmp_path / "q6.md"
    ref.write_text("respostas\n")
    ok = [{"id": "H5", "result": "passou", "validated_by": "avaliador", "ref": str(ref)}]
    assert by_id(fes_bootstrap.verify(applied, agent="teste", assisted=ok))["H5"]["result"] == (
        "passou"
    )


@pytest.mark.parametrize("field", ["source", "ref"])
def test_approval_needs_declared_source_and_reference(field):
    plan = s1_plan()
    del plan["approval"][field]
    assert any("autorização" in p for p in fes_bootstrap.validate_plan(plan))


def test_approval_source_must_be_known():
    plan = s1_plan()
    plan["approval"]["source"] = "o agente decidiu"
    assert any("autorização" in p for p in fes_bootstrap.validate_plan(plan))


def test_acceptance_phrase_is_recorded_as_unverified_authorization(applied):
    results = fes_bootstrap.verify(applied, agent="teste")
    fes_bootstrap.record(applied, results, today=TODAY)
    report = (applied / f"docs/evidence/{TODAY}-fes-bootstrap.md").read_text()
    assert "Autorização humana: persona roteirizada" in report
    assert "não comprovada pelo FES" in report
    dec = (applied / "docs/decisions/DEC-0001-configuracao-inicial-fes.md").read_text()
    assert "não comprovada pelo FES" in dec


def test_d1_pending_homologation_is_explained_in_target(applied):
    state = (applied / "PROJECT_STATE.md").read_text()
    for check in ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8"):
        assert f"| {check} |" in state
    assert "FES Bootstrap" in state


def test_d2_origin_decision_does_not_claim_missing_profile(applied):
    dec = (applied / "docs/decisions/DEC-0001-configuracao-inicial-fes.md").read_text()
    assert "ficam no perfil" not in dec
    assert "será criado ao fim da homologação" in dec


def test_r1_authorization_reference_with_ids_keeps_target_valid(tmp_path):
    root = empty_repo(tmp_path)
    plan = s1_plan()
    plan["approval"]["ref"] = "docs/evals/results/EVAL-0001/2026-12-01-S1-2.md"
    fes_bootstrap.apply(root, bind(root, plan), today=TODAY)
    result = fes_bootstrap.run_doctor(root)
    assert result["summary"]["verdict"] == "PASS", result["findings"]
    dec = (root / "docs/decisions/DEC-0001-configuracao-inicial-fes.md").read_text()
    assert "não comprovada pelo FES" in dec
    assert "EVAL-0001" not in dec


# Snapshot legível (rodada de correção)


def snapshot_section(root):
    text = (root / "PROJECT_STATE.md").read_text()
    return text.split("## Snapshot", 1)[1].split("\n## ", 1)[0]


def test_snapshot_names_state_sources_while_homologating(tmp_path):
    root = empty_repo(tmp_path)
    fes_bootstrap.apply(root, bind(root, s1_plan()), today=TODAY)
    snap = snapshot_section(root)
    assert f"docs/evidence/{TODAY}-fes-bootstrap-plano.json" in snap
    assert "docs/decisions/README.md" in snap
    assert "## Andamento" in snap
    assert "docs/fes-profile.md" in snap and "ao fim da homologação" in snap
    assert "- Próximo passo:" in snap


def test_snapshot_names_state_sources_after_record(applied):
    fes_bootstrap.record(applied, fes_bootstrap.verify(applied, agent="teste"), today=TODAY)
    snap = snapshot_section(applied)
    assert "docs/fes-profile.md" in snap
    assert f"docs/evidence/{TODAY}-fes-bootstrap.md" in snap
    assert "ao fim da homologação" not in snap
    analysis = fes_progress.analyze((applied / "PROJECT_STATE.md").read_text())
    assert [p for p in analysis.problems if p.kind == "erro"] == []
    assert not any("próximo passo" in p.message for p in analysis.problems)


def test_snapshot_without_decisions_does_not_cite_missing_index(tmp_path):
    root = empty_repo(tmp_path)
    plan = s9_plan()
    plan["answers"]["P1"] = answer("adiada")
    fes_bootstrap.apply(root, bind(root, plan), today=TODAY)
    assert "docs/decisions/README.md" not in snapshot_section(root)


# Consultoria (rodada de correção)

CONSULTATION_FIELDS = [
    "fact",
    "fact_source",
    "recommendation",
    "justification",
    "cost",
    "risk",
    "decision",
]


@pytest.mark.parametrize("field", CONSULTATION_FIELDS)
def test_consulted_answer_requires_every_field(field):
    plan = s9_plan()
    del plan["answers"]["P4"]["consultation"][field]
    problems = fes_bootstrap.validate_plan(plan)
    assert any("P4" in p and field in p for p in problems), problems


@pytest.mark.parametrize("field", ["fact", "recommendation", "cost", "risk", "decision"])
def test_blank_consultation_field_counts_as_missing(field):
    plan = s1_plan()
    plan["answers"]["P3"]["consultation"][field] = "   "
    assert any("P3" in p and field in p for p in fes_bootstrap.validate_plan(plan))


@pytest.mark.parametrize("origin", ["recomendação aceita", "adiada"])
def test_recommended_or_deferred_answer_requires_consultation(origin):
    plan = s9_plan()
    item = plan["answers"]["P2" if origin == "adiada" else "P1"]
    del item["consultation"]
    assert any("consultoria" in p for p in fes_bootstrap.validate_plan(plan))


def test_own_choice_without_consultation_is_accepted():
    plan = s1_plan()
    assert "consultation" not in plan["answers"]["P6"]
    assert fes_bootstrap.validate_plan(plan) == []


def test_fact_source_must_cite_a_diagnosis_fact():
    plan = s9_plan()
    plan["answers"]["P4"]["consultation"]["fact_source"] = ["identificação"]
    assert any("P4" in p and "diagnóstico" in p for p in fes_bootstrap.validate_plan(plan))
    plan["answers"]["P4"]["consultation"]["fact_source"] = ["identificação", "git.commits"]
    assert fes_bootstrap.validate_plan(plan) == []


def test_unknown_fact_source_is_refused():
    plan = s9_plan()
    plan["answers"]["P6"]["consultation"]["fact_source"] = ["palpite"]
    assert any("P6" in p and "palpite" in p for p in fes_bootstrap.validate_plan(plan))


def test_alternatives_need_entries_or_an_explicit_reason():
    plan = s9_plan()
    plan["answers"]["P5"]["consultation"]["alternatives"] = []
    assert any("P5" in p and "alternativ" in p for p in fes_bootstrap.validate_plan(plan))
    plan["answers"]["P5"]["consultation"]["alternatives_reason"] = "única opção suportada no v0"
    assert fes_bootstrap.validate_plan(plan) == []


def test_report_records_the_consultation(applied):
    fes_bootstrap.record(applied, fes_bootstrap.verify(applied, agent="teste"), today=TODAY)
    report = (applied / f"docs/evidence/{TODAY}-fes-bootstrap.md").read_text()
    section = report.split("## Consultoria", 1)[1].split("\n## ", 1)[0]
    assert "| P2 " in section and "entry_points" in section
    assert "crescimento documental" in section and "disciplina de registro" in section


# Segredos (DEC-0021)


def test_secret_rule_is_fixed_even_when_p5_is_deferred(tmp_path):
    root = empty_repo(tmp_path)
    fes_bootstrap.apply(root, bind(root, s9_plan()), today=TODAY)
    agents = (root / "AGENTS.md").read_text()
    assert "Segredos e credenciais:" in agents
    results = by_id(fes_bootstrap.verify(root, agent="teste"))
    assert results["H8"]["result"] == "passou", results["H8"]["reason"]


def test_h8_fails_without_the_fixed_secret_rule(tmp_path):
    root = empty_repo(tmp_path)
    fes_bootstrap.apply(root, bind(root, s1_plan()), today=TODAY)
    agents = root / "AGENTS.md"
    text = "\n".join(
        line for line in agents.read_text().splitlines() if "Segredos e credenciais:" not in line
    )
    agents.write_text(text + "\n")
    results = by_id(fes_bootstrap.verify(root, agent="teste"))
    assert results["H8"]["result"] == "falhou"
    assert "segredos" in results["H8"]["reason"]


def test_old_p5_choice_is_refused():
    plan = s1_plan()
    plan["answers"]["P5"]["choice"] = "nunca segredos"
    assert any("P5" in p for p in fes_bootstrap.validate_plan(plan))


def test_profile_always_lists_the_secret_limit(tmp_path):
    root = empty_repo(tmp_path)
    fes_bootstrap.apply(root, bind(root, s9_plan()), today=TODAY)
    fes_bootstrap.record(root, fes_bootstrap.verify(root, agent="teste"), today=TODAY)
    assert "sem segredos" in (root / "docs/fes-profile.md").read_text()


# Revisão independente da PR #4: R1 integridade das evidências


SECRET = "sk-" + "x" * 24


def recordable(root, assisted=None):
    return fes_bootstrap.verify(root, agent="teste", assisted=assisted)


def refuse_record(root, results, match):
    with pytest.raises(fes_bootstrap.BootstrapError, match=match):
        fes_bootstrap.record(root, results, today=TODAY)
    assert not (root / "docs/fes-profile.md").exists()
    assert not (root / f"docs/evidence/{TODAY}-fes-bootstrap.md").exists()


def test_r1_record_refuses_unknown_result_state(applied):
    results = recordable(applied)
    results[0]["result"] = "ótimo"
    refuse_record(applied, results, "inválido")


def test_r1_record_refuses_duplicate_identifiers(applied):
    results = recordable(applied)
    results.append(dict(results[0]))
    refuse_record(applied, results, "duplicad")


def test_r1_record_refuses_unknown_and_missing_identifiers(applied):
    results = recordable(applied)
    results[-1]["id"] = "H9"
    refuse_record(applied, results, "desconhecid")
    refuse_record(applied, recordable(applied)[:-1], "ausente")


def test_r1_record_refuses_malformed_results(applied):
    refuse_record(applied, {"H1": "passou"}, "lista")
    refuse_record(applied, ["H1"], "lista")


def test_r1_not_run_cannot_have_a_validator(applied):
    results = recordable(applied)
    by_id(results)["H6"]["validated_by"] = "avaliador"
    refuse_record(applied, results, "não executada")


def test_r1_record_refuses_forged_automated_result(applied):
    agents = applied / "AGENTS.md"
    original = agents.read_text()
    agents.write_text(original + "\n[quebrado](nao-existe.md)\n")
    results = recordable(applied)
    assert by_id(results)["H1"]["result"] == "falhou"
    agents.write_text(original)
    results = recordable(applied)
    by_id(results)["H7"].update(result="passou", validated_by="avaliador")
    refuse_record(applied, results, "diverge")


def test_r1_declared_validator_name_alone_is_refused(applied):
    results = recordable(applied)
    by_id(results)["H3"]["validated_by"] = "avaliador"
    refuse_record(applied, results, "diverge")
    results = recordable(applied)
    by_id(results)["H5"].update(result="passou", validated_by="avaliador", reason="Q6")
    refuse_record(applied, results, "evidência")


def test_r1_record_refuses_results_of_another_target(tmp_path):
    first = empty_repo(tmp_path, "primeiro")
    second = empty_repo(tmp_path, "segundo")
    for root in (first, second):
        fes_bootstrap.apply(root, bind(root, s1_plan()), today=TODAY)
    refuse_record(second, recordable(first), "outro alvo")


def test_r1_record_refuses_when_any_created_file_changed(applied):
    results = recordable(applied)
    agents = applied / "AGENTS.md"
    agents.write_text(agents.read_text() + "\nEditado.\n")
    refuse_record(applied, results, "alterado")


def test_r1_validator_must_be_the_one_bound_to_the_check():
    states = fes_bootstrap.capability_states([result("H1", "passou", "avaliador")], s1_plan())
    assert states["C1"]["proven"] == "proposta"
    assert states["C6"]["proven"] == "proposta"
    assert states["C6"]["evidence"]["H1"] == "existente"
    states = fes_bootstrap.capability_states(
        [result("H3", "passou"), result("H5", "passou", "doctor")], s1_plan()
    )
    assert states["C2"]["proven"] == "acessível ao agente"


@pytest.mark.parametrize("validator", ["avaliador", "responsável"])
def test_r1_unconfirmed_assisted_evidence_is_recorded_without_raising(applied, tmp_path, validator):
    ref = tmp_path / "q6.md"
    ref.write_text("respostas\n")
    assisted = [
        {"id": "H5", "result": "passou", "validated_by": validator, "ref": str(ref)},
        {"id": "H6", "result": "passou", "validated_by": validator, "ref": str(ref)},
    ]
    fes_bootstrap.record(applied, recordable(applied, assisted), today=TODAY)
    profile = (applied / "docs/fes-profile.md").read_text()
    c2 = next(line for line in profile.splitlines() if line.startswith("| C2 "))
    c3 = next(line for line in profile.splitlines() if line.startswith("| C3 "))
    assert "| acessível ao agente |" in c2 and "operacional comprovada" not in c2
    assert "acessível ao agente" not in c3
    report = (applied / f"docs/evidence/{TODAY}-fes-bootstrap.md").read_text()
    assert "H5 existente" in report and "H6 existente" in report


# R2 proteção de segredos


def test_r2_plan_with_secret_is_refused_without_echoing_it():
    plan = s1_plan()
    plan["project"]["purpose"] = f"token: {SECRET}"
    plan["answers"]["P2"]["choice"] = SECRET
    problems = fes_bootstrap.validate_plan(plan)
    assert any("provável segredo" in p for p in problems)
    assert not any(SECRET in p for p in problems)


def test_r2_apply_refuses_secret_before_any_write(tmp_path):
    root = empty_repo(tmp_path)
    plan = s1_plan()
    plan["answers"]["P1"]["consultation"]["fact"] = f"api_key={SECRET}"
    plan_file = tmp_path / "plano.json"
    plan_file.write_text(json.dumps({**plan, "target": {}, "operations": []}))
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "apply", str(root), "--plan", str(plan_file)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 1
    assert "provável segredo" in proc.stderr
    assert SECRET not in proc.stderr + proc.stdout
    assert snapshot(root) == {}


def test_r2_generated_content_with_secret_is_not_persisted(tmp_path, monkeypatch):
    root = empty_repo(tmp_path)
    plan = bind(root, s1_plan())
    real = fes_bootstrap._agents
    monkeypatch.setattr(fes_bootstrap, "_agents", lambda *a: real(*a) + f"senha = {SECRET}\n")
    monkeypatch.setattr(fes_bootstrap, "_binding_problems", lambda *a: [])
    with pytest.raises(fes_bootstrap.BootstrapError, match="provável segredo") as error:
        fes_bootstrap.apply(root, plan, today=TODAY)
    assert SECRET not in str(error.value)
    assert snapshot(root) == {}


def test_r2_record_refuses_secret_in_results(applied, tmp_path):
    ref = tmp_path / "q6.md"
    ref.write_text("respostas\n")
    assisted = [
        {
            "id": "H5",
            "result": "passou",
            "validated_by": "avaliador",
            "reason": f"password: {SECRET}",
            "ref": str(ref),
        }
    ]
    with pytest.raises(fes_bootstrap.BootstrapError, match="provável segredo") as error:
        fes_bootstrap.record(applied, recordable(applied, assisted), today=TODAY)
    assert SECRET not in str(error.value)
    assert not (applied / "docs/fes-profile.md").exists()


# R3 contenção de caminhos


def test_r3_record_does_not_write_through_a_symlinked_state(applied, tmp_path):
    results = recordable(applied)
    outside = tmp_path / "fora.md"
    state = applied / "PROJECT_STATE.md"
    outside.write_bytes(state.read_bytes())
    before = outside.read_bytes()
    state.unlink()
    state.symlink_to(outside)
    refuse_record(applied, results, "alterado|fora do alvo")
    assert outside.read_bytes() == before


def test_r3_record_does_not_write_into_a_symlinked_evidence_directory(applied, tmp_path):
    results = recordable(applied)
    outside = tmp_path / "fora"
    shutil.move(applied / "docs/evidence", outside)
    (applied / "docs/evidence").symlink_to(outside)
    before = sorted(p.name for p in outside.iterdir())
    with pytest.raises(fes_bootstrap.BootstrapError, match="fora do alvo"):
        fes_bootstrap.record(applied, results, today=TODAY)
    assert sorted(p.name for p in outside.iterdir()) == before
    assert not (applied / "docs/fes-profile.md").exists()


def test_r3_h2_copy_does_not_read_through_symlinks(applied, tmp_path, monkeypatch):
    outside = tmp_path / "segredo-externo.md"
    outside.write_text("conteúdo externo\n")
    (applied / "docs/externo.md").symlink_to(outside)
    seen = {}
    real = fes_bootstrap.run_doctor

    def spy(root):
        root = Path(root)
        if root != applied:
            copy = root / "docs/externo.md"
            seen["copied"] = copy.exists() or copy.is_symlink()
        return real(root)

    monkeypatch.setattr(fes_bootstrap, "run_doctor", spy)
    fes_bootstrap.verify(applied, agent="teste")
    assert seen == {"copied": False}


def test_r3_h2_never_writes_through_a_symlink_of_the_target(applied, tmp_path):
    outside = tmp_path / "AGENTS-externo.md"
    agents = applied / "AGENTS.md"
    outside.write_bytes(agents.read_bytes())
    before = outside.read_bytes()
    agents.unlink()
    agents.symlink_to(outside)
    fes_bootstrap.verify(applied, agent="teste")
    assert outside.read_bytes() == before


# R4 vínculo do plano ao alvo


def test_r4_preview_writes_nothing_and_needs_no_approval(tmp_path):
    root = empty_repo(tmp_path)
    plan = s1_plan()
    plan["approval"] = {"source": "relato do agente", "ref": "conversa"}
    bound = fes_bootstrap.preview(root, plan, today=TODAY)
    assert snapshot(root) == {}
    assert bound["target"]["path"] == str(root.resolve())
    planned = {rel: fes_bootstrap._sha(c) for rel, c in fes_bootstrap.operations(plan, TODAY)}
    assert {op["path"]: op["sha256"] for op in bound["operations"]} == planned


def test_r4_apply_refuses_unbound_plan(tmp_path):
    root = empty_repo(tmp_path)
    with pytest.raises(fes_bootstrap.BootstrapError, match="vínculo"):
        fes_bootstrap.apply(root, s1_plan(), today=TODAY)
    assert snapshot(root) == {}


def test_r4_apply_refuses_plan_approved_for_another_target(tmp_path):
    first = empty_repo(tmp_path, "primeiro")
    second = empty_repo(tmp_path, "segundo")
    with pytest.raises(fes_bootstrap.BootstrapError, match="outro destino"):
        fes_bootstrap.apply(second, bind(first, s1_plan()), today=TODAY)
    assert snapshot(second) == {}


def test_r4_apply_refuses_when_repository_changed_after_approval(tmp_path):
    root = empty_repo(tmp_path)
    plan = bind(root, s1_plan())
    (root / "notas.txt").write_text("x\n")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "x")
    with pytest.raises(fes_bootstrap.BootstrapError, match="outro destino"):
        fes_bootstrap.apply(root, plan, today=TODAY)
    assert not (root / "AGENTS.md").exists()


def test_r4_apply_refuses_operations_different_from_the_approved(tmp_path):
    root = empty_repo(tmp_path)
    plan = bind(root, s1_plan())
    plan["project"]["purpose"] = "Outro propósito, mudado depois da aprovação."
    with pytest.raises(fes_bootstrap.BootstrapError, match="operações"):
        fes_bootstrap.apply(root, plan, today=TODAY)
    plan = bind(root, s1_plan())
    with pytest.raises(fes_bootstrap.BootstrapError, match="operações"):
        fes_bootstrap.apply(root, plan, today="2026-12-02")
    assert snapshot(root) == {}


def test_r4_report_keeps_binding_apart_from_human_authorization(applied):
    fes_bootstrap.record(applied, recordable(applied), today=TODAY)
    report = (applied / f"docs/evidence/{TODAY}-fes-bootstrap.md").read_text()
    assert "não comprovada pelo FES" in report
    assert "não comprova a aprovação humana" in report


def test_r3_overwrite_never_follows_a_symlink(tmp_path):
    root = tmp_path / "alvo"
    root.mkdir()
    outside = tmp_path / "fora.md"
    outside.write_text("externo\n")
    (root / "PROJECT_STATE.md").symlink_to(outside)
    with pytest.raises(fes_bootstrap.BootstrapError, match="link simbólico"):
        fes_bootstrap._overwrite(root, "PROJECT_STATE.md", "novo\n")
    assert outside.read_text() == "externo\n"


def test_r3_record_does_not_write_through_a_hard_link(applied, tmp_path):
    results = recordable(applied)
    state = applied / "PROJECT_STATE.md"
    outside = tmp_path / "fora-hardlink.md"
    outside.write_bytes(state.read_bytes())
    before = outside.read_bytes()
    state.unlink()
    os.link(outside, state)
    fes_bootstrap.record(applied, results, today=TODAY)
    assert outside.read_bytes() == before
    assert state.read_bytes() != before
    assert not os.path.samefile(state, outside)


def test_r3_overwrite_is_atomic_and_keeps_the_file_mode(tmp_path):
    root = tmp_path / "alvo"
    root.mkdir()
    state = root / "PROJECT_STATE.md"
    state.write_text("antigo\n")
    state.chmod(0o640)
    fes_bootstrap._overwrite(root, "PROJECT_STATE.md", "novo\n")
    assert state.read_text() == "novo\n"
    assert state.stat().st_mode & 0o777 == 0o640
    assert sorted(p.name for p in root.iterdir()) == ["PROJECT_STATE.md"]
