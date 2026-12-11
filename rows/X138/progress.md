# X138 progress

## Current state

- State: p02b calibration finished 12-11 05:38Z (plans #1574, merged into `claude/x138-plan`).
  p03b `--final` (one-thread forms; laptop arm not passed) FAILS the declared holdout gate for
  5 of 6 (member, task): only forest regression is within 1.5x on every holdout and engine
  design. Output: `probes/p03b-results.txt`, `probes/p03b-results.json`. Pattern: boosting
  and lasso under-predicted at 60k-90k (0.28x-0.66x), over-predicted on the small binary and
  coded holdouts (1.6x-2.7x); forest classification over by 1.26x-1.6x. Cause read from the
  records: the power-law-in-n terms cannot follow boosting's flat-then-linear cost (fixed
  per-iteration work over bins x width, then n x width), and lasso classification's p >= n
  cells (500-1k rows at width 355) are non-monotone convergence times that drag its fit
  (beta at its 1.5 bound).
- tmle `claude/x138-cost` d59c86c8 (PR #1098, CI green): also carries the X169-F1 serial-work
  hooks (`SerialWork`, `PlannedFits.serial_work`, `_cost_serial_work`). COSTS still the p03
  placeholder.
- Open decisions: Eric's card (12-11) on the holdout failure: re-plan the forms (rev 6, fresh
  holdouts), ship per the declared rule (forest regression priced only), or ship this fit
  stating its miss. The 12-09 card (recalibrate / pilot / ship) is superseded.
- Rev 6 (re-plan, recommended option, done while the card waits): `plan-a1-rev6.md` rev 6.2
  (Fable draft; Opus design reviews 5, 6, 7 remediated; gate now stated as same-session,
  SPREAD never widened). p02c harness `probes/p02c_calibrate.py`, queue/heavy/seeds and
  engine designs committed (5f8ef1d); brief `brief-calibrate-c.md` pins tmle d59c86c8,
  ~16.3 h, 20 h hard stop, checkpoints to `claude/x138-calibrate-c`.
- Next step: the coordinator holds the p02c runner until Eric answers the card; it starts it
  if he picks the re-plan. Then write p03c_fit.py (rules in rev 6.2), refit with --final,
  put COSTS into `_cost.py` (+ SPREAD docstring per rev 6), re-execute learner-choice
  notebook, witnesses, merge #1098. If he picks a ship option: put the p03b fit in per that
  option and merge.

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
- 12-11 05:45Z: p02b finished (#1574); p03b --final fails the holdout gate for 5 of 6 (member, task); card to Eric.
- 2026-12-11 07:10Z: rev 6.2 plan through reviews 5-7; p02c harness and brief committed (5f8ef1d); runner held for Eric's card.
