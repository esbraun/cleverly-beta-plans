# X162 progress

## Current state

- State: audit in progress (thread "Deliver audit row X162"). C1 promises written; probes p01 to
  p07 run; findings F1 to F8 filed; R1 (CatBoost) and thread cells running; coverage.md and the
  findings review next.
- Pinned cleverly-tmle commit: `7f92b9e2`.
- Branches: plans `claude/project-thread-4k0xs5`; cleverly-tmle `claude/project-thread-4k0xs5`
  (no code yet).
- Open PRs: none.
- Running jobs: harness R1 and threads groups for `mediation_route.py` (natural, five
  mediators), output in scratch. Relaunch: the `ladder` command in `scale.md` resumes finished
  cells.
- Scratch: `/tmp/audit-X162` (harness cells, probe outputs); deleted at the end of the audit.
- Open decisions: none.
- Next step: read R1, write `scale.md`, `coverage.md` and `rows/X136/audit-evidence-X162.md`;
  findings review; fix F1 (blocker) and F2 goes to X136.

## Findings so far

| id | severity | class | one line |
| --- | --- | --- | --- |
| F1 | blocker | label | derived estimates (`ratio`, `contrast`) of a mediation fit read supported with no study (a natural block ratio equals `nte_rr`, experimental, but reads supported) |
| F2 | major | memory | 3.6 designs above the input, linear in n: 10.2 GB at 1M x 100 (owner X136) |
| F3 | minor | crash | all-zero binary outcome: raw scikit-learn error after 5 fits |
| F4 | minor | api | empty adjustment: "no usable covariate columns" instead of the randomized=True sentence |
| F5 | minor | api | the upper bound of a `g_bounds` pair is silently ignored |
| F6 | minor | docs | `validate()` score item reads "0 score row(s) ... nan" |
| F7 | minor | api | non-string column names stringified, then reported missing |
| F8 | minor | docs | refusal table class for three-arm incremental; incremental g_bounds reason names g |

Also confirmed: X150-F7 on mediation (methods table lists `tmle` for a continuous outcome that
refuses without `q_bounds`).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: thread "Deliver audit row X162" took the row (claim was in plans #1484). Probes
  p01 to p07, smoke (200 reps on five laws, no alarm), L0 scale ladders; findings F1 to F8.
