<p align="center"><img src="assets/fes.png" alt="FES — Flokin Engineering System" width="180"></p>

# FES — Flokin Engineering System

**Evidence-based project memory and continuity for agent-driven software projects.**

[Português (Brasil)](README.pt-BR.md)

> **Status: `v0.1.0-alpha`.** FES Doctor, FES Progress and FES Return are
> integrated and tested. The Bootstrap (NEW, ADOPT, REVIEW) and Doctor L4 are
> **experimental**: full homologation was not reached. See the
> [evaluation summary](docs/evaluation.md) for results, including the
> negative ones.

## Why

Agents forget. Sessions end, tools change, and decisions scattered across
chats and private agent memories are lost. FES keeps a project's memory in
the repository, where any agent or person can recover it, and states each
capability only as far as evidence proves it.

## What you get

| Component | Purpose |
|---|---|
| **FES Bootstrap** | Configures FES as a consultant: **NEW** (new repository), **ADOPT** (existing project, never changing its files), **REVIEW** (already configured, read-only) |
| **FES Doctor** | Diagnoses an FES instance: structure and coherence by default; declared commands (L3) and capabilities (L4) only with explicit authorization |
| **FES Progress** | Read-only progress view from `PROJECT_STATE.md` and local Git |
| **FES Return** | One structured return for the orchestrator, blocking probable secrets |

Each component is a skill in `.agents/skills/`: a `SKILL.md` that an agent
follows plus a deterministic script. Details in
[docs/architecture.md](docs/architecture.md).

## Requirements

Python 3.14 and Git. Runtime dependency: PyYAML (FES Doctor).

## Install

```sh
git clone https://github.com/sergiocardoso/fes.git fes && cd fes
python3 -m venv .venv && .venv/bin/pip install --group dev
.venv/bin/pytest
```

## Quickstart

Run every example on throwaway repositories:

```sh
bash examples/quickstart.sh
```

Walkthrough of each command (NEW, ADOPT, REVIEW, Doctor, Progress, Return)
in [docs/quickstart.md](docs/quickstart.md). In real use, ask your agent to
follow `.agents/skills/fes-bootstrap/SKILL.md` on your repository: it
diagnoses first, asks only what it cannot discover, and writes nothing before
you approve the plan.

## Limitations

- Skill instructions and generated artifacts use Portuguese keywords in v0.1.
- Only one agent (Claude Code) was exercised; other agents are intended, not
  verified.
- Experimental parts and known gaps: [docs/evaluation.md](docs/evaluation.md#limitations).

## Contributing and security

[CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) ·
[CHANGELOG.md](CHANGELOG.md)

## License and author

Apache License 2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
Created by **Sérgio Cardoso** — <https://sergiocardoso.dev>.
