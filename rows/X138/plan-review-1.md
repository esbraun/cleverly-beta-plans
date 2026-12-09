# X138 part A, plan review 1

Reviewer 1, 2026-12-07. Plan: `rows/X138/plan.md` (claude/x138-plan). Library read at cleverly-tmle
`e068d52c`.

**Verdict: approve with changes.** The route (state the cost before the fit, name a cheaper
option) is a sound disposition under plan section 4, and leaving the default library to Eric is
right. Finding 1 blocks implementation; findings 2 to 7 must be settled in the revision.

## Findings

1. **Blocker: the warning cannot be emitted unrecorded as written.** `IdentifiedEffect.estimate`
   (study.py:8664) and every engine `fit` are `@records_fit`. `test_every_package_warning_goes_through_the_recorder`
   bans raw `warnings.warn` in `src/`, and `_warnings.warn` records onto the result. The plan
   needs a named mechanism: an unrecorded helper in `_warnings`, allowlisted by that test. Also,
   `estimate` calls the engine's `fit`, so checking in both places warns twice. Check once, in the
   engine `fit`, after its preflight and from its prepared state. Then nothing is prepared twice and
   the folds are the fit's own. Re-running `_prepare_for_fit`/`_preflight` re-raises data warnings,
   so the planning has to run under `suppressed`. A refusal that only the plan raises (an
   `IMPLEMENTATION_GAP`) must skip the statement, not refuse a fit that would run.
2. **Major: `Count` cannot hold sums of rows.** Cost grows as rows^a, so a summed row count
   cannot be priced; the "row sums equal rows x fits" test points that way. Store a multiset
   `(label, task, rows) -> fits`, and have `add`/`scaled` multiply it. An inner fold trains on about
   `y.size*(V-1)/V`, not `y.size`. Mark default members with `SuperLearner._follows_threads()`
   (library `None` or `DefaultLibrary`), not by label. The `ratio_library` route adds
   `UnitGroupedLogisticCV` and `DoseSecondOrder` on 2n stacked rows, and the plan must say how it
   prices them. "Every site goes through `_count_into`" is false:
   survival/engine.py:1294-1349 and survival/longitudinal.py:1780-1854 write `candidates`
   directly. That is harmless for the default library, but the claim should be corrected.
3. **Major: the width is not available where the plan says.** `_counted_fits` returns only a
   `PlannedFits`, and the count sites see targets, never designs. Each engine's `_planned_fits` needs
   new code to report width by role: point and levels, two-phase, EP, dose, mediation, the
   longitudinal engines, discrete and continuous survival, and the trial. The treatment model sees
   W, the outcome model sees (A, W) or arm interactions, and a screened learner sees fewer columns.
   Add a test that every engine reports a width, like `test_every_engine_defines_a_preview_beside_its_fit`.
   The widest design also inflates the low end of the range.
4. **Major: the gate is wrong.** The n x width gate ignores fit count, nodes, intervals and stacked
   rows. Survival at 20k x 50 with 20 intervals is under 2e6 cells but far over 1 h. Drop the gate
   and measure the overhead of `planned_fits` at R1 on point, LTMLE and survival, or gate on a
   bound that counts the fits.
5. **Major: "one core" is not what the user runs.** The default members follow `threads_per_fit`:
   the forests' and the CV penalties' `n_jobs` take it (`fit_learner(follow_threads=...)`).
   Histogram gradient boosting uses every OpenMP core unless a limit is set. `Runtime.n_jobs`
   runs fits at once, and `SuperLearner(n_jobs=k)` with no library runs candidates in parallel.
   State core-hours, plus a wall estimate at the settings in force. Name `n_jobs`/`threads_per_fit`
   first: at an integer setting the results are bitwise equal, so it is the only cheaper option with
   no statistical cost. Then name a Super Learner without the forest, then boosting. A single
   learner offered as "the" fix conflicts with the statistical-merit rule.
6. **Major: the calibration design.**
   - The independent Gaussian design is a best case for saga's convergence and the forest's
     splitting. Calibrate and run the witnesses on the audit generator (70/20/10 mix, one-hot).
   - The grid stops at 30k rows, while R1 trains on about 81k. Add out-of-grid holdouts as
     acceptance points: a forest at 90k x 100 (regression) and 90k x 355 (classification), one
     repeat each.
   - The budget arithmetic is wrong. The regression forest alone needs about 1.7 h sequentially
     (481 s at 30k x 100, about 1,700 s at 355, 2 repeats). "Under 2 h" therefore means
     concurrent runs, which contend (p01 ran two side by side). Fix the concurrency, record it,
     and pin the commit.
   - The 2x hardware margin is an assumption, not evidence, because calibration and witnesses
     share one machine. Run p01 on Eric's laptop through the local RC, or label the margin an
     assumption.
   - A range of 4x or wider barely discriminates, and the a=1.0 mutation (about 17x) is blunt.
     Predeclare a point criterion (for example, within 1.5x) and a failure route.
7. **Major: the disposition overreaches.** R1 checks cover X163, X168 and X157, but the plan also
   closes X159 (EP, projection) and X179. Add their routes or narrow the claim.
8. **Minor: docs.**
   - Add `methods-learners.md` (cost notes near lines 49 and 908).
   - Add `docs/api/exceptions.md` and the generated object index for `CostWarning`, with the
     export in `__all__`.
   - Link the "Use more cores" section of `run-time-and-memory.md`.
   - The guides that need links are `longitudinal-estimators.md` and `survival-fitting.md`.
   - Add the `PlannedFits` docstring and the `summary` snapshot tests.
   - Add a `tests/docs_map.py` area for `learners/_cost.py`.
   - Say that the lasso's internal CV is priced as part of the whole member.
9. **Minor: tests.**
   - Prove "before the first learner" with the `note_learner_fit` counter and the warning raised
     as an error.
   - Add a no-change witness: with the gate forced to 0, the estimates, `fit_warnings` and folds
     are bitwise equal, and `np.random`'s state is unchanged. RNG risk is low: the engines take
     an int or `None`, and `make_folds(None)` draws from OS entropy (crossfit.py:1258).
10. **Minor:** say whether `refit_plan`, `planned_refits` and `rank_exposures_plan` fill
    `default_seconds`.
11. **Approve:** the default-library change goes to Eric as A2, with its studies.
