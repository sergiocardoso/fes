import hashlib
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

import fes_return

SCRIPT = Path(__file__).parents[1] / ".agents/skills/fes-return/fes_return.py"
needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="git indisponível")

BODY = """## Objetivo

Implementar X.

## Entregas

- Script.

## Decisões

- Opção A.

## Testes

| Verificação | Situação | Evidência |
|---|---|---|
| pytest | verificado | 10 passed |
| cópia real | não executado | aguarda o responsável |
| revisão externa | reportado | relato do revisor |

## Evidências

- `docs/evidence/x.md`

## Limitações

- Falhou Y; bloqueio Z.

## Próximo passo

Aprovar o commit.
"""


def write(root, body=BODY, *extra):
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "write",
            str(root),
            "--mission",
            "FES-001",
            "--increment",
            "2",
            "--agent",
            "Agente de teste",
            *extra,
        ],
        input=body,
        capture_output=True,
        text=True,
        check=False,
    )


def latest(root) -> Path:
    return root / ".fes/return/latest.md"


@pytest.fixture
def root(tmp_path):
    project = tmp_path / "projeto-a"
    project.mkdir()
    return project


def test_valid_body_has_no_problems():
    assert fes_return.validate(BODY) == []


def test_missing_section_is_reported():
    problems = fes_return.validate(BODY.replace("## Decisões\n\n- Opção A.\n\n", ""))

    assert any("Decisões" in p for p in problems)


def test_empty_section_is_reported():
    problems = fes_return.validate(BODY.replace("- Falhou Y; bloqueio Z.\n", ""))

    assert any("Limitações" in p for p in problems)


def test_tests_need_a_known_status():
    problems = fes_return.validate(BODY.replace("| reportado |", "| ok |"))

    assert any("ok" in p for p in problems)


def test_tests_section_needs_a_status_table():
    body = BODY.replace("| Verificação | Situação | Evidência |", "| Verificação | Resultado | X |")

    assert any("Situação" in p for p in fes_return.validate(body))


def test_body_cannot_bring_its_own_git_state():
    problems = fes_return.validate(BODY + "\n## Estado Git\n\nlimpa\n")

    assert any("Estado Git" in p for p in problems)


@pytest.mark.parametrize(
    "secret",
    [
        "ghp_" + "a1B2" * 9,
        "github_pat_" + "x" * 30,
        "AKIA" + "ABCDEFGHIJKLMNOP",
        "-----BEGIN OPENSSH PRIVATE KEY-----",
        "sk-ant-" + "x" * 30,
        "xoxb-" + "1" * 20,
        "password = hunter2hunter2",
        "Authorization: Bearer " + "a" * 30,
        "eyJ" + "a" * 20 + "." + "b" * 20 + "." + "c" * 20,
    ],
)
def test_secrets_are_detected_without_echoing_them(secret):
    found = fes_return.find_secrets(BODY + secret + "\n")

    assert found
    assert found[0][0] == BODY.count("\n") + 1
    assert all(secret not in name for _, name in found)


def test_mentioning_secrets_in_prose_is_allowed():
    assert fes_return.find_secrets("Nunca copiar tokens, senhas ou segredos.\n") == []


def test_write_creates_identified_return(root):
    proc = write(root)

    text = latest(root).read_text(encoding="utf-8")
    return_id = fes_return.RETURN_ID.search(text).group(1)
    assert proc.returncode == 0
    for expected in ("projeto-a", str(root.resolve()), "FES-001", "| Incremento | 2 |"):
        assert expected in text
    assert "Agente de teste" in text
    assert "## Estado Git" in text
    assert text.rstrip().endswith(f"— Fim do retorno {return_id} —")
    assert BODY.strip() in text


def test_write_reports_size_and_hash(root):
    proc = write(root)

    data = latest(root).read_bytes()
    assert hashlib.sha256(data).hexdigest() in proc.stdout
    assert str(len(data)) in proc.stdout


def test_return_is_restricted_to_owner_and_group(root):
    write(root)

    assert stat.S_IMODE(latest(root).stat().st_mode) == 0o640
    for directory in (root / ".fes", latest(root).parent):
        assert stat.S_IMODE(directory.stat().st_mode) & 0o777 == 0o750


def test_existing_permissive_directories_are_tightened(root):
    latest(root).parent.mkdir(parents=True)
    for directory in (root / ".fes", latest(root).parent):
        directory.chmod(0o777)

    write(root)

    for directory in (root / ".fes", latest(root).parent):
        assert stat.S_IMODE(directory.stat().st_mode) & 0o777 == 0o750


def test_invalid_body_writes_nothing(root):
    proc = write(root, BODY.replace("## Testes", "## Ensaios"))

    assert proc.returncode == 1
    assert "Testes" in proc.stderr
    assert not latest(root).exists()


def test_secret_blocks_the_write_without_echoing(root):
    token = "ghp_" + "Z9y8" * 9
    proc = write(root, BODY + token + "\n")

    assert proc.returncode == 1
    assert token not in proc.stderr + proc.stdout
    assert not latest(root).exists()


def test_secret_in_status_cell_is_not_echoed_by_validation(root):
    token = "ghp_" + "Q7w6" * 9
    proc = write(root, BODY.replace("| pytest | verificado |", f"| pytest | {token} |"))

    assert proc.returncode == 1
    assert token not in proc.stderr + proc.stdout
    assert "token do GitHub" in proc.stderr
    assert not latest(root).exists()


def test_secret_outside_the_body_is_still_blocked(root):
    token = "ghp_" + "K3j2" * 9
    proc = write(root, BODY, "--agent", token)

    assert proc.returncode == 1
    assert token not in proc.stderr + proc.stdout
    assert "do retorno" in proc.stderr
    assert not latest(root).exists()


def test_only_the_latest_return_is_kept_and_no_temp_files_remain(root):
    write(root, BODY.replace("Implementar X.", "Primeiro."))
    write(root, BODY.replace("Implementar X.", "Segundo."))

    text = latest(root).read_text(encoding="utf-8")
    assert "Segundo." in text and "Primeiro." not in text
    assert [p.name for p in latest(root).parent.iterdir()] == ["latest.md"]


def test_existing_symlink_is_replaced_not_followed(root, tmp_path):
    victim = tmp_path / "vitima.md"
    victim.write_text("original", encoding="utf-8")
    latest(root).parent.mkdir(parents=True)
    latest(root).symlink_to(victim)

    assert write(root).returncode == 0
    assert victim.read_text(encoding="utf-8") == "original"
    assert not latest(root).is_symlink()


def test_return_directory_leaving_the_project_is_refused(root, tmp_path):
    outside = tmp_path / "fora"
    outside.mkdir()
    (root / ".fes").symlink_to(outside)

    proc = write(root)

    assert proc.returncode == 2
    assert list(outside.rglob("*")) == []


def test_returns_of_different_projects_are_distinguishable(root, tmp_path):
    other = tmp_path / "projeto-b"
    other.mkdir()
    write(root)
    write(other)

    assert "projeto-b" in latest(other).read_text(encoding="utf-8")
    assert "projeto-b" not in latest(root).read_text(encoding="utf-8")


def test_git_state_unknown_outside_a_repository(root):
    state = fes_return.read_git(root)

    assert state["state"] == "unknown"
    assert state["reason"]


def test_git_state_unknown_when_git_refuses(root, monkeypatch):
    (root / ".git").mkdir()
    refused = subprocess.CompletedProcess([], 128, "", "fatal: detected dubious ownership\n")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: refused)

    state = fes_return.read_git(root)

    assert state == {
        "state": "unknown",
        "reason": "git status falhou: fatal: detected dubious ownership",
    }


def git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        check=True,
        capture_output=True,
    )


@pytest.fixture
def repo_with_upstream(tmp_path, root):
    remote = tmp_path / "remoto.git"
    git(tmp_path, "init", "-q", "--bare", str(remote))
    (root / "README.md").write_text("# a\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "base")
    git(root, "remote", "add", "origin", str(remote))
    git(root, "push", "-q", "-u", "origin", "main")
    return root


@needs_git
def test_git_state_with_upstream_and_local_commit(repo_with_upstream):
    git(repo_with_upstream, "commit", "-q", "--allow-empty", "-m", "local")

    state = fes_return.read_git(repo_with_upstream)

    assert state["state"] == "clean"
    assert state["branch"] == "main"
    assert state["upstream"] == "origin/main"
    assert (state["ahead"], state["behind"]) == (1, 0)
    assert len(state["head"]) == 40


@needs_git
def test_git_section_says_remote_was_not_consulted(repo_with_upstream):
    (repo_with_upstream / "novo.md").write_text("x\n", encoding="utf-8")

    section = fes_return.render_git(fes_return.read_git(repo_with_upstream))

    assert "modificada (1 alteração(ões))" in section
    assert "remoto não consultado" in section


SKILL = SCRIPT.parent / "SKILL.md"
SHELLS = [shell for shell in ("bash", "zsh") if shutil.which(shell)]


def copy_function() -> str:
    text = SKILL.read_text(encoding="utf-8")
    start = text.index("fes_copy_return() {")
    return text[start : text.index("\n}\n", start) + 2]


def run_copy(shell, project, bin_dir=None, **env):
    path = f"{bin_dir}:/usr/bin:/bin" if bin_dir else "/usr/bin:/bin"
    default_tmp = project.parent / "tmp-copia"
    default_tmp.mkdir(exist_ok=True)
    environment = {"PATH": path, "TMPDIR": str(default_tmp)} | env
    return subprocess.run(
        [shell, "-c", copy_function() + "\nfes_copy_return"],
        cwd=project,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture
def fake_wl_copy(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    received = tmp_path / "recebido"
    stub = bin_dir / "wl-copy"
    stub.write_text(f"#!/bin/sh\ncat > '{received}'\n", encoding="utf-8")
    stub.chmod(0o755)
    return bin_dir, received


@pytest.mark.parametrize("shell", SHELLS)
def test_copy_sends_exact_bytes_and_reports_hash(shell, root, fake_wl_copy):
    bin_dir, received = fake_wl_copy
    write(root)
    data = latest(root).read_bytes()

    proc = run_copy(shell, root, bin_dir, WAYLAND_DISPLAY="wayland-0")

    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert received.read_bytes() == data
    assert f"Copiado via wl-copy: {len(data)} bytes" in proc.stdout
    assert hashlib.sha256(data).hexdigest() in proc.stdout


@pytest.mark.parametrize("shell", SHELLS)
def test_copy_says_explicitly_when_no_clipboard_works(shell, root):
    write(root)

    proc = run_copy(shell, root)

    assert proc.returncode == 1
    assert "CÓPIA NÃO REALIZADA" in proc.stdout


@pytest.mark.parametrize("shell", SHELLS)
def test_copy_refuses_return_leaving_the_project(shell, root, tmp_path, fake_wl_copy):
    bin_dir, received = fake_wl_copy
    private = tmp_path / "privado.txt"
    private.write_text("segredo do responsável", encoding="utf-8")
    latest(root).parent.mkdir(parents=True)
    latest(root).symlink_to(private)

    proc = run_copy(shell, root, bin_dir, WAYLAND_DISPLAY="wayland-0")

    assert proc.returncode == 1
    assert "CÓPIA NÃO REALIZADA" in proc.stdout
    assert not received.exists()


@pytest.mark.parametrize("shell", SHELLS)
def test_copy_reports_missing_return(shell, root):
    proc = run_copy(shell, root)

    assert proc.returncode == 1
    assert "CÓPIA NÃO REALIZADA" in proc.stdout


def test_tightening_keeps_the_setgid_group_inheritance(root):
    (root / ".fes").mkdir()
    (root / ".fes").chmod(0o2777)

    write(root)

    mode = (root / ".fes").stat().st_mode
    assert mode & stat.S_ISGID
    assert stat.S_IMODE(mode) & 0o777 == 0o750


def test_insecure_directory_that_cannot_be_fixed_is_refused(root, monkeypatch):
    (root / ".fes").mkdir()
    (root / ".fes").chmod(0o2777)
    monkeypatch.setattr(fes_return.os, "getgroups", lambda: [])
    monkeypatch.setattr(fes_return.os, "getegid", lambda: -1)

    with pytest.raises(fes_return.ContainmentError):
        fes_return.write_return(root, "conteúdo\n")

    assert stat.S_IMODE((root / ".fes").stat().st_mode) == 0o2777
    assert not latest(root).exists()


def test_secure_directory_kept_when_it_cannot_be_changed(root, monkeypatch):
    (root / ".fes").mkdir()
    (root / ".fes").chmod(0o2750)
    monkeypatch.setattr(fes_return.os, "getgroups", lambda: [])
    monkeypatch.setattr(fes_return.os, "getegid", lambda: -1)

    fes_return.write_return(root, "conteúdo\n")

    assert latest(root).exists()


def leftover_temporaries(project):
    return list((project.parent / "tmp-copia").iterdir())


@pytest.mark.parametrize("shell", SHELLS)
def test_copy_reports_unreadable_return(shell, root):
    write(root)
    latest(root).chmod(0)

    proc = run_copy(shell, root)

    assert proc.returncode == 1
    assert "CÓPIA NÃO REALIZADA: não foi possível abrir" in proc.stdout
    assert leftover_temporaries(root) == []


@pytest.mark.parametrize("shell", SHELLS)
def test_copy_reports_mktemp_failure(shell, root):
    write(root)

    proc = run_copy(shell, root, TMPDIR=str(root.parent / "nao-existe"))

    assert proc.returncode == 1
    assert "CÓPIA NÃO REALIZADA: mktemp falhou" in proc.stdout


@pytest.mark.parametrize("shell", SHELLS)
def test_copy_reports_read_failure_and_cleans_up(shell, root, tmp_path, fake_wl_copy):
    bin_dir, received = fake_wl_copy
    (bin_dir / "cat").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    (bin_dir / "cat").chmod(0o755)
    write(root)

    proc = run_copy(shell, root, bin_dir, WAYLAND_DISPLAY="wayland-0")

    assert proc.returncode == 1
    assert "CÓPIA NÃO REALIZADA: falha ao ler o retorno" in proc.stdout
    assert not received.exists()
    assert leftover_temporaries(root) == []


@pytest.mark.parametrize("shell", SHELLS)
def test_copy_cleans_up_when_return_leaves_the_project(shell, root, tmp_path):
    private = tmp_path / "privado.txt"
    private.write_text("segredo", encoding="utf-8")
    latest(root).parent.mkdir(parents=True)
    latest(root).symlink_to(private)

    run_copy(shell, root)

    assert leftover_temporaries(root) == []


@pytest.mark.parametrize("shell", SHELLS)
def test_copy_cleans_up_when_no_clipboard_works(shell, root):
    write(root)

    run_copy(shell, root)

    assert leftover_temporaries(root) == []
