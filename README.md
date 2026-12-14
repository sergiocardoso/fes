<p align="center">
  <img src="assets/fes.png" alt="FES — Flokin Engineering System" width="180">
</p>

<h1 align="center">Flokin Engineering System (FES)</h1>

<p align="center"><strong>An evidence-driven engineering framework for AI-native software development.</strong></p>

<p align="center">Project memory · Context engineering · Agent continuity · Human governance</p>

<p align="center">
  <a href="LICENSE"><img alt="License: Apache 2.0" src="https://img.shields.io/badge/License-Apache%202.0-blue.svg"></a>
  <img alt="Python 3.14" src="https://img.shields.io/badge/Python-3.14-3776AB.svg">
  <img alt="Version 0.1.0-alpha" src="https://img.shields.io/badge/Version-0.1.0--alpha-orange.svg">
  <img alt="Agent-neutral architecture" src="https://img.shields.io/badge/Architecture-Agent--neutral-555.svg">
</p>

<p align="center"><a href="README.pt-BR.md">Português (Brasil)</a> · <a href="FES-HANDBOOK.en.md">Handbook</a> · <a href="FES-HANDBOOK.md">Handbook (PT-BR)</a> · <a href="docs/quickstart.md">Quickstart</a> · <a href="docs/architecture.md">Architecture</a> · <a href="docs/evaluation.md">Evaluation</a></p>

---
> **Agents are replaceable. Project knowledge should not be.**

FES is an open-source, evidence-driven engineering system for software projects that use humans and coding agents. Its core method also works without an LLM. It keeps intent, decisions, project state and evidence versioned and discoverable across sessions, without relying on a particular agent's private memory.

**Release target: `v0.1.0-alpha`.** Doctor, Progress and Return are integrated and tested in the documented first cycle. Bootstrap (NEW, ADOPT, REVIEW) and Doctor L4 remain experimental. Cross-agent continuity and measurable efficiency gains are not established.

## Start here

| What do you want to do? | Where to start |
| --- | --- |
| Understand and apply the method, even without AI | [FES Handbook](FES-HANDBOOK.en.md) · [PT-BR](FES-HANDBOOK.md) |
| Try the tools or adopt FES in a repository | [Quickstart](docs/quickstart.md) |
| Understand the components and contracts | [Architecture](docs/architecture.md) |
| Check evidence, failures and limitations | [Evaluation](docs/evaluation.md) |
| Work on this repository | [AGENTS.md](AGENTS.md) and [PROJECT_STATE.md](PROJECT_STATE.md) |
| Contribute or report a problem | [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) |

The handbook is available in English and Brazilian Portuguese. Both versions label proposed practices separately from implemented capabilities; human acceptance in a new context remains pending.

## A small workflow — with or without AI

1. Read the project's instructions, current state and relevant decisions.
2. Establish the goal, observable deliverable, scope and acceptance criteria.
3. Describe the desired behavior and prepare the smallest safe plan, with rigor proportional to risk.
4. Execute yourself or delegate within approved permissions and budget.
5. Run relevant checks; compare the evidence with the acceptance criteria and obtain human approval when required.
6. Record decisions, tested results, limitations and the next step in the repository. Stop at the approval gate.

An optional conversational assistant helps explore alternatives and write a bounded execution prompt; a coding agent can then implement and return evidence. Neither recommendation nor a structured prompt grants permission to start new work. The method is independent of provider; actual agent interoperability still requires verification.

You do not need to use every practice on every task. ICE/intent, specification, testing and continuity can be brief; EDD evaluates agent or process changes when appropriate. Context Engineering, Memory Engineering and Harness Engineering are complementary. See the handbook for practice selection and the worked no-AI example.

## The four components

FES combines human or agent judgment, deterministic Python tools, and versioned repository knowledge. Tools do not require an LLM API key; the agent you select may have its own requirements and costs.

| Tool | Purpose |
| --- | --- |
| [Bootstrap](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-bootstrap/SKILL.md) | Diagnose, consult and propose adoption: NEW creates missing approved files; ADOPT preserves existing files; REVIEW is read-only. Experimental. |
| [Doctor](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-doctor/SKILL.md) | L1 structure, L2 coherence, L3 explicitly authorized project commands, L4 capabilities on Bootstrap-configured targets. L4 is experimental. |
| [Progress](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-progress/SKILL.md) | Read declared progress and next step from PROJECT_STATE.md and local Git. |
| [Return](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-return/SKILL.md) | Write a structured return to .fes/return/latest.md; durable evidence belongs in the versioned record. |

The minimal instance uses AGENTS.md, PROJECT_STATE.md and a decision index; further artifacts depend on the approved plan. See [architecture](docs/architecture.md) for file formats, states, fingerprints, authorization and checks.

## Try it locally

For the validated Python 3.14 environment, Git, Bash and a recent pip supporting dependency groups:

```bash
git clone https://github.com/sergiocardoso/fes.git
cd fes
python3.14 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --group dev
.venv/bin/pytest
bash examples/quickstart.sh
```

The example exercises the components on disposable repositories; it is not a demonstration of cross-agent continuity.

To adopt FES in a real project, give your coding agent access to the two authorized checkouts. Ask it to read the Bootstrap skill, perform a read-only diagnosis, consult you, and present a preview before any writes. The current interactive consultation is agent-conducted. Follow the [exact command sequence](docs/quickstart.md) for NEW, ADOPT and REVIEW. Approve the matching preview, never a generic setup or changed plan.

## Evidence and limitations

A declared capability does not prove operation. FES distinguishes absent, proposed, installed, configured, accessible, operationally proven and evaluated effectiveness. See [evaluation](docs/evaluation.md) and [architecture](docs/architecture.md).

- The documented first cycle reported 383 local tests passing on the validated candidate. This is historical evidence, not a current CI result or proof of method effectiveness.
- Discoverability in a fresh session (Q6) failed in three runs; full Bootstrap homologation was not reached. H5–H7 do not demonstrate cross-agent continuity automatically.
- Claude Code was the conducted evaluation agent; other agents are intended targets, not verified integrations.
- Bootstrap REVIEW/L4 can have template-version reconciliation limitations; ADOPT recognizes a limited set of existing equivalents. Doctor L1 expects canonical names.
- Python 3.14 is the validated runtime; some keywords and generated artifacts are in Portuguese.
- Token savings, productivity, quality improvements and portability remain research questions.

## Security and contributions

Only use trusted repositories and authorized environments. Doctor L3 executes inspected project commands with the current user's permissions and is not a sandbox. Pattern-based secret detection is not a guarantee. Do not publish credentials, private data, or private development history. See [SECURITY.md](SECURITY.md).

Contributions, reproducible defects and transparent adoption experiments are welcome. Prefer small changes, measurable outcomes, honest evidence and preserved negative results. See [CONTRIBUTING.md](CONTRIBUTING.md), [product decisions](docs/decisions/DEC-0001-product-decisions-v0-1.md) and [CHANGELOG.md](CHANGELOG.md).

## About the author

**Created by Sérgio Cardoso — Senior Software Engineer | AI & Agentic Engineering**

FES is an independent Flokin project built to explore a question: how can we make AI-assisted software engineering more continuous, legible, accountable and verifiable as projects grow?

The work is open to inspection: the architectural choices are recorded in the [product decisions](docs/decisions/DEC-0001-product-decisions-v0-1.md), and the first cycle's seven increments, independent reviews and test results — including the failures — are summarized above and in the [evaluation report](docs/evaluation.md).

[Website](https://sergiocardoso.dev) · [GitHub](https://github.com/sergiocardoso) · [LinkedIn](https://www.linkedin.com/in/sergiocardososp/)

## License

FES is distributed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution.

<p align="center"><strong>Build with AI. Engineer for continuity. Verify with evidence.</strong></p>
