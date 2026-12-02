#!/usr/bin/env bash
# FES quickstart: reproducible examples on throwaway repositories.
# Run from anywhere: bash examples/quickstart.sh (uses .venv/bin/python by default).
# In real use the Bootstrap is conducted by an agent following its SKILL.md;
# here the owner's answers come from examples/plan-*.json.
set -euo pipefail

FES="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PY:-$FES/.venv/bin/python}"
SKILLS="$FES/.agents/skills"
BOOT="$SKILLS/fes-bootstrap/fes_bootstrap.py"
DOCTOR="$SKILLS/fes-doctor/doctor.py"
PROGRESS="$SKILLS/fes-progress/fes_progress.py"
RETURN="$SKILLS/fes-return/fes_return.py"
WORK="$(mktemp -d)"
TODAY="2026-01-15"

step() { printf '\n== %s\n' "$*"; }
gitc() { git -c user.name=demo -c user.email=demo@example.com "$@"; }
show() { "$PY" -c "import json,sys; d=json.load(sys.stdin); print($1)"; }
verdict() { "$PY" "$DOCTOR" "$@" --format json | show '"Doctor:", d["summary"]["verdict"], {k: v["status"] for k, v in d["levels"].items()}'; }

configure() {  # configure <target> <plan>: diagnose, preview, approve, apply, verify, record
  local target="$1" plan="$2"
  "$PY" "$BOOT" diagnose "$target" | show '"mode:", d["mode"], "stops:", d["stops"]'
  "$PY" "$BOOT" preview "$target" --plan "$plan" --today "$TODAY" > "$WORK/preview.json"
  "$PY" -c 'import json,sys; p=json.load(open(sys.argv[1])); p.update(json.load(open(sys.argv[2]))); json.dump(p, open(sys.argv[3], "w"))' \
    "$plan" "$WORK/preview.json" "$WORK/approved.json"
  "$PY" "$BOOT" apply "$target" --plan "$WORK/approved.json" --today "$TODAY" | show '"created:", d["files"]'
  "$PY" "$BOOT" verify "$target" --agent "quickstart" > "$WORK/results.json"
  show '[(r["id"], r["result"]) for r in d]' < "$WORK/results.json"
  "$PY" "$BOOT" record "$target" --results "$WORK/results.json" --today "$TODAY" | show '"recorded:", d'
  gitc -C "$target" add -A && gitc -C "$target" commit -qm "Configure FES"
}

step "NEW: configure an empty repository"
git init -q "$WORK/new"
configure "$WORK/new" "$FES/examples/plan-new.json"

step "Progress"
"$PY" "$PROGRESS" "$WORK/new" --view summary --color never

step "Doctor L1-L2 and L4 (current verification against the profile)"
verdict "$WORK/new" --capabilities

step "REVIEW: read-only differences and gaps"
"$PY" "$BOOT" review "$WORK/new" | show '"created:", d["created"], "gaps:", d["gaps"]'

step "Doctor L3: present the commands, then run exactly what was authorized"
printf '\n## Comandos\n\n- Testes: `git status --short`\n' >> "$WORK/new/AGENTS.md"
gitc -C "$WORK/new" commit -qam "Declare test command"
FINGERPRINT="$("$PY" "$DOCTOR" "$WORK/new" --format json \
  | show 'd["levels"]["L3"]["reason"].rsplit("--commands ", 1)[1].strip("`")')"
echo "authorization: --commands $FINGERPRINT"
verdict "$WORK/new" --commands "$FINGERPRINT"

step "ADOPT: adopt FES in an existing project without changing its files"
mkdir "$WORK/adopt" && git init -q "$WORK/adopt"
printf '# Demo\n\nExisting project.\n' > "$WORK/adopt/README.md"
printf '# Instructions\n\n- Run the tests before finishing.\n' > "$WORK/adopt/CLAUDE.md"
gitc -C "$WORK/adopt" add -A && gitc -C "$WORK/adopt" commit -qm "Existing project"
BEFORE="$(sha256sum "$WORK/adopt/CLAUDE.md" "$WORK/adopt/README.md")"
configure "$WORK/adopt" "$FES/examples/plan-adopt.json"
[ "$BEFORE" = "$(sha256sum "$WORK/adopt/CLAUDE.md" "$WORK/adopt/README.md")" ] \
  && echo "existing files unchanged"

step "FES Return: one structured return for the orchestrator"
"$PY" "$RETURN" write "$WORK/new" --mission DEMO --increment 1 --agent "quickstart" <<'BODY'
## Objetivo

Show the FES quickstart.

## Entregas

- Throwaway repositories configured with NEW and ADOPT.

## Decisões

- Owner answers taken from the example plans.

## Testes

| Check | Result | Situação |
|---|---|---|
| Doctor | PASS | verificado |

## Evidências

- `docs/evidence/` inside each throwaway repository.

## Limitações

- Example data only.

## Próximo passo

Read the README and adopt FES in a real project.
BODY

step "Done: throwaway repositories in $WORK"
