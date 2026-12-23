# X187 part B plan: centre each clustered variance on its own estimate's mass

Rev 1, 2026-12-23

Code is cited at cleverly-tmle main `0ebd1067c`. Part A (labels, #1272) is merged; its plan is in git
history. Probes: [strata_probe.py](probes/part-b/strata_probe.py), [witnesses.py](probes/part-b/witnesses.py).

## 0. Evidence and sources

No new paper. The rule is the one `docs/technical-reference/inference.md`, "Unequal cluster sizes",
already states: a curve is `D_i = phi_i - c_i psi`, and the variance divides each re-centred cluster
total by one minus the cluster's share of `sum c_i` (CV3 of MacKinnon, Nielsen and Webb 2023, eq. 18,
cited there). The code passes the wrong `c_i`, or the wrong number of clusters, in five places.

| id | estimate of a clustered point fit | `c_i` of its curve | what the variance reads today |
| --- | --- | --- | --- |
| B1 | `att[b vs a]`, three or more arms | `w 1(A=b)` | `w 1(A!=a)` (`estimators/tmle.py:11406`) |
| B2 | **every** baseline-stratum estimate: arm means, ATE, RR, OR, PAR, PAF, ATT, ATC, `ey_obs`, in `TMLE`, `DRTMLE` and `AdaptiveIPTW` | the marginal mass times `1(S=s)` | the marginal mass (`ClusterReference.centring`, `inference/influence.py:759`) |
| B3 | `conditional_form="known_score"` ATT and ATC | `w g0(c given W)` (`_conditional_effects`, `influence.py:5823`) | `w 1(A=c)` |
| B4 | the same stratum estimates | the clusters with a row in the stratum, `m_s` | `(m-1)/m` over every cluster of the data |
| B5 | `contrast()`, `ratio()` and other derived estimates whose inputs have different masses | each input's own | the first input's mass for all (`_shared_centring`, `inference/results.py:796`) |

B2 answers the question progress.md left open: the gap is not special to the ATT. The effective count,
the inflation `I` and the df already read the stratum's rows and `m_s` clusters
(`ClusterReference.effective` passes `rows=`), so today the SE and its own reference disagree.

B5 is a convention today, and `smooth_contrast`'s docstring claims the quadratic form it does not give:
on the witness the ATT minus ATE SE is not `g' Cov g`. After B2 it would be a defect, because a subgroup
contrast `ate[s1] - ate[s0]` would centre both strata on stratum 1's rows. On the witness that reads
.11603 where the quadratic form reads .12006 (today .11731).

## 1. Scope

**Ships.** B1 to B5, for every clustered point fit whose variance is the centred curve variance.

**Unchanged.** Marginal estimates of two-arm fits with `conditional_form="arm_mean"`; the ATC of any
marginal arm-mean fit; unclustered fits; fold-evaluated and replicate variances; floors, support rules
and the t reference's formula. Clustered fold-evaluated fits refuse strata already.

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
the quadratic form of `covariance()`. No convention is left.

**Linear-remainder check.** Not applicable: no nuisance, estimate or curve changes.

## 3. Which numbers move

Standard errors, intervals, p-values, bands and the omitted-variable limits that read them. No point
estimate and no influence curve moves. The df and the status move only for B1 and B3, whose effective
count reads the new mass (dominance `I` and `K_rho`).

Paired probe, in-sample `TMLE`, the S-l1 strata laws, 100 draws per cell, base against head on one fit:

| strata | clusters per stratum | SE ratio, ATE family | SE ratio, ATT and ATC | coverage base to head |
| --- | --- | --- | --- | --- |
| whole clusters, equal sizes | 15 / 30 | 1.018 / 1.009 | 1.022 / 1.011 (1.000 to 1.066) | .962 to .963 / .957 to .957 |
| whole clusters, unequal sizes | 15 / 30 | 1.032 / 1.015 (up to 1.068) | 1.038 / 1.018 (up to 1.209) | .933 to .941 / .958 to .958 |
| rows within clusters | 15 / 30 | 1.000 (0.995 to 1.006) | 1.000 (0.954 to 1.057) | unchanged |

Three-arm witness (60 unequal clusters): the marginal ATT SEs move by under 0.1%, the stratum ones by 1.5% to 3.1%.

**Longitudinal code.** `influence_variance`, `influence_covariance` and `band_scores` are shared. An
unweighted longitudinal curve has mass 1 on every row, so `m` is every cluster and the result is the same
to the last bit. A weighted one moves only when a whole cluster has weight 0 (B4).

**X54 S-l2 and S-l3: not touched.** At `claude/x54-l23-code` @ `d402d96f` neither study passes weights or
strata, both fit with `simultaneous=False`, and neither calls `contrast()` or `ratio()`. Their numbers are
bit-identical, so their runs do not wait for this part.

## 4. Registered studies

| study | cells on the changed path | class |
| --- | --- | --- |
| `few_cluster_point_estimands` (S-l1) | every `stratum_*` key of `tmle_in_sample`, `tmle_stacked` and `drtmle_known`: 3,328 positive cells and their diagnostics. Nothing else: its three-arm option requests no ATT or ATC, and it reports no contrast | **rerun already pending** (`reruns-pending.md`, fix 6). No rerun is added. Its `moved` column gains part B. The shipped floors stand: SEs move up where they move, so a passing positive cannot turn short, and the package floors rest on the positives |
| `sparse_arm_support` | none. `A3_ATT` is three-arm but not clustered; its clustered cells have two arms and no strata | unaffected |
| `canonical_adaptive_iptw`, its pairing | none. Law ST has strata and no clusters; law CL has clusters and no strata | unaffected |
| `known_score_att` | none. No clusters | unaffected |
| `cluster_mass_concentration`, `few_cluster_confirm`, `few_cluster_arm_means`, `few_cluster_floor_*`, `few_cluster_adaptive_learners`, `clustered_in_sample_tmle`, `clustered_unequal_cvtmle` | none. Two arms, no strata | unaffected |
| stratified studies (`tmle3_stratified*`, `drtmle_stratified`, `stratified_drtmle_foldwise`, `fold_evaluated_strata`, `learned_rule_strata`, the C-TMLE strata study) | none. No clusters | unaffected |
| replicate-weight studies | none. The replicate variance replaces the clustered one | unaffected |

No study is rerun by this part. The S-l1 rerun waits for X313, so part B merges first and that rerun
measures it; X313's width projection must count the 1% to 4% that whole-cluster strata gain. The implementer
reruns the scan (clusters with strata, three-arm ATT, known score, contrasts, or weight-0 clusters) over
`tests/studies` and puts the table in the PR body.

## 5. Code

| file | change |
| --- | --- |
| `inference/cluster.py:151-255`, `:584`, `:639` | one helper `cluster_terms(curve, cluster, centring) -> (J,)` returns `u` with `Var = sum u_g^2 / n^2`: the mask of read clusters, their shares, `T_g`, and `sqrt((m-1)/m)`. Equal shares over the read clusters keep the direct de-meaned form. `influence_variance`, `influence_covariance` (per column) and `band_scores` call it, so they cannot diverge. When every cluster is read, each keeps today's arithmetic to the last bit. Fewer than 2 read clusters gives `nan` |
| `inference/influence.py:759` | `ClusterReference.centring(name)` multiplies the mass (own, else weights, else ones) by the stratum's rows. IPTW is fixed by the same line |
| `inference/influence.py:879` | a component of a stratum ATE takes its parent's mass. `stratum_of` holds reported names only, so a lookup by the part's name falls back to the whole fit when `ey1` was not requested |
| `estimators/tmle.py:11406` | `_conditional_centring` keys each ATT on its own arm, by building the reported names from the arm codes with `arm_alias` and `stratum_alias`, never by parsing a label. Under `known_score` the mass is `w g0(c given W)` from `_known_score`. `effective_of` (`:9524`) follows |
| `inference/influence.py` (`ParameterEstimate`, `make_estimate`) | new field `cluster_terms`, `None` except on a derived estimate whose inputs' masses differ. It scales with the curve |
| `inference/results.py:745-810`, `:909`, `:1089`, `:1717` | `_shared_centring` returns the common mass when all inputs share it, which keeps today's path. Otherwise the derived estimate carries `sum_k g_k u_k` and its variance reads that. `estimate_covariance` and a later contrast read the stored terms |
| `inference/multiplier.py:822`, `:1293`, `:1784` | bands read the stored terms of such a member |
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
5. **Components.** `ate` alone and `ate` with `ey1`, `ey0` give the same stratum components.
6. **Quadratic form.** `contrast` and `ratio` equal `g' Cov g` for ATT minus ATE, `ate[s1] - ate[s0]` and
   `att[b] - att[c]`, in either input order, and for a contrast of contrasts. The first-input rule fails.
   Disjoint whole-cluster strata have covariance exactly 0.
7. **Bands.** The sum of squares of a member's scores gives its variance, strata and derived members included.
8. **Bit identity.** Frozen SEs of two-arm marginal, weighted, stacked, longitudinal and MSM clustered fits.
9. **IPTW and DRTMLE** stratum SEs pass tests 1 and 3.
10. **Plot note** absent on a clustered ATT, a stratum ATE and a mixed contrast.

Existing modules to run: `test_effective_clusters`, `test_arm_label_invariance`, `test_cluster_status`,
`test_few_cluster_reference`, `test_estimand_floors`, `test_few_cluster_point_estimands_*`, the inference,
band, serialization, IPTW and plot-diagnostic modules, and any test that refits S-l1 rows.

## 7. Plots and assessment

No new estimator, engine, target, option or support-key value, so no kind joins the sweep. Every plot,
refutation and sensitivity operation reads the variance through the functions above. The diagnostics
note changes (test 10). `cluster_terms` is a stored field, so the serialization round trip covers it.

## 8. Docs

`inference.md`: "Unequal cluster sizes" (the per-target mass, the domain-convention paragraph), the path
table's strata row and the derived-estimate row. The S-l1 page's rerun note and `reruns-pending.md`.
Docstrings of the functions above. Release notes of the next version: which SEs move and in which
direction. Then what `python -m tests.docs_impact` lists.

## 9. Order

`cluster_terms` with bit-identity tests, B2 and B4, B1 and B3, B5, bands and plot note, docs. One PR.
It depends on no row. After the merge tell X313's owner, if it has one, and close X187.

## 10. Open questions

None.
