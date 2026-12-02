import pytest

from conftest import edit
from fes_doctor.result import build_result

DEC1 = "docs/decisions/DEC-0001-primeira.md"
DEC2 = "docs/decisions/DEC-0002-segunda.md"
ICE1 = "docs/ice/ICE-0001-investigacao.md"
SDD1 = "docs/sdd/SDD-0001-desenho.md"
EVAL1 = "docs/evals/EVAL-0001-avaliacao.md"


def errors(repo):
    result = build_result(repo)
    return {(f["rule"], f["file"]) for f in result["findings"] if f["severity"] == "error"}


def test_valid_repository_has_no_findings(repo):
    result = build_result(repo)

    assert result["findings"] == []
    assert result["summary"] == {"error": 0, "warning": 0, "verdict": "PASS"}


def test_levels_three_and_four_are_not_run_rather_than_failed(repo):
    levels = build_result(repo)["levels"]

    assert levels["L1"]["status"] == "run"
    assert levels["L2"]["status"] == "run"
    assert levels["L3"]["status"] == "not_run" and levels["L3"]["reason"]
    assert levels["L4"]["status"] == "not_run" and levels["L4"]["reason"]


def test_manual_rule_six_is_reported_as_not_run(repo):
    criteria = {c["id"]: c for c in build_result(repo)["criteria"]}

    assert criteria["RL6"]["verdict"] == "NOT_RUN"
    assert criteria["RL1"]["verdict"] == "PASS"


def test_no_capability_is_claimed_by_document_levels(repo):
    assert build_result(repo)["capabilities"] == []


def test_missing_required_artifact(repo):
    (repo / "AGENTS.md").unlink()

    assert ("L1-REQUIRED", "AGENTS.md") in errors(repo)


def test_missing_decision_index(repo):
    (repo / "docs/decisions/README.md").unlink()

    assert ("L1-REQUIRED", "docs/decisions/README.md") in errors(repo)


def test_document_without_front_matter(repo):
    edit(repo, ICE1, "---\nid: ICE-0001", "id: ICE-0001")

    assert ("L2-FRONTMATTER", ICE1) in errors(repo)


def test_unparseable_front_matter(repo):
    edit(repo, ICE1, "title: Investigação", "title: [aberto")

    assert ("L2-FRONTMATTER", ICE1) in errors(repo)


def test_missing_required_field(repo):
    edit(repo, SDD1, "owners: [owner]\n", "")

    assert ("L2-FIELDS", SDD1) in errors(repo)


def test_unknown_field_is_only_a_warning(repo):
    edit(repo, ICE1, "sources: []", "sources: []\nrelated_sdd: [SDD-0001]")

    result = build_result(repo)
    warnings = {(f["rule"], f["file"]) for f in result["findings"] if f["severity"] == "warning"}

    assert ("L2-UNKNOWN-FIELD", ICE1) in warnings
    assert result["summary"]["verdict"] == "PASS"


def test_relation_field_must_be_a_list(repo):
    edit(repo, ICE1, "related_sdds: [SDD-0001]", "related_sdds: SDD-0001")

    assert ("L2-SHAPE", ICE1) in errors(repo)


def test_invalid_status(repo):
    edit(repo, EVAL1, "status: proposed", "status: done")

    assert ("L2-STATUS", EVAL1) in errors(repo)


def test_invalid_decision_type(repo):
    edit(repo, DEC2, "type: operation", "type: process")

    assert ("L2-TYPE", DEC2) in errors(repo)


def test_investigation_type_is_fixed(repo):
    edit(repo, ICE1, "type: investigation", "type: research")

    assert ("L2-TYPE", ICE1) in errors(repo)


def test_id_must_match_file_name(repo):
    edit(repo, SDD1, "id: SDD-0001", "id: SDD-0009")

    assert ("L2-ID", SDD1) in errors(repo)


def test_duplicate_id(repo):
    (repo / "docs/sdd/SDD-0001-copia.md").write_text(
        (repo / SDD1).read_text(encoding="utf-8"), encoding="utf-8"
    )

    duplicated = [f for f in build_result(repo)["findings"] if "duplicado" in f["message"]]

    assert len(duplicated) == 1
    assert duplicated[0]["file"] in {SDD1, "docs/sdd/SDD-0001-copia.md"}


def test_document_in_wrong_folder(repo):
    (repo / "docs/sdd/DEC-0003-perdida.md").write_text("# perdida\n", encoding="utf-8")

    assert ("L2-ID", "docs/sdd/DEC-0003-perdida.md") in errors(repo)


def test_rl1_reference_to_missing_document(repo):
    edit(repo, SDD1, "related_decisions: [DEC-0001]", "related_decisions: [DEC-0001, DEC-0042]")

    assert ("RL1", SDD1) in errors(repo)


def test_rl1_ignores_external_issues_and_prs(repo):
    edit(repo, DEC2, "related_prs: []", "related_prs: [PR-77]")

    assert errors(repo) == set()


def test_rl2_supersedes_without_reciprocal(repo):
    edit(repo, DEC1, "superseded_by: DEC-0002", "superseded_by: null")
    edit(repo, DEC1, "status: superseded", "status: accepted")
    edit(repo, "docs/decisions/README.md", "architecture | superseded", "architecture | accepted")

    assert ("RL2", DEC2) in errors(repo)


def test_rl2_superseded_status_requires_successor(repo):
    edit(repo, DEC1, "superseded_by: DEC-0002", "superseded_by: null")
    edit(repo, DEC2, "supersedes: [DEC-0001]", "supersedes: []")
    edit(repo, DEC2, "Substitui DEC-0001.", "Substitui a anterior.")

    assert ("RL2", DEC1) in errors(repo)


def test_rl3_body_citation_missing_from_metadata(repo):
    edit(repo, ICE1, "Decidido em DEC-0001", "Decidido em DEC-0001, ver EVAL-0001,")

    assert ("RL3", ICE1) in errors(repo)


def test_rl5_eval_target_must_be_a_declared_component(repo):
    edit(repo, EVAL1, "target: doctor", "target: bootstrap")

    assert ("RL5", EVAL1) in errors(repo)


def test_rl7_created_must_be_iso_date(repo):
    edit(repo, ICE1, "created: 2026-12-01", "created: 01/12/2026")

    assert ("RL7", ICE1) in errors(repo)


def test_local_source_must_exist(repo):
    edit(repo, DEC2, "  - docs/decisions/DEC-0001-primeira.md", "  - docs/nao-existe.md")

    assert ("L2-SOURCES", DEC2) in errors(repo)


def test_source_anchor_must_exist(repo):
    edit(repo, DEC1, "ICE-0001-investigacao.md#contexto", "ICE-0001-investigacao.md#outra")

    assert ("L2-SOURCES", DEC1) in errors(repo)


def test_broken_link(repo):
    edit(repo, "AGENTS.md", "(PROJECT_STATE.md)", "(PROJECT-STATE.md)")

    assert ("L2-LINK", "AGENTS.md") in errors(repo)


def test_link_outside_repository(repo):
    edit(repo, "PROJECT_STATE.md", "Nada em andamento.", "[fora](../../outro.md)")

    assert ("L2-LINK", "PROJECT_STATE.md") in errors(repo)


def test_broken_anchor(repo):
    edit(repo, DEC1, "#objetivo)", "#objetivos)")

    assert ("L2-ANCHOR", DEC1) in errors(repo)


def test_links_in_any_markdown_file_are_checked(repo):
    (repo / ".agents/skills/x").mkdir(parents=True)
    (repo / ".agents/skills/x/SKILL.md").write_text("[a](nada.md)\n", encoding="utf-8")

    assert ("L2-LINK", ".agents/skills/x/SKILL.md") in errors(repo)


def test_virtualenv_markdown_is_ignored(repo):
    (repo / ".venv/lib").mkdir(parents=True)
    (repo / ".venv/lib/README.md").write_text("[a](nada.md)\n", encoding="utf-8")

    assert errors(repo) == set()


def test_decision_missing_from_index(repo):
    row = "| [DEC-0002](DEC-0002-segunda.md) | Segunda | operation | accepted |\n"
    edit(repo, "docs/decisions/README.md", row, "")

    assert ("L2-DEC-INDEX", DEC2) in errors(repo)


def test_index_status_diverges(repo):
    edit(repo, "docs/decisions/README.md", "operation | accepted", "operation | proposed")

    assert ("L2-DEC-INDEX", DEC2) in errors(repo)


def test_findings_carry_line_numbers(repo):
    edit(repo, "AGENTS.md", "(PROJECT_STATE.md)", "(PROJECT-STATE.md)")

    finding = next(f for f in build_result(repo)["findings"] if f["rule"] == "L2-LINK")

    assert finding["line"] == 3
    assert finding["evidence"] == "PROJECT-STATE.md"


def test_findings_are_deterministic(repo):
    edit(repo, "AGENTS.md", "(PROJECT_STATE.md)", "(X.md)")
    edit(repo, ICE1, "status: active", "status: open")

    assert build_result(repo)["findings"] == build_result(repo)["findings"]


def test_rl7_impossible_date_is_a_finding_not_a_crash(repo):
    edit(repo, ICE1, "created: 2026-12-01", "created: 2026-13-01")

    assert ("RL7", ICE1) in errors(repo)


@pytest.mark.parametrize(
    ("rel", "old", "new"),
    [
        (ICE1, "status: active", "status: [active]"),
        (ICE1, "type: investigation", "type: {a: 1}"),
        (ICE1, "id: ICE-0001", "id: [ICE-0001]"),
        (ICE1, "sources: []", "sources: []\n1: x"),
        (ICE1, "related_sdds: [SDD-0001]", "related_sdds: [[SDD-0001]]"),
        (DEC2, "supersedes: [DEC-0001]", "supersedes: [{a: 1}]"),
    ],
)
def test_invalid_metadata_types_are_findings_not_crashes(repo, rel, old, new):
    edit(repo, rel, old, new)

    assert ("L2-SHAPE", rel) in errors(repo)


def test_markdown_symlink_outside_is_reported_and_not_read(repo, tmp_path):
    outside = tmp_path / "fora"
    outside.mkdir()
    (outside / "segredo.md").write_text("[x](nada.md)\n", encoding="utf-8")
    (repo / "externo.md").symlink_to(outside / "segredo.md")

    found = errors(repo)

    assert ("L2-CONTAINMENT", "externo.md") in found
    assert ("L2-LINK", "externo.md") not in found


def test_document_folder_symlinked_outside_is_not_validated(repo, tmp_path):
    outside = tmp_path / "fora"
    (repo / "docs/ice").rename(outside)
    (repo / "docs/ice").symlink_to(outside)

    findings = build_result(repo)["findings"]

    assert {f["rule"] for f in findings if f["file"] == ICE1} == {"L2-CONTAINMENT"}


def test_symlink_inside_the_repository_is_allowed(repo):
    (repo / "atalho.md").symlink_to(repo / "PROJECT_STATE.md")

    assert errors(repo) == set()


def test_transient_fes_area_is_not_inspected(repo):
    (repo / ".fes/return").mkdir(parents=True)
    (repo / ".fes/return/latest.md").write_text("[relativo](docs/x.md)\n", encoding="utf-8")

    assert errors(repo) == set()
