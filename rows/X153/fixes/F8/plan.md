# X153-F8 fix plan (rev 2): a selector path keeps only scalars and shared propensities

Finding: [X153-F8](../../../../external-review/library-audit-2026-12-06/findings/X153-F8.md).
Branch: cleverly-tmle `claude/x153-f2-f8`, on `claude/x153-minors` (on the F1 branch).
Rev 2 folds in the plan review (`review-1.md`): the rev 1 reader list was wrong, nothing reads an
analysis candidate's `submodel` after the path is built, and `targeted` can be rebuilt without a
solve.

## Measured

At R0 the analysis path holds 356 `_Candidate`s, 3.13 GB, 11 n-vectors each (binary treatment):
propensity 2 (the same array as the accepted set's cache entry), submodel 6, targeted 3.

## Change (`estimators/ctmle.py`)

1. Analysis-path candidates (tag `"full"`, through `build_path` and `_cross_validate_patient`'s
   `iter_path` loop alike) are stored slim: `submodel=None` and `targeted=None`, keeping
   `epsilon`, the scalars, the covariates and the propensity (shared with the cache), plus a new
   field `initial_index`: the path index of the candidate whose targeted fit was its initial fit
   (`None` for the base outcome fit). `_forward_path` knows it: `base_fit` is `self.base.outcome`
   or `current.targeted` after a `stepped` retry.
2. `_Selector.rebuild(path, k)` gives candidate k's targeted fit by replaying
   `self.apply(initial, self.submodel(propensity), epsilon)` along the `initial_index` chain.
   `target()` returns exactly `self.apply(initial, submodel, epsilon)`, and `apply` does not
   solve, so the rebuilt fit is bitwise the search's and `target_solves` does not move.
   `submodel(propensity)` is a pure function of the propensity, the fixed base, bounds and data.
3. Readers after the path: the final nuisance (`chosen.targeted`) and lasso's `final_step`
   (`start.targeted`) call `rebuild`; the discrete path's candidates all start from the base fit.
   `_warn_on_unordered_candidates` and `CTMLESelection` read scalars only.
4. Delete `_Selector.score`, which has no caller.
5. Fold branches pop the accepted set's cache entry as well once the next step is accepted
   (never looked up again); under `patience=` all fold selectors are alive at once, so this
   saves up to 5 x 0.57 GB at R0. The analysis branch keeps its accepted entries: the slim path
   shares them as its propensities.

## Gate

Whole-process peak RSS above the input of the instrumented R0 ordered cell and the default greedy
cell (30 min) after the change: under 3 GB and under 8 designs (2.3 GB at R0's 285 MB design),
the section 4 line. The path itself should fall to about 0.57 GB.

## Tests

- every analysis-path candidate is slim after greedy, ordered, discrete and lasso fits, with and
  without `patience=`;
- `rebuild` returns, array by array, the targeted fit the search computed (captured by a spy on
  `target`), including a candidate reached after a `stepped` retry;
- estimate, selection record and work counts bitwise equal with slimming disabled (monkeypatch),
  for greedy, ordered, discrete, lasso, a penalized fit and `patience=`;
- fold caches hold O(1) entries at the end of a fold under patience.

Study moved: none.
