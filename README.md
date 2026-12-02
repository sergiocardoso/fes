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

<p align="center"><a href="README.pt-BR.md">Português (Brasil)</a> · <a href="docs/quickstart.md">Quickstart</a> · <a href="docs/architecture.md">Architecture</a> · <a href="docs/evaluation.md">Evaluation</a></p>

---

> **Agents are replaceable. Project knowledge should not be.**

FES is an open-source engineering framework designed to help humans and coding agents work on the same software project across sessions, tools and development cycles. It combines repository-native knowledge, explicit decisions, structured agent instructions and deterministic verification.

The goal is not to make an LLM remember everything. The goal is to design an engineering environment in which the information needed to make the next decision is discoverable, versioned and verifiable — without depending on the memory of a particular agent.

**Release target: `v0.1.0-alpha`.** The first implementation focuses on Memory Engineering. Doctor, Progress and Return are integrated and tested; Bootstrap and Doctor L4 remain experimental. Cross-agent continuity and measurable efficiency gains are not yet established.

## The problem: coding is only one part of engineering

Coding agents can generate implementations, tests and documentation. But a project is more than the code produced in a single conversation.

When a session ends, the next engineer or agent must recover the intent behind the implementation, the decisions that constrain it, what was actually tested and what remains unresolved. If this information lives only in chat history or vendor-specific memory, continuity becomes fragile.

| Common failure mode | FES design response |
|---|---|
| Context is reconstructed from long conversations | Explicit entry point, current state and linked decisions |
| Architectural decisions disappear between sessions | Versioned decision records in the repository |
| An agent proposes changes before understanding the project | Read-only diagnosis and consultation before approval |
| A generated document is mistaken for an operational capability | Declared state separated from proven state |
| The executor reports success without enough evidence | Deterministic checks, test evidence and independent review as an engineering practice |
| An existing project is overwritten by a generic setup | Non-destructive ADOPT mode and an explicit migration proposal |
| Work continues indefinitely without a clear stopping point | Explicit scope, acceptance criteria, next step and human gates |

FES treats these as engineering-system problems, rather than simply prompt-quality problems.

## Engineering principles

1. **Repository-native memory.** Store technical knowledge with the project, under version control. Private agent memory is not the canonical source of project decisions.
2. **Progressive context discovery.** Start from `AGENTS.md`, then follow references to the state, relevant decisions, specifications and evidence. Avoid loading the entire repository indiscriminately.
3. **Separation of judgment and verification.** Use the agent for interpretation, consultation and reasoning; use deterministic code where a contract can be checked mechanically.
4. **Evidence before claims.** A capability is not operational just because a configuration file or skill exists. Its state must be supported by applicable evidence.
5. **Human-controlled autonomy.** An agent can recommend and execute within an approved scope. Recommendations are not authorization.
6. **Proportional adoption.** Reuse what a project already has. Introduce only the artifacts and controls that solve a real problem.
7. **Portability by design.** Keep the canonical instructions independent of a particular model or vendor. Validate actual compatibility before claiming support.

## How FES relates to AI engineering practices

FES brings together established software engineering disciplines and emerging approaches to agent-driven development. The table describes the engineering model, not a claim that every discipline has its own automated FES module.

| Practice | Role in the engineering system |
|---|---|
| **AI-Native Software Engineering** | Treat agents as participants in the engineering process: design the repository, workflow and controls for human–agent collaboration from the start, not as an afterthought. |
| **Agentic Engineering** | Engineer how agents plan, act and report within a defined scope, permissions and checkpoints, rather than using them as isolated code generators. |
| **Intent-Driven Development** | Establish the outcome, constraints and purpose before implementation. |
| **Structured investigation (ICE)** | Separate facts, hypotheses, alternatives and open questions before committing to a solution. |
| **Spec-Driven Development (SDD)** | Translate intent into a proportionate specification, contracts and acceptance criteria. |
| **Test-Driven Development (TDD)** | Use executable tests to drive implementation and protect against regressions. |
| **Evaluation-Driven Development (EDD)** | Define evaluation scenarios and success criteria before assessing agent behavior; preserve negative results. |
| **Harness Engineering** | Design the instructions, tools, permissions, checkpoints and feedback around an agent. |
| **Context Engineering** | Make the relevant context discoverable at the right moment, instead of treating more context as inherently better. |
| **Memory Engineering** | Give technical decisions, state and evidence a durable home outside the model's transient context. |
| **Agent Legibility** | Structure project knowledge so that a new agent can locate and interpret it. |
| **Independent Verification** | Review important outputs from a separate context, using contracts and evidence rather than the executor's confidence. |
| **Flokin Anti-Piração** | A scope-control practice: distinguish a real blocker from a non-blocking finding and stop when the agreed delivery is complete. |

**Implementation boundary:** v0.1 ships one Bootstrap paradigm module, Memory Engineering. The remaining practices inform FES's design and development process; they are not individually automated modules or certifications in this release.

## Architecture: agent reasoning + deterministic tools

```mermaid
flowchart TD
    H[Human / project owner] -->|Intent and approval| A[Coding agent]
    A -->|Discover relevant context| M[Versioned project memory]
    M -->|State, decisions and evidence| A
    A -->|Diagnose and propose| B[FES Bootstrap]
    H -->|Approve plan| B
    B -->|Create missing artifacts| M
    A -->|Request verification| D[FES Doctor]
    M --> D
    M --> P[FES Progress]
    D -->|Findings| A
    P -->|Declared progress| A
    A --> R[FES Return]
    R -->|Structured handoff| H
    H -->|Next approved mission| A
```

The architecture deliberately separates three concerns:

- **Agent layer:** the LLM interprets context, interviews the owner, proposes a plan and produces a handoff.
- **Deterministic layer:** Python tools inspect artifacts, validate contracts, calculate fingerprints, generate reports and perform explicitly approved operations.
- **Knowledge layer:** Git-tracked Markdown, structured metadata and evidence provide continuity without requiring an external knowledge service.

FES is not an LLM runtime, autonomous coding agent or orchestration service. Bring your own coding agent. The tools do not require a model API key; the chosen agent may have its own account, network requirements and costs.

## The four components

| Component | Responsibility | Entry point |
|---|---|---|
| **Bootstrap** | Diagnose, consult, configure or review an FES instance | [Skill](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-bootstrap/SKILL.md) |
| **Doctor** | Check structure, coherence, authorized commands and capabilities | [Skill](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-doctor/SKILL.md) |
| **Progress** | Read declared progress, dependencies, current activity and next step | [Skill](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-progress/SKILL.md) |
| **Return** | Produce a structured handoff to the human or orchestrator | [Skill](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-return/SKILL.md) |

Each component pairs an agent-facing `SKILL.md` with a deterministic Python implementation. See the [architecture reference](docs/architecture.md).

### 1. FES Bootstrap — adoption as consultation

Bootstrap is not a blind template installer. It starts with observable facts and uses an agent-led conversation to decide what the project needs.

| Mode | When to use it | Behavior |
|---|---|---|
| **NEW** | A new Git project | Create approved, missing FES artifacts |
| **ADOPT** | An existing project | Inventory and preserve existing files; reuse recognized mechanisms; propose migration without executing it |
| **REVIEW** | An already configured project | Inspect current artifacts, verification and gaps without rewriting the target |

```mermaid
flowchart LR
    B0[Identify] --> B1[Diagnose]
    B1 --> B2[Consult]
    B2 --> B3[Preview and approve]
    B3 --> B4[Apply]
    B4 --> B5[Verify]
    B5 --> B6[Record]
```

During consultation, the agent asks only what cannot be discovered, accepts “I don't know”, explains alternatives and trade-offs, and records the owner's decision. Critical choices about private agent memory and external sources require explicit acceptance. The preview binds approved operations to the target and file-content hashes; application refuses mismatches. A preview is not proof that a human actually authorized a plan.

The Memory Engineering module considers six capabilities: decision placement, context recovery on entry, continuity, coherence, governance of sources and validity. The initial verification records what was checked and what could not be established.

### 2. FES Doctor — evidence, not confidence

Doctor provides structured JSON or a derived Markdown report. It distinguishes what was checked, what failed and what was not run.

| Level | Default | Purpose |
|---|---|---|
| **L1 — Structure** | On | Check required project artifacts. |
| **L2 — Coherence** | On | Validate metadata, IDs, statuses, relations, links and path containment. |
| **L3 — Commands** | Off | Run explicitly authorized test and lint commands declared by the project. |
| **L4 — Capabilities** | Off | Compare declared capabilities against current verification of a Bootstrap-configured target. |

L3 first presents the exact command list and a fingerprint bound to the resolved target. An authorized execution checks the fingerprint and uses the same command snapshot for validation and execution. This reduces authorization drift, but it is **not a sandbox or authentication system**.

L4 treats missing evidence, invalid declarations, refuted claims and states declared above what is proven as errors. A higher proven state produces a warning that the declaration is outdated. Historical evidence is not automatically proof that a capability still works today.

### 3. FES Progress — continuity without reconstruction

Progress reads the declared hierarchy of missions, increments, tasks and subtasks in `PROJECT_STATE.md`, along with local Git information. It has summary, detail and focus views.

It is intentionally read-only. It does not invent task states or prove that every declared activity happened. It makes the recorded state visible, including approvals, blockers and dependencies.

### 4. FES Return — explicit handoff

Return consolidates a mission into a structured Markdown artifact: objective, deliveries, decisions, tests, evidence, limitations, next step and Git state.

The latest return is written locally to `.fes/return/latest.md`; durable evidence belongs in versioned project records. Known secret patterns are rejected, but this is not a substitute for reviewing sensitive content.

A human or orchestrator can use this artifact to resume a mission in a new session without relying solely on the preceding conversation.

## Capability maturity: declared vs. proven

An important distinction in FES is the difference between a mechanism that exists, one an agent can access, and one whose effectiveness has actually been demonstrated.

```mermaid
flowchart LR
    A[Absent] --> B[Proposed] --> C[Installed] --> D[Configured]
    D --> E[Accessible to agent] --> F[Operationally proven] --> G[Effectiveness evaluated]
```

The **declared state** is what the profile claims. The **proven state** is the highest state supported by validated, applicable evidence. **Current verification** records the checks attempted now. A check that was not run is not a failure, but it cannot raise the proven state.

The ladder is deliberately conservative: a generated file is not a demonstrated behavior, passing tests are not the same as a successful cross-agent handoff, and an operational mechanism is not proof of measurable effectiveness.

## Getting started

### Requirements

- Python 3.14 and Git.
- A recent pip with dependency-group support (`--group`).
- PyYAML for Doctor; pytest and Ruff for development checks.
- A coding agent for the interactive Bootstrap consultation. The examples use Bash and disposable Git repositories.

### Install and try the examples

```bash
# Clone the FES distribution
git clone https://github.com/sergiocardoso/fes.git
cd fes

python3.14 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --group dev

# Run the test suite
.venv/bin/pytest

# Exercise all four components on disposable repositories
bash examples/quickstart.sh
```

The example workflow exercises NEW, ADOPT, REVIEW, Doctor, Progress and Return. It is a deterministic demonstration, not a substitute for the human consultation or fresh-session evaluations.

### Apply FES to a real project

Start a coding-agent session with access to your FES checkout and the intended target repository. Give it the following instruction, adapting the two paths:

```text
Read <fes-checkout>/.agents/skills/fes-bootstrap/SKILL.md.
Apply the FES Bootstrap workflow to <target-repository>.
Begin with read-only diagnosis. Present the facts, mode and gaps.
Ask only questions that cannot be answered from the project.
Do not write files before I explicitly approve the previewed plan.
Record the verification results, including checks that were not run.
```

A project that already has instructions or decision records should be diagnosed rather than forced into NEW mode. ADOPT preserves existing artifacts; REVIEW is intended for a configured target. See the [step-by-step guide](docs/quickstart.md) for the full CLI sequence.

### Inspect a project directly

From the FES checkout, substitute your target's absolute path:

```bash
TARGET=/path/to/project
PY=.venv/bin/python

# Identify the adoption mode and inspect facts
$PY .agents/skills/fes-bootstrap/fes_bootstrap.py diagnose "$TARGET"

# Structure and coherence; no command execution by default
$PY .agents/skills/fes-doctor/doctor.py "$TARGET"

# Current capabilities of a Bootstrap-configured target (experimental)
$PY .agents/skills/fes-doctor/doctor.py "$TARGET" --capabilities

# Recover the declared current activity and next step
$PY .agents/skills/fes-progress/fes_progress.py "$TARGET" --view focus
```

For L3, review the presented commands and use `--commands` with the corresponding fingerprint only after explicitly approving them. Do not execute commands in untrusted repositories.

## What a project looks like with FES

An illustrative NEW instance (actual files depend on the approved plan):

```text
my-project/
├── AGENTS.md                 # Canonical entry for humans and agents
├── CLAUDE.md                 # Optional short vendor adapter
├── PROJECT_STATE.md          # Current state, progress and next step
├── docs/
│   ├── decisions/
│   │   ├── README.md         # Decision index
│   │   └── DEC-0001-...md    # Versioned architectural decision
│   ├── evidence/             # Approved plan and verification records
│   └── fes-profile.md        # Declared/proven capability profile
└── ...                       # Existing application code
```

ICE, SDD and EVAL documents can extend the knowledge model as needed. They are not all automatically generated by the v0.1 Bootstrap. Start with the smallest set of artifacts that the project needs.

## Developed using its own engineering principles

FES is also a case study in the engineering approach it advocates. Its first cycle was developed across seven increments, with specifications, evaluation scenarios, test-driven corrections and independent review.

| Evidence from the first cycle | Reported result |
|---|---|
| Automated tests in the validated release candidate | 383 passed locally |
| Deterministic examples | NEW, ADOPT, REVIEW, Doctor, Progress and Return exercised locally |
| Independent review | Three increments required changes; identified blockers were corrected test-first |
| Fresh-session discoverability evaluation (Q6) | Failed in three runs; the negative result remains documented |
| Cross-agent continuity and effectiveness | Not established |

The test count is a historical local validation result, not a live CI status or a measure of the methodology's effectiveness. The anonymized [evaluation report](docs/evaluation.md) documents the scope, failures and limitations.

This is a central principle of the project: **an engineering system that demands evidence from agents must apply the same standard to itself.**

## Scope, limitations and research direction

FES is deliberately released at an early experimental stage to make the engineering approach inspectable and invite reproducible feedback.

- Bootstrap NEW, ADOPT, REVIEW and Doctor L4 are experimental. Full homologation has not been reached.
- Claude Code is the agent exercised in conducted evaluations. Codex, OpenCode and other agents are intended integration targets, not verified compatibility claims.
- Fresh-session, second-session and different-agent checks (H5–H7) require assisted evaluation. The current tools do not independently establish those capabilities.
- REVIEW and L4 may not reconcile records created with earlier templates; template-version compatibility is a known limitation.
- ADOPT recognizes a closed set of equivalent mechanisms; reusing alternatives may fail Doctor L1's canonical filename checks.
- Python 3.14 is the validated runtime. Skills and generated artifacts use Portuguese keywords in v0.1, despite the bilingual README.
- Token savings, development speed, cross-agent portability and engineering quality improvements are research questions, not established outcomes.

Future evaluation should compare real project adoption against a baseline: time to resume work, context needed, correctness of recovered decisions, unauthorized changes, rework and the quality of handoffs. Contributions that improve the measurement of these outcomes are particularly valuable.

## Security and trust boundaries

FES is designed for explicit approval and local project inspection, not isolation. Bootstrap constrains its writes to the target and refuses paths that escape it; Doctor L3 can execute project code with the current user's permissions. Do not use L3 on untrusted repositories. Secret detection is heuristic, and local evidence should be reviewed before sharing it publicly.

See [SECURITY.md](SECURITY.md) for vulnerability reporting and the security model.

## Documentation and contributions

| Resource | What it covers |
|---|---|
| [Architecture](docs/architecture.md) | Components, contracts and verification levels |
| [Quickstart](docs/quickstart.md) | Practical command-by-command examples |
| [Evaluation](docs/evaluation.md) | Results, failed scenarios and known limitations |
| [Product decisions](docs/decisions/DEC-0001-product-decisions-v0-1.md) | Core architectural choices |
| [Contributing](CONTRIBUTING.md) | Development and contribution conventions |
| [Changelog](CHANGELOG.md) | Changes by version |

Feedback, reproducible bug reports and real adoption cases are welcome. Prefer small, testable contributions with clear evidence over broad changes that increase complexity without establishing value.

## About the author

**Created by Sérgio Cardoso — Senior Software Engineer | AI & Agentic Engineering**

FES is an independent Flokin project built to explore a question: how can we make AI-assisted software engineering more continuous, legible, accountable and verifiable as projects grow?

The work is open to inspection: the architectural choices are recorded in the [product decisions](docs/decisions/DEC-0001-product-decisions-v0-1.md), and the first cycle's seven increments, independent reviews and test results — including the failures — are summarized above and in the [evaluation report](docs/evaluation.md).

[Website](https://sergiocardoso.dev) · [GitHub](https://github.com/sergiocardoso) · [LinkedIn](https://www.linkedin.com/in/sergiocardososp/)

## License

FES is distributed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution.

<p align="center"><strong>Build with AI. Engineer for continuity. Verify with evidence.</strong></p>
