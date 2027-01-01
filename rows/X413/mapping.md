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
| score assessment: tied cut | a note with the fraction of the tied group that is used, so that the requested share is exact; a sentence where a block's edge is near the cut (below) |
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
| hazard working model walk whose `coding_bound` exceeds the score report’s tolerance (X372) | `not_solved` |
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
| score assessment: cut at the edge of a tied block, where the limit is not normal | `targeting_curves.py:176` (`tied_edge`) | a sentence, by a new condition: a block at least one standard error wide with its edge within two standard errors of the cut. Today's reads the sample's edge and nearly never fires |
| score assessment: tie rule for a continuous score with atoms | `targeting_curves.py:176` (`atoms`) | nothing printed: the independent review proved the missing step |
| label in sweeps of the bounds and in simulated studies | `sensitivity/positivity.py:1844`, `survival/diagnostics.py:1805`, `validation/simulation.py:998` | columns with the names of the cautions |
| tilt or omitted-confounder limits, licensed between studied values only for a `supported` estimate | `validation/_interpretation.py:4762`, `sensitivity/omitted_variable.py:1887` | unchanged. The record that decides stays until X414 |

The tied edge is a gap in the theory, but the rule's closed list for `experimental` does not name it. So it gets a sentence, and no use is added to that list.

## Added by the independent review

Each line was read in the code at `83bee4ba`. "Not checked" is a sentence and not a caution: *the number of … could not be counted for this fit*. It is printed once, and the export holds the code with no count. A missing count never counts as a passed one.

| reason today | where | outcome |
| --- | --- | --- |
| arm leverage without a readable count | `estimators/_arm_leverage.py:1225-1231` | "not checked" for `few_rows` |
| arm leverage not corrected; one row holds over half of an arm's variance | `estimators/_arm_leverage.py:101-114` | `few_rows`, with its count |
| outcome model whose columns cannot be counted | `_design_width.py:1491`, `:1562` | in sample: `same_rows` without a count. Cross-fitted: nothing |
| two policies that no row of the sample tells apart | `inference/influence.py:2914-2921` | `few_rows` with count 0. Today's sentence that the interval is no evidence of no effect is kept |
| missing or incompatible records for hidden variance | the same | "not checked" for `few_events` |
| variance for unseen outcomes added, or only flagged | `inference/influence.py:528-543` | `few_events`, and the sentence says which of the two |
| score assessment: under 200 rows in the top group | `targeting_curves.py:125-142` | `few_rows`. Under 50 rows or 40 clusters no interval, as today, and its five local reasons for no interval stay |
| score assessment: under 40 clusters, few deciding rows, silent outcome, constant cell, collinear direction dropped, narrowed limit | `effect_curves.py:1555-1612` | `few_clusters`, `few_rows`, `few_events`, `few_events`, `not_solved`, `limits_bind` by the bias per arm ([formula](build-answers-3.md)) |
| score assessment: fewer than the 800 clusters of the study (`effect_curves.py:1733-1759`), weights, unequal cluster sizes, reference, missing outcomes, arms, folds, replicate design | the same | nothing printed |
| structural nested models: floors of 0, 24 or 40 deciding rows. The 40 holds without clusters too | `longitudinal/structural.py:1222-1232` | `few_rows` at the same three floors. Clusters by `few_clusters` |
| dose response: subset of the density, low degrees of freedom of the influence curve | `estimators/dose_response.py:1271-1274`, `:2041-2055` | `few_rows` by window. The degrees of freedom are printed in the table and carry no caution ([why](build-answers-3.md)) |
| survival: ratio, number of causes, restricted sample | `survival/result.py:209-261` | nothing printed |
| case-control designs, derivatives | `_support.py:4143-4153`, `:4935-4961` | nothing printed |
| max-T: configuration and family size | `exposure_ranking.py:214-264` | the note on adjusted p-values |
| binary outcome; declared bounds | `_support.py:465-474` | binary: nothing. Declared: the assumption that the bounds are true, among the assumptions |
| a learned rule that gives everyone, or all but 5%, one treatment | `_support.py:486-501` | its sentence among the assumptions, beside the `experimental` of the learned rule |
| bootstrap draws lost by a failed refit, by an incomplete input, or by a value that is not finite | `inference/results.py:2412-2453` | `not_solved` on the bootstrap column, with the three numbers apart. Under two draws no interval, as today |

**Warnings are not cautions and stay as they are**, with their category and text: reduced folds and capped weights, levels out of range, truncation, failure of a mechanism, Monte Carlo share, tuning edges, concentrated weights, ignored learner weights, the trial's variance fallback, collaborative failures, Riesz tails and exhausted solvers, weak features, quadrature, and `SparseInfluenceWarning`. The last reads another number than `heavy_tail`: 200 rows with 40 effective ones warn and carry no caution. Only `OutcomeTailWarning` goes, and the replay lists that as an allowed missing occurrence. And six texts lose a word ([plan](plan.md), section 4).
