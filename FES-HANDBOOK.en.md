# Flokin Engineering System — Operations handbook

**Editorial candidate 0.2 · 14 December 2026 · English translation**
**Status: candidate for review and formal adoption.** This handbook does not change existing decisions or constitute a new published release of FES. It brings together the method already described by FES and proposes integrating Flokin practices currently documented separately. Proposals must be accepted and versioned before becoming normative.

> Agents are replaceable. Project knowledge must endure.

[Português (Brasil)](FES-HANDBOOK.md)

## Contents

1. [What FES is](#1-what-fes-is)
2. [Start here](#2-start-here)
3. [Sources, memory and state](#3-sources-memory-and-state)
4. [Engineering cycle](#4-engineering-cycle)
5. [Human and AI collaboration](#5-human-and-ai-collaboration)
6. [Prompt standard](#6-prompt-standard)
7. [Workflows and direction control](#7-workflows-and-direction-control)
8. [Tools](#8-tools)
9. [Complete example without AI](#9-complete-example-without-ai)
10. [Closing and resuming work](#10-closing-and-resuming-work)
11. [Maturity and evaluation](#11-maturity-and-evaluation)
12. [Glossary and references](#12-glossary-and-references)
13. [Engineering practices catalog](#13-engineering-practices-catalog)

## 1. What FES is

The Flokin Engineering System (FES) is a software engineering system guided by intent, versioned context, human accountability and evidence. It was designed for projects using agents, but its principles do not require AI.

It addresses the loss of continuity and verifiability: the person or agent arriving tomorrow should be able to understand why a change exists, what was decided, what works, what remains and the next safe action.

FES has three layers:

- **Method:** working rules, discovery, planning, execution, validation and continuity. A person can apply it.
- **Knowledge:** Markdown files, specifications, decisions, state, history and evidence preserved in Git.
- **Tools:** skills and deterministic scripts supporting adoption, verification, progress visualization and handoffs.

FES is not a coding agent, an LLM API, an external memory service or an automatic guarantee of quality. No keyword executes a workflow by itself. No document replaces testing, permissions or human judgment.

Principles:

1. Start with the problem, not an architecture.
2. Prove the smallest useful result before expanding.
3. Do not depend on private chat history.
4. Distinguish approved intent from observed behavior.
5. Use relevant context, not maximum context.
6. Sensitive decisions require actual authorization.
7. Claim only what evidence supports.
8. Close cycles and preserve even negative results.

## 2. Start here

If you have never used FES, you do not need to read every SDD, install tools or know the names of every practice.

### Manual path (without AI)

1. Choose a project and a bounded problem.
2. Read the rules, current state and relevant decisions.
3. Define a result someone can observe.
4. Record intent, boundaries and acceptance criteria.
5. Make the smallest sufficient change.
6. Check the result through tests or appropriate observation.
7. Record evidence and the next action.
8. Stop at the end of the authorized scope.

This is the minimum method. When choosing an engineering practice, use section 13; it is not a mandatory checklist of all methodologies. Fully preparing a FES instance with metadata and verifiers is a distinct step.

### Path with an agent

The human sets direction and accepts the contract. An optional advising AI helps reason, consult sources, challenge assumptions and prepare a mission. An executing agent works on the repository within the approved scope. The same person or tool may perform multiple roles, but self-assessment does not count as independent review.

To adopt the tools in a project, read section 8 and the official quickstart. Do not apply generic configuration over existing files.

## 3. Sources, memory and state

GitHub is the versioned reference for the published FES methodology. A local checkout represents a specific version that may contain unpublished work. The running environment may be on another version. Compare commit, environment and date before declaring contradictions.

In a Flokin project, Notion organizes strategy, portfolio, studies and links to repositories. It is not a parallel canonical copy of the technical FES method. Conversations and an AI's memory are aids, not authorities.

| Question | Where to look |
| --- | --- |
| How do I work in this repository? | AGENTS.md and more specific applicable instructions |
| Where are we and what comes next? | PROJECT_STATE.md |
| Why did we choose a solution? | docs/decisions/README.md and related decisions |
| What do we want to change, and why? | Mission ICE/intent |
| What behavior is required? | Accepted SDD/spec |
| How should it be implemented? | Corresponding plan |
| What was actually verified? | Executed tests, reports and evidence for the version |
| Does a capability work? | Profile, evidence and current verification |
| How do we hand over work? | Versioned state, evidence and handoff/Return |

Read AGENTS.md → PROJECT_STATE.md → relevant decisions → mission contract → necessary code and evidence. Do not read the entire repository indiscriminately. A human can follow the same order without an agent.

When determining current state, compare observed execution, code/configuration for that version and applicable evidence. When establishing the desired state, follow the approved intent and specification. A spec cannot prove that something already exists. Record discrepancies rather than silently choosing one account of the facts.

Illustrative instance structure, subject to the version and approved plan:

    project/
      AGENTS.md
      PROJECT_STATE.md
      docs/
        decisions/
          README.md
          DEC-0001-...md
        evidence/
        fes-profile.md
        ice/              # when relevant
        sdd/              # when relevant
        evals/            # when relevant

Reuse equivalent documents in existing projects. This structure does not imply that every file is mandatory or that Bootstrap creates them all. Never write credentials, private data or secrets into prompts, commits and reports; record only safe references.

## 4. Engineering cycle

| Stage | Question | Required result |
| --- | --- | --- |
| Discovery (ICE / intent) | What problem, context and result? | Mission contract and open questions |
| Specification (SDD) | What must the system do? | Behavior, boundaries and observable criteria |
| Plan | How should the current version change? | Files, sequence, dependencies and checks |
| Execution | What is the smallest change that fulfills the contract? | Implementation and feedback, with TDD when applicable |
| Evaluation | Does the result meet acceptance criteria? | Tests, observation, evidence and proportional review |
| Closing | What remains for the next session? | State, decisions, limitations and next action |

In FES, ICE stands for Investigação, Contexto e Escopo (Investigation, Context and Scope): the discovery document containing the mission contract and intent. IDSD (Intent-Driven Software Development) is a distinct, intent-centered approach, not an expansion of ICE. Intent is recorded in the ICE without creating a separate IDSD artifact. ICE and intent need not be duplicate documents. SDD and plan have different functions but can share a file. Has intent changed? Reevaluate the contract before dependent implementation. Is the contract unchanged and only the technique different? Update the plan.

### Rigor proportional to risk

- **Trivial:** small, reversible change without significant impact on data, security or contracts. Objective, boundaries, verification and a brief record.
- **Normal:** manageable behavior or feature change. Concise ICE, spec and plan, applicable checks and review.
- **Critical:** data, authentication, payments, availability, production, integrity or hard-to-reverse changes. Contract, contingency, review, evidence and explicit human gates.

Do not introduce documents, dependencies, parallel agents or tools that do not meet an actual need.

### Testing, evaluation and review

TDD guides development through tests: expected failure → minimum implementation → success → improvement when needed. EDD prepares scenarios, criteria and comparisons to study the behavior of agents, prompts, skills or configurations. Define the criteria before the experiment and preserve failures. Software tests do not automatically demonstrate agent effectiveness.

Choose checks that actually exercise the acceptance criteria. Distinguish PASS (executed with a favorable result), FAIL (executed and failed), NOT_RUN (not executed) and NOT_APPLICABLE (not applicable, with a reason). Independent verification uses separate context and evidence rather than treating the executor's opinion as independent approval. Review and publication requirements belong to each project's governance.

## 5. Human and AI collaboration

This section consolidates Flokin's conversation and mission practices as a proposed integration. It does not assume an automated integration.

### Roles

| Role | Responsibility |
| --- | --- |
| Human owner | Vision, priority, value, constraints, approvals and final judgment |
| Advising AI (optional) | Understand, critique, compare alternatives, establish the contract and prepare delegation |
| Executor (human or agent) | Read rules, implement within scope, verify and document |
| Independent verifier, when needed | Examine contract, diff and evidence in a separate context |

### From conversation to execution

1. Open the conversation with a mission, not a list of technologies. Provide the project, desired result and authorized sources.
2. The AI should understand and challenge assumptions; ask only for what is needed to proceed. Do not assume access to Notion, GitHub or history.
3. If there is a genuinely complex decision, conduct a Flokin Debate. For simple tasks, proceed directly.
4. Convert intent into a contract: deliverable, acceptance criteria, boundaries, risk, authorization and next action.
5. Select resources and a model proportionate to the work. A strong model can help structure a complex mission but should not be mandatory for every action. Interface selection depends on the operator; do not promise unmeasured savings or quality.
6. Generate a single execution prompt when delegating. Reference existing files rather than duplicating their contents.
7. The executor confirms context and authorization, executes, verifies and returns evidence.
8. The adviser assesses the return against the acceptance criteria without reinventing the contract. The owner accepts, requests a correction within scope or closes the mission.
9. Update the appropriate files. The next mission is a decision, not an automatic execution.

**One mission per conversation, not one conversation per stage.** When switching models, losing context or starting an independent mission, close or prepare a handoff. The summary must be readable even if the original chat is unavailable.

## 6. Prompt standard

A prompt is a delegation contract, not a replacement for documentation. The following standard is a proposed consolidation; adapt it to risk.

Before writing it, confirm:

- Is the intent clear? Is there an observable result?
- Which sources, version, paths and decisions actually matter?
- Which skills, commands and resources exist? Which require authorization?
- What is already covered by persistent instructions and should not be repeated?
- What will not be done? What cost, time or action limit applies when defined?
- Are acceptance criteria and checks concrete?
- Where will the return be recorded? What condition closes the mission?

### Execution template

```text
Mission: [project and specific objective]
Deliverable and acceptance: [verifiable result and conditions]
Context: [repository, known version/environment and relevant references]
Rules: read AGENTS.md, PROJECT_STATE.md and relevant documents.
Resources: [actual skills, tools and commands, if needed]
Scope: [authorized changes]; out of scope: [boundaries]
Verification: [applicable checks and expected evidence]
Return: [deliverables, decisions, results, limitations and next action]
Stop at the applicable human gate. Do not expand scope or costs.
```

This structure is adaptable: for a trivial task, a few lines suffice. Do not invent filenames, paths, tool capabilities or permissions. Clarify indispensable missing information before acting. Do not supply secret or excessive context; reference paths and sections. Suggest a model only for a reason (complexity, available capabilities, budget); never claim that the prompt controls routing.

### Advisory template

```text
I am working on [project]. The result I want is [result].
Consult [authorized sources] and identify the actual state.
Challenge my proposal, clarify material gaps and suggest the smallest mission.
If delegation is necessary, generate one observable, proportionate prompt.
Do not start implementation or incur costs without applicable authorization.
```

Generating a prompt is unnecessary for asking a question, making a human decision or performing a manual action. More prompts, documents or tokens are not indicators of progress.

## 7. Workflows and direction control

These practices have different maturity levels. Some are documented within the Flokin ecosystem but still need promotion and formal integration into public FES. Do not advertise commands as automated without implementation and evidence.

| Workflow | Use | Result |
| --- | --- | --- |
| Mission Protocol | Organize a mission (documented in Flokin) | Short contract, value slice, closure |
| Flokin Debate | Decide among meaningful alternatives (documented in Flokin) | Assessment, counterarguments and human decision |
| Anti-Piração | Avoid scope drift (publicly described principle) | Focus, minimum action, stop |
| Flokin Pausa | Consolidate, review and resume (documented in Flokin) | Recoverable state and next action |
| Model Routing | Match model/effort to need (Flokin guidance) | Proportionate selection, no guarantee of savings |
| Flokin Shield | Experimental sustainability proposal | Assess value, effort and whether continuing is worthwhile |
| Cognitive Persona Layer | Experimental proposal for cognitive perspectives | Controlled evaluation before adoption |

### Flokin Debate

Bound the question, facts, alternatives and round length. Invite only useful perspectives (one person can represent counterarguments on paper). In AI, perspectives are simulations, not actual experts consulted, market research or independent evidence. Challenge assumptions, costs, risks, opposing arguments and gaps. Finish with a provisional recommendation, the smallest experiment if needed and the owner's decision. Debate does not authorize implementation.

### Anti-Piração

At each relevant action, ask: what is the mission, what has been delivered, what remains for acceptance, and what is the smallest next action? The Mission Protocol suggests a structured silent checkpoint every three user prompts within a mission, earlier when scope grows or two investigations make no progress.

- ON TRACK: continue.
- NON-BLOCKING DEVIATION: record it if useful and authorized; return to the objective.
- REAL BLOCKER: present evidence, impact and the smallest safe correction.

Do not turn checkpoints into recursive audits.

### Flokin Pausa

Use when finishing a significant stage, accumulating deliverables, changing the main conversation or losing direction. Stop opening new workstreams and preserve the work. Review:

1. Scope, repository and authorization.
2. Local state, PRs, branches and work not yet preserved.
3. Documentation consistency and sources.
4. Technical health and valid evidence.
5. Deliverables, failures and discoveries.
6. Known economics, cost and effort.
7. Direction: continue, simplify, suspend or change.
8. Recoverable context and only one recommended next mission.

Pausa does not authorize commit, push, merge, removal, deploy, costs or production changes outside permissions. Pausa ends when the relevant state is clear and the next action can be decided, even when non-blocking items remain.

### Flokin Shield (proposal)

A week of commits does not prove a week of value. The idea is to limit investment before obtaining a demonstrably useful result, study demand before expanding, agree a budget with the owner and decide to continue, reduce, pivot or stop. No effectiveness has been demonstrated. Do not add ceremonies if Anti-Piração and Pausa already suffice.

## 8. Tools

In the public documentation consulted, v0.1.0-alpha is the intended version. Doctor, Progress and Return are integrated and tested according to published records; Bootstrap and Doctor L4 are experimental. Check the actual release state in the repository and version used.

| Tool | Purpose | Requires an LLM? |
| --- | --- | --- |
| FES Bootstrap | Diagnose, propose adoption and create approved missing artifacts | Script: no; official consultation is agent-led or can be studied manually |
| FES Doctor | Diagnose structure/consistency and, when enabled, commands/capabilities | No |
| FES Progress | Read-only overview of recorded state and Git | No |
| FES Return | Write a structured Markdown handoff | No; a human can write the content |

Bootstrap: NEW creates what is missing in a new project, ADOPT preserves existing files and proposes migration without executing it, REVIEW inspects a configured target read-only. Diagnose → consult → plan/preview → authorize → apply → verify → record. Preview and apply must match, including the date; on a discrepancy, create a new preview and get new approval. Do not invent a plan or execute on an unknown project.

### Installation and inspection

In the official public distribution checkout, follow the requirements of that version. Documented examples use Git, Python 3.14, pip with dependency groups and a virtual environment. Install dependencies only after deciding they are necessary; the manual method does not depend on them. In Bash, after preparing the environment as described in the README:

```bash
TARGET=/caminho/absoluto/do/projeto
PY=.venv/bin/python

# Diagnóstico somente leitura
"$PY" .agents/skills/fes-bootstrap/fes_bootstrap.py diagnose "$TARGET"

# Doctor padrão: L1 e L2
"$PY" .agents/skills/fes-doctor/doctor.py "$TARGET"

# Progresso declarado e próxima ação
"$PY" .agents/skills/fes-progress/fes_progress.py "$TARGET" --view focus
```

- L1: presence of structure. L2: metadata, states, relationships, links and containment.
- L3: commands under Testes/Lint in AGENTS.md, disabled by default. Inspect the commands and approve the corresponding fingerprint before execution. It is not a sandbox. Do not use it on an untrusted repository.
- L4: comparison of capabilities in a Bootstrap-configured target, experimental; do not enable it as universal proof.
- Progress does not prove the tasks it reads.
- Return writes .fes/return/latest.md; the body must contain Objetivo, Entregas, Decisões, Testes (a table with a Situação column), Evidências, Limitações and Próximo passo. These Portuguese field names are retained for compatibility (Objective, Deliverables, Decisions, Tests/Status, Evidence, Limitations and Next action). Secret detection is heuristic. Durable records belong in the repository according to policy, not just the latest file.

Use the quickstart for the relevant version's preview/apply/verify/record/Return syntax. The above commands come from public documentation; they were not executed for this draft.

## 9. Complete example without AI

The following example is instructional and separate from any real project. It shows the method; it does not simulate full instance adoption via Bootstrap.

**Mission EX-001:** standardize tag names in a Python utility by trimming leading and trailing whitespace and converting to lowercase.

**ICE:** identical tags become duplicates when entered with whitespace or uppercase letters. Deliver a pure function, without a database or external service. Trivial risk in this isolated example.

**SDD/acceptance:** string inputs. "  Azul " returns "azul"; "VERDE" returns "verde"; a whitespace-only string returns an empty string. Do not address persisted data, domain emojis, type validation, database duplication or the interface.

**Plan:** create a disposable directory, write the test before the function, run the test to observe the expected failure, implement the function and run it again. Do not install dependencies.

Manually create test_tags.py:

```python
import unittest
from tags import normalize

class TagsTest(unittest.TestCase):
    def test_trim_and_lower(self):
        self.assertEqual(normalize("  Azul "), "azul")

    def test_uppercase(self):
        self.assertEqual(normalize("VERDE"), "verde")

    def test_blank(self):
        self.assertEqual(normalize("   "), "")

if __name__ == "__main__":
    unittest.main()
```

Run python3 -m unittest -v. Before creating tags.py, the import fails; this demonstrates the absence of the module, not correctness of behavior. Now create tags.py:

```python
def normalize(value: str) -> str:
    return value.strip().lower()
```

Run python3 -m unittest -v again and observe whether all three tests pass. If they fail, fix them and rerun. Check the files you changed. The test is limited to the three criteria above; it does not prove the security of a real application.

Record the result in the mission's state and evidence, with the Python version, command, observed result and date. Example fields, **to be completed with actual execution**:

```markdown
# EX-001 — normalização de etiquetas
- Estado: [concluído/em validação/etc.]
- Objetivo: normalizar string de etiqueta.
- Aceite: [resultado observado de cada caso].
- Evidência: [comando, ambiente, saída efetiva].
- Fora do escopo: armazenamento e interface.
- Próximo passo: aguardar decisão sobre integração; não iniciar automaticamente.
```

These example fields mean State, Objective, Acceptance, Evidence, Out of scope and Next action; record actual values, not placeholders.

**Verification of the original draft:** on 14 December 2026, the two Python blocks above were extracted and executed in a temporary directory with Python 3.12.16 via unittest. Before implementation: expected import failure (exit 1). After implementation: three tests passed (exit 0). This validates only the instructional example; it does not validate FES installation, its scripts or the handbook's effectiveness for others.

Done. A person completed an entire mission without sending a prompt, activating a skill, paying for AI or accessing an LLM service. If you delegate the same work, use the section 6 template and the same acceptance conditions.

## 10. Closing and resuming work

Definition of Done: implemented within scope + verified with appropriate evidence + continuity recorded. Distinguish implemented, verified, PR opened, merged, published, validated in production and commercially validated.

Before closing:

- [ ] Objective and criteria actually met, or partial state made explicit.
- [ ] Files and decisions identified; conflicts recorded.
- [ ] Checks performed with environment, versions, results and limitations.
- [ ] Outstanding items and blockers visible; no unsupported claims.
- [ ] Knowledge recorded in an authorized destination without secrets.
- [ ] Single next action and human gate identified.

To resume, a human or agent reads AGENTS.md, PROJECT_STATE.md and the related mission/decisions/evidence. A concise handoff includes objective, deliverables, sources, boundaries, decisions, checks, open items and next action. If Notion is available, it can point to these records and contribute business context; it does not require access to the original chat.

Pausing, changing providers, running out of credits or losing access to a model should not erase knowledge. The methodology can continue manually.

## 11. Maturity and evaluation

Use the documented capability-state ladder: absent → proposed → installed → configured → accessible to the agent → proven operational → effectiveness evaluated. Each advancement requires corresponding evidence. Do not conflate declared status, proven status and current verification.

The consulted public version focuses Bootstrap on Memory Engineering. The first cycle recorded local tests and examples, but discovery evaluation in a new session did not attain full acceptance. Cross-agent continuity, measurable savings and methodology effectiveness remain to be demonstrated. See the version's report.

**Proposed acceptance criteria for this handbook:**

- A developer new to FES reads this file without AI and explains purpose, layers, sources of truth, cycle, risks, completion criteria and continuity mechanisms without consulting Flokin conversations.
- They complete the manual example and distinguish observed checks from what was not tested.
- A person finds on GitHub where to adopt, verify, contribute and consult limitations without navigating redundant documents.
- An agent using another tool, with authorized access to the same project version, recovers objective, decisions, state, evidence, outstanding items and next action without memory of the previous session. Record the task, sources, answers and discrepancies; do not assume the test passed.
- The handbook distinguishes existing tools, manual practices and experimental proposals, and contains no fabricated commands, acronyms or links. The catalog covers the 23 practices from the previous study and complementary discoveries without making all of them mandatory.
- Review and publication follow development and distribution governance; references, examples and Portuguese/English documentation remain consistent.

## 12. Glossary and references

| Term | Meaning in this approach |
| --- | --- |
| ICE | Investigação, Contexto e Escopo (Investigation, Context and Scope); discovery document containing the mission's intent |
| IDSD | Intent-Driven Software Development; distinct, intent-centered approach |
| SDD | Development driven by specifications of behavior and acceptance |
| TDD | Software test-driven development |
| EDD | Development driven by evaluation of agent behavior |
| Context Engineering | Make necessary context discoverable when needed |
| Memory Engineering | Preserve decisions, evidence and state beyond an agent's transient memory |
| Agent Legibility | Make evidence of actual software behavior available, as well as making its structure readable |
| PCD | Progressive Context Disclosure: load the essential base first, open details as needed |
| ASE | Agentic Software Engineering: organize humans, agents, context, tools, controls and evidence |
| BDD | Behavior-Driven Development: scenarios of observable behavior |
| DDD | Domain-Driven Design: domain-oriented modeling |
| Harness Engineering | Instructions, tools, controls, permissions and feedback surrounding the agent |
| Gate | Verifiable condition or approval separating authorized from unauthorized actions |
| Handoff | Explicit transfer of context to another person or session |
| Skill | Reusable procedure guiding an agent; not equivalent to a mandatory control |
| MVP | Smallest product capable of testing real value |

Public references consulted on 14 December 2026, on the main branch:

- [FES — Portuguese README](https://github.com/sergiocardoso/fes/blob/main/README.pt-BR.md)
- [AGENTS.md](https://github.com/sergiocardoso/fes/blob/main/AGENTS.md)
- [Component quickstart](https://github.com/sergiocardoso/fes/blob/main/docs/quickstart.md)
- [Architecture](https://github.com/sergiocardoso/fes/blob/main/docs/architecture.md)
- [Evaluation](https://github.com/sergiocardoso/fes/blob/main/docs/evaluation.md)
- [Contributing](https://github.com/sergiocardoso/fes/blob/main/CONTRIBUTING.md)
- [Security](https://github.com/sergiocardoso/fes/blob/main/SECURITY.md)

The integration proposals drew on internal practices Flokin Mission Protocol v1 (27 November 2026), Flokin Debate, Flokin Pausa v1 (29 November 2026), Flokin Shield (proposal dated 12 December 2026) and Operational Manifesto v2 (5 October 2026). Private records must not be published with the handbook. Acceptance of each practice into the public methodology must be recorded in GitHub.

## 13. Engineering practices catalog

This chapter consolidates, as an AI-independent reference, the 23 practices from Flokin's AI-Native study catalog of 29 November 2026, supplemented by December discoveries. It is not a list of mandatory stages. Choose only the practices that address the mission. The detailed internal catalog remains study material; formal adoption and technical FES states are defined on GitHub.

### Interpreting maturity

- **Method foundation:** principle or procedure described in public FES documentation; does not imply a dedicated implementation or proven effectiveness.
- **Implemented support:** a corresponding tool or artifact exists in the public records consulted; limitations and degree of proof are those in sections 8 and 11.
- **Complementary reference:** useful engineering practice present in the study catalog; adoption depends on the project. Do not claim a specific FES module exists.
- **Experimental proposal:** idea or technique whose integration and effectiveness need verification before promotion; no automatic authorization to execute, install or spend.

These editorial labels group the nature of practices and **do not replace** the capability-state ladder in section 11. In any project, separately declare the capability's state, what demonstrates it, its version and limits. Do not turn a conceptual description into operational status.

### 13.1. Quick selection

| Symptom or need | Smallest combination to consider |
| --- | --- |
| We are solving the wrong problem | IDSD/ICE + mission contract |
| Ambiguous requirement or behavior | SDD; BDD if a user journey is involved |
| Deterministic bug | TDD; Agent Legibility if runtime-dependent |
| Complex domain or ambiguous language | DDD + SDD |
| Product works technically but is not good | Agent Legibility + human evaluation; EDD when comparing variants |
| Agent cannot find context | Context Engineering + PCD + documentation architecture |
| Old errors and decisions recur | Memory Engineering + session continuity |
| Agent cannot execute or observe | Harness Engineering + Agent Legibility |
| Expensive or lengthy session without progress | Trajectory Evaluation + Anti-Piração; token savings if measurable |
| Many contradictory rules | Harness Debt Management + Context Engineering |
| Significant authorization or integrity risk | Containment + independent verification |
| Model/skill change promises better results | EDD + baseline; Model Routing if that is the decision |
| Truly independent tasks | Selective orchestration; do not parallelize by default |

### 13.2. Foundations — intent, specification and software

#### 01 — Agentic Software Engineering (ASE) / AI-Native Engineering

**Type and status:** emerging discipline; conceptual foundation of FES.

- **What and why:** organize engineering around people, agents, context, tools, permissions and evidence as parts of one system. Avoid isolated delegations without continuity or governance.
- **Use / avoid:** useful in projects with recurring assisted work; do not introduce an agent into a task a human can solve more easily.
- **Manual / with AI:** in human-only mode, an owner performs the cycle, preserves decisions and reviews deliverables. With AI, specify advisory, execution and evaluation roles and bound authority.
- **Verify:** compare accepted deliverables, time to acceptance, rework, interventions, violations and continuity. Code volume does not prove productivity.

#### 02 — SDD — Spec-Driven Development

**Type and status:** specification-driven development approach; method foundation. FES also uses SDD to name a Software Design Document, an artifact. Consult the applicable convention.

- **What and why:** transform intent into behavior, contracts, invariants and verifiable acceptance criteria; avoid implementing incompatible solutions.
- **Use / avoid:** before meaningful changes to behavior, interfaces or risk; do not create a long document for a trivial adjustment.
- **Manual / with AI:** write a proportionate specification, review cases and boundaries before implementation. With an agent, require a plan subordinate to the approved contract, not silent reinterpretation.
- **Verify:** map each requirement to a scenario/test/evidence and record gaps; spec approval does not mean functionality has been delivered.

#### 03 — IDSD — Intent-Driven Software Development and ICE

**Type and status:** intent-driven development (IDSD, evolving terminology); ICE is the Investigation, Context and Scope document adopted by FES; it records intent and is not synonymous with IDSD. Method foundation.

- **What and why:** understand the result, reason, context, expectations, alternatives and constraints before choosing a solution. "I want resumption to preserve decisions" is intent; installing a vector database is a technical hypothesis.
- **Use / avoid:** new ideas, direction changes, ambiguous requests; for clear tasks, record only what is necessary.
- **Manual / with AI:** interview the owner, record problem, out-of-scope items and success. AI can challenge assumptions against sources and ask only about unresolved matters.
- **Verify:** the owner recognizes the intent, criteria address the problem and material changes are explicit. Do not duplicate ICE and intent.

#### 04 — TDD — Test-Driven Development

**Type and status:** established practice; method foundation, with evidence of use and tests in the historical FES cycle.

- **What and why:** red → green → refactor. First a test showing behavior not yet satisfied; then minimum implementation and improvement while preserving the contract.
- **Use / avoid:** logic, regressions, invariants; do not force TDD into open research, text review or aesthetic quality. An infrastructure failure does not demonstrate the desired property.
- **Manual / with AI:** write the test, observe expected failure, implement, rerun tests and examine the diff. The agent records command, version and results without relaxing the test to get PASS.
- **Verify:** relevant initial failure, subsequent success, applicable regressions exercised and criteria covered. The suite demonstrates only the scenarios it covers.

#### 05 — BDD — Behavior-Driven Development

**Type and status:** established observable-behavior approach; complementary reference, not a confirmed FES module.

- **What and why:** align business, implementation and tests with scenarios in behavioral language. Given an authorized user, when opening an empty calendar, then observe a no-events message.
- **Use / avoid:** journeys, business rules and interface states; do not break every internal detail into redundant scenarios.
- **Manual / with AI:** owner and developer describe Given/When/Then. The agent derives applicable tests without inventing requirements or requiring a specific tool.
- **Verify:** reproducible scenario, observed result traceable to the need; do not confuse scenario text with execution.

#### 06 — DDD — Domain-Driven Design

**Type and status:** established domain-modeling approach; complementary reference.

- **What and why:** model concepts, language, rules and business boundaries according to the domain, avoiding generic abstractions that obscure responsibilities.
- **Use / avoid:** complex domains, relevant entities and invariants; a simple CRUD application does not need elaborate architecture.
- **Manual / with AI:** discuss concepts and examples with owners, record useful language and boundaries. The agent uses that vocabulary and contracts to implement; it does not invent a model based solely on names.
- **Verify:** domain-validated rules and examples, exercised invariants and understandable responsibilities. Number of layers is not a merit metric.

### 13.3. Context, harness, skills and evidence

#### 07 — Context Engineering

**Type and status:** discipline; method foundation, without a demonstrated full automatic optimization suite.

- **What and why:** decide which rules, facts, decisions, tools and evidence are available now, based on authority, relevance, recency, completeness, cost and privacy. Context is not synonymous with prompt.
- **Use / avoid:** large repositories, multiple sessions, conflicting contracts; directly supply the few facts needed in a simple task. Do not install RAG or a vector database by default.
- **Manual / with AI:** read mission, state and index; open relevant sources, confirm version, resolve conflicts and note gaps. The agent loads context on demand, preserves mandatory rules and distinguishes authorized instructions from external data.
- **Verify:** the executor finds correct information without fabricating facts, omitting requirements or rereading unnecessarily. Measure context errors, discovery time and real tokens when available. See also 18 and 13.6.

#### 08 — Harness Engineering

**Type and status:** discipline; method foundation, with partial support from implemented scripts and skills.

- **What and why:** design the execution environment: tools, input/output, dependencies, permissions, feedback, validation, gates and recovery. It is not merely a prompt or framework.
- **Use / avoid:** recurring commands, test execution, artifact production, tool failures or authorization; do not build a generic harness for a simple read.
- **Manual / with AI:** check dependencies and authorized environment, document actual command and input/output contract, exercise success/failure and record evidence. The agent uses canonical tools and real limits; critical controls depend on permissions/CI, not just text.
- **Verify:** commands work in the identified environment, failures are visible, denied actions are actually prevented where the control applies. Doctor L3 is not a sandbox. Measure time, failures, interventions and recovery.

#### 09 — Agent Skills — Reusable skills

**Type and status:** pattern for packaging procedures; implemented support in FES skills, without universal proof of discovery or compliance.

- **What and why:** specify a reusable skill's purpose, triggers, inputs, procedure, boundaries, references, return and verification.
- **Use / avoid:** recurring specialized work, such as instance diagnosis; do not create a skill for every command or duplicate global rules.
- **Manual / with AI:** a person reads and applies the procedure as a checklist; an agent discovers it through its description, loads the relevant skill and follows canonical files. Record lack of capability or access.
- **Verify:** correct selection in positive and negative cases, output meeting the contract, boundaries preserved. Use EDD for behavioral changes; instructions do not demonstrate enforcement.

#### 10 — EDD — Eval-Driven Development

**Type and status:** evaluation-guided development, a consolidating practice; method foundation, with historical evaluations and preserved negative results. General effectiveness has not been demonstrated.

- **What and why:** evaluate whether a change to the system, agent, model, prompt, skill, memory or harness improves capabilities or prevents regressions. One successful output does not prove improvement.
- **Use / avoid:** significant variability, comparison of variants, model changes, semantic quality and method regressions; a deterministic fix may require only TDD.
- **Manual / with AI:** define decision and hypothesis; freeze baseline, representative cases and criteria before execution; include common cases, boundaries and earlier failures; measure variants under comparable conditions. Humans can blindly assess artifacts. AI judges are optional, require calibration and cannot approve themselves.
- **Verify:** use critical gates, deterministic graders, human or semantic rubrics, quality and cost metrics. Record attempts, versions, inputs, configuration, positive and negative outcomes, uncertainty and decision. If data is missing, the result is inconclusive; a small sample does not prove generalization.
- **Example:** compare two instructions for a script-generation task in a few fixed cases; keep criteria for utility, clarity, visual feasibility, time and effort. Adopt a variant only if it meets gates and demonstrates benefit. Do not change criteria after seeing outputs. No additional cost without approval.

#### 11 — Independent Verification

**Type and status:** quality practice; method foundation, exercised historically in FES increments with caveats.

- **What and why:** the executor is not the only entity that verifies; review uses contract, diff, artifacts and evidence, avoiding reliance on the author's narrative.
- **Use / avoid:** significant risk, critical decisions, important delivery, evaluation of a new capability; review proportionately, without convening multiple agents for simple tasks.
- **Manual / with AI:** an independent reviewer examines the same version, reproduces relevant checks and presents demonstrable defects. A separate AI verifier session receives criteria and sources, not executor conclusions; it does not replace human authority.
- **Verify:** findings with location, severity, evidence and impact; record false positives and remaining risks. Context independence does not guarantee absence of correlated errors.

#### 12 — Trajectory Evaluation

**Type and status:** emerging practice; complementary reference linked to Anti-Piração.

- **What and why:** assess how the work reached the outcome; a deliverable may pass despite unauthorized changes, repeated searches, excessive cost or unnecessary steps.
- **Use / avoid:** long sessions, recurring rework, harness comparisons; do not require detailed telemetry for a trivial task or collect private reasoning.
- **Manual / with AI:** record necessary observable events, scope changes, commands, errors, recovery and evidence. The agent uses checkpoints when two investigations make no progress. Do not build monitoring alongside the delivery.
- **Verify:** deviations, attempts without progress, time to outcome, omitted checks and interventions. Fewer steps do not automatically mean better quality.

#### 13 — Harness Debt Management

**Type and status:** descriptive maintenance practice; complementary reference.

- **What and why:** review rules, skills, adapters, gates and tools that have become redundant, obsolete or contradictory.
- **Use / avoid:** lengthy instructions, tool updates, recurring failures; do not remove security policy merely because no recent failure occurred.
- **Manual / with AI:** inventory only the portion causing friction; classify keep, review or removal candidate; link to the failure and rule that motivated it. The agent proposes a diff and comparison without changing accepted governance on its own.
- **Verify:** compare coverage, conflicts, context cost and violations before/after; preserve history and rollback. Do not create new rituals to combat rituals.

#### 14 — Mission Contracts

**Type and status:** artifact/practice; foundation of intent and scope in FES, integrated into the Mission Protocol proposal in section 7.

- **What and why:** a short agreement defining objective, observable deliverable, boundaries, authorization, resources, criteria and stopping condition.
- **Use / avoid:** work involving decisions, execution or delegation; a direct question does not require a new formal mission.
- **Manual / with AI:** write purpose, allowed change, out-of-scope items and verification before acting. Adviser prepares contract and prompt; executor reports against the same mission; owner decides material changes.
- **Verify:** outcome checked against the contract, no unauthorized material change, actual state and next action recorded. A non-blocking deviation is an open item, not a new mission.

#### 15 — Agent Legibility — Agent-readable observability

**Type and status:** architectural practice described by FES; specific tools depend on the project. No universal proof of observability exists.

- **What and why:** make actual software behavior observable to its operators, human or agent. Code and documents reveal structure; execution, interface, logs, metrics and artifacts demonstrate actual properties. Complements knowledge legibility (practice 17).
- **Use / avoid:** UI, integration, debugging, video/audio, performance or journeys; a unit test may suffice for a pure function. Do not grant production access merely for visibility.
- **Manual / with AI:** choose the property to observe, authorized environment and minimum tool; reproduce the case, capture output with origin/version and compare against acceptance. An agent can use a browser, test, log or artifact inspection if access is demonstrated; otherwise it states the limitation.
- **Verify:** evidence actually addresses the requirement; distinguish observed, inferred and not observed. A decoded MP4 proves limited technical integrity, not artistic quality; an isolated screenshot does not demonstrate an entire journey.

#### 16 — Memory Engineering

**Type and status:** discipline; central foundation and the only paradigm module of Bootstrap v0.1 described publicly; implemented at an experimental stage, without full acceptance or proven portability.

- **What and why:** design capture, classification, validation, consolidation, retrieval and review of persistent knowledge. Accumulate valid learning without perpetuating error. Context Engineering selects what is needed now; Memory Engineering governs what endures.
- **Use / avoid:** multiple sessions, decisions, research, recurring failures, resumption. Do not turn every hypothesis into a rule, store secrets or replicate unauthorized memory.
- **Manual / with AI:** distinguish observed event, hypothesis, proposal, accepted decision and evidenced learning. Link source, version, scope, status and relationship to previous decisions; preserve negative results and supersessions. Record in the appropriate state, decision or evidence. The agent retrieves from canonical sources, not private memory.
- **Verify:** a new operator, without the previous chat, locates intent, current decisions, evidence and next action without inventing facts. Check contradictions, retrieval, recurrent errors and time. Bootstrap/Doctor provide partial support; H5–H7 require assisted evaluation and do not automatically demonstrate continuity between agents.
- **Rule:** runtime truth is not memory. A historical test does not demonstrate current execution; review when version or contract changes.

### 13.4. Complementary practices and boundaries

#### 17 — Repository Knowledge Architecture

**Type and status:** organization approach; method foundation, with versioned artifacts and Doctor structural checks.

- **What and why:** organize documents as a navigable map of purpose, rules, state, contracts, decisions and evidence, with references and authorship.
- **Use / avoid:** long-running projects, multiple people/agents; do not build a graph, vector index or complex documentation tree if links and direct search suffice.
- **Manual / with AI:** start with README/AGENTS and state; follow IDs and links to current documents. The agent consults only the relevant chain. A graph can help discover relationships but is not authoritative.
- **Verify:** navigation in a new checkout, valid links and IDs, current decision found, historical material identified. Automation detects structure, not complete semantic truth.

#### 18 — Progressive Context Disclosure (PCD)

**Type and status:** progressive loading pattern; aligned with the public principle of progressive discovery, without proven context-routing automation.

- **What and why:** mandatory context and short map first; then skill descriptions, details and references on demand. Avoid diluting important rules in indiscriminate context.
- **Use / avoid:** many skills and domains; for small projects, reading directly may be better. Do not summarize away or hide critical requirements.
- **Manual / with AI:** read the index and base; choose the relevant procedure; open details and cross-cutting dependencies according to a concrete question. The agent discovers skills, rules and tools via actual descriptions. On fallback, consult the original.
- **Verify:** correct selection, preserved mandatory requirements, omissions and excessive reading. Measure quality and cost together, not only saved tokens.

#### 19 — Containment-First Autonomy

**Type and status:** architecture and security pattern; aligned with human governance and permissions, without claiming a generic sandbox module.

- **What and why:** limit potential harm through environment, scope and permissions to enable safe autonomy within those boundaries.
- **Use / avoid:** agents with file, execution, integration or data-changing access; do not confuse a Markdown rule, worktree or fingerprint with security isolation.
- **Manual / with AI:** separate environments, use least-privilege credentials and permissions, approve sensitive actions and monitor effects. The agent acts only in the permitted environment, does not bypass controls or assume deploy/merge authorization.
- **Verify:** exercise permitted and denied cases in an authorized disposable environment; confirm actual reach of CI, branch protection and controls. N/D (unavailable) if not observed.

#### 20 — Long-running Continuity

**Type and status:** operational practice; method foundation, with state, Progress and Return implemented. Cross-agent independence has not been demonstrated.

- **What and why:** preserve the mission across chat, tool, operator or context-window changes and interruptions.
- **Use / avoid:** significant cycles, pauses, operator changes; do not transcribe entire conversations or open a chat for each microstep.
- **Manual / with AI:** update state and decisions, prepare a handoff with version, acceptance, evidence, boundaries, outstanding items and next action. The new operator reads documentation, checks conflicts and respects the human gate. An agent can consume FES Return when available.
- **Verify:** test resumption with a session or person without history, comparing answers against the frozen source. Measure errors, time and rework; do not use the operator's own report as independent proof.

#### 21 — Selective Multi-Agent Orchestration

**Type and status:** emerging architectural pattern; complementary reference, not a proven FES orchestration runtime.

- **What and why:** divide tasks only when independence, result contracts and verifiable integration exist. Specialization does not imply multiple active entities.
- **Use / avoid:** truly independent analyses, separate review, tasks with verifiable isolation; avoid parallel agents in conflicting files/decisions or when a single person can solve the task better.
- **Manual / with AI:** distribute work with individual responsibility and explicit dependencies; consolidate and verify. Agents, if authorized, receive minimally relevant context, non-conflicting write scope, budget and standardized return.
- **Verify:** integrated quality, conflicts, correlated errors, total cost and time to acceptance, compared with the simpler path. Do not assume independence or acceleration.

#### 22 — AI-Assisted Formal Verification

**Type and status:** mathematical verification is an established discipline; agent assistance is emerging. Complementary reference, not a proven FES capability.

- **What and why:** formalize a property and seek proof or verify a model with suitable tools; useful when example-based tests cannot satisfy the required assurance.
- **Use / avoid:** critical invariants, modelable domain and justifiable cost; do not introduce a prover/model checker for ordinary changes or confuse broad testing with formal proof.
- **Manual / with AI:** a human defines properties, assumptions and model; runs the verifier and reviews correspondence to software. AI may help formulate properties and interpret counterexamples; it does not replace verification or approval.
- **Verify:** tool result, assumptions, formalized property, model boundaries and relation to actual software version. Proof about an incorrect model does not guarantee the product.

#### 23 — Agent-scale Source Control

**Type and status:** emerging operational practice; research reference, without a proven FES scaling bottleneck.

- **What and why:** preserve history, isolation and integration when many simultaneous changes pressure Git, review and CI.
- **Use / avoid:** only when measured branch, queue, conflict and integration bottlenecks exist; conventional Git and PRs often suffice.
- **Manual / with AI:** keep changes small, bases clear, PRs reviewable and worktrees when useful. Agents operate within permissions and never integrate or publish merely because a diff is finished.
- **Verify:** queue time, conflicts, review time, rework, history integrity and checks on the integrated version. Do not force push or lower protection to produce a better metric.

### 13.5. Project adoption worksheet

The catalog answers what to choose; a short worksheet answers how the practice works in that actual project. Reuse existing files and profiles. Do not create 23 documents or implement every practice.

| Field | Illustrative answer |
| --- | --- |
| Practice and need | Memory Engineering: do not repeat already rejected decisions |
| What and how | Record decision and negative result with source/version |
| Where | Existing decision/evidence index and files |
| When | Change in understanding or meaningful closing |
| Who | Executor records; owner approves decision according to applicable rule |
| Retrieval | Read state and follow decision ID/link |
| Verification | Another session identifies decision and rationale without original chat |
| Boundaries and stop condition | Do not record secrets or expand scope; report lack of access |
| Capability state | Declared/proven; evidence reference and current verification |

Completing this worksheet is not authorization to act, does not prove installation and does not elevate maturity status.

### 13.6. Complementary discoveries — context and economics

The techniques below complement Context Engineering, Memory Engineering and Harness Engineering. They are not new mandatory paradigms. FES-CONTEXT-001 research of 9 December 2026 proposed a controlled comparison; the record consulted indicates that the SPIKE was neither authorized nor executed. There is no validated economic gain or mandatory Shunt/RTK integration.

| Technique | Problem and when to choose (or avoid) | Manual / AI application | How to verify / status |
| --- | --- | --- | --- |
| Context Pollution | History, discarded hypotheses and contradictory instructions dilute the mission; do not treat text volume as the only problem. | Manual: classify facts, proposals, decisions and obsolete material. AI: load current state and relevant sources; discard irrelevant content, never critical requirements. | Measure contradictions, omitted requirements, drift and resumption; risk to control, not a FES tool. |
| Mandatory Context | Rules, authorization, security, critical contracts and acceptance cannot be omitted; do not turn the base into all documentation. | Manual: minimum checklist and original references. AI: read before acting, retrieve details on demand; do not automatically summarize away invariants or boundaries. | Each essential item included/retrievable and correctly applied, omission cases detected; selection rule aligned with FES, no autonomous module. |
| Prompt Engineering | Ambiguous delegation; avoid lengthy prompts that repeat persistent instructions. | Manual: state a readable work contract. AI: follow section 6 standard and reference existing files, criteria, authorization and stopping condition. | Fewer clarifications and less rework without losing requirements; proposed operational standard. |
| Context Routing / Smart Context | Too much or too little domain context; avoid infrastructure when an index suffices. | Manual: rules and state → index → relevant sources → original when a gap exists. AI: select context by mission and risk, with fallback; use authorized sources only. | Retrieval accuracy, preservation of mandatory context, cost and failures; proposed improvement to PCD principle, not a new module. |
| Smart Read | Long files or scattered queries; do not use excerpts to ignore critical contracts, concurrency, security, migrations or difficult bugs. | Manual: search by symbols, sections, lines and references; read entire file when necessary. AI: deterministic extraction, excerpts with path/version and fallback to source; use a worker only if authorized and necessary. | Retrieval of facts and source/test relationships, traceability, no critical losses; evaluation candidate, not an accepted capability. |
| Smart Output | Voluminous command output; never hide warnings, failures, exit status or necessary evidence. | Manual: inspect summary and original output when relevant. AI: explicit filters preserving status, errors and raw-output recovery; do not repeat a command with side effects to recover a log. | Golden outputs, exit codes, stdout/stderr, truncation and recovery without reexecution; evaluation candidate (RTK OSS, no installation assumed). |
| Smart Cache | Measured repetition of extraction/reading; do not use cache as authority or share sensitive data. | Manual: reuse a result identified by version/hash and revalidate on change. AI: if authorized, deterministic cache with version, dependency, policy, isolation and invalidation keys. | Demonstrate hits and invalidation, absence of stale data or leakage; deferred proposal until repetition justifies it. |
| Smart Write | Reduce duplication or unnecessary writing; do not delegate critical contracts without review or write directly without checking the target. | Manual: edit only what is necessary, reuse template, inspect diff. AI: references and template first; if delegating, use temporary target, diff, schema, tests and human gate. | Diff scope, integrity, tests and review; deferred proposal, automatic writing not approved. |
| Token Economics | Growing consumption without quality gain; do not optimize a counter at the expense of acceptance or security. | Manual: record time, effort, observed cost and accepted deliverables. AI: measure input/output/cache/reasoning when exposed, calls, retries, human review and time to acceptance; distinguish estimates from actual consumption. | Total cost per accepted mission (including attempts and review; no division by zero), quality and critical losses. Unavailable for missing telemetry. No demonstrated FES savings. |
| Model Routing | Tasks of different complexity require different capabilities and budgets; do not always pick the most expensive or cheapest model. | Manual: choose a competent owner; when using AI, choose proportionate class/model. Strong advising AI can formulate a complex mission and recommend an executor, but actual selection belongs to the operator and tool. | Compare quality, cost, latency and rework under equivalent gates. Internal guidance of 4 December; integration and savings not proven. |
| Grill with Docs | Ambiguous assumption, scope or contract; do not conduct an interrogation if sources already answer. | Manual: challenge hypothesis against current contract, code and decision; resolve only material gaps. AI: use the relevant skill if available, or ask grounded questions without claiming a skill was executed. | Consistent scope and decisions, material issues resolved or bounded, no new recursive investigations; complementary technique, not a mandatory gate. |

**Proposed minimum economics protocol:** freeze cases and baseline, compare native tools with isolated alternatives, maintain equivalent conditions, verify preservation of facts and critical errors before comparing tokens, cost and latency. Never buy credits, install a proxy, send code to third parties or change controls without authorization. If comparable telemetry is absent, economic evaluation is inconclusive.

The Smart techniques are not five implemented FES modules. Shunt and RTK are investigated references, not approved dependencies. Before any integration, verify licenses, version, security, host contract, privacy and marginal benefit. Do not reuse third-party published percentages as your own metric.

### 13.7. Experimental workflows and validation

Section 7 explains the documented operational workflows and their stopping conditions. The catalog does not create another duplicate ritual.

| Proposal | Manual / with AI | Learning criterion / status |
| --- | --- | --- |
| Cognitive Persona Layer (CPL) | A person can adopt product, engineering and evidence lenses to challenge a decision. With AI, experiment with explicit operational cognitive criteria in existing roles, without biographies, fictitious authority or mandatory character names. Do not use for a trivial decision. | Compare A: original Debate, B: lenses with mnemonic reference, C: the same lenses without reference. Freeze criteria and context; separate verifier, disqualifying critical failures, recorded cost and quality. FES-CPL-001 proposed 12 December; no execution approval or demonstrated effectiveness in the consulted record. |
| Flokin Shield | In a short review, compare observable deliverable, effort, value and feedback; decide whether to continue, reduce, pivot or stop. AI helps challenge evidence and avoid opening workstreams. Do not apply an extra ritual if Pausa and Anti-Piração suffice. | Assess time to useful value, unauthorized expansion, sustainable effort and external utility distinct from tests/commits. Pilot proposed 12 December, not incorporated into the core as a proven capability. |

### 13.8. Catalog completion criteria

The aim is to select practices that help complete a mission, not maximize the number of methodologies. A normal software change may use proportionate ICE/SDD, TDD and a continuity record without complex EDD, personas, cache, graphs or multiple agents. Changing an agent or harness may require EDD; a visual investigation may require Agent Legibility; resumption requires current sources and memory.

Before publishing the handbook, check all 23 original names, the complementary discoveries, actual states on GitHub, the manual path, distinctions between principles and tools, and use of every practice with and without AI. A newcomer should be able to choose the smallest suitable combination and explain how to verify the result. Human evaluation in a new context remains pending until actually executed.

**Editorial traceability:** 2026 Reference Catalog (23 guides, revision of 29 November and worksheet of 1 December), guides to Context Engineering, Harness Engineering, Agent Legibility, Memory Engineering, PCD and EDD, FES guidance consulted in Notion, FES-CONTEXT-001 and FES-CPL-001 debates and public documentation referenced in section 12. Internal records were consulted to retrieve concepts and proposals; the writing synthesizes their contents, does not replicate private information or declare formal integration. The catalog does not replace versioned decisions on GitHub.

---

**Proposed editorial rule for adoption:** this handbook is the candidate human entry point, readable offline, for the corresponding version. README describes the product and directs readers to the handbook; AGENTS.md guides agents and humans within the repository; technical references preserve contracts and details. A change affecting the procedure must update the handbook or declare its contents still valid. The handbook does not maintain a competing copy of volatile states, decisions or evidence for individual projects.
