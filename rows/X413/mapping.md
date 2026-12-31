# Where each reason of today goes

Every way the code marks an estimate at cleverly-tmle `83bee4ba`, and its outcome under [the rule](../../guide/cautions.md). Line numbers are in `src/cleverly/`. [The plan](plan.md) checked the first list, made at `810f4aeb`, against the code again. The second table holds what that check added.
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
| score assessment: tied cut | a note on the table: the group is not the one asked for; `experimental` where a block's edge is near the cut (below) |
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

## Added by the check of 2026-12-31

| reason today | where | outcome |
| --- | --- | --- |
| variance that no deciding row could show, added or only flagged, and its three forms for medians, dropped and derived contrasts | `inference/influence.py:526-545` | `few_events`, with the count of deciding rows of the rarer outcome |
| contrast of policies in `AdaptiveIPTW` that share most rows | `estimators/iptw.py:2306` | `few_rows`, by the 24 deciding rows |
| fold-evaluated or pooled side report of a fit | `estimators/base.py:441` | the cautions of its own estimate, no other text |
| C-TMLE with a patience, folds or repeats that no study used | `estimators/ctmle.py:1195`, `estimators/_option_support.py` | nothing printed |
| Riesz fits: form of the policy, bounded ratio, unbounded or unchecked bound | `_support.py:4214-4225` | `limits_bind` where a limit applies, else nothing printed |
| sieve chosen by the user or by cross-validation, custom final learner | `_support.py` | the rate condition among the assumptions |
| refits of a bootstrap that failed | `inference/results.py:2943` | `not_solved` on the bootstrap column, with the number of failed refits |
| percentile interval outside the average effect | `inference/results.py:2951` | nothing printed |
| score assessment: configuration, weights, clusters, missing outcomes, pairs of arms, folds | `targeting_curves.py:176` | nothing printed |
| score assessment: cut at the edge of a tied block, where the limit is not normal | `targeting_curves.py:176` (`tied_edge`) | `experimental`, by a new condition: the edge within two standard errors of the cut. Today's reads the sample's edge and nearly never fires |
| score assessment: tie rule for a continuous score with atoms | `targeting_curves.py:176` (`atoms`) | nothing printed: the independent review proved the missing step |
| retained label in sweeps of the bounds and in simulated studies | `sensitivity/positivity.py:1844`, `survival/diagnostics.py:1805`, `validation/simulation.py:998` | columns with the names of the cautions |
| tilt or omitted-confounder limits, licensed between studied values only for a `supported` estimate | `validation/_interpretation.py:4762`, `sensitivity/omitted_variable.py:1887` | unchanged. The private record decides until X414 |

The row on the tied edge adds one use to those that the rule lists for `experimental`. It is a gap in the theory and not a missing study, so it fits the definition. The owner can change that before the merge.
