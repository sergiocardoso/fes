import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import edit
from fes_doctor.markdown import anchors
from fes_doctor.result import build_result, read_git, render_markdown

DOCTOR = Path(__file__).parents[1] / ".agents/skills/fes-doctor/doctor.py"


def run_doctor(*args):
    return subprocess.run(
        [sys.executable, str(DOCTOR), *args], capture_output=True, text=True, check=False
    )


def test_result_has_the_contract_fields(repo):
    result = build_result(repo)

    assert list(result) == [
        "schema_version",
        "run_id",
        "generated_at",
        "doctor_version",
        "target",
        "levels",
        "findings",
        "capabilities",
        "criteria",
        "summary",
    ]
    assert result["schema_version"] == 1


def test_markdown_is_derived_from_json_only(repo):
    edit(repo, "AGENTS.md", "(PROJECT_STATE.md)", "(X.md)")
    result = build_result(repo, run_id="run-1", generated_at="2026-12-01T10:00:00-03:00")

    from_json = render_markdown(json.loads(json.dumps(result)))

    assert from_json == render_markdown(result)
    assert "run-1" in from_json
    assert "X.md" in from_json
    assert "não executado" in from_json


def test_markdown_escapes_table_pipes():
    result = {
        "run_id": "r",
        "generated_at": "t",
        "doctor_version": "v",
        "target": {"path": ".", "commit": None, "worktree": {"state": "unknown", "reason": "r"}},
        "levels": {},
        "findings": [
            {
                "rule": "L2-LINK",
                "level": "L2",
                "severity": "error",
                "file": "a.md",
                "line": 1,
                "message": "a | b",
                "evidence": "x",
            }
        ],
        "capabilities": [],
        "criteria": [],
        "summary": {"error": 1, "warning": 0, "verdict": "FAIL"},
    }

    assert "a \\| b" in render_markdown(result)


def test_github_style_anchors():
    text = "# Título `código` — fim\n## Seção\n## Seção\n```\n# não\n```\n## FES Doctor: L1/L2\n"

    assert anchors(text) == {"título-código--fim", "seção", "seção-1", "fes-doctor-l1l2"}


def test_cli_exit_zero_and_markdown_on_valid_repo(repo):
    proc = run_doctor(str(repo))

    assert proc.returncode == 0
    assert "PASS" in proc.stdout


def test_cli_exit_one_on_error(repo):
    edit(repo, "AGENTS.md", "(PROJECT_STATE.md)", "(X.md)")

    proc = run_doctor(str(repo), "--format", "json")

    assert proc.returncode == 1
    assert json.loads(proc.stdout)["summary"]["verdict"] == "FAIL"


def test_cli_exit_two_when_target_is_not_a_directory(tmp_path):
    proc = run_doctor(str(tmp_path / "nada"))

    assert proc.returncode == 2
    assert proc.stderr


def test_cli_out_writes_json_and_derived_markdown(repo):
    out = repo / "relatorios"

    proc = run_doctor(str(repo), "--out", str(out))

    result = json.loads((out / "fes-doctor-result.json").read_text(encoding="utf-8"))
    report = (out / "fes-doctor-report.md").read_text(encoding="utf-8")
    assert proc.returncode == 0
    assert report == render_markdown(result)


def test_doctor_does_not_write_without_out(repo):
    before = sorted(p.relative_to(repo) for p in repo.rglob("*"))

    run_doctor(str(repo))

    assert sorted(p.relative_to(repo) for p in repo.rglob("*")) == before


needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="git indisponível")


def head(repo):
    return subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()


def git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        check=True,
        capture_output=True,
    )


@pytest.fixture
def committed_repo(repo):
    (repo / ".gitignore").write_text("ignorado/\n", encoding="utf-8")
    git(repo, "init", "-q")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    return repo


@needs_git
def test_worktree_clean_after_commit(committed_repo):
    target = build_result(committed_repo)["target"]

    assert target["worktree"] == {"state": "clean"}
    assert target["commit"] == head(committed_repo)


@needs_git
def test_ignored_files_keep_the_worktree_clean(committed_repo):
    (committed_repo / "ignorado").mkdir()
    (committed_repo / "ignorado/x.md").write_text("x\n", encoding="utf-8")

    assert read_git(committed_repo)[1] == {"state": "clean"}


@needs_git
def test_modified_tracked_file(committed_repo):
    edit(committed_repo, "PROJECT_STATE.md", "Nada em andamento.", "Mudou.")

    assert read_git(committed_repo)[1] == {"state": "modified", "changes": 1}


@needs_git
def test_untracked_file_counts_as_modified(committed_repo):
    (committed_repo / "novo.md").write_text("# novo\n", encoding="utf-8")

    assert read_git(committed_repo)[1]["state"] == "modified"


@needs_git
def test_worktree_check_does_not_write_the_index(committed_repo):
    edit(committed_repo, "PROJECT_STATE.md", "Nada em andamento.", "Mudou.")
    index = committed_repo / ".git/index"
    before = index.stat().st_mtime_ns

    read_git(committed_repo)

    assert index.stat().st_mtime_ns == before


def test_worktree_unknown_outside_git(repo):
    commit, worktree = read_git(repo)

    assert commit is None
    assert worktree["state"] == "unknown"
    assert worktree["reason"]


def test_worktree_unknown_when_git_refuses(committed_repo, monkeypatch):
    refused = subprocess.CompletedProcess([], 128, "", "fatal: detected dubious ownership\n")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: refused)

    assert read_git(committed_repo) == (
        None,
        {"state": "unknown", "reason": "git status falhou: fatal: detected dubious ownership"},
    )


def test_worktree_unknown_without_git_binary(committed_repo, monkeypatch):
    def missing(*args, **kwargs):
        raise FileNotFoundError("git")

    monkeypatch.setattr(subprocess, "run", missing)

    assert read_git(committed_repo)[1]["state"] == "unknown"


@pytest.mark.parametrize(
    ("worktree", "expected"),
    [
        ({"state": "clean"}, "limpa: o conteúdo inspecionado corresponde ao commit"),
        (
            {"state": "clean", "ignored_inspected": ["a.md"]},
            "1 arquivo(s) ignorado(s) pelo Git foram inspecionados",
        ),
        ({"state": "modified", "changes": 2}, "modificada (2 alteração(ões))"),
        ({"state": "unknown", "reason": "sem git"}, "desconhecida (sem git)"),
    ],
)
def test_markdown_separates_reference_commit_from_inspected_content(repo, worktree, expected):
    result = build_result(repo)
    result["target"] = {"path": ".", "commit": "abc", "worktree": worktree}

    report = render_markdown(result)

    assert "Commit de referência: `abc`" in report
    assert expected in report


@needs_git
def test_commit_of_an_additional_worktree(committed_repo):
    extra = committed_repo.parent / "extra"
    git(committed_repo, "worktree", "add", "-q", str(extra))

    target = build_result(extra)["target"]

    assert target["commit"] == head(committed_repo)
    assert target["worktree"] == {"state": "clean"}


@needs_git
def test_repository_without_commits_has_no_reference_commit(repo):
    git(repo, "init", "-q")

    commit, worktree = read_git(repo)

    assert commit is None
    assert worktree["state"] == "modified"


@needs_git
def test_ignored_files_inspected_prevent_claiming_commit_content(committed_repo):
    (committed_repo / "ignorado").mkdir()
    (committed_repo / "ignorado/nota.md").write_text("# nota\n", encoding="utf-8")

    result = build_result(committed_repo)

    assert result["target"]["worktree"] == {
        "state": "clean",
        "ignored_inspected": ["ignorado/nota.md"],
    }
    assert "corresponde ao commit" not in render_markdown(result)


def test_unknown_git_state_does_not_claim_absence_of_commit(repo):
    result = build_result(repo)

    assert result["target"]["commit"] is None
    assert "Commit de referência: desconhecido" in render_markdown(result)


def test_cli_refuses_out_outside_the_target(repo, tmp_path):
    out = tmp_path / "fora"

    proc = run_doctor(str(repo), "--out", str(out))

    assert proc.returncode == 2
    assert not out.exists()


def test_cli_refuses_out_through_symlink_leaving_the_target(repo, tmp_path):
    outside = tmp_path / "fora"
    outside.mkdir()
    (repo / "saida").symlink_to(outside)

    proc = run_doctor(str(repo), "--out", str(repo / "saida"))

    assert proc.returncode == 2
    assert list(outside.iterdir()) == []


def test_cli_refuses_to_write_over_an_output_symlink(repo, tmp_path):
    victim = tmp_path / "vitima.json"
    victim.write_text("original", encoding="utf-8")
    (repo / "saida").mkdir()
    (repo / "saida/fes-doctor-result.json").symlink_to(victim)

    proc = run_doctor(str(repo), "--out", str(repo / "saida"))

    assert proc.returncode == 2
    assert victim.read_text(encoding="utf-8") == "original"


def test_cli_invalid_metadata_exits_one(repo):
    edit(repo, "docs/ice/ICE-0001-investigacao.md", "status: active", "status: [active]")

    assert run_doctor(str(repo)).returncode == 1


def test_cli_numeric_supersedes_in_successor_exits_one(repo):
    dec2 = "docs/decisions/DEC-0002-segunda.md"
    edit(repo, dec2, "supersedes: [DEC-0001]", "supersedes: 5")

    proc = run_doctor(str(repo), "--format", "json")

    assert proc.returncode == 1
    findings = json.loads(proc.stdout)["findings"]
    assert {"L2-SHAPE", "RL2"} <= {f["rule"] for f in findings if f["file"].startswith("docs/dec")}
