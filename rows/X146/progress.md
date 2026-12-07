# X146 progress

## Current state

- State: audit, scale cells and every X146-owned fix are done. Majors F1, F2, F3, F8 merged
  (cleverly-tmle #1006, #1008); minors F4, F5, F6, F11, F12 merged (#1018). F9 belongs to X166
  (g-formula), F7 goes with X148-F6. Finding number F10 was not used.
- Open: C4 and C5. X145's fuzzer and cross-check landed (plans #1395); the probe
  `probes/fuzz_learners.py` reruns the fuzzer with L0, a scaler pipeline, an untasked Super
  Learner and CatBoost in every slot (7 cases; default, in-sample, repeated-split and two-job
  options), then the cross-check reads each run's labels.
- Running jobs: the four variant runs, `/tmp/audit-X146/fuzz-<variant>` (scratch; rerun from the
  probe if lost).
- Open decisions: none.
- Next step: read each variant against the L0 baseline, file what differs, update coverage C4, C5
  and close the row.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises, probes p01-p10, coverage and findings F1-F7 filed (thread "Audit learners and cross-fitting").
- 2026-12-06: findings reviews 1 and 2; F8, F9 added; probes p11-p15.
- 2026-12-06: fix PRs cleverly-tmle #1006 (F8, F2) and #1008 (F1, F3); scale route, specs and runner brief.
- 2026-12-07: #1006 and #1008 merged; C6 cells (runner and here) read, evidence for X138; findings F11, F12; minors PR #1018.
- 2026-12-07: plans #1403 and cleverly-tmle #1018 merged; scratch and worktrees deleted.
- 2026-12-07: C4, C5 started on main 43bc455a. The harness wrapper now routes a wrapped pipeline's fit keywords to its final step (it had dropped every instrumented pipeline from a Super Learner under weights: a harness bug, not the library's).
