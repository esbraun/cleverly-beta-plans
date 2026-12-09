# X138 progress

## Current state

- State: part A implemented on tmle `claude/x138-cost` (d29ebad0): priced `planned_fits`,
  `CostWarning` before the outermost default-library fit, docs. Implementation review 1
  (approve with changes) remediated. p02 calibration done (plans PR #1490); p03 fit: all six
  (member, task) models pass the 90k holdouts within 1.5x (two regression members by the
  declared fallback form, checked on the reserve); `COSTS` filled. R1 statements (p05): LTMLE
  31, IPSI 139, survival 202 core-hours, low ends 9 to 67, all above 5; plan step 0.5 to 1.9 s.
- Branches: plans `claude/x138-plan`; tmle `claude/x138-cost`; runner branches
  `claude/x138-calibrate` (PR #1490), `claude/x138-witnesses`.
- Open PRs: plans #1490 (p02 records).
- Running jobs: p04 whole-fit witnesses (brief `brief-witnesses.md`), requested 2026-12-09.
- Open decisions: none. Eric 2026-12-09 chose "keep the default library, state its cost" (no
  part A2).
- Next step: implementation review 2; read the witnesses; open the tmle PR; plans PR with
  results, TRACKER 9f and row 119 updates.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; witnesses gathered (X163-F10, X157, X168, X146); p01 member costs measured; part A plan drafted.
- 2026-12-07: plan reviews 1 and 2 (approve with changes), rev 3; p02 probe and brief; implementation commits 8d5c0e30, c7b3db60.
- 2026-12-09: resumed by "Finish X138 part A"; p02 runner requested.
- 2026-12-09: Eric kept the default library. Warning, docs, review 1 and remediation; p02 run and p03 fit accepted; COSTS filled; p05 R1 statements; witnesses to a runner.
