---
id: DEC-0001
title: Product decisions of FES v0.1
type: architecture
status: accepted
created: 2026-12-02
owners: [project-owner]
supersedes: []
superseded_by: null
related_ice: []
related_sdds: []
related_issues: []
related_prs: []
sources:
  - docs/architecture.md
---

# DEC-0001 — Product decisions of FES v0.1

## Context

FES was built in a private repository through seven increments, each with
tests, evidence and independent review. This record consolidates, for the
public distribution, the decisions that shape the product.

## Decision

| Area | Decision |
|---|---|
| Neutral entry | `AGENTS.md` is the single neutral entry point; vendor files such as `CLAUDE.md` are short adapters that point to it |
| Skills | Canonical source in `.agents/skills/`; scripts use the standard library, plus PyYAML for the Doctor |
| Memory | Project knowledge lives in the repository (decisions, state, evidence), not in an agent's private memory |
| Paradigm modules | The Bootstrap configures capabilities through paradigm modules; v0.1 ships one: Memory Engineering |
| Capability ladder | `ausente`, `proposta`, `instalada`, `configurada`, `acessível ao agente`, `operacional comprovada`, `eficácia avaliada`; never declare above what evidence proves |
| Declared vs proven | Declared state never above proven state; missing evidence, failed current verification or declared above proven are errors; a check not run is not a failure and raises nothing |
| Doctor | Read-only by default; L1–L2 always; L3 (commands) and L4 (capabilities) only with explicit authorization |
| Secrets | Every generated `AGENTS.md` carries a fixed rule: never record secrets or credentials |
| Consultant mode | The Bootstrap diagnoses before asking, accepts "I don't know", recommends with cost and risk, and writes nothing before the plan is approved |
| Toolchain | Python 3.14, pytest and Ruff, in an isolated virtual environment |
| Distribution | The public repository is generated from the private development repository by a curated export; code is not edited directly in the public copy |

## Consequences

- Capabilities are stated with evidence; several remain experimental (see
  `docs/evaluation.md`).
- Generated artifacts and skill instructions use Portuguese keywords in v0.1.
