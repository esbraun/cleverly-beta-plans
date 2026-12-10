# X169-F1 fix plan: count `SurvivalCTMLE`'s selection and state its cost before it runs

Finding: [X169-F1](../../../../external-review/library-audit-2026-12-06/findings/X169-F1.md).
Review: [findings review 1](../../findings-review-1.md). Pinned commit: cleverly-tmle `4b50873d`.

## Problem

The greedy selection scores M(M + 1)/2 + 1 candidate pairs per path, where M = 2w + 1 for w
baseline covariates. Restarts re-score the remaining moves, so it runs between that many and
1 + M(M + 1) targeting solves. There are arms x horizons x (selection folds + 1) paths, and the
outer cross-fit (`n_folds > 1`) repeats them per fold. At R0 (w 100) that is about 7.9 days per
horizon on one core, 158 days at the default 20 horizons, with the selection serial. `planned_fits`
counts only the initial hazard fits and labels them `exact`, and nothing states the cost. Under
audit plan section 4 an unusable default is a major finding unless the library states its cost
before running, from `planned_fits`, and names a cheaper option. The search is the analysis, so
the fix states the cost. It does not shrink the search: a cheaper search (screening, a capped
path, parallel paths) is X140's to assess as an analysis or speed change.

## Change

1. **Count the search in `planned_fits`.** `_plan_hazard_block` (`collaborative.py:2085`) adds
   one `builder.search(...)` entry, "survival C-TMLE candidate pairs and targeting solves". It is
   computed from the resolved preflight: arms (static levels, shared by regimens on one arm, as
   `candidate_pairs` says), the horizons, `selection_folds + 1`, outer folds, and M from the
   covariates the search reads (after the constant and duplicate drop that the fit applies, so
   the count matches the fit's pools). The pair count is exact. The solve count is an upper
   bound, 1 + M(M + 1) per path, with the pair count as its minimum and the reason "a restart
   after a pass that does not improve re-scores the remaining moves". `learner_fits` is 0: the
   candidates are fitted by the module's own Newton solver. The `PlannedFits` record then reads
   `exact=False` with a `min_fits`-style statement, and its notes say the selection fits no
   learner and how the count grows (quadratic in w, linear in horizons, folds and n).
   A held censoring node (no censoring, all censored) changes no pool, so the count does not
   depend on it; a test pins that.
2. **Price the search.** One cost model term in X138 part A's pricing module
   (`cleverly/learners/_cost.py`, "core-seconds = c x rows^a x width^b"): core-seconds per
   targeting solve as a function of the at-risk person-node rows up to the horizon and the
   candidate's term count. A calibration probe (`rows/X169/fixes/F1/probes/p05_calibrate.py`)
   times solves on a grid n in {2,000, 8,000, 32,000} x w in {5, 20, 50} at one horizon, fits the
   exponents, and checks the fit predicts the held-out cell (n 8,000, w 50) within 1.5x. The
   g2 candidate build (40% of the time at n 2,000) is priced inside the same term, because the
   probe times whole candidate positions. The selection's core-hours join `PlannedFits`'s priced
   total (X138's `default_core_hours`, renamed by that row if it widens it to non-learner work),
   marked "extrapolated" beyond the calibrated sizes. The figure is a floor, and the note says so,
   because restarts can double it.
3. **Warn before the selection.** X138 part A's `CostWarning` check in `fit`, after preflight, fires
   when the priced best case passes 1 h. For `SurvivalCTMLE` the cores are 1 for the selection
   (it runs serially; BLAS threads are not counted), and the message says so. It names, in order:
   - `horizons=`: the cost is linear in the horizons named, and the default is every node;
   - `LTMLE` on the same `TimeToEvent` design: hazard targeting with a fitted mechanism and
     intervals, whose cost is its learner fits;
   - `SurvivalDRTMLE`, for risk curves with doubly robust inference;
   - fewer covariates or `selection_folds`, as analysis choices the user makes, with the quadratic
     and linear growth stated.

   It names `planned_fits` as the way to price a choice. The warning is not stored on the
   result, so no artifact changes.
4. **Docs.** The `SurvivalCTMLE` docstring states the count formula and the growth and points
   to `planned_fits`. `docs/user-guide/survival-fitting.md` (near :187) and
   `docs/technical-reference/collaborative-tmle.md` (the cost table at :14-18 covers point C-TMLE;
   add the survival search) state M(M + 1)/2 + 1 pairs per path and the p01 table.
   `docs/user-guide/run-time-and-memory.md` gets a line in X138's default-cost section. Run
   `python -m tests.docs_impact` and fix every page it lists.

## Dependency

Items 2 and 3 build on X138 part A (`CostWarning`, `_cost.py`, the outermost-fit check), which
the thread "Finish X138 part A" is implementing. Item 1 and the docs do not depend on it and land
first if X138 has not merged: the count alone is a statement of the work, and the warning
follows on X138's merge in the same PR if it merges before review, else in a follow-up PR on
this entry. The fix-table entry closes only when all four items are on main.

## Witnesses and tests (targeted)

- **Count equals the work.** Parametrized over w in {1, 3, 6}, horizons (one, two, default),
  the two static arms with and without a second regimen on one arm (which shares its search),
  `selection_folds` in {2, 3},
  `n_folds` in {1, 2}, study and direct: the planned pair count equals the realized
  `sum(record.candidate_pairs)` over `result.selection` exactly, and the realized
  `sum(target_solves)` lies within [pairs, upper bound]. A restart-forcing risk table drives
  `greedy_rule` to check the upper bound is reached, not exceeded.
- **Mutation control.** Dropping the `+ 1` or the folds factor in the count makes the equality
  test fail (checked once during review, by hand).
- **Same refusal.** `planned_fits` raises the same refusal as `fit` on every refused setting
  (`step_bound`, `stopping`, `iterate`, `max_memory_bytes` until X169-F2 lands, a non-binary
  treatment).
- **Warning.** With a fake price it fires once on `fit`, once through the study, and not on a
  nested refit; with the line forced to 0 the estimates, `fit_warnings`, folds and selection
  records are identical to a run without the check.
- **Calibration acceptance.** p05's held-out cell within 1.5x; `planned_fits` itself under 2 s at
  R0 (no data-sized work in the count).

## Study impact

None. The count, price and warning change no estimate, fold, seed or learner call; no study
regenerates. The G50 study artifacts are untouched.

## Acceptance

The four items merged; `planned_fits` at R0 (n 100k, w 100, default horizons) prints the exact
pair count (2 x 20 x 6 x 20,302 = 4,872,480 pairs) and a priced core-hours floor; a default fit at
R0 warns before the selection, naming the options above; the docs state the growth.
