# X11 F1 (part (e)) implementation notes: the stacked learned-rule report

Branch `x11-pr-f1` (worktree `/home/user/x11-pr-f1`, from main 3a17ea5). Plan: `X11-wave2-plan.md`
rev 2.1, section 2. The study `learned-rule-stacked` is **not** declared or run yet; every stacked
fit reads experimental (no P11 row keys `stacked`).

## What was built

- **Row 10 removed.** `learned_rule_scheme_refusal` drops the `not cv_evaluation` branch. The
  table in `refuse_learned_rule_composition`, `point-treatment-tmle.md` and the tests is
  renumbered: old rows 11, 12, 13 are now 10, 11, 12 (`repeats>1` with `id=`, bootstrap, weighted
  blip learner). F2 still finds the in-sample row at 9.
- **Shared remedy texts.** `LEARNED_RULE_CONFIGURATION` no longer names `cv_evaluation=True`:
  "cross_fit=True on the engine, or CrossFitting(enabled=True) on the method, with n_folds of at
  least 2 and n_bootstrap=0 (...)". `_LEARNED_RULE_METHOD_CLAUSE` (`crossfit.py`) reads
  "CrossFitting(enabled=True) with n_folds of at least 2". The cluster-fold refusal
  (`_preflight_cluster_validation_folds`) and `refuse_empty_stratum_folds` lose their
  learned-rule special case, so a learned-rule fit is offered the stacked report like an arm fit
  (`learned_rule=` kwarg of `refuse_empty_stratum_folds` deleted). `LEARNED_RULE_REMEDY` (X11 (a))
  is unchanged.
- **Record for every scheme.** `_fit_single` builds `extra["learned_rule"]` whenever
  `learned_rule` is set. Fold-evaluated splits read `detail.fold_estimates` as before; stacked
  splits read `stacked_fold_estimates(nuisance, fluctuations["regime"].targeted, weights)`, the
  weighted fold mean of `Qbar*(d_i, W_i)`, unscaled (descriptive; documented as such).
  `LearnedRuleSplit` gains `scheme` ("fold_evaluated" | "stacked", validated) and
  `fold_masses` (W_v on the mean-one weight scale); `fold_weights` is 1/V under fold evaluation
  and W_v/W under stacked. `LearnedRuleRecord.scheme`; `TARGET_KIND` is now a dict keyed by
  scheme ("fold-mass-weighted data-adaptive value" for stacked); `describe()` names the stacked
  report and the fold-weight range. New constant `SCHEMES`.
- **Truth helper.** `learned_rule_truth` weights the refitted fold values by
  `extra["learned_rule"].splits[0].fold_weights`. It now also refuses a fit with `repeats>1`
  (it silently returned the first split's target before; small addition, not in the plan).
- **Repeats.** `_combine_repeats` passes `influence_variance` (the split's own centred rule) for
  the stacked report and `_second_moment_over_n_squared` for the fold-evaluated report.
- **Identification texts** (`targets/builtin.py`, `study.py` assumption/definition and the
  rendered `sum_v omega_v E_W[...]`) are scheme-neutral: weight 1/V under fold evaluation, the
  fold's share of the rows / weight mass under the stacked report. Identification is fixed before
  the method is chosen, so it cannot name one scheme.
- **Compositions** as the plan states: strata admitted experimental (stratified fluctuation
  unchanged; W-e4 checks it); fold targeting admitted experimental; `repeats>1` on rows mean;
  row 8 (strata + id=) kept for every scheme, its text reworded to cover both reports; row 10
  (old 11, repeats + id=) kept. Strata + fold targeting keeps the general X61 refusal.
- **Support.** No `_support.py` logic change was needed: the key already reads `stacked` and adds
  `unequal_clusters` for any learned-rule fit with unequal sizes. Comments updated in
  `_support.py` and `_support_rows.py`.

## Deviations from the plan

1. **Stored variance factor.** The plan writes the stacked variance as `n^-2 sum_i (Z_i - psi)^2`.
   The shipped stacked regime report stores the centred rule `{n(n-1)}^-1 sum_i (phi_i - phibar)^2`
   (`influence_variance`), and I kept it: switching the learned-rule estimate to
   `covariance_rule="second_moment"` would make `simultaneous_bands` refuse every stacked stratified
   fit (multiplier.py refuses second-moment estimates). Since `phibar = 0` to solver tolerance, the
   stored value is the plan's form times `n/(n-1)`. W-e1 checks the identity against
   `variance * n(n-1)`. The repeats variance is the same centred rule on the mean curve (not
   `n^-2 sum phibar^2`), so R = 1 and R > 1 agree. Docs state the exact form. Under `id=` the
   stacked variance is the shipped cluster-robust variance of cluster totals.
2. **Omitted-variable bound on a stacked fit refuses** (`IMPLEMENTATION_GAP`, X11 (n2)). The
   plan does not mention the bound. The shipped combined representer averages the fold rules with
   1/V; on a stacked fit the value weights them by W_v/W, so reusing it would silently bound a
   different functional. Generalising `_combined_rule_regimes` to W_v/W is straightforward but
   needs its own exact-law bias witness; I refused and added it to roadmap (n2) instead. Docs:
   `validation-methods.md` row, `point-treatment-tmle.md`, roadmap (n2).
3. **User-guide paragraph** (`docs/user-guide/estimands.md`, "Learned treatment rules") said the
   default `CrossFitting()` refuses, and listed wave-1-stale limits (no weights, no strata). I
   rewrote that one paragraph; not in the plan's docs list.
4. **W-e2 unequal split plan** uses a grouped `random_partition` over clusters of unequal size
   (SplitPlan only accepts generator-recorded plans, and row-level V-folds are near equal), so
   the W-e2 fits carry `id=`. The weighted variance check reads the row rule of the clustered
   fit's curve.

## Witnesses (`tests/unit/test_learned_rule_stacked.py`, 22 tests)

- W-e1: exact discrete law of `test_learned_rule_strata.py` (1,000 rows, 3 unequal folds,
  oracle g, `tol=1e-12`), stacked, no strata. `Z_i` rebuilt longhand from the oracle and each
  fold's targeted table; identity holds to 1e-12; stored `variance*n(n-1)` matches to 1e-9; nonzero
  `|s_v| > 1e-2` and cross = -0.441 < -between = -0.068 (stacked variance below the fold second
  moment); drop-the-cross-term mutation fails; fold targeting: `|s_v| < 1e-9`, cross ~ 1e-11. Second
  case on the continuous law at equal folds (80 x 5): the fold-evaluated fit at the same split
  shares epsilon and stores `sum D^2 / n^2`, and stacked = that + cross + between across the two fits.
- W-e2: unequal cluster plan (483 rows, folds 85 to 113), unweighted and weighted: masses,
  `fold_weights = W_v/W`, fold values rebuilt from the targeted fit, point = weighted sum (1e-12);
  1/V mutation off by > 1e-4 (observed 1.5e-4 and 5.9e-4); weighted n_v/n mutation off by > 5e-4
  (observed 1.0e-3); weighted variance = `W^-2 sum w^2 (Z - psi_w)^2 * n/(n-1)`.
- W-e3: repeats=4 = mean of four single-split fits at the split seeds (exact); variance =
  `influence_variance(phibar)`; |median - mean| > 0.002 (observed 0.0027).
- W-e4: exact law with strata, rows and weighted: each stratum estimate =
  `sum_v (W_{v,s}/W_s) psi_{s,v}` (1e-9), the 1/V weighting differs in stratum 0; each stratum's
  pooled score solved (< 1e-9) while some fold's own score > 1e-3.
- Surfaces: record scheme/target/describe; fold-evaluated record keeps 1/V on unequal folds;
  unknown scheme raises; key `("stacked",)`, label experimental, `unequal_clusters` kept; bound
  refuses with X11 (n2) and its remedy runs.
- `tests/unit/test_datasets_treatment_rules.py`: `learned_rule_truth` on an unequal cluster
  plan equals `sum (n_v/n) value_v` from an independent sklearn refit, the 1/V mutation is off by
  > 2e-4 (observed 5.8e-4); repeats>1 refuses.

## Open questions

- Should `LEARNED_RULE_CONFIGURATION` steer callers to the fold-evaluated (supported) report
  rather than the scheme-neutral minimum? I chose the minimum because both fit.
- The bound on the stacked report: generalise (W_v/W combined representer + exact-law witness)
  in this PR or leave it in (n2)?
- Study design (next step): the plan's cluster cell and the reporting row are unchanged by this
  code; the declaration should also state the `n/(n-1)` variance form.

## Review fixes (X11-F1-impl-review.md)

- Q1: both remedies keep the scheme-neutral minimum and end with "cv_evaluation=True on the
  engine (CrossFitting(fold_evaluation=True) on the method) gives the fold-evaluated report that
  the registered studies cover". Q2: the stacked bound stays refused under (n2). Q3: the study
  declaration states the stored variance rule per cell.
- **Behaviour change for both reports (PR description).** `learned_rule_truth` now refuses a fit
  of more than one split (`ValueError`, "the fit must use one split (repeats=1)"). It used to
  return the first split's target in silence, which was wrong for a fit whose estimate is the
  mean over splits. No caller in the repo passes a repeated fit.
