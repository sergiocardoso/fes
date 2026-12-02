# Contributing to FES

Thank you for your interest. FES is in alpha; issues and pull requests are
welcome.

## How this repository is maintained

This public repository is generated from the private development repository
by a curated export. Accepted changes are ported back there before the next
export, so the history here starts at the public release.

## Development

```sh
python3 -m venv .venv && .venv/bin/pip install --group dev
.venv/bin/pytest
.venv/bin/ruff check . && .venv/bin/ruff format --check .
.venv/bin/python .agents/skills/fes-doctor/doctor.py .
bash examples/quickstart.sh
```

- **Test first.** Every fix or feature comes with a test that failed before it.
- **Evidence, not claims.** Never declare a capability above what a check
  proves; keep negative results.
- **Decisions.** Changes to contracts or behavior get a decision in
  `docs/decisions/`.
- **No secrets.** Never commit secrets, credentials, personal paths or private
  URLs.
- **Commits.** Conventional Commits (`feat:`, `fix:`, `docs:` ...), with the
  reason in the body.
- **Language.** Public documentation in English; skills and generated
  artifacts currently use Portuguese keywords.

By contributing you agree that your contributions are licensed under the
Apache License 2.0.
