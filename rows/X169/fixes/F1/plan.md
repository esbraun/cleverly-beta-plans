# X169-F1 fix plan: count `SurvivalCTMLE`'s selection and state its cost before it runs

Rev 2 (plan review 1 applied: [plan-review-1.md](../plan-review-1.md)).
Finding: [X169-F1](../../../../external-review/library-audit-2026-12-06/findings/X169-F1.md).
Review: [findings review 1](../../findings-review-1.md). Pinned commit: cleverly-tmle `4b50873d`.
Paths below are under `src/cleverly/` (`longitudinal/collaborative.py` unless named).

## Problem

The greedy selection scores M(M + 1)/2 + 1 candidate pairs per path. M = 2w + 1: w moves in the
g1 pool and w + 1 in the g2 pool (`:1149-1152`), where w is `len(state.prepared.baseline_names)`,
the covariate list `_Mechanisms` reads (`:782`). Pairs per path are exact: `built` collects
distinct term sets, and candidates at different steps differ in size (`:1300-1311`, `:1371`).
Each step allows at most one restart (`greedy_rule`, `:1103-1116`), so a path runs between its pair
count and 1 + M(M + 1) targeting solves. A fit runs one path per distinct arm level x horizon x
(`selection_folds` + 1) (`run_selection`, `by_arm`, `:2296-2311`). Regimens on one arm share a path.
The selection runs once per fit. The outer cross-fit (`n_folds`) does not repeat it: it only
cross-fits each distinct mechanism fit, inside `_Mechanisms._splits` (`:820-850`), so a g1 or g2
mechanism fit costs `n_folds` Newton fits on the in-fold rows. Those mechanism fits are cached per
(branch, term set) across arms and horizons (`:883-888`), so how many there are depends on the
data. Bootstrap and `repeats` are refused (`:1940-1946`) and multiply nothing.

At R0 (w 100, default 20 horizons) that is 2 x 20 x 6 x 20,302 = 4,872,480 pairs, about 7.9 days
per horizon on one core counted on pairs. The selection is serial. `planned_fits` counts only the
initial hazard fits and labels them `exact`, and nothing states the cost. Under audit plan
section 4 an unusable default is a major finding unless the library states its cost before
running, from `planned_fits`, and names a cheaper option. The search is the analysis, so the fix
states the cost. It does not shrink the search: a cheaper search (screening, a capped path,
parallel paths) is X140's to assess.

## Change

1. **Count the search in `planned_fits`.**
   - **Schema.** `PlanBuilder.search(name, maximum, stops_early, learner_fits)`
     (`_planned_fits.py:1014`) stores one maximum and no minimum. Extend the searches record with
     optional `pairs` (exact), `solves_min`, `solves_max`, and `mechanism_fits_min`,
     `mechanism_fits_max` per branch (g1, g2), and print them in `PlannedFits.summary()`. A search
     with these fields reads "pairs exact; targeting solves between a and b; mechanism Newton fits
     between c and d". `PlannedFits.exact` keeps meaning exact learner fits (`:210-212`); the
     selection fits no learner (`learner_fits=0`), so the learner count stays honestly exact and the
     search carries its own bounds.
   - **Hook.** `_plan_hazard_block` gets the `builder` argument. Pass it at every call site:
     `estimator.py:8794`, `drift.py:1892` and `drift.py:1928` (the others ignore it).
   - **Counts.** Computed from the resolved preflight: distinct arm levels, horizons,
     `selection_folds + 1`, and M from `baseline_names` after the constant and duplicate drop the
     fit applies. Pairs = paths x (1 + M(M+1)/2). Solves in [pairs, paths x (1 + M(M+1))].
     Mechanism Newton fits per branch: at least one distinct term set per step reached (M + 1 for
     the full path) and at most one per pair across paths, each times the outer split count
     (`n_folds`, or 1 for single folds) and, for selection-fold paths, times their own training
     split. The note says the selection fits no learner, that pairs grow quadratically in w and
     linearly in horizons and selection folds, and that the mechanism fits grow with `n_folds`. A
     held censoring node changes no pool, so the count does not depend on it; a test pins that.
2. **Price the search.** Three cost-model terms in X138 part A's pricing module
   (`cleverly/learners/_cost.py`, "core-seconds = c x rows^a x width^b"), one per kind of work:
   - targeting solves: at-risk person-node rows up to the horizon, by the candidate's term count;
   - candidate builds: n x T x L, by term count (they do not depend on the horizon);
   - distinct g1 and g2 Newton fits: stack rows (every fitted node: `_fit_retention` loops over
     every node, `:917`) by k^2, k the column count.

   Calibration probe `rows/X169/fixes/F1/probes/p05_calibrate.py` times each term in isolation
   (instrumented calls, not whole positions), on n in {2,000, 8,000, 32,000} x w in {5, 20, 50},
   plus w = 100 at n 2,000. At n 32,000, w 50 it times a fixed sample of 20 candidate positions
   per term at the first step and the full-set step, not a full path. It fits the exponents and
   checks the fit predicts the held-out cell (n 8,000, w 50) within 1.5x per term. The price is
   solves x term 1 + builds x term 2 + mechanism fits x term 3, each over its bound range, so
   `PlannedFits` states a range of selection core-hours, labelled "estimate" and "extrapolated"
   beyond the calibrated sizes. It is not called a floor: cache sharing and restarts move it in
   opposite directions. p05 runs after X169-F2 merges, because F2 changes the g2 fit cost.
3. **Warn before the selection.** X138 part A as written fires only "whenever a slot resolves to
   the default library" and leaves survival engines' direct writes unpriced
   (`rows/X138/plan.md:63-67, 112-118`), with cores = `os.cpu_count()`. A CatBoost user would get no
   warning. F1 needs three extensions in X138's check, agreed with the thread "Finish X138 part A"
   before it merges (this thread messages it when this plan merges):
   - a priced non-learner term on `PlannedFits` (the selection range above);
   - a trigger that fires on that term whatever learner the slots use;
   - cores = 1 for that term, so best-case wall = learner core-hours / cores + selection
     core-hours (low end) / 1. The check fires when that passes 1 h.

   The message says the selection runs on one core and names, in order:
   - `horizons=`: the cost is linear in the horizons named, and the default is every node;
   - `LTMLE` on the same `TimeToEvent` design: hazard targeting with a fitted mechanism and
     intervals, whose cost is its learner fits;
   - `SurvivalDRTMLE`, for risk curves with doubly robust inference;
   - fewer covariates or `selection_folds`, as analysis choices, with the growth stated.

   It names `planned_fits` as the way to price a choice. The warning is not stored on the
   result, so no artifact changes.
4. **Docs.** The `SurvivalCTMLE` docstring states the count formula and the growth and points
   to `planned_fits`. `docs/user-guide/survival-fitting.md` (near :187) and
   `docs/technical-reference/collaborative-tmle.md` (the cost table at :14-18 covers point C-TMLE;
   add the survival search) state M(M + 1)/2 + 1 pairs per path and the p01 table.
   `docs/user-guide/run-time-and-memory.md` gets a line in X138's default-cost section. Run
   `python -m tests.docs_impact` and fix every page it lists.

## Dependency and order

- Item 1 and the docs depend on nothing and land first, in one PR.
- Item 2 waits on X169-F2 (g2 cost) and on X138 part A's `_cost.py`.
- Item 3 waits on X138 part A with the three extensions above. Items 2 and 3 land together in a
  second PR.
- The fix-table entry closes only when all four items are on main.

## Witnesses and tests (targeted)

- **Count equals the work.** A pairwise design (not the full product) over w in {1, 3, 6},
  horizons (one, two, default), arms (two static levels; two levels plus a second regimen on one
  arm, which shares its path), `selection_folds` in {2, 3}, `n_folds` in {1, 2}, study and direct:
  about 12 fits at n 200, budgeted against `tests/ci-budget.json` in the PR (expected under 60 s
  in the module's tier). Realized counts are deduped by (arm level, horizon) before summing,
  because regimens on one arm report the same record (`:1473-1474`). The planned pair count
  equals the realized sum of `candidate_pairs` exactly; realized solves and distinct mechanism
  fits (cache sizes `len(_g1)`, `len(_g2)` x splits) lie within their planned bounds.
- **Committed mutation controls.** A test that drops the `+ 1` or doubles a factor in the count
  fails the equality (parametrized over the mutated formula, kept in the test file). A committed
  always-worse risk table forces a restart at every step, so realized solves reach exactly
  1 + M(M+1) per path, and a mutated upper bound one below fails.
- **Same refusal.** `planned_fits` raises the same refusal as `fit` on `step_bound`, `stopping`,
  `iterate` and a non-binary treatment. `max_memory_bytes` is refused in `__init__` (`:1813`), so
  that case tests construction, until X169-F2 removes the refusal.
- **Warning.** With a fake price it fires once on `fit`, once through the study, not on a nested
  refit, and with a non-default learner; with the line forced to 0 the estimates, `fit_warnings`,
  folds and selection records equal a run without the check.
- **Calibration acceptance.** p05's held-out cell within 1.5x per term; `planned_fits` itself
  under 2 s at R0 (no data-sized work in the count).

## Study impact

None. The count, price and warning change no estimate, fold, seed or learner call; no study
regenerates.

## Acceptance

The four items merged; `planned_fits` at R0 (n 100k, w 100, default horizons, 10 outer folds)
prints 4,872,480 pairs exact, the solve and mechanism-fit ranges, and a priced core-hours range;
a default fit at R0 warns before the selection with any learner, naming the options above; the
docs state the growth.
