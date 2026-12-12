# X157 progress

## Current state

- State: F7 implemented and reviewed; cleverly-tmle #1149 (branch `claude/project-thread-amct75`,
  `7d57a623`) in CI, admin-merge when green. Plan rev 4 (`fix-F7-plan.md`): IPSI and SDR shares
  refit as (w, m, c) with a fixed per-fold-count term c (`guard/fit/fitshare.py`, `fit.out`).
  Over 96 rows the prediction reads 1.29 to 2.24 of the measured footprint; the audit cell
  (IPSI F10 100k) reads 1.80 to 1.97 (was 3.4).
- Findings: F1-F3, F10 fixed; F4, F5, F8, F9 merged (#1073); F6 fixed by X137 (#1143); F7 in #1149.
- Known limits (in the reference): SDR F3/F5/F20 and IPSI F3 have no 100k rows, so c = 0 and they
  may still over-predict at 100k; above 20 folds the per-component extrapolation steps up
  (conservative). Follow-up after 0.2.11: measure those cells at 100k on current code.
- Branches: plans `claude/project-thread-amct75`; cleverly-tmle `claude/project-thread-amct75`.
- Running jobs: none. Open decisions: none.
- Next step: merge #1149, close the row (`tools/plans.py close-row`), tell the coordinator.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed; venv built at main 4e57880a; X157-F1 filed from the X145 observation
  (`probes/p01_single_incremental.py`).
- 2026-12-07: C1 to C5 probes (p02-p09), F2-F5 filed (plans #1433). L0 ladders for both routes;
  runner A's R1 cells (plans #1448); F6 and F7 filed with X137 evidence; p10 edges, F8 filed.
- 2026-12-07: point R1 cell; findings review 1 (F3 blocker, sent to coordinator); F9 filed;
  fix-table entries; dropout probe law fixed.
- 2026-12-07: tutorials reproduce; F10 filed; F3/F10 plan (rev 3, two reviews), implemented,
  implementation review 1 fixed; cleverly-tmle #1053 opened.
- 2026-12-07: F2 fix reviewed, cleverly-tmle #1056 opened; F7 plan rev 1 (measure first);
  F1 fixed by X156's #1034 (merged a0967d8d).
- 2026-12-07: #1056 merged (F2 fixed); runner B recorded (R2 pass apart from F6; default
  cell to X138 under X163-F10).
- 2026-12-07: #1053 merged (F3, F10 fixed); F7 plan rev 2 and 3 after two reviews, measure.py and
  runner brief; minors implemented, reviewed, #1073 opened.
- 2026-12-11: F7 resumed for 0.2.11 (thread "Fix X157-F7 for 0.2.11"); recheck at main
  `a1d96b03`; run 2 brief written (run 1 stale after X137 parts 2a and 4).
- 2026-12-11: run 2 recorded (95/95, plans 6b3e55ae); plan rev 4: cause 6 (fixed overhead as a
  multiple of the draw), route = per-F fixed term c refitted by `guard/fit/fitshare.py`.
- 2026-12-12: run 2 and run 3 recorded (`guard/records/`, `guard/records-run3/`); plan rev 4
  (fixed term c) implemented; Opus implementation review (1 blocker: stale `1.96` allow-list
  entry; 5 minors) remediated; cleverly-tmle #1149 opened.
