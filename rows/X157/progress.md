# X157 progress

## Current state

- State: probes C1-C7 done. Runner A (#1448) and runner B (#1470) results recorded; the default-
  library IPSI cell timed out at 5 h and went to X138 as a second witness of X163-F10.
- Findings: F1 fixed (X156 #1034), F2 fixed (#1056, merged), F3 and F10 (blockers) fixed
  (cleverly-tmle #1053, merged 00cf6a15), F6 (major, owner X137), F7 (major, guard refuses
  parallel IPSI; plan rev 1 `fix-F7-plan.md`, review pending), F4, F5, F8, F9 in #1073 (reviewed, CI queued).
- Branches: plans `claude/project-thread-5qwg4g`; runner branches `claude/x157-scale-A`,
  `claude/x157-scale-B`; cleverly-tmle `claude/x157-f3-factor-range`, `claude/x157-f7-guard-share`
  (empty so far).
- Open PRs: plans #1449, #1470; cleverly-tmle #1073.
- Running jobs: none.
- Open decisions: none.
- Scratch: `/tmp/audit-X157` (deleted at the end).
- Next step: merge #1073, #1449, #1470 when green. F7: plan rev 3 (two reviews), runner brief
  `guard/brief.md` asked of the coordinator; read the records, write rev 4 (route), fix, review.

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
