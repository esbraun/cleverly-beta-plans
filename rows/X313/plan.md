# X313 plan: price the leverage of a clustered arm once

Rev 1, 2026-12-23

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
| [X318 plan](../X318/plan.md), section 2 | the closed form of that df from cluster shares, and `deciding_clusters_df` |

Not read first-hand here: Bell and McCaffrey (2002), Satterthwaite (1946). The docs already cite them for the
same moment match. Section 2 derives what it uses, and the new text cites them for the method's name only.

## 1. Scope

**Cause.** Two defects, both in the clustered path of the arm leverage correction.

1. *The factor prices leverage twice.* A clustered variance is already the delete-one-cluster one: `_leveraged_sums`
   (`C:190`) divides each cluster's total by one minus its share. After a solved fluctuation an arm's residual totals sum to
   zero, so that division inflates them too. X151's F5 plan (line 865) said that this leverage "belongs to the centring", so
   nothing is counted twice. That is wrong. At equal clusters the base variance is already unbiased for the arm's
   residual part, and `ArmLeverage.factor` (`I:1681`) then multiplies it by `(c + 1)/(c - 1)`: 1.22 at 10 clusters.
2. *The df is held, not computed.* `LeverageCorrection.df` (`I:1822`) reads the arm's **rows** above the count floor and 1
   below it. On a fit with treatment assigned by cluster it falls from about 38 to 1.

In the committed `few_cluster_point_estimands` record, 5,217 of the 5,248 controls lost to an over-wide positive belong to
the estimates that take this factor. At 10 clusters the median SE ratio of a kind that takes the factor is 1.16 to 1.49, and of a kind without it 0.85 to 1.02.

**Ships**, on clustered fits only.

1. The factor becomes the unbiased level of each arm's residual part *relative to the base variance the fit reports*
   (section 2), between 1 and 2.
2. The df of every corrected estimate is the Bell-McCaffrey df of its own cluster shares, on both sides of the count
   floor. The hold at 1 goes.
3. The label at the count floor stays, with its text. A fit there is short without a correction (0.80 to 0.93).
4. A registered study, `clustered-arm-reference`, and a new revision of `sparse-arm-support` that closes the
   0.2.12 exception (section 5).
5. The rerun of `few_cluster_point_estimands`, which this row owns, and of the other studies with
   `X313-few-cluster-width` reds.

**Unchanged.** Point estimates, curves, base variances, every unclustered fit, `ARM_SUPPORT_FLOOR` and its siblings, the few-cluster
floors, every status and label, and every estimate without a derived count (learned rules, stochastic
regimes, MSM coefficients, projections, `LTMLE`).

**Pilot.** Same fits, both rules ([tables](pilot/results.md)). TMLE differences, means and attributable
effects, 143 cell-estimates of 500 to 4,000 fits:

| reading | shipped | this plan |
| --- | --- | --- |
| SE over SD: smallest, median, largest | 1.01, 1.13, 1.47 | 0.95, 1.01, 1.11 |
| coverage: smallest, median, largest | 0.933, 0.96, 0.99 | 0.920, 0.95, 0.976 |
| width over the uncorrected, by-cluster law, ATE: count in [1.7, 2), then [2, 2.3) | 9.67, 1.50 | 1.85, 1.71 |
| the same, treated mean | 11.23, 1.72 | 2.54, 2.18 |

The lowest coverages, 0.920 to 0.935, are arm means of a binary outcome at 6 to 12 clusters. Their SE ratio is 0.95 to 1.03, so the
shortfall is the skew of the estimate and not the variance. They sit below the arm-mean floor of 15 and
stay labelled. The shipped interval hides that skew under extra width.

**Rejected.**

| alternative | reason |
| --- | --- |
| no factor on clustered fits | right at equal clusters, short where one arm sits in few clusters: SE over SD 0.87 and coverage 0.904 on `site`, 0.931 to 0.941 on `ct_equal100` |
| keep `b = 0` and divide the double count out | adds a second-order allowance that the t reference already carries. X151 needed it with a df read on rows |
| the delete-one-cluster refit of the fluctuation, in closed form | reads the outcome residual of the cluster that dominates. SE over SD reached 1.76 on the `site` ATE and 14.7 on the `site24` ATT |
| the df of the arm with the fewest clusters (X151's "factor and df on vs_cl") | a bound, not the df of the contrast. It covered 0.978 to 0.986 on `ct_equal100`, which is why X151 rejected a cluster df, and 0.982 on the `site` ATT here. The combined df covers 0.955 to 0.957 on `ct_equal100` |
| the review's approximation, a factor of 3 with 31 df | suggested by the draws it would be judged on, with no derivation |
| withhold below three deciding clusters, as X318 does for an SNMM estimate | the estimate is already labelled at the count floor, its interval covers there (0.98 to 1.00), and withholding would replace one cliff with another |
| the same rule on unclustered fits | their base variance prices only `1/n`, so nothing is counted twice, and `sparse-arm-support` validated `b = 0` there. Their df has a floor of 5, which bounds the step at the count floor to 31% of width, against a factor of 5.6 here |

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
`(n^2 / (V n_v)^2) tr(M_v Cov(R)_v)`, with `M_v` the same centred form on the fold's clusters. The fold total of `R` is not zero, so the full
covariance block is needed. It has a closed form in the fold's sums of `q`, `l`, `s` and their products, so it costs O(J).

**The factor.** `m_a = min(max(1/E_a, 1), 2)`, and a contrast combines arms as today: `m = 1 + sum_a s_a (m_a - 1)` over the residual
shares (`I:1806`).

- *Floor 1.* Where `E_a > 1` the base is conservative for that arm. The correction never narrows the base variance, whose own
  evidence is the few-cluster and concentration studies.
- *Cap 2.* It binds where `E_a < 1/2`, which with small `s_g` is the count floor `1 - 2A + B < 1/2`. There one cluster holds more than half
  of the arm and `1/E_a` grows without bound. `m_a` is continuous at the cap.

**The df.** The working variance of cluster g's total in the whole curve is

    p_g = sum_a gamma_a^2 V_a q_ag + V_P s_g^2 / sum_h s_h^2.

`V_a` is arm a's residual part `R_a` (`I:1550`) over `max(1 - 2A + B, 1/2)`, and `V_P` the base variance of the remaining, plug-in part of
the curve. The plug-in part is a function of the covariates and may be fully shared in a cluster, so its share goes with squared averaging mass
(the treated mass for an ATT). Then

    d = deciding_clusters_df(p),      df = max(min(D, d), 1),

with `D` the smaller of today's cluster reference (`cluster_reference_df`, `C:1942`) and the row count less one. The row cap on weighted
fits (`ARM_DF_CAP_SCOPE`) is dropped on a clustered fit, because `d` reads the weights.

- *Continuous.* `d` is a smooth function of the shares, with no switch at the count floor or at 40 clusters.
- *At the floor.* X151 held the df at 1 because the variance "has under one degree of freedom" there. That is true of
  two equal clusters. One cluster with half the arm among many small ones gives `d` near 4, and `d` tends to 1 as its share
  tends to 1.
- *A contrast is not a bound.* Two arms of 10 equal deciding clusters each give about 19, and not 9.
- *Outcome dependence.* The outcome enters only through the pooled `V_a` and `V_P`, never through one cluster's
  residual. So the reference does not shrink on the draws whose variance happens to be small.

*First order.* With bounded cluster sizes and average positivity every share is `O(1/J)`. So `m -> 1` and `d` grows
with J, and the limit theory is untouched.

**Post-fit contrasts.** Loadings are linear. The derived estimate merges arms by key as today (`_contrast_arms`, `I:3467`), takes
its plug-in part from its own curve, and computes its own `E`, `m` and `d`. So `ey1 - ey0` keeps equalling the fitted ATE.

**Repeated splits.** `_record` (`L:851`) keeps the draw with the largest factor, and the smallest `d` over draws.

**Refit variances.** A cluster jackknife or a replicate variance takes no factor today (`apply_leverage`, `I:3500`). It keeps that, and
its df becomes `min(D, d)`.

## 3. Code

| where | change |
| --- | --- |
| `C`, beside `influence_variance` | `residual_level(mass, share, centring, folds=None) -> float`, the `E_a` of section 2, for the delete-one and the fold-evaluated base |
| `I:1620` `ArmLeverage` | new fields `cluster_mass`, `cluster_share` (read-only arrays over the clusters of the estimate, `None` when unclustered) and `level` (`E_a`, `nan` when unclustered). `factor()` returns `1/level` between 1 and 2 when it is finite, else today's form. `concentrated` stays |
| `I:1700` `LeverageCorrection` | new field `cluster_df`. `df` returns `max(min(label_count - 1, cluster_df), 1)` when it is set, and ignores `cap_count` and the hold. The unclustered branch is unchanged |
| `L:525` `_piece`, `L:414` `arm_counts`, `L:654` `regime_counts` | keep the per-cluster vectors, on one cluster coding per scope: the clusters the estimate reads (`_read_clusters`, `C:205`) |
| `L:851` `_record` | computes `level` and `cluster_df` from the estimate's curve, its centring mass (`ClusterReference.centring`, which holds the treated mass of an ATT and restricts to a stratum) and its `partition`. A record on a refit variance gets `cluster_df` only |
| `L:921` `with_arm_leverage` | takes the `ClusterReference`. Callers: `tmle.py:5267`, `tmle.py:5299`, `base.py:1579` |
| `I:3417` `shared_leverage` and its callers in `results.py` (`:995`, `:1206`, `:1854`) and `two_phase.py:1457` | the derived record recomputes `level` and `cluster_df` from merged arms and the derived curve |
| `sensitivity/marginal.py:1218` | reads `leverage.df`, so it follows. Its text is checked |
| `S:185` to `S:268` | comments of `ARM_LEVERAGE_ALLOWANCE`, `ARM_LEVERAGE_COUNT_FLOOR` and `ARM_DF_CAP_SCOPE` say that they rule unclustered fits. `CLUSTER_ARM_ALLOWANCE`, its shapes and `cluster_arm_allowance` (`L:165`) are deleted with the revision of 5.2, because `tests/studies/sparse_arm_support.py` pins the constant (`:361`, `:944`). Until then the term stays 0 |
| `S`, `_summary/vocabulary.py`, `CONCENTRATED_LEVERAGE_NOTE` (`L:96`) | the note keeps "One row or cluster holds more than half" and drops "under one degree of freedom", which is false among many small clusters |

Memory is `2 J` floats an arm and estimate, at most twice the curve the estimate already holds. No learner is added, read or tracked, so
the nuisance standard holds.

## 4. Tests

- `residual_level` equals the brute-force expectation of the shipped `influence_variance` and `cross_validated_variance` to 1e-10,
  on unit and weighted rows, unequal clusters, by-cluster treatment, a stratum and an ATT's centring. **Mutations** that must fail it: `s = 0`, `l` for `q`, the
  cross terms dropped, the fold blocks read as one.
- Exact values: 1 at J equal clusters, `(J - 1)/(J - 2)` with treatment in half of them. The mutation "today's
  factor" fails both.
- Continuity: on a one-parameter family of designs whose largest cluster grows through the floor, factor, df and half-width change by under 2% a step
  of 0.01 in the count. Today's rule must fail this.
- `cluster_df` equals an independent row-loop computation to 1e-10 for every arm estimand, a log ratio, an ATT and a stratum. Mutations: plug-in part dropped, gradient dropped, shares by row, the
  minimum over arms.
- `contrast(ey1 - ey0)` equals the ATE in value, SE, df and interval, on one split and on 11.
- The count-floor label is present below the floor and absent above it, on a by-cluster fit. The mutation that drops the label fails.
- Jackknife and replicate fits keep their variance and take the df. A fold-evaluated fit takes the smaller of `J - V` and `d`.
- Unchanged bit for bit: every unclustered case of `test_arm_leverage*.py`, and one-row clusters against no `id`
  where today's rule agrees.
- Zero-weight rows, a weight rescale and a relabelling of clusters change nothing. `save()` and `load()` keep the fields.
- `result.covariance()`, bands and the truncation sweep reproduce the estimate's own factor.
- Rewritten because the rule changed: the clustered cases of `test_arm_leverage.py` (`:422`, `:863`, `:896`, `:967`, `:1065`) and
  `test_arm_leverage_derived.py` (`:312`, `:356`, `:705`, `:760`). Each is listed in the PR body.

## 5. Studies

### 5.1 `clustered-arm-reference` (new, registered)

**Laws** ([pilot/fresh.py](pilot/fresh.py)). None is a law of the studies that suggested the rule. Cluster covariate X and row covariate W are standard normal, `u` is a
cluster effect, and `logit P(Y = 1) = -0.3 + 0.6 A + 0.6 X + 0.5 W + u`. The propensity is a correct logistic GLM. The outcome GLM is main effects: it is the
logistic-normal margin only approximately, which a correct propensity covers. Truths are exact quadratures. Stacked cross-fitted `TMLE`, five
grouped folds.

| cell | clusters | treatment | kept fits | role |
| --- | --- | --- | --- | --- |
| `site` | 80 of 25, `u` SD 0.4 | by cluster, logit `1.4 X` | 40,000 | gated: floor, width, coverage |
| `site24` | 24 of 30, `u` SD 0.4 | by cluster, logit `0.7 X` | 20,000 | gated on coverage and width at the floor |
| `within14` | 14 of 10 to 50, `u` SD 0.6, `u` by A SD 0.8 | by row, logit `0.6 W + 0.3 X` | 20,000 | gated |
| `thin` | 150 of 12, no X term | by row, 0.7 in 40 clusters and 0.03 elsewhere | 20,000 | gated |
| `weights` | 60 of 20, `u` SD 0.4, one lognormal weight a cluster, log SD 0.7 | by row, as `within14` | 20,000 | gated |
| `fold14`, `insample14` | as `within14` with 14 of 30, fold-evaluated; as `within14`, in sample | | 20,000 each | gated |
| `drtmle14` | as `within14`, `DRTMLE` with a declared mechanism | | 4,000 | reported |

The estimands are the ATE and both arm means, gated, and the ATT. The ATT is reported everywhere: a clustered ATT is experimental on every
estimand (F44 part d).

**Gates.**

| gate | rule |
| --- | --- |
| coverage | the 99% exact lower end is at least 0.935 |
| width | the 99% bootstrap interval of the root-mean-square SE over the SD lies in [0.93, 1.07]. Not gated on `site24`, where the pilot reads 1.04 to 1.08 |
| both sides of the floor, `site` and `site24` | pooled coverage over fits with a count under 2, and over [2, 3), each has a 99% lower end of at least 0.935 |
| no jump, `site` and `site24` | the median width over the uncorrected in [1.7, 2) is at most 1.5 times that in [2, 2.3), by the upper end of a 99% bootstrap interval |
| label | the shipped label equals "row count under its floor, or count floor" in every fit |
| control 1, today's rule | fails the width gate high on `site`, `site24` and `within14`, and fails the no-jump gate |
| control 2, no factor | fails the width gate low on `site` |
| control 3, the count-floor label dropped | fails the label gate |

**Forecast** (4,000 fits a cell, [pilot/sizing.txt](pilot/sizing.txt)).

| cell | coverage, ATE and arm means | SE over SD | today's SE over SD | no factor |
| --- | --- | --- | --- | --- |
| `site` | 0.958 to 0.964 | 1.00 to 1.01 | 1.13 to 1.14 | 0.87 to 0.88 |
| `site24` | 0.971 to 0.976 | 1.04 to 1.08 | 1.19 to 1.24 | 0.90 to 0.93 |
| `within14` | 0.946 to 0.953 | 1.00 to 1.01 | 1.10 to 1.11 | 0.99 to 1.01 |
| `thin` | 0.948 to 0.952 | 1.00 to 1.01 | 1.01 to 1.04 | 0.99 to 1.00 |
| `weights` | 0.962 to 0.964 | 1.00 to 1.02 | 1.05 to 1.07 | 1.00 to 1.01 |

At these sizes each coverage and width gate passes with probability at least 0.9999 at the pilot's readings, and each control
passes its gate with probability below 0.0001. The bin under 2 holds 14% to 26% of the `site` fits and the bin [2, 3) 9% to 15%, so 3,800 or more each, and 11% to 34% of the `site24` fits, so 2,100 or more. Each covers
0.972 or more for the gated estimands. `fold14`, `insample14` and the no-jump gate have no pilot at these laws. Before the declaration, a sizing pilot of 4,000 fits a gated cell on its own seeds computes them, and the
design test sums every miss to at most 0.10. It can change a size, never a law, a gate or the rule.

**Reported.** The ATT in every cell. On `site` it covers 0.929 in the pilot with a right-sized SE (0.99), against 0.951 today. Today's figure
rests on the held intervals: its fits with a count in [2, 8) cover 0.92 to 0.94. The docs state this limit. Also the label share by cell.

**Cost.** About 0.25 CPU-seconds a fit (`DRTMLE` 5): about 17 core-hours. One Claude Cloud runner of four cores needs about five hours.

**Comparator.** None. No package known here gives this df for a cross-fitted TMLE arm. The brute-force expectation of section 4 is the independent check.

**Red reading, declared before the run.** Width red low: the working shares `q` misstate within-cluster correlation, and
the next plan adds it. Width red high on `fold14` only: the fold blocks. Coverage red with width green: the df, or the skew of a binary mean; compare the empirical 95% point of the t ratio with the
df's. A bin red alone: the cap of 2. A control that passes: the study cannot show its claim, and the row stops.

### 5.2 `sparse-arm-support`, revision X313

*Reason to rerun: fix.* Its F18 verdict is FAIL on a check that omits the count-floor label, and this row changes every clustered interval it gates. All 194,000 replicates rerun on
fresh seeds, about 125 core-hours by its docstring, of which 114 are the default-learner cells.

1. The safety check states both label rules.
2. Rule 3′ (a) reads the shipped label. Its bar of 0.99 stays on the two laws with treatment assigned within clusters or without clusters.
   On `ct_equal100`, where treatment is assigned by cluster, the acceptable labelled share is declared: at most 5% for the ATE and each arm mean and at most 10% for the
   ATT. F18 read 3.0%, 1.4%, 1.8% and 6.2%. A cluster that holds more than half an arm is a property of such a design, the label is true of
   it, and no interval rule changes the share.
3. `ct_equal100` gains gates on both sides of the floor and a mutation that drops the count-floor label.

Point 2 replaces a bar that Eric's exception covers, so it is his to accept (open question 1).

### 5.3 Studies with `X313-few-cluster-width` reds

| study | reds | reason |
| --- | --- | --- |
| `few_cluster_point_estimands` | 63 keys | fix; its brief is `rerun-fcpe/` |
| `few_cluster_floor_stacked` | 34 | fix |
| `few_cluster_floor_tmle` | 7 | fix |
| `clustered_unequal_cvtmle` | 2 | fix |
| `few_cluster_fold_variance` | 2 | fix |
| `clustered_few_cluster_tmle` | 1 | fix |

**Forecast for the held study.** On its own laws at 9 to 20 clusters the pilot reads an SE over SD of 0.94 to 1.11 for the TMLE kinds, against the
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

The row adds no estimator, engine, target, estimand, option, support key, status or `KINDS` entry. Three private fields join two result records.

| operation | answer |
| --- | --- |
| every plot in `cleverly.plotting` | unchanged: each draws `ci`, which reads the new factor and df. `test_plotting_result_matrix.py` covers clustered fits |
| simultaneous bands | supported: they read the multiplier and `reference_df`, and `reference_df` does not change. Witness in section 4 |
| marginal bounds, missingness tilt | supported through `leverage.multiplier` and `leverage.df`. Existing tests, with a clustered case added for the df |
| omitted-variable bounds, E-values, refutation tests, positivity and weight diagnostics | unchanged: they read the uncorrected SE, the reported interval or the weights |
| truncation sweep | supported: it recomputes the counts at each bound. Witness in section 4 |

## 7. Docs

- `docs/technical-reference/inference.md`: "Arm leverage correction" (rule, table at the floor, the "six or fewer clusters" and few-cluster-width limits),
  "Few clusters" and "Unequal cluster sizes" where they name the factor. The text that both terms price the same thing goes.
- `docs/roadmap.md`: F45 is delivered, except the unclustered held factor, which F45 is rewritten to hold. The F28 and F44 texts lose the over-width sentences, and
  F44 part (d) gains the `site` ATT reading.
- Method-evidence pages: a new one for 5.1, the validation grid, `red-cells.md`, and the pages of every study in 5.2 and 5.3.
- Ledgers: `reruns-pending.md`, `recorded-before.md`, `cleverly._reruns_pending`, and `CLAIMS` in `red_cells.py`.
- `docs/architecture-invariants.md`, if it states the factor. A new module joins `tests/docs_map.py`.
- Release notes: clustered arm intervals get narrower.

## 8. Order of work

1. X318 in main, or its branch as the base.
2. `residual_level` and its exact tests, then `cluster_df`, then the callers, the post-fit contrasts and the texts.
3. Implementation review. Then the sizing pilot, the declaration of 5.1, its design review and run.
4. The declaration of 5.2 with its design review and run, and the probes of 5.3.
5. The PR, with 5.1 and 5.2 registered. The reruns of 5.3 land in it when they finish in time. `few_cluster_point_estimands` (901 core-hours) follows in its own PR, and
   its ledger row stays until then.

## 9. Open questions

1. *Does a declared share for by-cluster laws replace the 0.99 bar of rule 3′ (a), and so close the 0.2.12 exception?* For Eric. Recommended: yes. The
   label is true on those fits, and the bar was written for laws where a label would be a false alarm.
2. *What happens to `X313-held-factor`?* Recommended: it stays red under the rewritten F45. A change to the unclustered hold would need the unclustered selection of X151 again, for one cell that is
   too wide on labelled fits.
3. *Do the few-cluster floors move?* Not in this row's first PR. The reruns of 5.3 read them, and a floor that rises ships with the rerun that shows it.
