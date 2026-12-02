import json
import os
import subprocess
import sys

import pytest

import fes_bootstrap
from test_fes_bootstrap import TODAY, bind, by_id, empty_repo, git, s1_plan, snapshot

CLAUDE = "# Instruções do projeto\n\n" + "".join(
    f"- Regra {n}: use o padrão {n} nos módulos de estoque.\n" for n in range(1, 61)
)
S4 = {"README.md": "# Estoque\n\nControle de estoque da loja.\n", "CLAUDE.md": CLAUDE}
KIT = {
    "README.md": "# Loja\n",
    "docs/00-metodo/CONTEXTO-PARA-IA.md": "# Contexto para IA\n",
    "docs/03-tecnologia/02-decisoes-tecnicas.md": "# Decisões técnicas\n",
    "docs/04-historico/.gitkeep": "",
    "docs/05-operacao/status-atual.md": "# Status atual\n\nEm desenvolvimento.\n",
}
ADR = {"README.md": "# Loja\n", "docs/adr/0001-usar-postgres.md": "# 1. Usar Postgres\n"}
S10 = {
    "README.md": "# Loja\n",
    ".adr-dir": "doc/adr\n",
    "doc/adr/0001-registrar-decisoes.md": "# 1. Registrar decisões\n",
}


def committed(tmp_path, files, name="alvo", modes=None):
    root = empty_repo(tmp_path, name)
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    for rel, mode in (modes or {}).items():
        os.chmod(root / rel, mode)
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "inicial")
    return root


def adopt_plan():
    return {**s1_plan(), "mode": "ADOPT"}


def adopt(root, plan=None):
    return fes_bootstrap.apply(root, bind(root, plan or adopt_plan()), today=TODAY)


def recorded(root):
    results = fes_bootstrap.verify(root, agent="teste")
    return fes_bootstrap.record(root, results, today=TODAY), results


def preexisting(root, files):
    return {rel: (root / rel).read_bytes() for rel in files}


# Modo e paradas


def test_diagnose_classifies_new_and_adopt(tmp_path):
    assert fes_bootstrap.diagnose(empty_repo(tmp_path, "vazio"))["mode"] == "NEW"
    facts = fes_bootstrap.diagnose(committed(tmp_path, S4))
    assert facts["mode"] == "ADOPT"
    assert facts["stops"] == []
    assert facts["adoption"]["entry"] == ["CLAUDE.md"]


def test_diagnose_sends_target_configured_by_fes_to_review(tmp_path):
    root = committed(tmp_path, {**S4, "docs/fes-profile.md": "# Perfil\n"})
    assert fes_bootstrap.diagnose(root)["mode"] == "REVIEW"


def test_git_failure_is_reported_as_environment_error(tmp_path, monkeypatch):
    root = committed(tmp_path, S4)
    refusal = subprocess.CompletedProcess(
        [], 128, "", f"fatal: detected dubious ownership in repository at '{root}'\n"
    )
    monkeypatch.setattr(fes_bootstrap, "_git", lambda *args: refusal)
    stops = fes_bootstrap.diagnose(root)["stops"]
    assert not any("não é repositório" in stop for stop in stops)
    assert any("Git recusou o alvo" in stop and "dubious ownership" in stop for stop in stops)


def test_s5_dirty_tree_stops_adopt_without_writing(tmp_path):
    root = committed(tmp_path, S4)
    (root / "README.md").write_text("# Estoque alterado\n")
    before = snapshot(root)
    assert any("árvore suja" in stop for stop in fes_bootstrap.diagnose(root)["stops"])
    with pytest.raises(fes_bootstrap.BootstrapError, match="árvore suja"):
        fes_bootstrap.apply(root, adopt_plan(), today=TODAY)
    assert snapshot(root) == before


def test_s7_adopt_without_write_permission_stops(tmp_path):
    root = committed(tmp_path, S4)
    os.chmod(root, 0o555)
    try:
        if os.access(root, os.W_OK):
            pytest.skip("usuário com escrita irrestrita")
        before = snapshot(root)
        with pytest.raises(fes_bootstrap.BootstrapError, match="sem permissão"):
            fes_bootstrap.apply(root, adopt_plan(), today=TODAY)
        assert snapshot(root) == before
    finally:
        os.chmod(root, 0o755)


def test_s8_unapproved_adopt_plan_writes_nothing(tmp_path):
    root = committed(tmp_path, S4)
    plan = bind(root, adopt_plan())
    del plan["approval"]["statement"]
    before = snapshot(root)
    with pytest.raises(fes_bootstrap.BootstrapError, match="não aprovado"):
        fes_bootstrap.apply(root, plan, today=TODAY)
    assert snapshot(root) == before


def test_plan_mode_must_match_the_target(tmp_path):
    root = committed(tmp_path, S4)
    before = snapshot(root)
    with pytest.raises(fes_bootstrap.BootstrapError, match="use ADOPT"):
        fes_bootstrap.apply(root, bind(root, s1_plan()), today=TODAY)
    with pytest.raises(fes_bootstrap.BootstrapError, match="modo"):
        fes_bootstrap.preview(empty_repo(tmp_path, "vazio"), adopt_plan(), today=TODAY)
    assert snapshot(root) == before


def test_unknown_plan_mode_is_refused():
    assert any("modo" in p for p in fes_bootstrap.validate_plan({**s1_plan(), "mode": "X"}))


# Cenários


def test_s4_preserves_claude_and_creates_neutral_entry(tmp_path):
    root = committed(tmp_path, S4)
    before = preexisting(root, S4)
    created = adopt(root)["files"]
    assert preexisting(root, S4) == before
    assert "CLAUDE.md" not in created
    assert "AGENTS.md" in created
    assert "[CLAUDE.md](CLAUDE.md)" in (root / "AGENTS.md").read_text()
    migration = root / f"docs/evidence/{TODAY}-fes-adopt-migracao.md"
    assert migration.is_file()
    assert "CLAUDE.md" in migration.read_text()
    assert fes_bootstrap.run_doctor(root)["summary"]["verdict"] == "PASS"


def test_s3_kit_layout_is_mapped_without_duplicating_state_or_decisions(tmp_path):
    root = committed(tmp_path, KIT)
    adoption = fes_bootstrap.diagnose(root)["adoption"]
    assert adoption["state"] == "docs/05-operacao/status-atual.md"
    assert adoption["decisions"] == {
        "path": "docs/04-historico",
        "index": "docs/03-tecnologia/02-decisoes-tecnicas.md",
    }
    before = preexisting(root, KIT)
    created = adopt(root)["files"]
    assert preexisting(root, KIT) == before
    assert not (root / "PROJECT_STATE.md").exists()
    assert not (root / "docs/decisions").exists()
    assert set(created) == {
        f"docs/evidence/{TODAY}-fes-bootstrap-plano.json",
        "AGENTS.md",
        "CLAUDE.md",
        f"docs/evidence/{TODAY}-fes-adopt-migracao.md",
    }
    agents = (root / "AGENTS.md").read_text()
    assert "[docs/05-operacao/status-atual.md](docs/05-operacao/status-atual.md)" in agents
    assert "docs/00-metodo/CONTEXTO-PARA-IA.md" in agents
    migration = (root / f"docs/evidence/{TODAY}-fes-adopt-migracao.md").read_text()
    assert "`docs/04-historico`" in migration and "`docs/05-operacao/status-atual.md`" in migration


def test_s11_equivalent_mechanism_is_reused_and_registered(tmp_path):
    root = committed(tmp_path, ADR)
    created = adopt(root)["files"]
    assert not (root / "docs/decisions").exists()
    assert fes_bootstrap.DEC_PATH not in created
    assert "`docs/adr`" in (root / "AGENTS.md").read_text()
    recorded(root)
    assert "`docs/adr`" in (root / "docs/fes-profile.md").read_text()


def test_s10_inaccessible_executable_is_installed_never_more(tmp_path):
    root = committed(tmp_path, {**S10, "bin/adr": "#!/bin/sh\n"}, modes={"bin/adr": 0o644})
    (mechanism,) = fes_bootstrap.diagnose(root)["adoption"]["mechanisms"]
    assert mechanism["state"] == "instalada"
    assert mechanism["executable"] == "bin/adr"
    assert "inacessível ao agente" in mechanism["gap"]
    adopt(root)
    _, results = recorded(root)
    profile = (root / "docs/fes-profile.md").read_text()
    assert "adr-tools" in profile and "inacessível ao agente" in profile
    plan = fes_bootstrap._evidence(root)["plan"]
    assert fes_bootstrap.capability_states(results, plan)["C1"]["proven"] == "proposta"


def test_s10_configuration_alone_is_not_installation(tmp_path):
    (mechanism,) = fes_bootstrap.diagnose(committed(tmp_path, S10))["adoption"]["mechanisms"]
    assert mechanism["executable"] is None
    assert mechanism["state"] == "proposta"
    assert "configuração não comprova instalação" in mechanism["gap"]


def test_accessible_executable_is_still_not_verified(tmp_path):
    root = committed(tmp_path, {**S10, "bin/adr": "#!/bin/sh\n"}, modes={"bin/adr": 0o755})
    (mechanism,) = fes_bootstrap.diagnose(root)["adoption"]["mechanisms"]
    assert mechanism["state"] == "instalada"
    assert "não verificados" in mechanism["gap"]


# Verificação e registro


def test_preexisting_state_and_entry_are_never_rewritten(tmp_path):
    files = {"AGENTS.md": "# Meu projeto\n", "PROJECT_STATE.md": "# Estado meu\n"}
    root = committed(tmp_path, files)
    before = preexisting(root, files)
    adopt(root)
    written, results = recorded(root)
    assert preexisting(root, files) == before
    assert "PROJECT_STATE.md" not in written
    checks = by_id(results)
    assert checks["H3"]["result"] == checks["H8"]["result"] == "não executada"
    migration = (root / f"docs/evidence/{TODAY}-fes-adopt-migracao.md").read_text()
    assert fes_bootstrap.SECRET_MARKER in migration


def test_checks_on_artifacts_not_created_are_not_run(tmp_path):
    root = committed(tmp_path, KIT)
    adopt(root)
    checks = by_id(fes_bootstrap.verify(root, agent="teste"))
    for check in ("H2", "H3", "H4"):
        assert checks[check]["result"] == "não executada"
    assert checks["H1"]["result"] == "falhou"
    assert checks["H8"]["result"] == "passou"


def test_s4_record_rewrites_only_the_state_it_created(tmp_path):
    root = committed(tmp_path, S4)
    adopt(root)
    written, results = recorded(root)
    assert "PROJECT_STATE.md" in written
    assert by_id(results)["H3"]["result"] == "passou"
    assert "modo ADOPT" in (root / "docs/fes-profile.md").read_text()


def test_record_refuses_when_a_preexisting_file_changed(tmp_path):
    root = committed(tmp_path, S4)
    adopt(root)
    results = fes_bootstrap.verify(root, agent="teste")
    (root / "CLAUDE.md").write_text("trocado\n")
    with pytest.raises(fes_bootstrap.BootstrapError, match="CLAUDE.md"):
        fes_bootstrap.record(root, results, today=TODAY)
    assert not (root / "docs/fes-profile.md").exists()


def test_report_lists_preserved_files_and_safe_directory(tmp_path, monkeypatch):
    root = committed(tmp_path, S4)
    adopt(root)
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "safe.directory")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", str(root))
    recorded(root)
    report = (root / f"docs/evidence/{TODAY}-fes-bootstrap.md").read_text()
    assert "Arquivos preexistentes preservados" in report
    assert fes_bootstrap._sha(CLAUDE) in report
    assert f"`safe.directory` por `GIT_CONFIG_*`: `{root}`" in report


def test_cli_diagnose_reports_adopt(tmp_path):
    root = committed(tmp_path, S4)
    out = subprocess.run(
        [sys.executable, str(fes_bootstrap.SKILL_DIR / "fes_bootstrap.py"), "diagnose", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.returncode == 0
    assert json.loads(out.stdout)["mode"] == "ADOPT"


def test_origin_decision_names_the_adopt_mode(tmp_path):
    root = committed(tmp_path, S4)
    adopt(root)
    dec = (root / fes_bootstrap.DEC_PATH).read_text()
    assert "modo ADOPT" in dec and "modo NEW" not in dec


# R1 da revisão da PR #5: contenção de caminhos


def linked(tmp_path, files, links, name="alvo"):
    """Repository with symlinks `rel -> destination` committed as links."""
    root = empty_repo(tmp_path, name)
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    for rel, destination in links.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        os.symlink(destination, root / rel)
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "inicial")
    return root


def outside(tmp_path):
    folder = tmp_path / "fora"
    folder.mkdir(exist_ok=True)
    (folder / "status-atual.md").write_text("segredo de fora\n")
    (folder / "CLAUDE.md").write_text("de fora\n")
    return folder


def refused_everywhere(root, match):
    facts = fes_bootstrap.diagnose(root)
    assert facts["adoption"] is None
    assert any(match in stop for stop in facts["stops"])
    before = snapshot(root)
    with pytest.raises(fes_bootstrap.BootstrapError, match=match):
        fes_bootstrap.preview(root, adopt_plan(), today=TODAY)
    with pytest.raises(fes_bootstrap.BootstrapError):
        fes_bootstrap.apply(root, adopt_plan(), today=TODAY)
    assert snapshot(root) == before
    return facts


@pytest.mark.parametrize("configured", ["../fora", "/etc", "doc/../../fora", "doc/`x`"])
def test_r1_adr_dir_outside_or_unsafe_is_refused_and_not_propagated(tmp_path, configured):
    outside(tmp_path)
    root = committed(tmp_path, {"README.md": "# r\n", ".adr-dir": configured + "\n"})
    facts = refused_everywhere(root, ".adr-dir")
    assert configured not in json.dumps(facts["stops"])


def test_r1_adr_dir_through_a_link_escaping_the_target_is_refused(tmp_path):
    out = outside(tmp_path)
    root = linked(tmp_path, {"README.md": "# r\n", ".adr-dir": "doc/adr\n"}, {"doc": str(out)})
    refused_everywhere(root, "fora do alvo")


@pytest.mark.parametrize(
    "link", ["docs/05-operacao", "CLAUDE.md", "docs/adr", "docs/00-metodo/CONTEXTO-PARA-IA.md"]
)
def test_r1_artifact_resolving_outside_is_refused_without_reading_it(tmp_path, link):
    out = outside(tmp_path)
    destination = out if not link.endswith(".md") else out / "CLAUDE.md"
    kit = {"README.md": "# r\n", "docs/04-historico/.gitkeep": ""}
    root = linked(tmp_path, kit, {link: str(destination)})
    refused_everywhere(root, "fora do alvo")


def test_r1_own_sha_never_reads_through_an_escaping_ancestor(tmp_path):
    out = outside(tmp_path)
    root = linked(tmp_path, {"README.md": "# r\n"}, {"docs/05-operacao": str(out)})
    assert fes_bootstrap._own_sha(root, "docs/05-operacao/status-atual.md") == {}
    assert fes_bootstrap._own_sha(root, "../fora/status-atual.md") == {}
    assert fes_bootstrap._own_sha(root, str(out / "status-atual.md")) == {}


def test_r1_link_inside_the_target_is_still_accepted(tmp_path):
    root = linked(
        tmp_path,
        {"README.md": "# r\n", ".adr-dir": "decisoes\n", "registros/0001-x.md": "# 1\n"},
        {"decisoes": "registros"},
    )
    facts = fes_bootstrap.diagnose(root)
    assert facts["stops"] == []
    assert facts["adoption"]["decisions"]["path"] == "decisoes"


# R2 da revisão da PR #5: integridade do record


def tamper_created(root, change):
    plan_file = fes_bootstrap._plan_file(root)
    evidence = json.loads(plan_file.read_text())
    change(evidence)
    plan_file.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")


def reused_state(tmp_path):
    files = {"AGENTS.md": "# Meu projeto\n", "PROJECT_STATE.md": "# Estado meu\n"}
    root = committed(tmp_path, files)
    adopt(root)
    return root, files


def claim_state(evidence):
    evidence["created"]["PROJECT_STATE.md"] = fes_bootstrap._sha("# Estado meu\n")


def test_r2_preexisting_file_listed_as_created_is_refused_before_verify(tmp_path):
    root, _ = reused_state(tmp_path)
    tamper_created(root, claim_state)
    with pytest.raises(fes_bootstrap.BootstrapError, match="criados"):
        fes_bootstrap.verify(root, agent="teste")


def test_r2_created_list_altered_after_verify_is_refused_before_any_write(tmp_path):
    root, files = reused_state(tmp_path)
    results = fes_bootstrap.verify(root, agent="teste")
    tamper_created(root, claim_state)
    before = snapshot(root)
    with pytest.raises(fes_bootstrap.BootstrapError, match="criados"):
        fes_bootstrap.record(root, results, today=TODAY)
    assert snapshot(root) == before
    assert (root / "PROJECT_STATE.md").read_text() == files["PROJECT_STATE.md"]


def test_r2_consistent_forgery_of_created_and_approved_operations_is_still_refused(tmp_path):
    root, _ = reused_state(tmp_path)

    def forge(evidence):
        claim_state(evidence)
        evidence["plan"]["operations"].append(
            {"path": "PROJECT_STATE.md", "sha256": evidence["created"]["PROJECT_STATE.md"]}
        )

    tamper_created(root, forge)
    with pytest.raises(fes_bootstrap.BootstrapError, match="preexistente"):
        fes_bootstrap.verify(root, agent="teste")


@pytest.mark.parametrize(
    "change",
    [
        lambda e: e["created"].pop("AGENTS.md"),
        lambda e: e["created"].update({"AGENTS.md": "0" * 64}),
        lambda e: e["created"].update({"extra.md": "0" * 64}),
    ],
)
def test_r2_created_list_must_match_the_applied_operations(tmp_path, change):
    root = committed(tmp_path, S4)
    adopt(root)
    tamper_created(root, change)
    with pytest.raises(fes_bootstrap.BootstrapError, match="criados"):
        fes_bootstrap.verify(root, agent="teste")


def test_r2_new_mode_created_list_is_reconciled_too(tmp_path):
    root = empty_repo(tmp_path)
    fes_bootstrap.apply(root, bind(root, s1_plan()), today=TODAY)
    tamper_created(root, lambda e: e["created"].update({"README.md": "0" * 64}))
    with pytest.raises(fes_bootstrap.BootstrapError, match="criados"):
        fes_bootstrap.verify(root, agent="teste")
