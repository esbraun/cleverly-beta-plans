# Fix-20 plan review 1 (Opus medium, 2026-11-25)

Reviewed rev 1. Findings, condensed; dispositions are in plan rev 2.

Blockers
- B1. R's default floor min(ceil(n_eff/20), p) equals p whenever p <= n_eff/20 (n = 2,000 balanced:
  p <= 100), so the default still keeps every covariate; witness and end-to-end tests at
  `min_retain=None` cannot pass. R screens only when p is large next to n_eff (tmle.R:1777, 1780, 1352).
- B2. `_screened` also wraps the dose hazard-table fits (density.py:1468; _nuisance.py:2479-2502),
  the policy classifier's stacked design (policy.py:4428; _nuisance.py:2464, 2617) and the vector
  chain-rule designs (_nuisance.py:2442). Those designs are long/stacked or contain treatment
  columns; today the screen can drop bin or treatment columns. Fold-subset Y has the wrong length
  there and FWL would partial a column of X.
- B3. R fills with `order(abs(cor(A, W)))`, ascending: the weakest treatment predictors. The rev 1
  "instrument-prone" rationale is wrong. The QAW offset is unused in 2.1.1.

Should-fix
- S1. lambda.min is not selection-consistent; at n = 2,000 noise and Z (collider-correlated with C
  given A, picks up shrunk C signal) enter often. Measure keep rates over >= 200 seeds; assert
  ranking/path entry, or construct sample-orthogonal Z; mutation controls must fail on ~every seed.
- S2. Linear partialling of a continuous A leaves nonlinear treatment signal; partial a basis.
- S3. Confounders acting on Y only through A x W are dropped by an additive lasso; R shares it.
- S4. Duplication vs integer weights changes contiguous inner folds; test at fixed alpha/path.
- S5. Inner CV ignores clusters and sort order; groups reach only the final step (_fitting.py:265).
- S6. Route list: drtmle.py:1383 is the fit-count planner; real fits are fit_inner_designs
  (drtmle.py:1100-1112); also cross_fit_companion (_nuisance.py:2515, refused), plan_nuisances
  (3119), IPSI reuses the propensity; no tmle.py route fits g outside fit_nuisances.
- S7. Missed tests: test_adaptive_iptw_api.py:443,477; test_oat_per_arm_support.py:142,440;
  test_composite_missing_data.py:1512-1535; known-mechanism, omitted-variable plug-in, CTMLE
  derivative tests. _mechanism_stack.py:280 string-matches "CorrelationScreener". The support must
  stay inside Wg (test_treatment_covariates.py:297).
- S8. R also screens g.Delta with retainW (tmle.R:1893-1896); cleverly screens only g. Record.
- S9. Continuous-treatment n_eff = n is not R's rule (R gives 5); record or justify.

Nits: F1, F3 correct; F2 also affects categorical A (Pearson vs arm codes). FWL equals unpenalized
A for the path, not for CV error. Canonical R runners set prescreenW.g=FALSE
(tests/studies/canonical_mar_*.py, tests/canonical/*/run_study.R): no result moves. Reword
validation-methods.md:1494 and sensitivity/_summaries.py:68. scikit-learn>=1.8 supports LassoCV
sample_weight. No leakage.
