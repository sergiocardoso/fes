# AGENTS.md — FES (Flokin Engineering System)

Neutral entry point for any agent or person working on this repository. FES is
developed with FES: this repository is also an FES instance.

## Read order

1. This file.
2. [PROJECT_STATE.md](PROJECT_STATE.md) — current state and next step.
3. [docs/decisions/README.md](docs/decisions/README.md) — decisions in force.
4. [docs/architecture.md](docs/architecture.md) — components and contracts.

Do not read everything: follow IDs and links until you have enough context.

For the human-readable methodology, see the [FES Handbook (English)](FES-HANDBOOK.en.md)
or [Português (Brasil)](FES-HANDBOOK.md). Consult the relevant sections only; proposals in the
handbook are not accepted decisions or automated capabilities.

## Comandos

Commands. FES Doctor L3 reads this section by its Portuguese title and
recognizes the `Testes` and `Lint` labels (Portuguese keywords in v0.1).

- Environment, once: `python3 -m venv .venv && .venv/bin/pip install --group dev`
- Testes (tests): `.venv/bin/pytest`
- Lint: `.venv/bin/ruff check .`
- Lint (formatting): `.venv/bin/ruff format --check .`
- FES Doctor: `.venv/bin/python .agents/skills/fes-doctor/doctor.py .`
- Quickstart examples: `bash examples/quickstart.sh`

## Project memory

- **Decisions:** one file per decision in `docs/decisions/`, with metadata;
  index in [docs/decisions/README.md](docs/decisions/README.md).
- **Private agent memory:** personal preferences only; project knowledge goes
  to the repository.
- **Secrets and credentials:** never record secrets or credentials; record
  only a reference to where they are kept safely.
- **State and progress:** `PROJECT_STATE.md`, section `## Andamento`.

## Rules

- Test-driven: every change ends with tests, Ruff and FES Doctor passing.
- Never declare a capability above what evidence proves.
- Keep negative results; do not hide limitations.
- Do not install tools or add dependencies without a decision.
