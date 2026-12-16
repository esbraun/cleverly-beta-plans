# X166-F8 fix plan: a GLM allowance for the binned density route of the longitudinal memory guard

Finding: [X166-F8](../../../../external-review/library-audit-2026-12-06/findings/X166-F8.md)
(major). In range, with `GLM()` as treatment learner on the binned density route, the guard
predicts 0.30 to 0.32 times the traced peak. The guard counts the arrays the estimator holds, plus
an allowance for the default learner library only (`learner_bytes`, `adaptive_density`). `GLM.fit`
followed by `predict_proba` peaks at about 4.5 times the pooled design it is given:
`full_design`, the active-column copy, the weighted copies inside `information` and
`_alias_relation`'s least squares. scikit-learn's `LogisticRegression` peaks at 0.3 times.

## Options

- A. **Allowance (recommended).** Treat a `GLM` density learner as the default library is
  treated: a per-estimator `(fixed, slope)` term over `n_train * B * (B + p + 1)`, fitted by the
  same linear program (`generate.allowance_fit`) on traced and resident cells measured with
  `treatment_learner=GLM()`. It reuses the shipped machinery, its generator and its doc tests, and
  it is evidence-based like every other constant.
- B. Cut `GLM`'s working set. A follow-up, not this fix: even a lean IRLS holds two to three
  copies of the pooled design, which the bare constants don't count. On this route the bin index
  is the sum of k times each indicator, so the density design is always rank-deficient (the last
  indicator is aliased): "all columns active" and "skip the alias least squares" never fire. A
  follow-up targets the copies that do occur (`_alias_relation` re-slicing `design[rows][:, active]`,
  the Gram-Schmidt basis) and reruns `glm_allowance.py` when it lands, or `GLM_FACTOR` goes stale.
- C. Refuse `GLM` as a density learner. That would remove a documented composition, and the
  finding is about prediction, not about the composition. Rejected.

## Change (option A)

Builds on main 5535a74b or later (X168-F6's `POOLED` constants, X157-F7 #1149 and X169-F2 #1150
are already there).

1. **Detection.** `FitCounts.glm_density: bool`, set in `fit_counts` when a binned density's
   treatment learner is `type(learner) is GLM` with `interactions == 1`. It excludes
   `adaptive_density`. `learner_bytes` adds
   `GLM_FIXED[estimator] + GLM_ALLOWANCE[estimator] * n_train * B * (B + p + 1)` once per fitting
   process, like the library term. LTMLE and SDR get their own constants; IPSI has no density
   route. `outside_range` gains reasons for: a `GLM` with `interactions >= 2` (`full_design`
   expands the columns combinatorially), a `SuperLearner` whose library holds a `GLM`
   (cross-fitted candidates, not calibrated), a `Pipeline` ending in `GLM` (a scaler adds a copy,
   not measured), and the `GLM_RANGE` box from the fitted cells (n, B, width, T, plans, jobs).
   The refusal's factor sentence follows `_factor`, which uses `GLM_FACTOR`.
2. **Measurement** `tests/diagnostics/x106_j2d_memory/glm_allowance.py`, the allowance cell
   runner's record shape (`counts`, `peak` or `rise`, `set`, `id`), on the continuous law of
   `tests/studies/longitudinal_mtp_common.py`, LTMLE and SDR, binned route:
   - base: n in {2,000, 5,000, 20,000} x B in {20, default} x folds in {1, 3} x width in
     {5, 15}, plus a high-B cell (B = 140 at n = 5,000) and width 17 at 5,000;
   - T: one T = 4 cell at 5,000, or `GLM_RANGE` states T (2, 2) if the law can't vary it;
   - jobs: folds 3 at n_jobs 2 and 4 at 5,000, traced and resident; otherwise jobs > 1 goes
     outside `GLM_RANGE`;
   - check: n in {2,500, 10,000} at default B, K = 50 noise columns at 20,000, and one
     `ratio="classifier"` cell with `GLM` (or the doc narrows the GLM claim to the binned route);
   - final (sealed, not fitted): F8's three cells, `p14 20000 10 1 glm` among them.
   Each cell runs in its own process with BLAS threads pinned to 1. Traced cells use
   `tracemalloc`; resident cells read the rise of peak RSS against `LEARNER_RESIDENT_FLOOR` (1.10).
   Each record also stores the bare reading (term off), the witness that the cell shows the
   failure. Two cells are smoked in this thread; the grid (about an hour on 4 cores) runs in a
   Sonnet medium runner thread that pushes records as checkpoints. Records are committed under
   `tests/diagnostics/x106_j2d_memory/`. It is not a registered study, so the study design review
   does not apply.
3. **Generator and tests.** `generate.py` gains `GLM_ALLOWANCE_FILES`, `glm_allowance_cells()` and
   the LP for the second family, and prints the literals and doc rows.
   `test_longitudinal_memory_guard.py` gains record-based tests mirroring the default library's:
   readings at or above the floor in each set (base, check, sealed final); a pin on the LP refit;
   `GLM_FACTOR` equals the largest reading rounded up to a quarter; mutations that drop the slope,
   the fixed part or the width fall under a floor; over-count mutations (units, nodes, repeats)
   break `GLM_FACTOR`; detection witnesses (`GLM()` sets `glm_density`, `LogisticRegression` and
   the default library don't, the two flags exclude each other, `_factor` reads `GLM_FACTOR`, the
   wrapper and interaction reasons fire). No live `tracemalloc` fit runs in the unit tests.
4. **Docs**, `longitudinal-tmle.md` "Memory": the learner paragraph names the `GLM` allowance, its
   readings and its range. "Calibrated with GLM, logistic and linear learners" is corrected.
   `LogisticRegression` gets no allowance: the library doesn't track user-supplied nuisance
   learners (Eric, 11-29), so the doc narrows the 1.33 claim and quotes the 1.17 reading at
   5,000 x 10. `GLM` is the library's own learner, so it gets the allowance.
5. `TRACKER.md` gains a fix-table entry for X166-F8.

Plan review (Opus, 12-15): CHANGES, nine items, all folded in above.

study moved: none. This is a diagnostic calibration, not a validation study, and no registered
study reads the guard.
