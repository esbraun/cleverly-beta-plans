# X183 progress

## Current state

- State: implementation phase 12-09. tmle PR #1116 (branch `claude/project-thread-qj8yjx`)
  fixes F1-F7 with X165-F8 and X168-F2 folded in; implementation review (fresh Opus medium) found
  no blocker or major, its minors fixed on the branch. Plan-phase files in plans PR #1516.
- Pinned cleverly-tmle commit: `828bb2c7` (cleverly 0.2.10).
- Branches: plans `claude/project-thread-qj8yjx` (#1516); cleverly-tmle `claude/project-thread-qj8yjx` (#1116).
- Running jobs: none (CI on #1116 and #1516).
- Scratch: `/tmp/audit-X183`; deleted at row close.
- Open decisions: none. Studies moved: none.
- Next step: admin-merge #1516 and #1116 on green; then a plans PR records the fixes in
  coverage.md, closes the row (tools/plans.py close-row X183) and updates TRACKER.

## Findings

| id | severity | class | one line |
| --- | --- | --- | --- |
| F1 | minor | refusal, crash | `make_point_survival` / `point_survival_truth` do not check `arms`, `n_times`, `cluster_size`, `grid` (raw errors; meaningless truth on an ill-posed grid); folds X165-F8, X168-F2 |
| F2 | minor | docs | point-survival `grid=None` default and "no dropout at node 1" sentence wrong for some options |
| F3 | minor | api, refusal | siblings handle bad sizes and non-finite parameters differently (refuse, empty frame, raw NumPy error) |
| F4 | minor | refusal | truth functions accept probabilities outside [0, 1], price factors <= 1, `nodes < 1`; duplicate shift policy labels overwrite |
| F5 | minor | docs | `make_biased_sample` `sample_*` and `ate_selected` semantics |
| F6 | nit | docs | six docstring numbers and comments |
| F7 | minor | docs | two truth-precision claims not met (`two_decisions` cutoffs 4e-5, capped shift 1e-4) |

C2: every truth key matched an independent simulator or quadrature (no wrong truth on documented
input); all 11 protocol tutorials pass. C5 and the C6 scale cells are N/A (generators run in about
1 s and under 0.5 GB at n = 1e5). Details in `coverage.md`, promises in `promises.md`.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claimed by "Work through unclaimed audit rows", then moved to its own plan-phase
  thread "Deliver audit row X183".
- 2026-12-09: promises P1-P42; probes p01-p05, p20-p89; findings F1-F6; coverage.md.
- 2026-12-09: findings review 1: F1 censoring wording and severity reason, F2 grid wording, F3
  line and count fixed; F4 contact-schedules item dropped (it refuses when tilts are given),
  `nodes < 1` added; F6 clustered-contrast item dropped (correct), precision items moved to new
  minor F7.
- 2026-12-09: implementation phase in the same thread: tmle #1116 (F1-F7; F7 truth changes: two-
  decision cutoffs 0.23430305/0.32500161, default capped shift ATE 0.7761698); review remediated.
