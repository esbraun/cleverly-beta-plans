# X138 progress

## Current state

- State: plan-a1 rev 5 (price by member, task, rows, prevalence, screened; design shape;
  threads). Plumbing, docs and CI fixes on tmle `claude/x138-cost` (0d41b703, PR #1098):
  the cost preview's repeated draws are kept out of call-counting tests (`_cost.COSTS = {}`),
  the preview writes no support records (`_support.records_off`). `COSTS` is still the p03
  placeholder until p03b fits the p02b records.
- Branches: plans `claude/x138-plan`; tmle `claude/x138-cost`; runner branches
  `claude/x138-calibrate-b` (p02b grid, cloud), `claude/x138-laptop-threads` (956ea88a, laptop
  thread arm DONE 12-09: `rows/X138/probes/p02b-laptop/`, 540 records).
- Open PRs: tmle #1098.
- Running jobs: p02b grid runner (cloud; stalled at 578 records 10:35Z, nudged 17:56Z).
- Open decisions: Eric's card on the cost-model miss (recalibrate, recommended / pilot on user
  data / ship stating the miss); recalibration proceeds meanwhile.
- Next step: when the grid completes, write and run p03b (fit COSTS from grid + laptop threads),
  put COSTS in `learners/_cost.py`, re-execute `docs/examples/learner-choice.ipynb`, rerun
  witnesses p06/p08, merge #1098, plans PR (records, results, TRACKER 9f and row 119).

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; witnesses gathered (X163-F10, X157, X168, X146); p01 member costs measured; part A plan drafted.
- 2026-12-07: plan reviews 1 and 2 (approve with changes), rev 3; p02 probe and brief; implementation commits 8d5c0e30, c7b3db60.
- 2026-12-09: resumed by "Finish X138 part A"; p02 runner requested.
- 2026-12-09: Eric kept the default library. Warning, docs, review 1 and remediation; p02 run and p03 fit accepted; COSTS filled; p05 R1 statements; witnesses to a runner.
- 2026-12-09: review 2 remediated; p06 plan step; OpenMP cap; wall stated over the CPU range; deviations declared.
- 2026-12-09: review 3 (approve with changes) remediated; deviation texts corrected; p07 wall re-read (point passes); tmle #1098 opened.
- 2026-12-09: plan-a1 rev 5 and p02b probe; CI fixes for the cost preview on #1098; laptop thread arm done.
- 12-09 18:20Z: p03b_fit.py written (plan-a1 rev 5 items 4, 6, 7 and review-4 rules; holdouts/engine only under --final). Smoke on the partial grid (classification core, 70 cells per member): (A) chosen for all three; lasso classifier LOCO RMSE 0.84 (beta at its 1.5 bound), watch on the full grid. Thread, laptop-agreement and factor paths exercised on substitute data; literals round-trip through _cost.
