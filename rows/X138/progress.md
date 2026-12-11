# X138 progress

## Current state

- State: part A plan rev 3 approved after plan reviews 1 and 2. Implementation started on tmle
  `claude/x138-cost` (c7b3db60: `Count.sizes`, per-role widths in every engine, `_cost.py` with an
  empty `COSTS` table). Resumed 2026-12-09 by the thread "Finish X138 part A".
- Branches: plans `claude/x138-plan`; tmle `claude/x138-cost`; runner `claude/x138-calibrate` (plans).
- Open PRs: none yet.
- Running jobs: p02 calibration (brief `brief-calibrate.md`), requested 2026-12-09.
- Open decisions: Eric: keep the default library and state its cost (recommended), or also make it
  cheaper (part A2).
- Next step: the warning (ContextVar outermost-fit check, `CostWarning`) and docs on
  `claude/x138-cost`; then fill `COSTS` from p02, check holdouts, witnesses and R1 statements.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; witnesses gathered (X163-F10, X157, X168, X146); p01 member costs measured; part A plan drafted.
- 2026-12-07: plan reviews 1 and 2 (approve with changes), rev 3; p02 probe and brief; implementation commits 8d5c0e30, c7b3db60.
- 2026-12-09: resumed by "Finish X138 part A"; p02 runner requested.
