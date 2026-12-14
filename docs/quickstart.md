# Quickstart

For the complete human workflow, including a no-AI example and the practice
catalog, start with the [FES Handbook (English)](../FES-HANDBOOK.en.md) or
[Português (Brasil)](../FES-HANDBOOK.md).
This page is the executable command reference.

All commands below are run by [`examples/quickstart.sh`](../examples/quickstart.sh)
on throwaway repositories, so they stay real and reproducible (CI runs the
script too). Paths are relative to the FES repository; `PY` is
`.venv/bin/python`.

In real use the Bootstrap is **conducted by an agent** that follows
`.agents/skills/fes-bootstrap/SKILL.md`: it diagnoses, asks you questions P1–P6
one at a time (with recommendations and an "I don't know" protocol) and builds
the plan. Here your answers come from [`examples/plan-new.json`](../examples/plan-new.json)
and [`examples/plan-adopt.json`](../examples/plan-adopt.json).

## NEW — configure a new repository

```sh
BOOT=.agents/skills/fes-bootstrap/fes_bootstrap.py
git init demo
$PY $BOOT diagnose demo                                   # read-only facts, mode NEW
$PY $BOOT preview demo --plan examples/plan-new.json      # target commit + SHA-256 of each file
# merge the preview output ("target", "operations") into the plan you approve
$PY $BOOT apply demo --plan approved.json                 # creates only missing files, all or nothing
$PY $BOOT verify demo --agent "your agent" > results.json # checks H1–H8
$PY $BOOT record demo --results results.json              # profile, evidence report, final state
```

`preview` and `apply` must use the same date (`--today`); any change to the
plan, the target or the date needs a new preview and a new approval.

## ADOPT — adopt FES in an existing project

Same steps with `"mode": "ADOPT"` in the plan. Existing files (for example a
`CLAUDE.md`) are never changed: FES creates only what is missing and writes a
migration proposal in `docs/evidence/` that it never executes.

## REVIEW — check a configured project (read-only)

```sh
$PY $BOOT review demo
```

Reports created files as unchanged, changed (legitimate evolution) or missing,
deferred decisions, the current verification and the declared versus proven
comparison. It writes nothing.

## FES Doctor

```sh
DOCTOR=.agents/skills/fes-doctor/doctor.py
$PY $DOCTOR demo                       # L1–L2, Markdown report
$PY $DOCTOR demo --format json         # same result as JSON
$PY $DOCTOR demo --capabilities        # + L4 on a Bootstrap-configured target
```

L3 runs the `Testes` and `Lint` commands of the target's `AGENTS.md` (section
`## Comandos`). Without authorization it only lists them with a fingerprint:

```sh
$PY $DOCTOR demo --format json         # levels.L3.reason ends with: --commands <fingerprint>
$PY $DOCTOR demo --commands <fingerprint>
```

If the commands change after you saw them, nothing runs and a new
authorization is required. L3 is not a sandbox: use it only on repositories
you trust.

## FES Progress

```sh
$PY .agents/skills/fes-progress/fes_progress.py demo --view summary   # or detail, focus
```

## FES Return

```sh
$PY .agents/skills/fes-return/fes_return.py write demo --mission M1 --increment 1 \
  --agent "your agent" < body.md
```

The body needs the sections `## Objetivo`, `## Entregas`, `## Decisões`,
`## Testes` (a table with a `Situação` column), `## Evidências`,
`## Limitações` and `## Próximo passo`; see the script for a full example.
The return is written to `demo/.fes/return/latest.md`; probable secrets are
refused.
