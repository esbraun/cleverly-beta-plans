# X146 progress

## Current state

- State: DONE. Audit, scale cells, C4 and C5 complete; every X146-owned fix merged. Majors F1,
  F2, F3, F8 (cleverly-tmle #1006, #1008); minors F4, F5, F6, F11, F12 (#1018); F7 fixed by
  X148's #1015. F9 belongs to X166 (g-formula). Finding number F10 was not used.
- Running jobs: none. Scratch deleted.
- Open decisions: none.
- Next step: none for this row.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises, probes p01-p10, coverage and findings F1-F7 filed (thread "Audit learners and cross-fitting").
- 2026-12-06: findings reviews 1 and 2; F8, F9 added; probes p11-p15.
- 2026-12-06: fix PRs cleverly-tmle #1006 (F8, F2) and #1008 (F1, F3); scale route, specs and runner brief.
- 2026-12-07: #1006 and #1008 merged; C6 cells (runner and here) read, evidence for X138; findings F11, F12; minors PR #1018.
- 2026-12-07: plans #1403 and cleverly-tmle #1018 merged; scratch and worktrees deleted.
- 2026-12-07: C4, C5 started on main 43bc455a. The harness wrapper now routes a wrapped pipeline's fit keywords to its final step (it had dropped every instrumented pipeline from a Super Learner under weights: a harness bug, not the library's).
- 2026-12-07: C4 and C5 done (coverage.md): no learner-specific failure, planned candidate fits exact; F7 closed against #1015. Row done.
