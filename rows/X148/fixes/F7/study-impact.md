# X148-F7 study impact (2026-12-07)

Plan section "Studies": the only reported quantity part (b) can move is the small-sample df and
acceleration of an unclustered fold-evaluated estimate, which now read its curve uncentred, and
through them a skew-t interval. Part (a) changes no reported estimate or interval.

Method: `study_impact.py` (this folder) runs `draw_and_fit(replicates=1, n=PRIMARY_N, n_jobs=1)`
of every study module under `tests/studies/` that sets `cv_evaluation` and has a `draw_and_fit`,
on cleverly-tmle `claude/x148-f7`. A hook on `ParameterEstimate.__post_init__` compares, for
every `fold_evaluated` estimate built, the new df, acceleration and interval with the old ones
(the same estimate rebuilt under the centred rule). Raw output: `study-impact.jsonl`.

| measure | max over 27 measured modules, 1,322 fold-evaluated estimates (237 skew-t) |
| --- | --- |
| relative change in df | 8.1e-11 (missingness_tilt_inference) |
| absolute change in acceleration | 3.4e-12 |
| absolute change in an interval endpoint | 1.1e-14 (fold_evaluated_cvtmle) |
| relative to the interval width | 3.9e-13 |
| curve mean over its sd | 2.1e-10 |

Modules with no fold-evaluated unclustered estimate in their primary cell (canonical_cvtmle and
learned_rule_stacked report the stacked form; few_cluster_*, clustered_* are clustered, where df
is not read) show 0 estimates. The nine property modules without a `draw_and_fit`
(few_cluster_floor, fold_evaluated_strata_properties, support_cases, repeated_crossfit_properties,
cvtmle_properties, fold_targeted_cvtmle_properties, learned_rule_stacked_properties,
clustered_unequal_properties, clustered_few_cluster_properties) read the fits of the primary
modules above or clustered fits.

Verdict: last-digit rounding only. No study is regenerated. The clustered diagonal change reaches
only `covariance()`, `contrast()` and `ratio()`; `grep` of `tests/studies/` for those calls on a
cv fit finds none.

The adaptive TMLE cv form (`adaptive_tmle_trial`, `adaptive_tmle_selective`) keeps the df it
shipped with, centred once over all rows (its curve mean over sd reaches 3.6e-3, so an uncentred
or within-fold reading would move its intervals by up to 0.1% of the width). Both modules,
re-measured on the final code, show 0 change in df, acceleration and interval. The within-fold
reading is X148-F11, which regenerates those two studies under a reviewed brief.
