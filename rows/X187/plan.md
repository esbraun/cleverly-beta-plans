# X187 part B plan: centre each clustered variance on its own estimate's mass

Rev 5, 2026-12-23

Code is cited at cleverly-tmle main `0ebd1067c`. Part A (labels, #1272) is merged; its plan is in git
history. Probes: [strata_probe.py](probes/part-b/strata_probe.py), [witnesses.py](probes/part-b/witnesses.py).

## 0. Evidence and sources

No new paper. The rule is the one `docs/technical-reference/inference.md`, "Unequal cluster sizes",
already states: a curve is `D_i = phi_i - c_i psi`, and the variance divides each re-centred cluster
total by one minus the cluster's share of `sum c_i` (CV3 of MacKinnon, Nielsen and Webb 2023, eq. 18,
cited there). The code passes the wrong `c_i`, or the wrong number of clusters, in seven places.

| id | estimate of a clustered point fit | `c_i` of its curve | what the variance reads today |
| --- | --- | --- | --- |
| B1 | `att[b vs a]`, three or more arms | `w 1(A=b)` | `w 1(A!=a)` (`estimators/tmle.py:11406`) |
| B2 | **every** baseline-stratum estimate: arm means, ATE, RR, OR, PAR, PAF, ATT, ATC, `ey_obs`, in `TMLE`, `DRTMLE` and `AdaptiveIPTW` | the marginal mass times `1(S=s)` | the marginal mass (`ClusterReference.centring`, `inference/influence.py:759`) |
| B3 | `conditional_form="known_score"` ATT and ATC | `w g0(c given W)` (`_conditional_effects`, `influence.py:5823`) | `w 1(A=c)` |
| B4 | the same stratum estimates | the clusters with a row in the stratum, `m_s` | `(m-1)/m` over every cluster of the data |
| B5 | `contrast()`, `ratio()` and other derived estimates whose inputs have different masses | each input's own | the first input's mass for all (`_shared_centring`, `inference/results.py:796`) |
| B6 | the sensitivity limits of B1 to B4 estimates and of the two-arm ATT and ATC | the estimate's | the fit's weights, always (`VarianceOperator`, `inference/replicate.py:1257`, read at `sensitivity/omitted_variable.py:3756` and `sensitivity/marginal.py:1820`) |
| B7 | four readers that recompute a clustered variance or band after the stamp: the targeted MNAR tilt (`sensitivity/_tilt_targeting.py:739`, `:762`), the projection curve's band (`effect_curves.py:640-692`), `AdaptiveIPTW`'s table of forms (`with_error`, `estimators/iptw.py:2067`), and `check_model()` of a structural nested mean fit (`longitudinal/structural.py:1186-1188`, `:4344`, `:4354`) | the estimate's | one per row, always |

B2 answers the question progress.md left open: the gap is not special to the ATT. The effective count,
the inflation `I` and the df already read the stratum's rows and `m_s` clusters
(`ClusterReference.effective` passes `rows=`), so today the SE and its own reference disagree.

B5 is a convention today, and `smooth_contrast`'s docstring claims the quadratic form it does not give:
on the witness the ATT minus ATE SE is not `g' Cov g`, even before the leverage factor. After B2 it would be a defect, because a subgroup
contrast `ate[s1] - ate[s0]` would centre both strata on stratum 1's rows. On the witness that reads
.11603 where the quadratic form reads .12006 (today .11731).

B6 already breaks a documented rule today: at zero strength the clustered ATT's omitted-variable limits
are (.139690, .366832) against its interval (.139970, .366552). With B2 alone, every stratum bound of
`marginal_sensitivity_bounds` would turn 2% short.

B7 is wrong today too. On a 60-cluster witness the clustered ATT's SE is .039231 in the report and .039307
under a tilt of 1e-9; a weighted clustered ATE reads .035984 and .035899. A stratum projection band would
stay 0.6% short after B2, because the SE rises and the critical value falls by the same factor. On a weighted 60-cluster
witness the `check_model` SEs are 0.7% to 0.8% short (.019208 against .019363).

## 1. Scope

**Ships.** B1 to B4, B6 and B7 for every clustered point fit whose variance is the centred curve variance, and
B5 for every derived estimate.

**Unchanged**, except through B7 and the repeated fits of section 3. Marginal estimates of two-arm fits with `conditional_form="arm_mean"`; the ATC of any
marginal arm-mean fit; unclustered fits; fold-evaluated and replicate variances; floors, support rules
and the t reference's formula. Clustered fold-evaluated fits refuse strata already.
An estimate whose status withholds its interval keeps the diagnostic SE it was built with, as today: the
stamp skips it, and every estimate derived from it is withheld too. The variance of the plug-in `nu^2`
(`omitted_variable.py:2140`) keeps the weights: it is a guard on a correction, not an interval.
`check_model`'s Satterthwaite df keeps its de-meaned term scale, as its docstring states.

**Refused.** Nothing new.

**Out of scope.** The convention that a TMLE curve's targeting direction uses mass shares, and working
model coefficients (`inference.md` states both).

## 2. Theory

**B1 to B3.** `psi = sum phi / sum c`. Deleting cluster `g` gives `psi_(g) - psi = -S~_g / (M (1 - s_g))`
exactly, with `s_g` the share of `sum c`. This holds only for the curve's own `c`. A stratum estimate has
`c_i = 0` outside its stratum, so `s_g = n_gs / n_s`, not `n_g / n`.

**B4.** With independent clusters and equal shares over the `m_s` clusters that hold the stratum,
`E sum T_g^2 = V m_s / (m_s - 1)`. The factor `(m_s-1)/m_s` makes the variance exactly unbiased. The
factor `(m-1)/m` leaves it `(1-1/m)/(1-1/m_s)` too large, and today's code (equal whole-fit shares) gives
`m/(m-1)` in place of `m_s/(m_s-1)`, which is too small. At `m = 30`, `m_s = 15` the SE is 1.8% short today,
and would be 1.7% long with B2 alone. The rule that follows: `m` counts the clusters the estimate
reads, those with positive centring mass or a curve value that is not zero. A control-only cluster of
an ATT has zero mass and a nonzero curve, and stays. A cluster with neither adds an exact zero to
every deletion, so counting it only changes the factor.

This replaces the "survey domain convention" sentence of `inference.md`. Two invariances then hold and
are the tests: a stratum estimate's SE equals the SE of the same curve on the stratum's rows alone, and
adding a cluster of weight 0 changes no SE.

**B5.** The terms are linear in the curve at a fixed mass, so a derived estimate with gradient `g` has
terms `sum_k g_k u_k`, where `u_k` is input `k`'s vector at its own mass and count, and its variance is
`g' influence_covariance(curves, own masses) g`, with `g` on the inputs' inference scales. That identity
is **before the arm leverage multiplier**. `covariance()` scales each input by its own multiplier, and a
contrast takes one multiplier from its merged arms (`shared_leverage`), so the two still differ when the
multipliers differ (ATT minus ATE on the witness: .016784 against .016958). That rule is X151's and stays.

Two masses *differ* when their values differ, with `None` read as ones. A new array per estimate makes an
identity test useless. The rule per record: the terms replace the curve variance wherever
`make_estimate` calls `influence_variance(ic, cluster, centring)`, so also the curve part of the
jackknife, node and replicate records (`influence.py:4019`, `:4059`, `:4096`, `:4111`). The policy and
switched rules refuse clusters. The supplement of each record is unchanged.

**B6.** The omitted-variable limits at zero strength are the estimate's own interval, so they read its mass.
The marginal bound at `gamma = 1` is the AIPW estimate and not the TMLE, so it has no such identity: its ends
are centred on the target's stratum and arm, and read that mass. At a nonzero
strength the curve adds the bias curve, which is zero outside the same stratum, and the mass stays the
estimate's: a convention, stated in the docstring.

**Linear-remainder check.** Not applicable: no nuisance, estimate or curve changes.

## 3. Which numbers move

Standard errors, intervals, p-values, bands and the omitted-variable limits that read them. No point
estimate and no influence curve moves. The df and the status move only for B1 and B3, whose effective
count reads the new mass (dominance `I` and `K_rho`).

Paired probe, in-sample `TMLE` with a known mechanism, the S-l1 strata laws, 100 draws per cell, base
against head on one fit (`python strata_probe.py 100 tmle_in_sample_known`). The stacked and `DRTMLE`
families were not probed; the masses are design quantities, so their SE ratios have the same source.

| strata | clusters per stratum | SE ratio, ATE family | SE ratio, ATT and ATC | coverage base to head |
| --- | --- | --- | --- | --- |
| whole clusters, equal sizes | 15 / 30 | 1.018 / 1.009 | 1.022 / 1.011 (1.000 to 1.066) | .962 to .963 / .957 to .957 |
| whole clusters, unequal sizes | 15 / 30 | 1.032 / 1.015 (up to 1.068) | 1.038 / 1.018 (up to 1.209) | .933 to .941 / .958 to .958 |
| rows within clusters | 15 / 30 | 1.000 (0.995 to 1.006) | 1.000 (0.954 to 1.057) | unchanged |

Three-arm witness (60 unequal clusters): the marginal ATT SEs move by under 0.1%, the stratum ones by 1.5% to 3.1%.

**Repeated fits.** `median_estimates` drops every mass today. On a clustered fit with `repeats` above 1, each
estimate whose draws carry a mass (any estimate of a weighted fit, longitudinal ones included, and the ATT and
ATC of an unweighted one) therefore reads row mass in two places. Carrying the mass moves the `t` band's `nu_j`
(ATT 12.91 to 13.05 on the reviewer's witness) and the correlation behind the adjusted p-values of
`rank_exposures(adjustment="max_t")` (-.218372 to -.218256). Intervals do not move.

**Longitudinal code.** `influence_variance`, `influence_covariance` and `band_scores` are shared. An
unweighted longitudinal curve has mass 1 on every row, so `m` is every cluster and the result is the same
to the last bit. A weighted one moves in two cases: a whole cluster has weight 0 (B4), or a contrast mixes an estimate with
a node record, whose mass is one per row by the stated convention, with one that reads the weights (B5;
.038192 to .038177 on the reviewer's witness). Its repeated `t` band is the case above,
and `check_model` moves on a weighted clustered fit (B7). A
weighted longitudinal fit is otherwise the same to the last bit.

**X54 S-l2 and S-l3: not touched.** At `claude/x54-l23-code` @ `d402d96f` neither study passes weights or
strata, both fit with `simultaneous=False`, and neither calls `contrast()`, `ratio()` or `check_model()`. Their numbers are
bit-identical, so their runs do not wait for this part.

## 4. Registered studies

| study | cells on the changed path | class |
| --- | --- | --- |
| `few_cluster_point_estimands` (S-l1) | every `stratum_*` key of `tmle_in_sample`, `tmle_stacked` and `drtmle_known`: 3,328 positive cells and their diagnostics. Nothing else: its three-arm option requests no ATT or ATC, and it reports no contrast | **rerun already pending** (`reruns-pending.md`, fix 6). No rerun is added. Its `moved` column gains part B. The shipped floors stand. Mean SEs rise by 1% to 4% in the whole-cluster strata cells and by 0.0% in the row-strata cells, where single fits move both ways, so no positive is expected to turn short, and the package floors rest on the positives. The IID control's SE-ratio ceiling can read worse |
| `sparse_arm_support` | none. `A3_ATT` is three-arm but not clustered; its clustered cells have two arms and no strata | unaffected |
| `canonical_adaptive_iptw`, its pairing | none. Law ST has strata and no clusters; law CL has clusters and no strata | unaffected |
| `known_score_att` | none. No clusters | unaffected |
| `cluster_mass_concentration`, `few_cluster_confirm`, `few_cluster_arm_means`, `few_cluster_floor_*`, `few_cluster_adaptive_learners`, `clustered_in_sample_tmle`, `clustered_unequal_cvtmle` | none. Two arms, no strata | unaffected |
| stratified studies (`tmle3_stratified*`, `drtmle_stratified`, `stratified_drtmle_foldwise`, `fold_evaluated_strata`, `learned_rule_strata`, the C-TMLE strata study) | none. No clusters | unaffected |
| omitted-variable and marginal-bound studies | none. None passes `id=` (B6) | unaffected |
| structural nested mean studies (`structural_nested_mean_*`, `snmm_*`) | none. The one clustered setup (`S2C`) is unweighted, so its mass is one per row either way (B7) | unaffected |
| MNAR tilt studies (`missingness_tilt_*`) | none. The study declares clusters as not covered (B7) | unaffected |
| replicate-weight studies | none. The replicate variance replaces the clustered one | unaffected |

No study is rerun by this part. The S-l1 rerun waits for X313, so part B merges first and that rerun
measures it; X313's width projection must count the 1% to 4% that whole-cluster strata gain. The implementer
reruns the scan (clusters with strata, three-arm ATT, known score, contrasts, weight-0 clusters, the B7 readers with clusters, and repeated clustered fits) over
`tests/studies` and puts the table in the PR body.

## 5. Code

| file | change |
| --- | --- |
| `inference/cluster.py:151-255`, `:584`, `:639` | one private helper returns the read-cluster mask, the shares over the read clusters, their number `m`, and `T_g`. `influence_variance`, `influence_covariance` (per column) and `band_scores` read it and **keep their own arithmetic**, so a fit that reads every cluster gives the same bits. A covariance entry of columns with different `m` uses `sqrt((m_j-1)/m_j) sqrt((m_k-1)/m_k)`. Fewer than 2 read clusters gives `nan` |
| `inference/influence.py:759` | `ClusterReference.centring(name)` multiplies the mass (own, else weights, else ones) by the stratum's rows. IPTW is fixed by the same line. One read-only array per (mass, stratum) is cached and shared by the estimates, so storage does not grow with the targets |
| `inference/influence.py:879` | a component takes its parent's mass. A stratum component is named `ate[arm 1][s]`, which `stratum_of` never holds, so a lookup by its own name always reads the whole fit |
| `estimators/tmle.py:11406` | `_conditional_centring` keys each ATT on its own arm, by building the reported names from the arm codes with `arm_alias` and `stratum_alias`, never by parsing a label. Under `known_score` the mass is `w g0(c given W)` from `_known_score`. `effective_of` (`:9524`) follows |
| `inference/influence.py` (`ParameterEstimate`, `make_estimate`, `median_estimates:4302`) | new field `cluster_terms` (`u_k = sqrt((m_k-1)/m_k) T_k`, so `Var = sum u^2 / n^2`), `None` except on a derived estimate whose inputs' masses differ. It scales with the curve. `median_estimates` drops the mass today: it carries the draws' common mass, and the mean terms of the central draws |
| `inference/results.py:745-810`, `:909`, `:1089`, `:1717` | `_shared_centring` returns the common mass when all inputs share it, which keeps today's path. Otherwise the derived estimate carries `sum_k g_k u_k` and its variance reads that. `estimate_covariance` and a later contrast read the stored terms |
| `inference/multiplier.py:822`, `:1293`, `:1784` | a member with stored terms enters a band as `sum_k g_k sqrt((m_k-1)/m_k) u_k`, stored beside the terms, which is today's `(m-1)/m T` when the masses agree. The two vectors cannot be rebuilt from each other when the `m_k` differ, so one record holds both, and both take the curve's factor wherever the curve is mapped: the `ratio()` and `transform=` slopes, the map back to the reported scale (`_reported_curve`, `_reported_vector`, `results.py:585`, `:1538`), the transformed estimate (`:1077`) and the median |
| `inference/replicate.py:1223-1300`, `sensitivity/omitted_variable.py:3729`, `:3874`, `sensitivity/marginal.py:1780-1821` | `VarianceOperator.variance` and `covariance` take `centring=`, default the weights. The omitted-variable limits pass the bounded estimate's stored mass. The marginal bound accepts targets the fit did not report, so it builds the mass from the target's stratum and arm, with the function `_conditional_centring` uses. It refuses multi-arm and known-score ATTs already |
| `sensitivity/_tilt_targeting.py:739`, `:762` | pass the reported estimate's mass; the two arms take the parent's |
| `effect_curves.py:640-692`, `estimators/base.py:1825-1862` | `ProjectionCurve` and `ProjectionDraw` store the coefficients' mass, one per curve, and the critical value reads it |
| `estimators/iptw.py:2067` | the table reads the mass the report reads: the weights where the status supplies inference, one per row where it is withheld (an estimated mechanism). `_record` runs before `_inference_status`, so the table is built after the status |
| `inference/influence.py:5904`, `:5917` | the public `ratio_estimates` takes `centring=` and passes it on, with one test |
| `longitudinal/structural.py:1172`, `:4338-4358` | `_split_covariance` takes `centring=`, and `check_model` passes the weights of a weighted fit to all five calls. #1277 edits this file; merge main first |
| `plotting/_diagnostics.py:1802` | `_variance_gap` tries the estimate's own mass and terms first. Today a clustered ATT gets a false "not this curve's variance" note |

X238 (#1269) adds an argument beside the `ClusterReference` call and does not change these functions.

## 6. Tests

New module `tests/unit/test_cluster_centring.py`; unequal clusters, treated shares that differ by cluster.

1. **Mass against the curve.** For each target, arm count (2, 3), stratum (none, within clusters, whole
   clusters), weights and form, `centring` equals `c` built from the user's columns.
2. **Brute-force jackknife** of `sum phi / sum c` on the stratum's rows equals the SE before the leverage
   factor, for every B1 to B4 estimate. Mutations that restore the whole-fit mass, the all-treated mass,
   the arm indicator under `known_score`, and `m` for `m_s` each fail.
3. **Subset invariance.** The stratum SE equals `influence_variance` on the stratum's rows and clusters.
4. **Weight-0 clusters** added to a fit change no SE. A control-only cluster of an ATT is still counted.
5. **Components.** Each component of a stratum ATE has the stratum's mass as its `centring`, and its
   variance is `influence_variance` there. The lookup by the part's own name fails.
6. **Quadratic form.** `variance / multiplier` of a `contrast` or `ratio` equals
   `g' influence_covariance(own masses) g` for ATT minus ATE, `ate[s1] - ate[s0]` and `att[b] - att[c]`, in
   either input order, for a transformed contrast and for a contrast of contrasts. With no leverage
   correction it also equals `g' covariance() g`. The first-input rule fails. The weighted node pair of
   section 3 is one case. Equal values in distinct arrays take today's path. Disjoint whole-cluster
   strata have covariance exactly 0.
7. **Bands.** A member's scores have sum of squares `(m-1)/m` times `n^2` its variance before the
   multiplier. A derived member's scores are the gradient combination of its inputs' scores. With
   `repeats=3` the t band's `nu_j` reads the stratum's mass, and the arm's for an unweighted ATT.
8. **Bit identity.** The test holds a copy of today's three formulas. On random curves and on the stored
   curves of two-arm, stacked, longitudinal and MSM fits, with `None` and weight masses, equal and unequal
   clusters, all of them read, the new functions return exactly equal numbers. No fitted number is frozen.
9. **IPTW and DRTMLE** stratum SEs pass tests 1 and 3.
10. **Plot note** absent on a clustered ATT, a stratum ATE and a mixed contrast.
11. **Sensitivity limits.** The omitted-variable limits at zero strength equal the interval of a clustered ATT,
    also with `repeats=3`. For the marginal bound, `lower_std_error**2 / multiplier` equals
    `influence_variance` of the end's curve (`_target_ends`) at the mass built from the user's columns, for a
    stratum ATE reported and not reported, a stratum ratio and a two-arm ATT, at a relative tolerance of 1e-10 (the ATT gap is only 2e-4). Dropping `centring=` fails each.
12. **B7.** A tilt of 1e-9 gives the reported SE for a clustered ATT and a weighted clustered ATE. The
    projection band's critical value is `multiplier_critical_value` at the stratum's mass and differs at row
    mass. The IPTW table's row of the reported form equals the
    report's `plugin_std_error` before the leverage factor, for a declared and for an estimated mechanism.
    On a weighted clustered fit a one-split `check_model` covariance (`n_folds=1`) equals `influence_covariance` of the
    difference curves at the weights. Each fails today, except the IPTW estimated case, which fails when the
    weights are passed without reading the status.
13. **Chained maps.** A contrast whose input is a `ratio()` of two strata, and one whose input carries a
    transform, equal the direct contrast in variance and in band scores. Omitting the factor on either
    stored vector fails.
14. **No unlisted reader.** An AST scan of `src/cleverly` reports:
    - each call of `make_estimate`, `influence_variance`, `influence_covariance`, `band_scores` and
      `multiplier_critical_value` that passes a cluster, by keyword or position, and no centring;
    - each `variance` or `covariance` call on a `variance_operator(...)` result without `centring=`;
    - each direct `ParameterEstimate(...)` that sets `n_clusters` and no `centring`;
    - each of these calls that hides its arguments behind `**` and does not name `centring=`.

    Every hit needs an entry with one of three reasons: stamped later (naming the stamp), clusters refused
    (naming the refusal), or a default mass, with why it is right on a **weighted** fit. "One per row" alone is no
    reason. A new or a stale entry fails. Controls: the scan must report a source string that drops
    `centring=` from an operator call, one with a positional cluster, and one with a bare `ParameterEstimate`.

**Changed expectation.** `test_it_is_the_brute_force_jackknife[True-...]` draws clusters with no treated row
and a zero curve, and its reference counts them in `J`. The reference counts the read clusters instead,
and the old factor becomes a mutation control. No tolerance changes.

Existing modules to run: `test_effective_clusters`, `test_arm_label_invariance`, `test_cluster_status`,
`test_few_cluster_reference`, `test_estimand_floors`, `test_few_cluster_point_estimands_*`, the inference,
band, sensitivity-limit, serialization, IPTW and plot-diagnostic modules, and any test that refits S-l1 rows.

## 7. Plots and assessment

No new estimator, engine, target, option or support-key value, so no kind joins the sweep. Refutations
read refitted estimates. The omitted-variable and marginal limits change through B6 (test 11), and the targeted MNAR tilt and the projection band through B7 (test 12). E-values and
plots read the estimate's interval. The diagnostics note changes (test 10). `cluster_terms` is a stored field, so the serialization round trip covers it.

## 8. Docs

`inference.md`: "Unequal cluster sizes" (the per-target mass, the domain-convention paragraph), the path
table's strata row, `structural-dynamic-effects.md` (`check_model`), and the derived-estimate row, which also says that a contrast's leverage factor is its own.
The `smooth_contrast` docstring says the same. The S-l1 page's rerun note and `reruns-pending.md`.
Docstrings of the functions above. Release notes of the next version: which SEs move and in which
direction. Then what `python -m tests.docs_impact` lists.

## 9. Order

`cluster_terms` with bit-identity tests, B2 and B4, B1 and B3, B5, bands, B6, B7 and plot note, docs. One PR.
It depends on no row. After the merge tell X313's owner, if it has one, and close X187.

## 10. Open questions

None.
