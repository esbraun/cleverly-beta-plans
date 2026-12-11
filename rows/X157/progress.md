# X157 progress

## Current state

- State: F7 is the only open finding (gates 0.2.11, Eric 12-11). Thread "Fix X157-F7 for 0.2.11"
  owns it. Plan rev 3 (`fix-F7-plan.md`, two reviews) stands; its measurement run 1 (12-07, main
  `530661c9`) stopped after 23 of 95 cells (`guard/records-530661c9/`). X137 parts 2a and 4
  changed the IPSI and SDR fits since, so run 2 measures at main `a1d96b03`.
- Recheck at `a1d96b03` (width 155, n 100k, F 10, censored, 3 tilts): j 4 predicted 16.41 GiB
  against 6.75 GiB measured RSS (6.03 GiB PSS; 5 respawns); j 1 predicted 2.00 against 1.30.
  Per worker about 0.79 draws (table: 1.39); parent rise 1.08 GiB (model (m-1) d = 1.42).
- Findings: F1-F3, F10 fixed; F4, F5, F8, F9 merged (#1073); F6 fixed by X137 (#1143); F7 open.
- Branches: plans `claude/project-thread-amct75` (thread), `claude/x157-guard-run2` (runner brief,
  `guard/brief.md`), checkpoints `claude/x157-guard-run2-ckpt`; cleverly-tmle
  `claude/project-thread-amct75`.
- Running jobs: run 2 runner (asked of the coordinator 12-11).
- Open decisions: none.
- Next step: Opus review of plan rev 4 (fixed term c, `guard/fit/`), then implement, PR.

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
- 2026-12-11: run 2 recorded (95\/95, plans 6b3e55ae); plan rev 4: cause 6 (fixed overhead as a\n  multiple of the draw), route = per-F fixed term c refitted by `guard\/fit\/fitshare.py`.
