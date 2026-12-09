# X162 progress

## Current state

- State: audit done except the threads-group scale cells. Findings F1-F9 written; findings
  reviews 1 and 2 remediated; review 3 clean. Fixes for F1, F9 and F3-F8 in cleverly-tmle #1095
  (study moved: none). F2 owned by X136 (fix-table 9l, evidence file in rows/X136).
- TUT: run 12-09, pass for X162 (see coverage.md); its exact-day RMST drift is the red-main item
  owned by "Fix red main CI".
- Pinned cleverly-tmle commit: `7f92b9e2`.
- Branches: plans `claude/project-thread-4k0xs5` (#1491); cleverly-tmle `claude/project-thread-4k0xs5` (#1095).
- Running jobs: harness threads group for `mediation_route.py` (natural, five mediators), output
  in scratch; the `ladder` command in `scale.md` resumes finished cells.
- Scratch: `/tmp/audit-X162`; deleted at row close.
- Open decisions: none.
- Findings review 3 (12-09): clean; its two optional items applied on #1095.
- Next step: append threads cells to scale.md; merge #1095 then #1491 on green;
  record fixes merged; close the row.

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
