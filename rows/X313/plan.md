# X313 plan: price the leverage of a clustered arm once

Rev 5, 2026-12-23

Code is cited at cleverly-tmle `fc29f27c`. `I` is `src/cleverly/inference/influence.py`, `C` is
`src/cleverly/inference/cluster.py`, `L` is `src/cleverly/estimators/_arm_leverage.py` and `S` is
`src/cleverly/_inference_status.py`. Evidence: [scope.md](scope.md), [pilot/results.md](pilot/results.md).

## 0. Sources read

| source | what it gives |
| --- | --- |
| `861e276f:rows/X151/fixes/F5/v0212/plan.md`, section 4.3 | the exact expectation of an arm's residual variance after a one-parameter fluctuation, which section 2 extends |
| `861e276f:rows/X151/fixes/F5/plan.md`, lines 850 to 980 | why a cluster-count df was rejected in X151, answered in section 1 |
| `861e276f:rows/X151/fixes/F18/step7/result.md` and its review | the jump at the count floor and the exception this row owns |
| `861e276f:rows/X151/sources-1.md`, line 13 (Imbens and Kolesár 2012, NBER 18478, read first-hand 2026-12-07) | the Bell-McCaffrey df matches two moments of a clustered variance to a scaled chi-square under a working covariance |
| X318 (closed): cleverly-tmle `docs/technical-reference/structural-dynamic-effects.md`, "Clusters" | the closed form of that df for one mean from cluster shares, and `deciding_clusters_df` |
| [plan review 1](plan-review-1.md) | the scale error in the rev 1 df, and the exact df of a two-arm variance |
| [plan review 2](plan-review-2.md) | the factor prices the arms' part only, and a contrast can read several centring masses |

Not read first-hand here: Bell and McCaffrey (2002), Satterthwaite (1946). The docs already cite them for the
same moment match. Section 2 derives what it uses, and the new text cites them for the method's name only.

## 1. Scope

**Cause.** Two defects, both in the clustered path of the arm leverage correction.

1. *The factor prices leverage twice.* A clustered variance is already the delete-one-cluster one: `_leveraged_sums`
   (`C:190`) divides each cluster's total by one minus its share. After a solved fluctuation an arm's residual totals sum to
   zero, so that division inflates them too. X151's F5 plan (line 865) said that this leverage "belongs to the centring", so
   nothing is counted twice. That is wrong. At equal clusters that each hold the arm, the base variance is already unbiased for the arm's
   residual part under independent rows, and `ArmLeverage.factor` (`I:1681`) then multiplies it by `(c + 1)/(c - 1)`: 1.22 at 10 clusters.
2. *The df is held, not computed.* `LeverageCorrection.df` (`I:1822`) reads the arm's **rows** above the count floor and 1
   below it. On a fit with treatment assigned by cluster it falls from about 38 to 1.

In the committed `few_cluster_point_estimands` record, 5,217 of the 5,248 controls lost to an over-wide positive belong to
the estimates that take this factor. At 10 clusters the median SE ratio of a kind that takes the factor is 1.16 to 1.49, and of a kind without it 0.85 to 1.02.

**Ships**, on clustered fits only.

1. The factor becomes the unbiased level of each arm's residual part *relative to the base variance the fit reports* (section 2), between 1 and 2, and it multiplies
   that part only. Today it multiplies the whole variance, the plug-in part included.
2. The df of every corrected estimate is the smallest of today's reference, the Bell-McCaffrey df of the reported variance
   and the df of its deciding clusters (section 2), on both sides of the count floor. The hold at 1 goes.
3. The label at the count floor stays, with its text. A fit there is short without a correction (0.80 to 0.93).
4. A registered study, `clustered-arm-reference`, and a new revision of `sparse-arm-support` that closes the
   0.2.12 exception (section 5).
5. A contrast or a ratio built after repeated splits takes the correction, clustered or not. Today it takes none: with 3
   splits and no clusters the ATE reports an SE of 0.0950 and `contrast(ey1 - ey0)` one of 0.0890. Review 1 found it.
6. The rerun of `few_cluster_point_estimands`, which this row owns, and of the other studies with
   `X313-few-cluster-width` reds.

**Unchanged.** Point estimates, curves, base variances, every fitted estimate without clusters, `ARM_SUPPORT_FLOOR` and its siblings, the few-cluster
floors, every label, and every estimate without a derived count (learned rules, stochastic
regimes, MSM coefficients, projections, `LTMLE`, the structural models). One status can change: `ratio()` after repeated splits is experimental today because its uncorrected interval differs from
the registered ratio's (`_same_log_interval`, `base.py:172`). With item 5 the two agree, and it takes the registered ratio's own status, as it does on one split.
The evidence is the registered ratio's, because the two intervals are then the same numbers. Three rows of `POINT_RATIOS` have repeated splits: `T05.binary` (`repeated-crossfit-tmle`), and `AI.known_arms.targeted.repeated` and
`AI.known_arms.one_step.repeated` (`adaptive-iptw-repeats`). A fit outside them stays experimental.

**Pilot.** Same fits, both rules ([tables](pilot/results.md)). TMLE differences, means and attributable
effects, 220 cell-estimates of 1,000 to 12,000 fits:

| reading | shipped | this plan |
| --- | --- | --- |
| SE over SD: smallest, median, largest | 1.01, 1.13, 1.47 | 0.94, 1.00, 1.09 |
| coverage: smallest, median, largest | 0.933, 0.963, 0.990 | 0.919, 0.952, 0.975 |
| width over the uncorrected, by-cluster law, ATE: count in [1.7, 2), then [2, 2.3) | 9.67, 1.50 | 1.84, 1.71 |
| the same, treated mean | 11.23, 1.72 | 2.34, 2.01 |

Coverage is below 0.935 in 19 of the 220, all at 6 to 12 clusters on 1,000 fits (one Monte Carlo SE is 0.008). 16 of them are arm means of a binary outcome,
0.919 to 0.934, with an SE ratio of 0.95 to 1.03, so the shortfall is mostly the skew of the estimate and not the variance. They sit below the arm-mean
floor of 15 and stay labelled. The shipped interval hides that skew under extra width. The other three are contrasts, 0.928 to 0.933. The reruns of 5.3 read those laws with
many more fits, and they decide the floors.

**Rejected.**

| alternative | reason |
| --- | --- |
| no factor on clustered fits | right at equal clusters, short where one arm sits in few clusters: SE over SD 0.87 and coverage 0.904 on `site`, 0.931 to 0.941 on `ct_equal100` |
| keep `b = 0` and divide the double count out | adds a second-order allowance that the t reference already carries. X151 needed it with a df read on rows |
| the delete-one-cluster refit of the fluctuation, in closed form | reads the outcome residual of the cluster that dominates. SE over SD reached 1.76 on the `site` ATE and 14.7 on the `site24` ATT |
| the df of the arm with the fewest clusters (X151's "factor and df on vs_cl") | a bound, not the df of the contrast. It covered 0.978 to 0.986 on `ct_equal100`, which is why X151 rejected a cluster df, and 0.982 to 0.991 on the ATE and ATT of the `site` laws here. This plan's df covers 0.955 to 0.961 on `ct_equal100` |
| the exact Bell-McCaffrey df alone | right under its working law, and short when rows in a cluster are correlated and clusters differ in size: it covers 0.932 on the `siteu` ATT, and 0.915 of the fits below the floor. In [correlation.py](pilot/correlation.py) it covers 0.877 to 0.943 when a cluster is fully shared |
| the deciding-clusters df alone | one too large when a contrast reads only some of the arms: 0.941 for two of three arms at 3 clusters each, against 0.953 for the exact df |
| the review's approximation, a factor of 3 with 31 df | suggested by the draws it would be judged on, with no derivation |
| withhold below three deciding clusters, as X318 does for an SNMM estimate | the estimate is already labelled at the count floor, its interval covers there (0.98 to 1.00), and withholding would replace one cliff with another |
| the factor on the whole variance (revision 2 of this plan) | over-prices an arm mean, whose plug-in part is about 38% of its variance on `site24`: SE over SD 1.07 to 1.08 there, against 1.02 to 1.03. Differences barely move, because their plug-in part is small |
| a cap of 3 or 5 on the factor | mends the ATT where one cluster holds nearly all of the reference arm (0.924 and 0.940 on `site24` for counts under 1.3, against 0.918), and widens every other estimate: SE over SD 1.08 to 1.13 for the `site24` ATE and ATT ([pilot/cap.txt](pilot/cap.txt)) |
| the same rule on unclustered fits | validation scope, not theory. `sparse-arm-support` validated `b = 0` there, where the second-order allowance sits in the factor and the df counts rows. This rule puts it in the df. Their df has a floor of 5, which bounds the step at the count floor to 31% of width, against a factor of 5.6 here |

**The `X313-held-factor` red** (`ctmle_oat_per_arm_parametric`, `kappa_cubic` EY0, SE/SD 1.071) is an unclustered fit, so this rule does
not reach it. It is over-wide on labelled fits. It stays red under F45, narrowed to that part
(open question 2).

**X318.** No overlap in behaviour: it changes `StructuralNestedMean` only. This row reuses its helper
`deciding_clusters_df`, and both edit `C`, `I` and `S`. So implementation starts from a main that holds X318, or
from its branch `claude/project-thread-hp3eyb` once its study passes.

## 2. Theory

The estimand, identification, point estimate, influence curve and remainder do not change. No nuisance is
fitted on an estimated index here, so this row adds no linear remainder. `DRTMLE` keeps the status and the limits
it has.

**Setting.** For arm a with clever covariate h and weights w, let cluster g have leverage mass `l_g` (its share of
`sum w h^2`) and variance share `q_g` (its share of `sum w^2 h^2`), as `arm_leverage` computes them (`I:1550`). The fitted residual total of cluster
g is `R_g = U_g - l_g sum_h U_h`, with `U_g = sum_{i in g} w_i h_i e_i`. If the working variance of `U_g` is proportional
to `q_g`, then in units of `Var(sum U)`

    Cov(R) = diag(q) - q l' - l q' + l l'.

This is exact under independent rows of one variance. It also holds under within-cluster correlation whenever the
totals' variances keep the proportions `q`.

**The base.** The reported variance is a quadratic form in the cluster totals. With centring shares `s_g` over the J
clusters the estimate reads, the residual part has `sum_g R_g = 0`, and its base expectation is

    E_a = sum_g k_g ( q_g (1 - 2 l_g) + l_g^2 ),      k_g = ((J - 1)/J) / (1 - s_g)^2.

The target is 1. So the unbiased level of arm a relative to the base is `1/E_a`.

- J equal clusters with `l = q = s = 1/J` give `E_a = (J/(J-1)) (1 - 1/J) = 1`: no correction is due. The shipped factor there is
  `(J + 1)/(J - 1)`.
- An arm held by J/2 of J equal clusters gives `(J - 1)/(J - 2)`.
- `E_a` equals the brute-force expectation of the shipped `influence_variance` to 1e-8 on four designs, weighted and
  by-cluster ones included (`pilot/exact-check.txt`).

*Fold-evaluated fits* centre inside each fold (`C:415`). For V folds, `E_a` is the sum over folds of
`(W / (V W_v))^2 tr(M_v Cov(R)_v)`, with `W_v` the averaging mass of the fold and `M_v` the same centred form on the fold's clusters. The fold total of `R` is not zero, so the full
covariance block is needed. It has a closed form in the fold's sums of `q`, `l`, `s` and their products, so it costs O(J).

**The factor.** `m_a = min(max(1/E_a, 1), 2)`. With `V_0` the base variance and `B_a` the base variance of arm a's residual part alone (`T_a` below), the reported variance is

    V = min( V_0 + sum_a (m_a - 1) B_a,  max_a m_a V_0 ),

and the stored multiplier is `V / V_0`, never above 2. `E_a` is the level of the arm's residual part, so it corrects that part and nothing else. The plug-in part is a plain
mean of cluster totals, which the base already prices without bias.

- *Floor 1.* Where `E_a > 1` the base is conservative for that arm. The correction never narrows the base variance, whose own
  evidence is the few-cluster and concentration studies.
- *The bound `max_a m_a V_0`.* A guard, not a derivation. The sum treats the residual parts as independent. In a contrast whose inputs read the same rows (`att - ate`, or a stratum against the whole) those parts largely cancel in `V_0`,
  and nothing cancels in the added term: without the bound `V / V_0` has a median of 4.2 and a maximum over 500 for `att - ate` on `site24`, and SE over SD is 1.67. With it the four laws read 0.96, 0.99, 1.09 and 1.04 and cover 0.952 to 0.993 at the df below
  ([pilot/contrast.txt](pilot/contrast.txt)). On a fitted estimate it binds where an arm's residual part varies more than the whole curve: in 1% to 75% of the fits at few clusters (review 4). It moves coverage by at most 0.008 and SE over SD by at most 0.02 there, and one rule for
  all keeps `ey1 - ey0` equal to the ATE. The df of such a contrast ignores the shared rows, and no study covers it: the docs say so.
- *Cap 2.* It binds where `E_a < 1/2`, which with small `s_g` is the count floor `1 - 2A + B < 1/2`. There one cluster holds more than half
  of the arm and `1/E_a` grows without bound. `m_a` is continuous at the cap.

**The df.** Everything is on the scale of the curve that the variance reads. Let `T_a` be the arm's fitted residual totals by cluster
*as they enter that curve*, and `P = T - sum_a T_a` the rest, the plug-in part (for a PAR or a PAF it also holds the outcome mean's own part). `T_a` is the cluster total of `w h e` of
`arm_leverage` times three terms.

1. The outcome range of the scaler.
2. `n / W`, with n the rows of the fit and W the total weight the estimate averages over: all rows, the stratum, the treated rows of an ATT, the reference rows of an ATC. A
   fold-evaluated fit has one value a fold, `n / (V W_v)`. `M` carries no scale.
3. The arm's slope: 1 or -1, `1/mu_a` or `1/(mu_a (1 - mu_a))` on a log ratio, -1 for a PAR and `-1/E[Y]` for a PAF.

Revision 1 left out the ATT mass and the PAR and PAF slopes. That put the ATT's residual into its plug-in part, and cost it 0.022 of coverage on `site`.

Let `c_g` be that second term for the fold of cluster g, over its value for the whole fit: 1 for every cluster when the fit is not fold-evaluated. With `D_c = diag(c)`, the working covariance of the uncentred totals is `C = sum_a C_a + C_P`, with

    C_a = V_a D_c (diag(q_a) - q_a l_a' - l_a q_a' + l_a l_a') D_c,      C_P = V_P D_c diag(t) D_c,
    V_a = |T_a|^2 / max( sum_g c_g^2 (q_g (1 - 2 l_g) + l_g^2),  (1/2) sum_g c_g^2 q_g ).

`c` enters the diagonal squared. `t` is the squared averaging mass, summed to 1, and `V_P` is set so that the base variance of a total with covariance
`C_P` equals the base variance of `P`. The plug-in part may be fully shared in a cluster, so its
variance goes with squared mass. With `M` the matrix of the base variance, fold blocks included, two degrees of freedom follow. The reported form gives arm a's own block the weight `m_a`, the plug-in block `m_P = 1`,
and each cross block 1, so with i and j over the arms and P

    d_1 = (sum_i m_i tr(M C_i))^2 / ( sum_i m_i^2 tr(M C_i M C_i) + sum_{i != j} tr(M C_i M C_j) )   (Bell-McCaffrey, the reported form)
    d_2 = deciding_clusters_df( sum_a V_a D_c^2 q_a + V_P D_c^2 t )                               (the clusters that decide the estimate)
    df  = max(min(D, d_1, d_2), 1),

with `D` the smaller of today's cluster reference (`cluster_reference_df`, `C:1942`, or `fold_evaluated_reference_df`, `C:2002`) and the row count less one. The
bound on `V` does not enter the df. The row cap on weighted fits (`ARM_DF_CAP_SCOPE`) is dropped on a clustered fit, because both terms read the weights.

- *Why `d_1`.* It is the two-moment match for the variance that is reported, under the working law. Each arm is centred on
  its own, so two arms of K clusters give `2K - 2`, where `d_2` gives `2K - 1`.
- *Why `d_2` too.* `d_1` trusts the working law to say how much a dominant cluster varies. A cluster of m correlated rows varies more than `q` says, and its own
  residual cannot show it, because the arm mean follows that cluster. `d_2` counts the clusters that set the estimate, so it does not lean on
  that residual. In [correlation.py](pilot/correlation.py), with cluster totals fully shared and a cluster that holds 45%, 60% and 80% of an arm, the SE is 0.75, 0.61 and 0.41 of
  the SD. `d_1` covers 0.937, 0.928 and 0.877 there, and the smaller of the two 0.953, 0.967 and 0.982. With independent rows the smaller one covers 0.950 to
  0.991, the top only where one cluster holds 60% or more.
- *Continuous.* Both are smooth functions of the shares, and there is no switch at the count floor or at 40 clusters.
- *At the floor.* X151 held the df at 1 because the variance "has under one degree of freedom" there. That is true of two equal clusters. One cluster with half
  the arm among many small ones gives `d_2` near 4. `d_2` tends to 1 as its share tends to 1.
- *Outcome dependence.* No single cluster's residual enters. The outcome enters through the pooled `V_a` and `V_P`, which are themselves noisy when few
  clusters decide. So the study also reports coverage for counts in [3, 5) and [5, 8).

`M` and `C` are diagonal plus low rank in each fold block, so both traces cost O(J).

*What stays short.* Where clusters differ in size and rows in a cluster are strongly correlated, the working shares understate a large
cluster, and the SE is short of the SD. The df makes up the coverage. The docs state this limit.

*First order.* With bounded cluster sizes and average positivity every share is `O(1/J)`. So `m -> 1` and both df grow with J, and the limit
theory is untouched.

**Several centring masses.** A contrast of two strata, or of an ATT with an ATE, centres each input at its own mass (`_input_terms`, `results.py`). So the form is defined on
pieces, and a fitted estimate is the case of one input. Input i reads `J_i` clusters, and has gradient `g_i`, centring shares `s_i` and `H_i = sqrt((J_i - 1)/J_i) diag(1/(1 - s_i)) (I - s_i 1')` on those clusters, 0 elsewhere.

- The base variance is `V_0 = |sum_i g_i H_i S_i|^2 / n^2`, with `S_i` the input's cluster totals, as `cluster_terms` builds it today: each input has its own `(J_i - 1)/J_i`. A fold-evaluated fit has one such block a fold.
- Arm a enters with `G_a = sum_i g_ia H_i`, `g_ia` its slope in input i times `g_i`. So `B_a = |G_a T_a|^2 / n^2` and `E_a = tr(G_a Q_a G_a') / (sum_i g_ia)^2`, with `T_a` at gradient 1 and `Q_a` the working covariance
  `diag(q) - q l' - l q' + l l'`, with `D_c` on both sides in a fold-evaluated fit: the denominator is the variance that the arm adds to the estimate, in the same units. An arm whose slopes sum to 0 adds none, and its totals stay in the plug-in part. With one centring this is the `E_a` above.
- The plug-in totals are what is left, `Z_P = sum_i g_i H_i S_i - sum_a G_a T_a`. Their working covariance is `W_P = V_P H_P diag(t) H_P'`, with `H_P` the `H` at the centring share
  `p = sum_i |g_i| s_i / sum_i |g_i|`, `t` in proportion to `p^2`, and `V_P` set by `tr(W_P) = |Z_P|^2`. In a fold-evaluated fit `D_c` stands on both sides of `diag(t)`.
- `d_1` is the formula above with `tr(M C_i M C_j)` read as `tr(W_i W_j)`, `W_a = V_a G_a Q_a G_a'` with `V_a` read from `T_a` at gradient 1. `d_2 = deciding_clusters_df( sum_a (sum_i g_ia)^2 V_a D_c^2 q_a + V_P D_c^2 t )`. With one input both are the fitted form by identity.
- *An input that stores no record* has no arm: its whole curve is plug-in. So `ey1 - ey_obs` corrects its treated arm alone. If a clustered input stores a record without cluster arrays, its pieces cannot be read, and the contrast takes no factor, the smallest df of its
  inputs and the label of the worst one, and it is experimental. It never falls back to today's factor.

**Post-fit contrasts.** The derived estimate merges arms by key as today (`_contrast_arms`, `I:3467`), at the sum of their gradients within each centring. So on one split `ey1 - ey0` equals the fitted ATE. Two regimes that share rows are different: the fitted `ate_regime` stays uncorrected, as `regime_counts` decides today, and
a contrast of the two regime means takes the bounded form.

**Repeated splits.** Each draw r has its own arms, curve and centring, so it has its own multiplier and df. The median estimate takes the largest multiplier and
the smallest df: today's rule for the factor (`_record`, `L:851`), applied to both. A contrast or a ratio after repeated splits does the same:

1. each draw returns its raw derived estimate and its record, at that draw's gradient, curve and centring;
2. the median is taken over the raw estimates (`median_derived`, `results.py:1241`);
3. the combined record is applied once, before the callback map of the result and before the case-control map, in the order of `_unreported_ratio` (`base.py:1500`).

Each draw's arms are read again from its nuisance and fluctuation, as `_unreported_ratio` does, so nothing new is stored on a result. The route is `_leveraged`'s in `tmle.py`: `arm_counts` for arm estimands,
`regime_counts` for deterministic regimes, and no correction for the composed and continuous fits that carry only a label. An unclustered fit uses its own factor in the same steps.

**One row in each cluster.** Such a fit has the base variance of the same data without `id`, and takes this rule. At 120 rows and a count of
13 the factor is 1.07, against 1.17 without `id`. The difference is where the second-order allowance sits: in the df here, in the factor there. Both rules are valid, and the docs say that the two intervals differ by a few percent. Routing
such a fit to the other rule would make the interval jump when a second row joins one cluster.

**Refit variances.** A cluster jackknife or a replicate variance takes no factor today (`apply_leverage`, `I:3500`). It keeps that, and
its df becomes `min(D, d_1, d_2)`.

## 3. Code

| where | change |
| --- | --- |
| `C`, beside `influence_variance` | `ClusterForm`: the base variance on pieces, each with its centring shares, gradient and fold blocks, held as diagonal plus low rank. `level(arm)` is `E_a`, `part(arm)` is `B_a`, `variance()` is the bounded V and `reference_df()` is `d_1`. `d_2` calls X318's `deciding_clusters_df` |
| `I:1620` `ArmLeverage` | new read-only arrays over all J clusters of the fit, 0 where the estimate does not read, with the mask of the clusters it reads (a control cluster of an ATT has share 0 and is read): `cluster_mass`, `cluster_share` and `cluster_total` (`T_a` at gradient 1), `centring` and `read`, `None` when unclustered, and `level` (`nan` when unclustered). `factor()` returns `1/level` between 1 and 2 when it is finite. Today's form serves only a record with `cluster_mass` `None`, an unclustered one. `concentrated` stays |
| `I:1700` `LeverageCorrection` | new fields `cluster_df` and `cluster_multiplier` (`V / V_0`), which `multiplier` returns when it is set. `df` returns `max(min(label_count - 1, cluster_df), 1)` when it is set, and ignores `cap_count` and the hold. The unclustered branch is unchanged |
| `L:414` `arm_counts`, `L:525` `_piece`, `L:654` `regime_counts` | keep the per-cluster vectors, on the fit's cluster coding, with the mask from `_read_clusters` (`C:205`). `_piece` takes the scale of section 2 |
| `L` `_gradient` | returns -1 for a PAR and `-1/E[Y]` for a PAF. A one-arm record's share does not change |
| `L:851` `_record` | takes each draw's curve and centring beside its counts, and computes `level` and `cluster_df` a draw. A record on a refit variance gets `cluster_df` only |
| `L:921` `with_arm_leverage` | takes the draws' reports and the `ClusterReference`. Callers: `tmle.py:5265`, `tmle.py:5297`, `base.py:1577` |
| `I:3417` `shared_leverage` and its callers in `results.py` (`:995`, `:1854`) | the derived record recomputes `level` and `cluster_df` from merged arms and the derived curve. `results.py:1206` and `two_phase.py:1457` pass a record on. The second maps the curve, so it recomputes the df |
| `base.py:1200` (`contrast`) and `base.py:1382` (`ratio`) | the three steps above, through one helper shared with `_unreported_ratio`. `median_derived` gains an optional second return of each draw. Its callers in `structural.py:4542` and `longitudinal/estimator.py` (`:2846`, `:3034`, `:3460`) do not change |
| `sensitivity/marginal.py:1218` | reads `leverage.df`, so it follows. Its text is checked |
| `S:185` to `S:268` | comments of `ARM_LEVERAGE_ALLOWANCE`, `ARM_LEVERAGE_COUNT_FLOOR` and `ARM_DF_CAP_SCOPE` say that they rule unclustered fits. `CLUSTER_ARM_ALLOWANCE`, its shapes and `cluster_arm_allowance` (`L:165`) are deleted with the revision of 5.2, because `tests/studies/sparse_arm_support.py` pins the constant (`:361`, `:944`). Until then the term stays 0 |
| `S`, `_summary/vocabulary.py`, `CONCENTRATED_LEVERAGE_NOTE` (`L:96`) | the note keeps "One row or cluster holds more than half" and drops "under one degree of freedom", which is false among many small clusters. The glossary note that the df fall "as fewer rows carry" the uncertainty says clusters on a clustered fit |

Memory is `4 J` floats an arm and estimate. No learner is added, read or tracked, so the nuisance standard holds.

## 4. Tests

- `ClusterForm.level` equals the brute-force expectation of the shipped `influence_variance` and `cross_validated_variance` to 1e-10,
  on unit and weighted rows, unequal clusters, by-cluster treatment, a stratum and an ATT's centring. **Mutations** that must fail it: `s = 0`, `l` for `q`, the
  cross terms dropped, the fold blocks read as one.
- Exact values: 1 at J equal clusters, `(J - 1)/(J - 2)` with treatment in half of them. The mutation "today's
  factor" fails both.
- Continuity: on a one-parameter family of designs whose largest cluster grows through the floor, with counts from 1.3 to 4, factor, df and half-width change by under 2% a step
  of 0.01 in the count. Below 1.3 the t point alone can move by more. Today's rule must fail this.
- The factor leaves the plug-in part alone: with the arm residuals set to 0 the reported variance is the base variance, and on an arm mean it equals the bounded form of section 2 from a dense build, on one design where the bound does not bind and on one where it does. The mutation "factor on the whole variance" fails on the first.
- *Scale.* With every fitted value held fixed, the curve is linear in the outcome. Its derivative in one treated or control row's outcome equals that row's part of
  `T_a` (plus the outcome mean's part for a PAR or a PAF). Cases: a continuous outcome of range 40, an ATE, both arm means, an ATT, an ATC, a PAR, a PAF, a log risk ratio and log odds ratio, a stratum, a fold-evaluated
  stratum with unequal rows, and a weighted fit. Mutations that must fail: PAR slope 1, PAF slope 1, the `1/P(A = 1)` of the ATT dropped, the range dropped.
- `d_1` equals a dense trace built from the shipped variance function itself (its values on basis vectors) to 1e-10, on one block and on fold blocks, for the same cases and a three-arm contrast. Exact
  values: `K - 1` for one arm of K equal clusters, `2K - 2` for two arms of K among 3K clusters. Also `ate[S=0] - ate[S=1]` and `att - ate`, whose stored base variance the form must reproduce. Mutations: plug-in part dropped, the arms centred together (`2K - 1`), fold blocks read as one, shares by row, one centring for all inputs.
  The dense `C` is taken from simulated residual totals (rows of one variance, fitted arm means removed) and simulated plug-in totals, on folds of unequal size and mass, not from the plan's formula. Further mutations: `c` in place of `c^2` on the diagonal, the base form (every `m` 1) for `d_1`, `D_c` dropped from the plug-in block, one common
  `(J - 1)/J` for two strata that split the clusters 8 and 16.
- `att - ate` and `ate[S=0] - ate` on a by-cluster design with counts near 2: `V / V_0` is at most `max m_a`. The unbounded sum fails.
- `ey1 - ey_obs` agrees with its dense build, and so does the PAR with its own. No clustered path returns today's factor. That is a mutation.
- `d_2` equals `deciding_clusters_df` of the shares built by a row loop, a log risk ratio with arm means 0.05 and 0.3 included (the mutation "slopes dropped" fails there). The pieces form with one input equals the fitted form to 1e-10. The df is the smallest of the three terms, with a design where each one binds.
- `contrast(ey1 - ey0)` equals the ATE in value, SE, df and interval on one split, on 3 and on 11, clustered and not. The contrast of two regime means equals the fitted `ate_regime` in the same cases, for regimes that share no row. With shared rows the fitted one has no factor, and the built one is at most `max m_a` times its base. A
  case-control fit keeps the order of its map. A composed fit keeps no record. The mutation "no correction after the median", which is today's code, fails.
- After repeated splits `ratio()` equals the registered ratio and takes its status, supported on a fit where that is supported and experimental where it is not: `T05.binary`, both repeated `AI.known_arms` forms, and one fit outside them. The longitudinal and structural
  callers of `median_derived` return the same bits as before.
- The count-floor label is present below the floor and absent above it, on a by-cluster fit. The mutation that drops the label fails.
- Jackknife and replicate fits keep their variance and take the df. A fold-evaluated fit never exceeds `J - V` df.
- Unchanged bit for bit: every fitted estimate without clusters in `test_arm_leverage*.py`. One row in each cluster: the base variance equals that of no `id`, and
  the factor and df are the ones of section 2.
- Omitted-variable limits at zero strength equal the estimate's `ci` on a clustered fit whose factor and df both differ from today's, and so do the E-value's limits.
- Zero-weight rows, a weight rescale and a relabelling of clusters change nothing. `save()` and `load()` keep the fields.
- `result.covariance()`, bands and the truncation sweep reproduce the estimate's own factor.
- Rewritten because the rule changed: the clustered cases of `test_arm_leverage.py` (`:422`, `:863`, `:896`, `:967`, `:1065`) and
  `test_arm_leverage_derived.py` (`:312`, `:356`, `:705`, `:760`). Also the records and pins that a rerun of 5.2 or 5.3 moves: `test_few_cluster_floor_design.py`
  (`:1785`, `:1850`, `:2145`, `:2389`), `test_few_cluster_point_estimands_record.py` (`:153`, `:201`), `test_fold_training_floor.py:65`, `test_red_cell_ledger.py` (`:104`, `:168`) and
  `test_sparse_arm_support.py:688`. Each is listed in the PR body.

## 5. Studies

### 5.1 `clustered-arm-reference` (new, registered)

**Laws** ([pilot/fresh.py](pilot/fresh.py)). None is a law of the studies that suggested the rule. Cluster covariate X and row covariate W are standard normal, `u` is a
cluster effect, and `logit P(Y = 1) = -0.3 + 0.6 A + 0.6 X + 0.5 W + u`. The propensity is a correct logistic GLM. The outcome GLM is main effects: it is the
logistic-normal margin only approximately, which a correct propensity covers. Truths are exact quadratures. Stacked cross-fitted `TMLE` with five
grouped folds, unless the row says otherwise.

| cell | clusters | treatment | fits |
| --- | --- | --- | --- |
| `site` | 80 of 25, `u` SD 0.4 | by cluster, logit `1.4 X` | 80,000 |
| `siteu` | 80 of lognormal size (mean 25, log SD 0.8, at least 5), `u` SD 0.8 | as `site` | 80,000 |
| `site24` | 24 of 30, `u` SD 0.4 | by cluster, logit `0.7 X` | 80,000 |
| `within14` | 14 of 10 to 50, `u` SD 0.6, `u` by A SD 0.8 | by row, logit `0.6 W + 0.3 X` | 40,000 |
| `insample14` | as `within14`, in sample | | 40,000 |
| `fold15` | 15 of 30, else as `within14`, fold-evaluated (no ATT: the fit refuses it) | | 40,000 |
| `thin` | 150 of 12, no X term | by row, 0.7 in 40 clusters and 0.03 elsewhere | 40,000 |
| `weights` | 60 of 20, `u` SD 0.4, one lognormal weight a cluster, log SD 0.7 | by row, as `within14` | 40,000 |
| `drtmle14` | as `within14`, `DRTMLE` with a declared mechanism | | 4,000, reported |

The ATE, both arm means and the ATT are gated in every cell but the last. A clustered ATT stays experimental on every estimand (F44 part d): this study adds
evidence on it and moves no status.

**Denominator.** Every requested fit counts in the overall coverage gates: a fit with no point estimate or no interval is a miss there. It is left out of the SE ratio. It has no count, so it enters
no gate by count, and the lost share is reported beside those. More than 1.5% of such
fits in a cell is a failure. The pilot lost 65 of 12,000 to separation on `site24` and 26 of 4,000 to the effective-cluster floor on `weights`. Counted as misses they
lower the coverages below by at most 0.007.

**Gates.** Intervals are two-sided 99%, exact for a proportion and bootstrap for a ratio.

| gate | rule |
| --- | --- |
| coverage, low | the lower end is at least 0.935 |
| coverage, high | the upper end is at most 0.98. F45 asks for a rule that does not over-cover |
| width | the interval of the root-mean-square SE over the SD lies in [0.93, 1.07] |
| both sides of the floor, `site*` | coverage over fits with a count under 2, and over [2, 3), each has a lower end of at least 0.935 |
| no jump, `site*` | the median width over the uncorrected in [1.7, 2), over that in [2, 2.3), has an upper end of at most 1.3 |
| label | the shipped label equals "row count under its floor, or count floor", recomputed from the design, in every fit. It is read from the sparse-arm status, or from the count-floor note in the support reason where the few-cluster status outranks it (`site24`, `within14`, `insample14`). Outranked fits are counted, as `outranked_below_floor` does in 5.2 |

The jump bound comes from the rule. In an arm with one dominant cluster among many small ones, the counts 1.85 and 2.15 at the middle of the two bins give t points of 4.66 and 4.03 on
the deciding df and factors of 2 and 1.87: a ratio of 1.20 with no jump at all. The bound allows 8% more.

**Forecast** (4,000 fits a cell, 8,000 on `fold15`, 12,000 on `siteu` and `site24`; [pilot/sizing.txt](pilot/sizing.txt)).

| cell | coverage, ATE and arm means | coverage, ATT | SE over SD, all | today's | no factor |
| --- | --- | --- | --- | --- | --- |
| `site` | 0.955 to 0.964 | 0.951 | 0.97 to 1.00 | 1.13 to 1.14 | 0.83 to 0.88 |
| `siteu` | 0.960 to 0.968 | 0.946 | 0.96 to 0.99 | 1.11 to 1.17 | 0.81 to 0.86 |
| `site24` | 0.966 to 0.975 | 0.959 | 1.02 to 1.05 | 1.20 to 1.24 | 0.89 to 0.92 |
| `within14` | 0.946 to 0.953 | 0.958 | 1.00 to 1.02 | 1.10 to 1.12 | 0.99 to 1.01 |
| `insample14` | 0.945 to 0.950 | 0.950 | 0.99 to 1.00 | 1.08 to 1.10 | 0.99 to 1.00 |
| `fold15` | 0.949 to 0.952 | refused | 1.00 to 1.02 | 1.08 to 1.10 | 0.99 to 1.01 |
| `thin` | 0.948 to 0.952 | 0.950 | 1.00 to 1.01 | 1.01 to 1.04 | 0.99 to 1.00 |
| `weights` | 0.962 to 0.964 | 0.965 | 1.00 to 1.02 | 1.05 to 1.07 | 1.00 to 1.01 |

**One gate is expected to be red**: the coverage of the `site24` ATT over fits with a count under 2. It reads 0.939 on 4,212 fits, and passes with probability 0.43. *Diagnosis*
([pilot/att_floor.txt](pilot/att_floor.txt)): the shortfall sits in the 2,304 fits with a count under 1.3, where one cluster holds over 87% of the reference arm. That cluster sets the arm's mean, so its residual is close to 0, the
cap of 2 binds, and the SE is 0.86 of the SD. Counts in [1.3, 2) cover 0.967. There is no bias (0.0005, against an SD of 0.07). With 24 clusters more than half of the below-floor fits are of that kind. A cap of 5 would mend the bin (0.958), at an SE over SD of 1.13
for the ATT as a whole, so the width gate rules it out. *Owner*: F44 part d, a clustered ATT. The estimate carries the sparse-arm label and is experimental. The gate stays. A red there is read under this diagnosis only if
the ATE and arm means pass the same gate, the shortfall sits in counts under 1.3, and the lower end of coverage in [1.3, 2) is at least 0.935. Otherwise the row stops.

**Pass probability.** Taking the pilot's readings as the truth, every other gate passes with probability above 0.9999 and all together above 0.99. That figure leaves out the pilot's own error. With it, the
misses sum to 0.24. The largest are the coverage of the `insample14` ATE (0.05), the `site24` ATE width (0.04), the coverage of the `site` ATT over [2, 3) (0.03), and the `site` EY1 jump, the `site24` ATT width and the `within14` EY1 coverage (0.03 each). So
before the declaration a sizing pilot on its own seeds and on the implemented code runs 20,000 fits a cell, about 9 core-hours. The rule it must meet: the predictive misses of all gates but the expected red sum
to at most 0.10. If they do not, the sizes grow, up to 200,000 fits a cell. A gate whose reading itself fails its bar gets a diagnosis and an owner before the run, approved by the design review, or the row returns to
planning. A size may change, never a law, a gate or the rule. The declaration gives the joint figure with the expected red (about 0.43 times the rest) and without it.

**Controls.** Each reads the same fits, and the study is red if one passes the gate that it must fail. Pass probabilities are the pilot's.

| control | must fail | pass probability |
| --- | --- | --- |
| today's rule | width (high) and no jump, on every estimand of `site`, `siteu`, `site24` | 0.0000 |
| no factor | width (low) and coverage, low, on `site` and `siteu` | 0.0000 |
| the factor on the whole variance (revision 2) | width (high) on both arm means of `site24` | under 0.005 |
| new factor with today's reference df | coverage, low, on the `site` ATT and the `siteu` ATT and EY1 | 0.0000 |
| the exact df `d_1` alone | coverage, low, on the `siteu` ATT | 0.0000 |
| the smallest df over the arms | coverage, high, on the ATE and ATT of `site`, `siteu` and `site24` | 0.0000 |
| half the df | coverage, high, on the ATE of `siteu` and `site24` | 0.0000 |
| the count-floor label and note dropped | label | 0 by construction |

The study does not separate `d_2` alone from the plan's rule: they differ where a contrast reads some of the arms. The exact tests of section 4 do, with `2K - 2` against `2K - 1`.

**Reported.** Coverage and width by count in [1, 1.3), [1.3, 2), [3, 5), [5, 8) and 8 or more, the coverage with no factor in the bins under 2 and [2, 3), the median of each df term, and the label share by cell.

**Cost.** 440,000 `TMLE` fits at 0.2 CPU-seconds and 4,000 `DRTMLE` fits at 5: about 30 core-hours, eight hours on one cloud runner of four cores.

**Comparator.** None. No package known here gives this df for a cross-fitted TMLE arm. The dense trace of section 4 is the independent check.

**Red reading, declared before the run.** Width red low on `siteu` alone: the working shares misstate within-cluster correlation, and the docs' limit needs a wider
statement or the next plan changes the shares. Width red low elsewhere: the factor. Width red high on `fold15` only: the fold blocks. A width red high on an arm mean alone: the factor reaches the plug-in part. Coverage red with width green: the df, or the skew of a
binary mean; compare the empirical 95% point of the t ratio with the df's. A bin red alone: the cap of 2. A control that passes: the study cannot show its claim, and the row stops.

### 5.2 `sparse-arm-support`, revision X313

*Reason to rerun: fix.* Its F18 verdict is FAIL on a check that omits the count-floor label, and this row changes the clustered intervals it gates. That reason covers the 11 clustered cells: 59,200
replicates, about 3 core-hours by its `COST` table. They rerun whole on fresh seeds.

One more cell reruns whole: `DRTMLE_scale` (800 fits, about one core-hour). Its rows ran where `DRTMLE` read the calibrated propensity, and `provenance.json` lists it under `not_shipped`.

The other 39 cells hold no clusters and this row does not change them, so their F18 rows are carried forward under "Targeted regeneration record" in `docs/development/method-benchmarking.md`. The record gives what that section lists, and the commit
of each cell. The carry is proved by refitting the first 20 committed replicates of each of the 39 cells at the implementation commit, with the versions of both sides recorded (they
differ in the Python patch version only, 3.13.18 against 3.13.14): every estimate, SE, df and label must equal the committed row to 1e-9. That costs about 3 core-hours for the default-learner cells and under one for the
rest. A cell that differs reruns whole.

1. The safety check states both label rules.
2. Rule 3′ (a) reads the shipped label. Its bar of 0.99 stays on the laws with treatment assigned within clusters or without clusters.
   On `ct_equal100`, where treatment is assigned by cluster, about 3% of ATE fits, 1% to 2% of arm means and 5% to 6% of ATT fits are labelled (F18 and this pilot). They are labelled because the *fitted* propensity
   puts more than half of an arm's weight on one cluster. At the true propensity the shares are 0.0002 to 0.004.
   The label is a description: one cluster holds over half of the arm's weight. It does not say that the shipped interval fails, and 5.1 gates that interval on both sides of the floor. So on this law the bar is replaced by two gates.
   - *The label is exact.* The gate "label" of 5.1, fit by fit.
   - *The share is stable.* The expected share comes from 40,000 fits of the shipped propensity route (learner, grouped folds, bounds, calibration, `arm_counts`) on its own seeds, with no outcome or coverage read. The observed share must agree within the
     99.9% interval of the difference. This catches a dropped or an added label. It does not show that a label is needed.
   The coverage with no factor is reported, not gated. It is short below the floor and also just above it, so it shows that a correction is needed and not where the label should start.
3. `ct_equal100` gains the gates on both sides of the floor and the mutation that drops the count-floor label.

Point 2 replaces a bar that Eric's exception covered. He accepted it on 2026-12-24 (question 1).

### 5.3 Studies with `X313-few-cluster-width` reds

| study | reds | reason |
| --- | --- | --- |
| `few_cluster_point_estimands` | 63 keys | fix; its brief is `rerun-fcpe/` |
| `few_cluster_floor_stacked` | 34 | fix |
| `few_cluster_floor_tmle` | 7 | fix |
| `clustered_unequal_cvtmle` | 2 | fix |
| `few_cluster_fold_variance` | 2 | fix |
| `clustered_few_cluster_tmle` | 1 | fix |

**Forecast for the held study.** On its own laws at 9 to 20 clusters the pilot reads an SE over SD of 0.92 to 1.09 for the TMLE kinds, against the
1.20 that its control clause allows on the paired ratio's upper end. The 26 non-stratum keys that X187 could not reach are of these
kinds. Two doubts remain. `DRTMLE` at 10 clusters reads 1.05 to 1.34 on 500 fits, because of heavy-tailed standard errors that this rule does not touch, so some of its keys may stay
red. And narrower positives can move a floor back toward the pre-X151 record, whose floors the package ships. A floor that rises above the package's is a
finding to act on, not over-width.
The release check in `rerun-fcpe/hold.md` still applies: repeat the projection at the merge commit with 30 audit draws a key, then re-pin `RUN`.

**Every other registered study with a clustered point-arm interval** (`clustered_in_sample_tmle`, `lmtp_clustered_tmle`, `clustered_site_composition`, `few_cluster_arm_means`, `few_cluster_adaptive_learners`, `cluster_mass_concentration`, and any
that a search for `id=` in `tests/studies` adds) passed with the wider interval, so the risk is a coverage gate that turns red. The
implementation runs a paired probe on each: 200 replicates, base against head, at most 2 core-hours, rescaling the committed rows. A forecast
red is a rerun with the reason "invalidated". Otherwise the study stands, with a row in `recorded-before.md`. `few_cluster_arm_means` is the likeliest rerun: it sets the
arm-mean floors.

**Order.** 5.1 first. It decides whether the rule ships. Then 5.2, then 5.3 with the largest study last.

## 6. Plots and assessment

The row adds no estimator, engine, target, estimand, option, support key, status or `KINDS` entry. Eight private fields join two result records. One status moves: `ratio()` after repeated splits (section 2).

| operation | answer |
| --- | --- |
| every plot in `cleverly.plotting` | unchanged: each draws `ci`, which reads the new factor and df. `test_plotting_result_matrix.py` covers clustered fits |
| simultaneous bands | supported: they read the multiplier and `reference_df`, and `reference_df` does not change. Witness in section 4 |
| marginal bounds, missingness tilt | supported through `leverage.multiplier` and `leverage.df`. Existing tests, with a clustered case added for the df |
| omitted-variable bounds and E-values | supported, and their limits move: `_clamped_limit` (`omitted_variable.py:3880`) multiplies its error by the factor and reads the estimate's df, so a zero-strength limit stays the reported interval. Clustered witness in section 4 |
| the influence-curve diagnostic plot (`plotting/_diagnostics.py:1789`), linearized replicate variances (`replicate.py:737`), the bands' uncorrected SE (`multiplier.py:1428`) | supported: each divides the reported variance by the stored factor. The tests of each gain a clustered case |
| refutation tests, positivity and weight diagnostics | unchanged: they read the point estimate or the weights |
| contrasts and ratios after repeated splits | supported, corrected from this row on (section 2). Tests in section 4 |
| contrasts whose inputs share rows (`att - ate`), and those with an uncorrected input (`ey1 - ey_obs`) | supported as today, on section 2's bound and plug-in reading. Tests in section 4, no study |
| truncation sweep | supported: it recomputes the counts at each bound. Witness in section 4 |

## 7. Docs

- `docs/technical-reference/inference.md`: "Arm leverage correction" (rule, table at the floor, the "six or fewer clusters" and few-cluster-width limits),
  "Few clusters" and "Unequal cluster sizes" where they name the factor. The text that both terms price the same thing goes, and so does "A fit whose treatment is assigned by cluster already covers under the cluster rule".
  New text: the short SE under strong within-cluster correlation and unequal sizes, the one-row-a-cluster difference, the short ATT interval where one cluster holds nearly all of the reference arm (counts under 1.3), the bound on a contrast whose inputs share rows, and the correction of a contrast after repeated splits (`:1381`).
- `docs/roadmap.md`: F45 is delivered, except the unclustered held factor, which F45 is rewritten to hold. The F28 and F44 texts lose the over-width sentences, and
  F44 part (d) gains the ATT readings of 5.1. It also owns the expected red of `site24`, with its diagnosis.
- `docs/technical-reference/cv-tmle.md`, and the support texts `_support_rows.py` (`:3237`, `:3258`, `:10120`), `support_dispositions.py` (`:1424`, `:1545`) and `S:351`.
- `tests/canonical/few_cluster_floor_tmle/README.md`.
- Method-evidence pages: a new one for 5.1, the validation grid, `red-cells.md`, and the pages of every study in 5.2 and 5.3.
- Ledgers: `reruns-pending.md`, `recorded-before.md`, `cleverly._reruns_pending`, and `CLAIMS` in `red_cells.py`.
- `docs/architecture-invariants.md`, if it states the factor. A new module joins `tests/docs_map.py`.
- The `AdaptiveIPTW` docstring, which says that `contrast()` and `ratio()` are refused after repeats.
- Release notes: clustered arm intervals get narrower.

## 8. Order of work

1. X318 in main, or its branch as the base.
2. The fix for contrasts after repeated splits, with its tests: it stands alone. Then the scale and `ClusterForm` with their exact tests, then the df, the callers, the post-fit contrasts and the texts.
3. Implementation review. Then the sizing pilot, the declaration of 5.1, its design review and run.
4. The declaration of 5.2 with its design review and run, and the probes of 5.3.
5. The PR, with 5.1 and 5.2 registered. The reruns of 5.3 land in it when they finish in time. `few_cluster_point_estimands` (901 core-hours) follows in its own PR, and
   its ledger row stays until then.

## 9. Open questions

1. *On `ct_equal100` (100 equal clusters, treatment assigned by cluster) the sparse-arm label sits on 3% to 6% of ATE and ATT fits. Is that acceptable as a descriptive label, in place of the 0.99 bar of rule 3′ (a)? A yes closes the 0.2.12 exception.* **Answered: yes** (Eric, 2026-12-24 05:25Z, decision card "Yes, accept the label").
   For Eric. Recommended: yes. Four facts bear on it. The share is stable and comes from the fitted propensity, which puts over half of an arm on one cluster in those fits. The label is true of each of them, and gated fit by fit. The corrected
   interval covers on both sides of the floor in the pilot, except for an ATT whose count is under 1.3 (0.915 at 24 clusters, 0.926 at 80 unequal ones). On harder laws the label is far more common: 26% to 36% of ATE and ATT fits and
   14% to 20% of arm means on the `site*` laws of 5.1. A yes does not make a pass certain: rule 3′ (a) then reads the two other laws alone, whose expected ATT share is 0.9903 against 0.99, so that gate forecasts 0.724 and a red would need his word again
   ([sas/declaration.md](sas/declaration.md)).
2. *What happens to `X313-held-factor`?* Recommended: it stays red under the rewritten F45. The exclusion is by validation scope. A change to the unclustered hold would need the unclustered selection of X151 again, for one cell that is
   too wide on labelled fits.
3. *Do the few-cluster floors move?* Not in this row's first PR. The reruns of 5.3 read them, and a floor that rises ships with the rerun that shows it.
