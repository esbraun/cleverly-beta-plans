VERDICT: clear, 0 blockers, 2 majors (fixed), 2 minors (fixed)

Independent review of the library change with the three priced pairs: `codex/x138-costs` b5160acf on main 283c6af0.
The work continues on `claude/project-thread-90gych`, head `f0ab4206`.

## What holds

- All three entries equal the frozen literals, digit for digit, and give the sealed gate's predictions exactly on all 58 gated designs.
- The three pairs that missed, fits above 90,000 rows and a lasso below its range are refused, each with its reason.
- Ruff, mypy, the docs build and the learner-choice notebook pass. So do the cost, plan and summary tests, 630 of them on b5160acf.
- The statement for X163-F10's case (5 times, 100,000 rows, 100 columns, 8 threads) gives about 6.3 core-hours for the
  priced fits alone, warns, says that the forest is missing and can take most of the time, and names a cheaper learner.

## Findings

1. **Major, fixed in 3b3fa9ad: the CPU price above two threads was several times too high.** It grew in proportion to the threads: 4x at 8 threads
   over the two-thread price, while the text called it a lower bound. In the calibration, boosting at four threads used 1.15 to 2.1 times the
   one-thread CPU at 30,000 rows and 1.2 times at 90,000. The lasso used 1.02 to 1.22 times, not 4. By default boosting uses every core, so this was
   the usual case. Both times now stay at the last thread count that passed, and a note says that the CPU figure can be too low there.
2. **Major, fixed in a87c14f0: a fit with priced learners plans first, and the plan calls the user's own functions again.** 22 tests show it: memory guards (18),
   deferred MSM arrays (3) and structural repeats (1). On main the empty table hid it.
   - A function of the user's (a coding, an MSM weight, a policy) must run exactly as often in a fit as it does without the planning step. A second call can be
     slow, and a function that holds its own state would change the fit's numbers. Reuse the plan's result in the fit, or plan
     without the call. Where neither is possible on a route, skip the cost check there.
   - Test it with a counting function and a stateful one on each route that takes a function: the estimate must equal the one with an empty price table.
   - The memory tests may count only the fit's own check. The peak is still measured over the whole call, planning included,
     and must lie within the bound. The planning check must read the same counts as the fit's check.
3. **Minor, fixed in 3b3fa9ad: "estimated lower bound".** The figure is a point estimate with a factor of three on each side, so it is no bound. The text now says
   that it covers the priced fits alone.

The commit 3b3fa9ad and the test change after it need an independent reading before the merge.
4. **Minor, fixed in dd5d8352: one CatBoost, LightGBM or XGBoost learner in any slot switched the check off.** That first fix went by the package name and
   could run a user's objective or generator (`reading-last-commits.md`). Since 279d5b56 only the packages' own classes pass, and only when all they store is plain.

Second reading, head 45fd03fd (main merged in): finding 2 is met by skipping the plan where it would run the user's code. The 22 tests pass with the prices in place,
and so do the cost tests and the static tier.
