# Architecture

FES (Flokin Engineering System) gives agent-driven software projects a
memory that any agent or person can recover, with capabilities stated only as
far as evidence proves them. It is a set of skills in `.agents/skills/`, each
a `SKILL.md` (instructions for the agent) plus a script.

| Component | What it does | Script |
|---|---|---|
| FES Bootstrap | Configures FES in a repository as a consultant: NEW (new project), ADOPT (existing project, never changing its files), REVIEW (already configured, read-only) | `fes-bootstrap/fes_bootstrap.py` |
| FES Doctor | Diagnoses an FES instance: L1 structure, L2 coherence, L3 declared commands, L4 capabilities | `fes-doctor/doctor.py` |
| FES Progress | Read-only progress view of `PROJECT_STATE.md` and local Git | `fes-progress/fes_progress.py` |
| FES Return | Writes a single structured return to `.fes/return/latest.md`, blocking probable secrets | `fes-return/fes_return.py` |

Skill instructions and generated artifacts use Portuguese keywords in v0.1.

## Minimal instance

`AGENTS.md` (neutral entry), `PROJECT_STATE.md` (state, progress, next step)
and `docs/decisions/README.md` (decision index). Identified documents (DEC,
ICE, SDD, EVAL) carry YAML front matter with relations.

## FES Bootstrap

Steps B0–B6: identify, diagnose (read-only), consult (questions P1–P6, one at
a time, with "I don't know" protocol), plan and approval, apply, verify,
record.

- `diagnose` reports facts and a `mode`: `NEW`, `ADOPT` or `REVIEW`; it stops
  on a dirty tree, missing write permission, Git refusal or an artifact that
  resolves outside the target.
- `preview` binds the plan to the target commit and to the SHA-256 of every
  operation; `apply` refuses anything else and creates only missing files,
  all or nothing.
- ADOPT reuses existing state, decisions (`docs/decisions`, ADR folders,
  `.adr-dir`) and instructions, creates only what is missing and writes a
  migration proposal that is never executed.
- `verify` runs checks H1–H8 of the Memory Engineering module; `record`
  writes the profile and the evidence report after reconciling the list of
  created files and checking every created and preexisting file.
- `review` is strictly read-only: created files unchanged, changed (legitimate
  evolution, not a failure) or missing; deferred decisions; current
  verification; declared versus proven comparison; gaps.

### Memory Engineering module

Capabilities C1–C6 (decisions in the right place, recovery on entry,
continuity, coherence, source governance, validity) and checks H1–H8. H5–H7
(fresh session, second session, different agent) need assisted execution and
never raise a state in v0.1.

## FES Doctor

| Level | Default | What it checks |
|---|---|---|
| L1 | on | required artifacts exist |
| L2 | on | metadata, IDs, statuses, relations, links, containment |
| L3 | off | `Testes`/`Lint` commands of `AGENTS.md` section `## Comandos` |
| L4 | off | capabilities of a Bootstrap-configured target |

- **L3** without authorization reports `not_run` and lists the exact commands
  plus a fingerprint (SHA-256 of the resolved target and the command list).
  `--commands <fingerprint>` runs them only if the fingerprint still matches,
  from a single read of `AGENTS.md`; no shell; shell operators and `install`
  are refused; 600 s timeout; output discarded. These protections reduce
  risk; they do not sandbox: commands run with the user's permissions.
- **L4** (`--capabilities`) runs the current verification (distinct from the
  initial homologation) and compares it with the profile: missing evidence,
  refuting verification, declared above proven and unreadable declared state
  are errors; proven above declared is a warning; the profile is never
  changed.

Output: one JSON result (`--format json`) or a derived Markdown report; exit
0 without errors, 1 with errors, 2 on internal failure.

## FES Progress

Items in `PROJECT_STATE.md`, section `## Andamento`, two spaces per level:
`- <ID> <title> · <state>[ · fase: ][ · depende: ][ · motivo: ][ · ref: ][ · atual]`.
States: `concluído`, `em andamento`, `pendente`, `bloqueado`, `aguardando
aprovação`. The next step comes from the `Próximo passo:` paragraph.

## Security notes

- The Bootstrap writes only inside the target and never follows links out
  of it; the Doctor is read-only except L3, which executes project commands.
- Secret detection is pattern-based (known token formats); it is not a
  guarantee.
