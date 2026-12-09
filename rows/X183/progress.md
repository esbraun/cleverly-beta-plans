# X183 progress

## Current state

- State: plan phase (audit pass) done 12-09. Findings F1-F7 written, all minor or nit; findings
  review 1 (fresh Opus medium) remediated. No blocker or major, so no fix-table entries.
- Pinned cleverly-tmle commit: `828bb2c7` (cleverly 0.2.10).
- Branches: plans `claude/project-thread-qj8yjx` (this PR); cleverly-tmle none yet.
- Running jobs: none.
- Scratch: `/tmp/audit-X183` (probe scratch only); deleted at row close.
- Open decisions: none.
- Next step (implementation phase): one X183 minors PR in cleverly-tmle covering F1-F7, with
  X165-F8 (`causes`) and X168-F2 (`dose`) folded into F1's argument check; targeted tests only;
  implementation review; merge on green; record the fixes in coverage.md and close the row.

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
