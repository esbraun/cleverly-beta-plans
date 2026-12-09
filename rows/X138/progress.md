# X138 progress

## Current state

- State: part A implemented on tmle `claude/x138-cost` (2c1498b9): priced `planned_fits`,
  `CostWarning` before the outermost default-library fit, docs. Reviews 1 and 2 remediated.
  p03: all six (member, task) models pass the 90k holdouts within 1.5x. R1 statements (p05).
  p06 plan step on 8 engines: 0.06 to 1.9 s, `BlipProjection` 4.5 s (meets 1%, misses 2 s).
  Point witness (p04): CPU 1.11x point (pass); wall passes only under deviation 8.
  Deviations 1-9 declared in `plan.md` for implementation review 3.
- Branches: plans `claude/x138-plan`; tmle `claude/x138-cost`; runner branches
  `claude/x138-calibrate` (PR #1490), `claude/x138-witnesses`.
- Open PRs: tmle #1098 (part A, opened 2026-12-09); plans #1490 (p02 records).
- Running jobs: p04 witnesses (ltmle, survival) on the runner (brief `brief-witnesses.md`).
- Open decisions: none. Eric 2026-12-09 kept the default library (no part A2).
- Next step: read ltmle and survival witnesses with p07 (wall) and p04 (CPU); merge #1098 when
  green; plans PR with results, TRACKER 9f and row 119.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; witnesses gathered (X163-F10, X157, X168, X146); p01 member costs measured; part A plan drafted.
- 2026-12-07: plan reviews 1 and 2 (approve with changes), rev 3; p02 probe and brief; implementation commits 8d5c0e30, c7b3db60.
- 2026-12-09: resumed by "Finish X138 part A"; p02 runner requested.
- 2026-12-09: Eric kept the default library. Warning, docs, review 1 and remediation; p02 run and p03 fit accepted; COSTS filled; p05 R1 statements; witnesses to a runner.
- 2026-12-09: review 2 remediated; p06 plan step; OpenMP cap; wall stated over the CPU range; deviations declared.
- 2026-12-09: review 3 (approve with changes) remediated; deviation texts corrected; p07 wall re-read (point passes); tmle #1098 opened.
