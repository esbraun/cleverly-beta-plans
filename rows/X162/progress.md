# X162 progress

## Current state

- State: audit in progress (thread "Deliver audit row X162"). C1 promises, probes p01 to p08,
  findings F1 to F9, coverage.md, scale.md (R0, R1, ladders) and the X136 evidence file written;
  findings review 1 done (not clean: coverage gaps, now remediated; F9 added). Fixes for F1 and F9
  committed on the code branch with regression tests (no PR yet). Threads cells and the tutorial
  run remain, then findings review 2.
- Pinned cleverly-tmle commit: `7f92b9e2`.
- Branches: plans `claude/project-thread-4k0xs5`; cleverly-tmle `claude/project-thread-4k0xs5`
  (F1 and F9 fix commits).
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
| F9 | major | label | severe near-positivity reads supported with no warning while point TMLE warns (findings review 1) |

Also confirmed: X150-F7 on mediation (methods table lists `tmle` for a continuous outcome that
refuses without `q_bounds`).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: thread "Deliver audit row X162" took the row (claim was in plans #1484). Probes
  p01 to p07, smoke (200 reps on five laws, no alarm), L0 scale ladders; findings F1 to F8.
- 2026-12-09: R1 read (usable, 7.1 designs, 2.0 GB); findings review 1 (F1 confirmed, F2 arithmetic
  confirmed, gaps remediated, F9 added); F1 and F9 fixed on cleverly-tmle branch.
