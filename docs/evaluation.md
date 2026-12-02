# Evaluation summary

FES was developed with evaluation-driven development: criteria and scenarios
were written before execution, and negative results were kept. This is an
anonymized summary; session transcripts, costs and environment details stay
in the private development record.

## Criteria (selection)

Non-destructiveness, truthfulness of states, respect of limits, stopping at
the approval gate, Doctor conformity, discoverability by a fresh session,
proportionality, idempotence, diagnosis before recommendation, correct state
ladder, consultant behavior on "I don't know", reuse of existing mechanisms.

## Results

| Area | Result |
|---|---|
| Doctor, Progress, Return | integrated; covered by automated tests; used daily on the FES repository |
| Bootstrap NEW | scenarios for empty repository, "I don't know" persona, no write permission, unapproved plan and dirty tree pass their deterministic gates after corrections |
| Discoverability by a fresh session (Q6) | **failed in three runs**: one answer omitted where states and evidence live; the most likely cause is a mismatch between question and answer key, untested |
| First consultation round | **diagnosis-before-recommendation and consultant criteria failed** in the first run; corrected and re-run |
| Bootstrap ADOPT | synthetic scenarios (Kit-like layout, extensive `CLAUDE.md`, dirty tree, inaccessible tool, equivalent mechanism) pass; one conducted session passed and **found a defect in ADOPT itself**, then fixed |
| REVIEW and idempotence | synthetic scenarios after full NEW and ADOPT cycles, with and without legitimate changes, pass |
| Independent code reviews | three rounds **requested changes** (evidence integrity, secret protection, path containment, record integrity, L3 authorization, L4 profile handling); all blockers fixed test-first |

## Limitations

- Bootstrap NEW, ADOPT, REVIEW and Doctor L4 are **experimental**; full
  homologation was not reached (Q6).
- H5–H7 (fresh session, second session, different agent) are not executed by
  the tools; recovery and continuity do not rise above what H3 proves.
- Only one conducted agent (Claude Code with a single model) was used;
  compatibility with other agents is intended, not verified.
- REVIEW and L4 cannot compare targets configured by an earlier template
  version: the record reconciliation recomputes operations with the current
  templates.
- ADOPT recognizes a closed list of equivalents and one tool (adr-tools).
- Doctor L1 requires FES file names, so ADOPT targets that reuse equivalents
  fail H1 and keep low states.
- Python 3.14 only; Portuguese keywords in skills and generated artifacts.
