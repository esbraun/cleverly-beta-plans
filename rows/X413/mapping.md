# Where each reason of today goes

Every way the code marks an estimate at cleverly-tmle `810f4aeb`, and its outcome under [the rule](../../guide/cautions.md). Line numbers are in `src/cleverly/`. The plan of X413 checks this list against the code again.
The names here are reason codes. The user sees four cautions: `few_clusters` is part of `thin_data`, and `same_rows`, `limits_bind` and `fixed_weights` are parts of `fit_setting`.

| reason today | outcome |
| --- | --- |
| no matching row; row lacks the kind or family; unmeasured target, custom contrast or reference arm (`_support.py:4870`, `6639`) | nothing printed |
| 20 withholding statuses | no interval, as today |
| `few_cluster`, `few_cluster_estimand`, `unmeasured_estimand`; training clusters of a fold under 4 | `few_clusters` |
| `concentrated_psu`; replicate design under 15 degrees of freedom | `few_clusters` |
| adaptive learner under 40 clusters | nothing when cross-fitted, `same_rows` in sample |
| `sparse_arm`, sparse history, few deciding rows, constant cells of 1% to 10% of the variance | `thin_data` |
| Riesz fits without a count of effective rows | `thin_data`, with the text that no count exists |
| `low_dose_support` | `thin_data` |
| boundary-node supplement | `thin_data` |
| outcome floor with few events | `thin_data` |
| continuous survival at early or late times, sparse curve, jump bound | `thin_data`, counted at the time point; extrapolated jumps `not_solved` |
| continuous longitudinal: followers | `thin_data` |
| continuous longitudinal: share past the cap, weight floor, bounded visits | `limits_bind` |
| score assessment: small top group, few deciding rows | `thin_data` |
| score assessment: tied cut | a note on the table: the group is not the one asked for |
| `estimated_weight` | `fixed_weights` |
| `working_model_projection` | `experimental` |
| learned and optimal rules, longitudinal learned regimens | `experimental` |
| missing covariance between folds of a learned rule | `experimental`, with a sentence that names the setting |
| fixed value beside a learned rule | nothing printed |
| cross-fitted bootstrap; in-sample bootstrap in continuous time | `experimental`, on the bootstrap column |
| Benjamini-Hochberg p-values | `experimental`, on that column |
| exposure ranking, max-T under 4,000 rows (family-wise error 0.08 at 2,000) | a note on the adjusted p-values with the measured rate |
| in-sample learner outside the Donsker classes; design width | `same_rows` |
| reduced regressions of DR-TMLE with over four coefficients in sample | `same_rows` |
| mediation in sample | `same_rows` |
| `g_bounds`, `nuisance_bound`, mediation bounds | `limits_bind`, by the bias they can leave and not by the setting |
| score unsolved; separation; dropped collinear direction | `not_solved` |
| quadrature shift of a continuous working model (`estimators/tmle.py:6215`) | `not_solved` |
| undeclared outcome bounds | `heavy_tail` where a few rows hold the variance, and a sentence under the table for every such fit |
| cluster population; tied policies; one-sided rule; rate condition | sentence among the assumptions |
| row shortfalls (`T16`, two bands, `G39` at five visits) | evidence page |
| policy map, density bins, shift grid, submodel, stopping or kernel option not studied | nothing printed |
| bands: option, draws or family not studied | nothing printed |
| dose response: in sample, weights, kernel, band not studied | nothing printed, or `same_rows` for a flexible learner |
| estimate built outside a fit; E-values, contrasts, ratios, restricted means | the cautions of their inputs |
