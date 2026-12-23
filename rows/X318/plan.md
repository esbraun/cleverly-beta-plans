# X318 plan: a reference for the clusters that decide each SNMM estimate

Rev 4, 2026-12-23

Code is cited at cleverly-tmle `908fdb1e` (PR #1277, X231), on which this row builds. `S` is
`src/cleverly/longitudinal/structural.py`, `I` is `src/cleverly/inference/influence.py`, `C` is
`src/cleverly/inference/cluster.py`. Evidence: [scope.md](scope.md) and [pilot/results.md](pilot/results.md).

## 0. Sources read

| source | what it gives |
| --- | --- |
| `861e276f:rows/X151/sources-1.md`, line 13 (Imbens and Kolesár 2012, NBER 18478, read first-hand 2026-12-07) | the Bell-McCaffrey df matches the first two moments of a bias-corrected clustered variance to a scaled chi-square under a working covariance |
| X231 plan section 2 and `docs/technical-reference/structural-dynamic-effects.md`, "The leverage correction" | the corrected curve, and the exact expansion this plan reuses |
| `tests/canonical/snmm_near_floor/` | the finding: coverage 0.893 to 0.897 with a right-sized SE |

Not read first-hand here: Bell and McCaffrey (2002), Satterthwaite (1946), Carter, Schnepel and Steigerwald
(2017). The docs already cite the first two (`structural-dynamic-effects.md:503, 864`) for the same moment
match. Section 2 derives what it uses. The new text cites none of them for more than the name of the method.

## 1. Scope

**Cause.** `cluster_reference_df` (`C:1603`) reads a count of the whole fit: cluster masses, and
the treatment arms when treatment varies by cluster. At 40 or more it gives the normal reference. A blip
coefficient can rest on six rows in six of 200 clusters. Its variance estimate then has about 5
degrees of freedom, whatever the fit's count is.

**Ships.**

1. A design-based Bell-McCaffrey df for every estimate of a clustered `StructuralNestedMean` that shows an
   interval: blips, reference mean, levels, regimen contrasts, and what `result.contrast()` derives from them
   (section 2).
2. An estimate decided by fewer than three effective clusters is withheld, under a new parameter status
   `few_deciding_clusters_plugin`. The fit's own status stands, so its dense estimates keep their intervals.
3. A registered study, `snmm-clustered-thin`, with the fit-wide reference as its failing control. It licenses the
   Student t on the support row `G42.clustered`, so a thin estimate of a fit that row covers stays `supported`.
4. The limits and docs that state today's gap, rewritten with the result.

**Unchanged.** Point estimates, curves, standard errors, every unclustered fit, every refusal, the few-cluster
floors and labels, and every estimate decided by 40 or more clusters.

**Consequences to state in the docs.** A clustered fit with a thin estimate in its band family loses the
simultaneous band, because `_bands` (`S:2963`) gives none when a member reads a t. That is right: the
band's normal reference is the defect this row fixes. A dense fit of 40 equal clusters can cross the switch too,
because random treatment makes its clusters slightly uneven (`K_e` about 39). Its estimates then widen by 2% to 3%
and the band goes. At 45 equal clusters no fit of 2,058 did ([review 1](plan-review-1.md)).

**Rejected.**

| alternative | reason |
| --- | --- |
| the unclustered rule on cluster totals: the moment df of the curve (`satterthwaite_df`, `I:1241`), floored at 5 | it reads the fourth moment of about six terms. Coverage 0.936 to 0.940 on six thin clusters, 0.92 on four or five and 0.88 on three, against 0.947 to 0.956 for the design df. With few enough clusters the floor of 5 is wrong by construction |
| the exact matrix Bell-McCaffrey df | needs a `P x P` root per cluster and does not cover levels without more terms. On 3,000 fits a design its coverage is within 0.001 of the closed form's at four or more scattered or uneven clusters, 0.004 at three, and 0.006 with lognormal weights, where the closed form is the wider |
| no switch at 40 clusters | more principled at the margin (a 3% step in width at 40), but it would put a t on every dense clustered fit and so remove every clustered simultaneous band |
| a label below 20 deciding clusters | the few-cluster floors were measured on whole fits. The study gates thin estimates at about 4 and 6 deciding clusters directly |
| the within-cluster correlation in the working model | thin rows of one cluster share it, so it could lower the count of uneven clusters. With an intraclass correlation of 0.2 the five uneven clusters covered 0.953 without it. The study's `packed` law uses a stronger one and gates it |
| a skew term for clustered fits | under exponential noise it moves coverage from 0.930 to 0.937, and it widens a calibrated interval by 5%. The study reports a skewed cell and the docs state the limit |

**Other clustered estimators.** The scope asks whether they share the gap. They do, so far as probed: with 200
clusters and 12 rows at the rare value of a modifier, the clustered effect-modification projection
(`TMLE(effect_modification=...)`) covered 0.875 on 1,998 fits, with a normal reference and a
root-mean-square SE ratio of 0.89. Unclustered, the same law covers 0.924. Its status was `influence_curve`. Its curve carries no leverage
correction, so it needs a variance fix as well as a df, with its own theory and study. `BlipProjection`
(`src/cleverly/longitudinal/blip.py:1602`) and the working-model coefficients read the same rule. This row opens
[X319](../X319/scope.md) for them and does not delay the SNMM fix. A clustered ATE or ATT with eight
treated rows is already caught by `sparse_arm_plugin` and `few_cluster_estimand_plugin`.

## 2. Theory

The estimand, identification, point estimate, influence curve and remainder do not change. The remainder is
not of the linear-remainder form: no nuisance is fitted on an estimated index (the verdict of the X231 plan).
The only new object is the reference distribution of the studentized estimate.

**Loadings.** Fix an estimate `e` that is linear in psi plus its own term. With the nuisances held fixed its
first-order curve is, for row i,

    IC_i = w_i sum_t (Z~_tt,i' h_t) r_it + w_i o_i,      h = G^-T l,

with `l` the gradient of `e` in psi, `r_it` the node-t residual, and `o_i` the own term: 0 for a blip and a
regimen contrast's shared part, `adjusted_i - mu0` for the reference mean, plus
`(phi_i - phibar)' blip c(a)` for a level (`S:763-782`, `_level_curve`). So
`IC_i = H_i' x_i` with `x_i = (r_i1, ..., r_iT, o_i)` and `H_i = w_i (Z~_11,i' h_1, ..., Z~_TT,i' h_T, 1)`.

**Working model.** Rows are independent and `x_i` has mean zero and one covariance `Sigma` for every row.
`Sigma` is estimated by the weighted second moment of the fitted `x_i` over all rows. Cross-node terms
matter, because the residuals of two nodes share the outcome's noise. The working variance of cluster g is
`gamma_g = sum_{i in g} H_i' Sigma H_i` and its share is `p_g = gamma_g / sum_h gamma_h`. The model sets the
degrees of freedom only. The variance estimate stays the robust one.

**The df.** Where one direction decides the estimate, cluster g pulls the fit by its share `p_g`, its fitted
total is `u_g - p_g sum_h u_h` with `Var(u_g) = p_g` (in units of the variance), and the correction of X231
divides it by `sqrt(1 - p_g)`. The reported variance is then `v = sum_g (u_g - p_g sum u)^2 / (1 - p_g)`. Under
normal `u`, `E v = 1` and `Var v = 2 sum_{g,h} B_gh^2`, with

    B_gg = p_g,      B_gh = -p_g p_h / sqrt((1 - p_g)(1 - p_h)).

Matching a scaled chi-square to these two moments gives

    d = 1 / ( sum_g p_g^2 + sum_{g != h} c_g c_h ),      c_g = p_g^2 / (1 - p_g).

- K equal clusters give exactly `K - 1`. Two clusters give exactly 1, at any split. One dominant cluster
  tends to 1. The formula was checked against brute-force matrices on ten random
  share vectors ([pilot/results.md](pilot/results.md)).
- It differs little from `1 / sum p_g^2 - 1`, the Kish count less one, which falls below 1 on two uneven
  clusters and so is not used.
- With several directions `M_g` is a matrix and `d` is an approximation. Against the exact matrix
  value on the pilot's fits the medians are 5.35 against 5.30 on six thin clusters and 176.6 against
  176.6 on dense estimates.
- `K_e = d + 1` is the number of clusters that decide the estimate.

**The rule.** For an estimate that shows an interval, let `D` be the df it reads today, from the design and its own curve
(`None` is normal).

| case | reference |
| --- | --- |
| `K_e < 3` (`MINIMUM_T_REFERENCE_CLUSTERS`) | withheld, `few_deciding_clusters_plugin` |
| `d` finite and `floor(K_e + 0.5) < 40` (`FEW_CLUSTER_THRESHOLD`) | Student t at `min(D, d)` |
| otherwise | `D`, unchanged |

`d` is used as it is and not as `K_e - 2`. The `J - 2` of `cluster_reference_df` is a convention for a
whole-fit count. Here `d` is the moment match itself, and one less would widen a six-cluster interval by 7%.

*First order.* Under average positivity every `p_g` is `O(1/J)` with bounded cluster sizes, so `d` grows with J
and the reference tends to the normal. The limit theory on the docs page is untouched.

*What the count reads.* `p_g` reads weights, treatments, histories and fitted nuisances. The outcome
enters only through the pooled `Sigma`, which sets how nodes are traded off, never through one
cluster's residual. So the reference cannot shrink on the draws whose variance happens to be small. This is what the
moment rule gets wrong.

*Weights.* `H_i` carries `w_i`, so a heavy cluster counts for more. A zero-weight row has `H_i = 0`, and the
weighted second moment leaves it out of `Sigma`, so it stays inert. A constant rescale changes nothing.

*Derived contrasts.* The smallest df of the inputs is the wrong rule here. The difference of two levels cancels their
dense own noise and keeps the thin noise. With a strong covariate such a contrast covered 0.906 over 1,914 fits, where
the identical `ate_regimen` estimate covered 0.951 ([review 1](plan-review-1.md), finding 6). So `contrast()` computes
its own `d`. Loadings are linear: with `a` the delta-method gradient, the derived estimate has `h = sum_e a_e h_e` and
`o_i = sum_e a_e o_ie`, and the same formula applies. Its `D` is `ClusterReference.reference_df` read with the derived curve, the
call every reported estimate makes: the design counts, and the within-cluster count where the derived curve is correlated within
clusters. So a mean of two correlated levels keeps a t reference (24.9 df against today's 27.6 on 110 clusters), and a contrast of levels equals the regimen contrast in value, standard error and df. A contrast of thin estimates whose thin noise
cancels is no longer needlessly wide.

*Repeated splits.* Each split computes its own `d`. The median rule keeps the smallest, as it does today
(`I:4462`).

## 3. Code

| where | change |
| --- | --- |
| `C`, beside `cluster_reference_df` | new public `deciding_clusters_df(shares) -> float`: the closed form. The off-diagonal sum is `sum_g c_g (C - c_g)` with the largest term's complement summed directly, because `C^2 - sum c^2` cancels when one share is near 1. It returns `inf` for no positive share and 0 for a single cluster (`K_e = 1`, withheld). The value goes through `_integral` (`C:1201`), so three equal clusters give exactly 2 and are shown. Callers test for a finite value first, because `rounded_clusters(inf)` is -1 (`C:1049`) |
| `I:673` `ClusterReference` | new field `deciding_df: Mapping[str, float]`, default empty. `reference_df` (`I:818`) applies the rule of section 2 |
| `I:900` `restamp_cluster_reference` | after `_own_cluster_status`, an estimate that still shows an interval with `deciding_df + 1 < MINIMUM_T_REFERENCE_CLUSTERS` takes `few_deciding_clusters_plugin` |
| `src/cleverly/_inference_status.py` | the new status in `InferenceStatus`, `STATUS_RECORDS` (interval withheld), `PARAMETER_STATUSES` (`:2276`) and the order `precedent_status` reads. It stands after `no_cluster_variance_plugin` in the records, the `PRECEDENCE` tuple of `tests/unit/test_inference_status_registry.py` and the status table of `inference.md`, has its own `diagnostic_noun`, and is `reopened_by` F28. Its text says that fewer than three clusters decide this estimate, names the thin-cell check, and offers dropping the feature or merging levels. The current `no_cluster_variance_plugin` text speaks of the whole fit or a stratum, so it is not reused |
| `S:735` area | new `_ReferenceDesign` on `StructuralRepeat`, clustered fits only: the own-node residual designs `Z~_tt` (n x P), the node residuals (n x T), weights, cluster codes, and for each estimate its `h` and its own term. Method `deciding_df(coefficients)` sums `H_i' Sigma H_i` by cluster. The gradient and own term come from the functions that build the curve, so a curve and its loadings cannot drift: `_reference_curve` and `_level_curve` return them beside the curve |
| `S:2933` | pass `replace(_cluster_reference(data), deciding_df=...)` |
| `S:4483` `contrast` | passes a callback to `smooth_contrast` (`src/cleverly/inference/results.py:812`). There, a new keyword `reference_of(slopes, curve)` replaces `minimum_reference_df` when given, and returns the df or the withheld status. The slopes are the reported-scale gradient that function already computes. No other caller passes it. `smooth_contrast` calls it only when the combined status of the inputs supplies inference, because `reference_df` raises below three effective clusters and a fit-wide status must stand. On a repeated fit the callback needs the split's index, because `median_derived` (`:1136`) may replace the estimates and they cannot identify the split. `median_derived` gets a separate keyword for a callback that takes the index, and only the SNMM passes it. `function(estimates)` stays as it is, because five other closures take one argument: `src/cleverly/estimators/base.py:1132` and `:1246`, and `src/cleverly/longitudinal/estimator.py:2844`, `:3031` and `:3457`. The callback takes that split's record, and the median rule combines the results as today |
| `S:4673` `check_model` | the loop refuses when a regimen contrast it tests is withheld, or when the fit's status is. A withheld blip that it does not test no longer refuses the check |
| `S:4039` `_warn_thin_cell` | the sentence on the correction covers only affected estimates that show an interval. On a clustered fit it adds that the interval reads a t sized by the clusters that decide it. Withheld ones are named as withheld |
| `S:4079` `_warn_statuses` | a parameter status names its estimates, as `_warn_parameter_statuses` in `longitudinal/estimator.py` does. Today's text says that the fit takes the status |
| `_inference_status.py:993` (`T_REFERENCE_NOTE`), `:1033`, `src/cleverly/_summary/vocabulary.py:715` | the texts name `K - 2` and "fewer than 40 effective clusters, in the fit or in its stratum". Add the deciding clusters and their `K_e - 1` |
| `src/cleverly/_support_rows.py:7096` | `G42.clustered` licenses `wald_t` beside `point` and `wald`, with `snmm-clustered-thin` as evidence. The row covers 200 or more equal clusters, where the fit-wide count never gives a t, so the kind can only mean a deciding-cluster t. Its cells are the gated thin cells the key matches: `spread0`, `spread1` and `packed`. They gate a thin blip, regimen contrast and level. The limits say that the gated cells have a typical `K_e` of about 3.9 to 6.4, that at most about 0.2% of their fits fall below 3.8, and that the range from 3 to 3.8 is therefore shown and not measured on its own. The study publishes that share for each cell, and the row quotes the published values. If the study is red the kind is not added and thin estimates read `experimental` |
| `tests/studies/evidence/cluster_limits.py:693` `_g42_clustered` | reads the draws of the three new licensing cells beside `s2c`, so `CLUSTER_LIMITS` and `CLUSTER_COUNTS` are recomputed over all of them |
| `tests/studies/evidence/support_dispositions.py:1577` `kinds_of` | add the gated thin cells of `snmm-clustered-thin` to `T_REFERENCE_CELLS`, so a red one counts against `wald_t`. The dense cells and `s2c` stay `wald` |
| `_structural_memory.py` | the record adds n (P + T + 1 + levels) floats per split on a clustered fit. The guard counts it. Refit its constants with `structural_run.py` and `structural_fit.py` on clustered records |

No nuisance learner is added, read or tracked, so the nuisance standard holds.

## 4. Tests

- `deciding_clusters_df`: equals the brute-force matrix value on random shares to 1e-10; `K - 1` at K equal
  shares; exactly 1 at two clusters of any split; finite and at least 1 with a share of `1 - 1e-12`. Permutation and
  zero-share clusters change nothing. `inf` keeps the design reference. Three equal shares give
  exactly 2 at 1,000 random scales.
- Loadings: for every estimate of a three-node fit with weights, `sum_t H_it r_it + w_i o_i` equals the first-order
  curve to 1e-10. This is the witness for the own term and the gradient.
- `d` equals an independent computation, written in the test with explicit row loops, to 1e-10 for every estimate. The
  mutations below are asserted against this value, on the estimate each one moves most, because they move a thin
  `d` by little: `Sigma` as the identity, its cross-node terms dropped (first blip, rare A2 = 0), the own term dropped
  (a dense level on a weighted fit, about 178 to 201), shares by row in place of cluster (`packed`), weights dropped, `d - 1`.
- Exact law, no simulation: on a one-node design with one row in each thin cluster, equal weights and homoskedastic noise,
  the variance of the plain sum of squared corrected totals equals `2 / d` times its squared mean, from the matrix of the
  quadratic form. On the two-node designs the two agree within 3%.
- Derived contrasts: `contrast(level a - level n)` equals `ate_regimen[a vs n]` in value, standard error, df and interval,
  on a law with a strong covariate where the smallest input df is several times larger. The old rule must fail this.
  On 110 clusters (10 of 60 rows, 100 of 14) with a shared outcome effect of SD 1, the same equality holds and the mean of the two
  levels keeps a t below 40 df. Using the design-only df must fail that, and using the smallest input df must fail the equality.
  A ratio and a transformed contrast read the df of their gradient. Repeats too.
- Per-estimate witness: one fit holds a thin blip with a t near 5 df and a dense blip whose interval equals
  today's bit for bit.
- Withholding, on a mixed fit (thin rows in two clusters), with one split and with 11: the thin estimates are withheld with
  a finite `psi`, and the dense ones keep their interval. `inference_status` is the fit's, both summary levels print, and
  `assess()`, `to_frame()`, `save()` and `load()` work. `check_model()` runs when its contrasts are shown and refuses when one
  is withheld. `contrast()` of a withheld input is withheld. One cluster is still refused by `_refuse_sole_unit`.
- A fit withheld as a whole: 51 clusters, one of 1,300 rows and 50 of 14, has the status `no_cluster_variance_plugin`.
  `contrast()` of two of its levels raises nothing and keeps that status, not `few_deciding_clusters_plugin`.
- The point and longitudinal repeat tests of `contrast()` and `ratio()` pass untouched (the callers of `median_derived`).
- Warnings, on the same mixed fit: the status warning names the withheld estimates and does not speak of the fit, and the thin-cell
  warning claims a corrected interval only for estimates that show one.
- Support: on 200 equal clusters a thin and a dense estimate both read `supported`, with kinds `wald_t` and `wald`. On
  150 uneven clusters both read `experimental`, as today.
- `kinds_of` reads `wald_t` for each gated thin cell and `wald` for the dense cells and `s2c`. The two guards in
  `tests/unit/test_support_dispositions.py` skip a row that licenses both kinds, so this needs its own test.
- A fit of 20 equal clusters reads the smaller of `J - 2` and `d`.
- Unchanged: 20 committed `s2c` draws give every number bit for bit. Every unclustered test passes untouched.
- A repeated clustered fit reads the smallest df of its splits. `save()` and `load()` keep the df and the record.
- The band is absent, with its reason, when a member of its family is thin, and present on a dense clustered fit.
- A zero-weight row, a weight rescale and a relabelling of clusters change nothing.
- Summary: the df column shows, the t note names the deciding clusters, and `wald_test` and `ci` agree at the
  boundary.

## 5. Study `snmm-clustered-thin` (registered)

**Law.** New, and not the law or seeds of `snmm-near-floor` or of the pilot, which suggested the rule.

1. Cluster g has `P(W = 1)` of 0.3 or 0.7 with equal chance. W is binary, so every regression on W is saturated.
2. `A1 ~ Bern(0.3 + 0.4 W)`, `L2 = 0.5 W + 0.5 A1 + N(0, 1)`.
3. A2 is Bern(0.5) where A1 = 0. Where A1 = 1 it is Bern(0.5) in the dense cells. In the thin cells it takes one level except
   in the thin rows, which are drawn uniformly among the A1 = 1 rows after W, A1 and L2.
4. `Y = W + 0.8 L2 + A1 + (0.4 + 0.6 A1) A2 + u_g + N(0, 1)`.

So A2 depends on A1 alone (in the packed cells W also moves it, by 0.001 in probability, because clusters with more A1 = 1 rows are
favoured) and the main-effects `GLM` learners are correct at both nodes. The number of scattered thin rows
is Binomial(2,000, 0.000514) given at least six. In a packed cell the clusters are drawn in random order, each given its count
if it has that many A1 = 1 rows and passed over otherwise. The thin rows never depend on the noise, so the truths are exact:
first blip 1.4, second 0.4, modifier 0.6, contrast (1,1) against (0,0) 2.4, levels 0.7 and 3.1. Five folds, one split.

| cell | clusters | thin rows | gated thin estimates | gated dense width | kept fits |
| --- | --- | --- | --- | --- | --- |
| `spread0` | 250 of 8, `u` SD 0.5 | A2 = 0, six or more, scattered | first, modifier | second, contrast | 60,000 |
| `spread1` | 250 of 8, `u` SD 0.5 | A2 = 1, six or more, scattered | modifier, contrast, level (1,1) | first, second | 60,000 |
| `sizes` | 50 of 24 and 100 of 8, `u` SD 0.5 | A2 = 0, six or more, scattered | first, modifier | second, contrast | 60,000 |
| `packed` | 200 of 10, `u` SD 1 | A2 = 0, 10 rows in four clusters (4, 2, 2, 2) | first, modifier | second, contrast | 60,000 |
| `dense` | 50 of 24 and 100 of 8, `u` SD 0.5 | none | four targets, coverage | all four | 20,000 |
| `dense40` | 40 of 50, `u` SD 0.5 | none | four targets, coverage | reported, with the t share and lost bands | 60,000 |
| `uneven` | 200 of 10, `u` SD 1 | A2 = 0, 13 rows in five clusters (6, 2, 2, 2, 1) | reported | reported | 10,000 |
| `mid` | 250 of 8, `u` SD 0.5 | A2 = 0, 20 rows, scattered | reported | reported | 10,000 |
| `few` | 30 of 40, `u` SD 0.5 | A2 = 0, 10 rows, scattered | reported | reported | 10,000 |
| `weighted` | as `spread0`, lognormal weights, log SD 0.5 | as `spread0` | reported | reported | 10,000 |
| `skewed` | as `spread0`, centred exponential noise | as `spread0` | reported | reported | 10,000 |

`spread0`, `spread1` and `packed` have 200 or more equal clusters and match the support row. `sizes` gates uneven clusters, which no row
covers.

`packed` is the site case: a rare practice kept to a few sites. Its shares are uneven, so the count of rows
(10), of thin clusters (4) and `K_e` all differ. `uneven` is harsher: the X231 standard error runs about 9% short there
(review 1, finding 11), which this row does not fix and the docs state.

**Gates.**

| gate | rule |
| --- | --- |
| coverage, thin | the exact 99% interval lies in [0.94, 0.97] |
| coverage, `dense` and `dense40` | the same in [0.935, 0.965] |
| SE ratio, all gated coverage cells | the 99% bootstrap interval of the root-mean-square SE over the SD lies in [0.93, 1.07] |
| control | on the same fits the fit-wide reference fails the thin coverage gate, with its interval wholly below 0.95 |
| second control, `packed` | the moment df with its floor of 5 fails the thin coverage gate. This shows that the study can tell the shipped rule from the obvious alternative |
| width | each gated dense width is on average less than 0.5% above the fit-wide reference's |
| withheld | at most 1% of a gated cell's attempts are withheld or refused for an unnamed reason |

**Size.** Pass probability of one thin coverage gate at 60,000 kept fits, computed from the binomial:

| true coverage | 0.943 | 0.945 | 0.9465 | 0.950 to 0.965 |
| --- | --- | --- | --- | --- |
| probability | 0.705 | 0.996 | 0.99999 | above 0.9999 |

A prototype of the rule on these laws gives the readings below (3,000 fits a cell, seeds not the study's,
[pilot/results.md](pilot/results.md)).

| cell | today | the rule | SE ratio |
| --- | --- | --- | --- |
| `spread0`, first and modifier | 0.887, 0.891 | 0.946, 0.947 | 0.99, 0.99 |
| `spread1` on the clusters of `sizes`: modifier, contrast, level (1,1) | 0.904, 0.902, 0.900 | 0.955, 0.957, 0.955 | 1.01, 1.01, 1.01 |
| `packed`, first and modifier | 0.850, 0.854 | 0.957, 0.959 | 0.95, 0.96 |
| `dense40`, four targets | 0.938 to 0.941 | 0.938 to 0.949 | 0.98 to 1.00 |
| `uneven`, reported | 0.844, 0.845 | 0.957, 0.953 | 0.92, 0.93 |

The moment df covers 0.914 to 0.917 on `packed`. The SE ratio of `packed` is the gate nearest its edge.

A dense gate at 20,000 fits passes with probability 0.9996 at a coverage of 0.945. `dense40` needs more, because its modifier has a
`K_e` of 39.99, keeps the normal reference, and covers 0.940 over 11,541 prototype fits. At 60,000 it passes with probability 0.993
there. If every true coverage is 0.945, the misses of the nine thin and eight dense gates sum to at most 0.04. At the prototype's
coverages they sum to less than 0.02. A fit-wide reference that covers 0.92 passes with probability below 1e-100. The design
test recomputes all of it, the SE-ratio gates included.

Before the declaration, a sizing pilot of 4,000 kept fits for each gated cell runs on its own seed. It can
change a size, never a law, a band or the rule. If it shows a thin or `dense` coverage below 0.945 by more than its Monte
Carlo error, stop and diagnose.

**Comparator.** None. No package known here gives a per-coefficient clustered df for cross-fitted g-estimation. The
brute-force matrix test of section 4 is the independent check of the df.

**Red reading, declared before the run.**

| red gate | reading |
| --- | --- |
| thin coverage, SE ratio green | the df: the working model, or several directions in one estimate |
| `packed` coverage only | within-cluster correlation of the thin rows. The next plan adds it to `gamma_g` |
| SE ratio | X231's correction under correlation, not this row's rule |
| level (1,1) only | the own term of a level, which is not leverage-corrected |
| a dense width | `d` reads thin noise in an estimate that does not rest on it |
| `dense40` coverage | for the modifier, today's normal reference just above the switch, which this row does not change. For the others, the switch or the standard error |
| a control passes | the study cannot see the defect |

No red gate moves a band, a size, a law or a seed.

About half the attempts of `spread1` are refused, because a fold's treatment `GLM` separates when a level is that rare. The
refusal reads treatments and histories only, so it does not touch the noise. `attempts.csv` publishes it.
The metrics publish, for each gated thin cell, the share of fits with a `K_e` below 3.8 and the smallest `K_e`. The support row quotes them.

**Cost.** 370,000 fits at about 0.12 seconds, so 12 to 13 CPU-hours, and up to 2 more for refused attempts: about 4 hours on one 4-core cloud runner. No
Google Cloud. Checkpoints go to plans `claude/x318-clustered-thin-ckpt`, results to cleverly-tmle
`claude/x318-clustered-thin`. A run-only thread runs it from a brief in `rows/X318/study/brief.md`.

**Other studies.** None reruns. `snmm-near-floor`'s two reported clustered cells move from 0.89 towards 0.95 and gate
nothing, so they take a row in `tests/canonical/recorded-before.md`. The `s2c` cells of `structural-nested-mean` do not
move (section 4 tests it). Check whether `blip-projection` or `refuter-calibration-longitudinal` fits a clustered SNMM. If
one does, it takes a row too.

## 6. Plots and assessment

The row adds one inference status, `few_deciding_clusters_plugin`, and one licensed kind on an existing support row. It adds
no estimator, engine, target, option, result class, estimand or support-key value, so `KINDS` in
`tests/unit/_capability_sweep_support.py` and the plot result matrix gain no kind. `tests/unit/test_inference_status_registry.py`
reads the status.

| operation | answer |
| --- | --- |
| plots of estimates and intervals | supported: they read `ci`. A withheld parameter status already draws as a point. The withholding test draws one mixed fit |
| band plot | unchanged: it already handles a fit with no band |
| `check_model` | supported: its own Hotelling reference and `pure_curves` do not change. Its refusal is narrowed (section 3) |
| refuters, coverage studies, sensitivity | supported: they refit or read `ci`, `pvalue` and `reference_df`. A refit can now withhold one estimate, as other parameter statuses do; a test runs one refuter on a mixed fit |
| assessment | supported: the thin-cell finding stands beside the longer interval, and a withheld estimate is reported as such |

## 7. Docs

- `docs/technical-reference/structural-dynamic-effects.md`: "Clusters" (lines 249 to 263) and "The reference"
  (265 to 275), the status table (291, 292), the witness table, the study list.
- `docs/technical-reference/inference.md`: "Few clusters", and the `reference_df` and status tables (from line 801).
- `docs/technical-reference/scope-and-refusals.md:154, 158` and `docs/architecture-invariants.md:325-341`.
- `docs/user-guide/inference.md:225-240, 317`, and `docs/user-guide/longitudinal-estimators.md` where it links `snmm-near-floor`.
- The limits: strong skew, very uneven packing, and the 40-cluster switch.
- `method-evidence/snmm-near-floor.md` (recorded-before note), the new `method-evidence/snmm-clustered-thin.md`, the evidence
  page, the validation grid, the study registry and descriptions.
- `docs/roadmap.md`: a line in F28 for estimates decided by fewer than three clusters. It holds no entry for this row. The next release notes take a line, because intervals change.
- Run `python -m tests.docs_impact --worktree --body-file <draft body>` last.

## 8. Order of work

1. Base the branch on X231's merge (PR #1277). Do not start on code before it lands.
2. The closed form with its tests, then the loadings and the record, the stamp and status, `contrast()`, and the texts. Implementation review.
3. The study module, its design test and the sizing pilot. Design review. The run, in a run-only thread.
4. Registration, docs, docs review, PR.

X187 Part B edits clustered ATT and ATC variances in `I` and `C`. The two rows share files and not functions. Whoever
lands second merges main and reruns the targeted cluster tests.

X319 (the other clustered estimators) reuses `deciding_clusters_df` and waits for this row's study.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| Is `K_e < 3` too strict for an SNMM estimate? | keep it. The library applies the same line to every clustered estimate, and at `d` near 1 the 95% t quantile is about 12 |
| Should 3 to 5 deciding clusters carry the experimental label? | no, if `packed` passes: it measures about four, and the pilot covered 0.953 to 0.956 at three. The support row licenses the t only then |
