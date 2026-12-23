# X318 plan: a reference for the clusters that decide each SNMM estimate

Rev 1, 2026-12-23

Code is cited at cleverly-tmle `908fdb1e` (PR #1277, X231), on which this row builds. `S` is
`src/cleverly/longitudinal/structural.py`, `I` is `src/cleverly/inference/influence.py`, `C` is
`src/cleverly/inference/cluster.py`. Evidence: [scope.md](scope.md) and [pilot/results.md](pilot/results.md).

## 0. Sources read

| source | what it gives |
| --- | --- |
| `rows/X151/sources-1.md`, line 13 (Imbens and Kolesár 2012, NBER 18478, read first-hand 2026-12-07) | the Bell-McCaffrey df matches the first two moments of a bias-corrected clustered variance to a scaled chi-square under a working covariance |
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
   interval: blips, reference mean, levels and regimen contrasts (section 2).
2. An estimate decided by fewer than three effective clusters is withheld, with the existing status
   `no_cluster_variance_plugin`.
3. A registered study, `snmm-clustered-thin`, with the fit-wide reference as its failing control.
4. The limits and docs that state today's gap, rewritten with the result.

**Unchanged.** Point estimates, curves, standard errors, every unclustered fit, every refusal, the few-cluster
floors and labels, and every estimate decided by 40 or more clusters.

**Consequences to state in the docs.** A clustered fit with a thin estimate in its band family loses the
simultaneous band, because `_bands` (`S:2963`) gives none when a member reads a t. That is right: the
band's normal reference is the defect this row fixes. A fit of about 40 to 45 clusters can cross the switch at 40 for its
dense estimates too, because random treatment makes their clusters slightly uneven. They then widen by about 3% and
the band goes.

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

**The rule.** For an estimate that shows an interval, let `D` be today's design df (`None` is normal).

| case | reference |
| --- | --- |
| `K_e < 3` (`MINIMUM_T_REFERENCE_CLUSTERS`) | withheld, `no_cluster_variance_plugin` |
| `floor(K_e + 0.5) < 40` (`FEW_CLUSTER_THRESHOLD`) | Student t at `min(D, d)` |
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

*User contrasts.* `result.contrast()` takes the smallest df of its inputs (`minimum_reference_df`, `I:1101`).
That is conservative when an input is thin and the thin noise cancels. If every input is dense and the
combination cancels the dense noise, it can be too short. Regimen contrasts do not go through it: their
own gradient is used. The docs state the limit.

*Repeated splits.* Each split computes its own `d`. The median rule keeps the smallest, as it does today
(`I:4462`).

## 3. Code

| where | change |
| --- | --- |
| `C`, beside `cluster_reference_df` | new public `deciding_clusters_df(shares) -> float`: the closed form. The off-diagonal sum is `sum_g c_g (C - c_g)` with the largest term's complement summed directly, because `C^2 - sum c^2` cancels when one share is near 1. It returns `inf` for no positive share and 0 for a single cluster (`K_e = 1`, withheld) |
| `I:673` `ClusterReference` | new field `deciding_df: Mapping[str, float]`, default empty. `reference_df` (`I:818`) returns the minimum of today's value and `deciding_df[name]` when `rounded_clusters(d + 1) < FEW_CLUSTER_THRESHOLD` |
| `I:900` `restamp_cluster_reference` | after `_own_cluster_status`, an estimate with `deciding_df + 1 < MINIMUM_T_REFERENCE_CLUSTERS` takes `no_cluster_variance_plugin` |
| `S:735` area | new `_working_shares(stage, solution, gradient, own, cluster)`: `H_i' Sigma H_i` summed by cluster. O(n (T + P)) per estimate, no per-cluster matrices. The gradient and own term come from the functions that build the curve, so a curve and its loadings cannot drift: `_reference_curve` and `_level_curve` return their own term and gradient beside the curve |
| `S:2933` | pass `replace(_cluster_reference(data), deciding_df=...)`. Only a clustered fit computes it |
| `S:3560-3580` area, `_warn_thin_cell` | on a clustered fit the sentence on the correction also says that the interval reads a t with the df shown |
| `src/cleverly/_inference_status.py:1033`, `:1493-1532`, `src/cleverly/_summary/vocabulary.py:715` | the texts say "fewer than 40 effective clusters, in the fit or in its stratum". Add "or among the clusters that decide the estimate" |
| `src/cleverly/_support_rows.py:7100` | the `G42.clustered` limit, from the study's numbers |
| `_structural_memory.py` | two float vectors of n and one of J at the peak, below the terms the guard already counts. Confirm with `structural_fit.py`, and change the prediction only if the measurement asks for it |

No nuisance learner is added, read or tracked, so the nuisance standard holds.

## 4. Tests

- `deciding_clusters_df`: equals the brute-force matrix value on random shares to 1e-10; `K - 1` at K equal
  shares; exactly 1 at two clusters of any split; finite and at least 1 with a share of `1 - 1e-12`. Permutation and
  zero-share clusters change nothing.
- Loadings: for every estimate of a three-node fit with weights, `sum_t H_it r_it + w_i o_i` equals the first-order
  curve to 1e-10. This is the witness for the own term and the gradient.
- Exact law, no simulation: on a fixed design with K thin clusters, one row each, and homoskedastic noise, the variance of
  the reported variance equals `2 / d` times its squared mean, computed from the quadratic form's matrix.
- Mutations that must fail: `Sigma` taken as the identity; its cross-node terms dropped (the first blip under a rare
  later level sees it); shares by row in place of cluster (the packed design sees it: 10 rows in 4 clusters);
  weights dropped from `H`; the own term dropped (the level under a rare A2 = 1 sees it); `d - 1` in place of `d`.
- Per-estimate witness: one fit holds a thin blip with a t near 5 df and a dense blip whose interval equals
  today's bit for bit.
- Withholding: thin rows in two clusters give a finite estimate, `no_cluster_variance_plugin` for the thin
  estimates only, and the dense ones keep their interval. One cluster is still refused by `_refuse_sole_unit`.
- A fit of 20 equal clusters reads the smaller of `J - 2` and `d`.
- Unchanged: 20 committed `s2c` draws give every number bit for bit. Every unclustered test passes untouched.
- A repeated clustered fit reads the smallest df of its splits. `contrast()` of a thin and a dense estimate reads
  the thin df. `save()` and `load()` keep the df.
- The band is absent, with its reason, when a member of its family is thin, and present on a dense clustered fit.
- A zero-weight row, a weight rescale and a relabelling of clusters change nothing.
- Summary: the df column shows, the t note names the deciding clusters, and `wald_test` and `ci` agree at the
  boundary.

## 5. Study `snmm-clustered-thin` (registered)

**Law.** New, and not the law or seeds of `snmm-near-floor` or of the pilot, which suggested the rule. Normal W
with a cluster component (variance 0.36 between, 0.64 within). `A1 ~ Bern(expit(0.4 W))`.
`L2 = 0.5 W + 0.5 A1 + N(0, 1)`. A2 follows `expit(0.3 L2)` where A1 = 0. Where A1 = 1 one level is rare. The rows
at the rare level are fixed in number first, and are otherwise drawn independently of the history.
`Y = W + 0.8 L2 + A1 + (0.4 + 0.6 A1) A2 + u_g + N(0, 1)`. The truths are first blip 1.4, second 0.4, modifier 0.6
and contrast (1,1) against (0,0) 2.4. GLM learners, five folds, one split.

| cell | clusters | thin rows | gated estimates | kept fits |
| --- | --- | --- | --- | --- |
| `spread0` | 250 of 8, `u` SD 0.5 | A2 = 0, six or more (binomial given six), clusters at random | first, modifier | 60,000 |
| `spread1` | 50 of 24 and 100 of 8, `u` SD 0.5 | A2 = 1, six or more, clusters at random | modifier, contrast | 60,000 |
| `packed` | 200 of 10, `u` SD 1 | A2 = 0, 10 rows in four clusters (4, 2, 2, 2) | first, modifier | 60,000 |
| `dense` | 50 of 24 and 100 of 8, `u` SD 0.5 | none, A2 balanced | all four | 20,000 |
| `mid` | 250 of 8 | A2 = 0, 20 rows | reported | 10,000 |
| `few` | 30 of 40 | A2 = 0, 10 rows | reported | 10,000 |
| `weighted` | as `spread0`, lognormal weights, log SD 0.5 | as `spread0` | reported | 10,000 |
| `skewed` | as `spread0`, centred exponential noise | as `spread0` | reported | 10,000 |

`packed` is the site case: a rare practice kept to a few sites. Its shares are uneven, so the count of rows
(10), of thin clusters (4) and `K_e` all differ.

**Gates.**

| gate | rule |
| --- | --- |
| coverage, thin | the exact 99% interval lies in [0.94, 0.97] |
| coverage, dense | the same in [0.935, 0.965] |
| SE ratio, all gated | the 99% bootstrap interval of the root-mean-square SE over the SD lies in [0.93, 1.07] |
| control | on the same fits the fit-wide reference fails the thin coverage gate, with its interval wholly below 0.95 |
| second control, `packed` | the moment df with its floor of 5 fails the thin coverage gate. This shows that the study can tell the shipped rule from the obvious alternative |
| width, `dense` | the mean interval is less than 0.5% wider than under the fit-wide reference |
| withheld | at most 1% of a gated cell's attempts are withheld or refused for an unnamed reason |

**Size.** Pass probability of one thin coverage gate at 60,000 kept fits, computed from the binomial:

| true coverage | 0.943 | 0.945 | 0.9465 | 0.950 to 0.965 |
| --- | --- | --- | --- | --- |
| probability | 0.705 | 0.996 | 0.99999 | above 0.9999 |

At 20,000, a dense gate passes with probability 0.9996 at a coverage of 0.945. The pilot's thin coverages are
0.947 to 0.956. The bound that the misses sum over the ten coverage gates gives a pass probability of at least
0.97 for all of them together if every true coverage is 0.945, and above 0.999 at the pilot's pooled
0.950. A normal reference that covers 0.92 passes with probability below 1e-100. The design test
recomputes all of it, the SE-ratio gates included.

Before the declaration, a sizing pilot of 4,000 kept fits for each gated cell runs on its own seed. It can
change a size, never a law, a band or the rule. If it shows a gated coverage below 0.945, stop and diagnose.

**Comparator.** None. No package known here gives a per-coefficient clustered df for cross-fitted g-estimation. The
brute-force matrix test of section 4 is the independent check of the df.

**Red reading, declared before the run.**

| red gate | reading |
| --- | --- |
| thin coverage, SE ratio green | the df: the working model, or several directions in one estimate |
| `packed` coverage only | within-cluster correlation of the thin rows. The next plan adds it to `gamma_g` |
| SE ratio | X231's correction under correlation, not this row's rule |
| dense coverage or width | the switch at 40 fires on dense estimates |
| a control passes | the study cannot see the defect |

No red gate moves a band, a size, a law or a seed.

**Cost.** 240,000 fits at about 0.12 seconds, so 8 CPU-hours, or 2 to 2.5 hours on one 4-core cloud runner. No
Google Cloud. Checkpoints go to plans `claude/x318-clustered-thin-ckpt`, results to cleverly-tmle
`claude/x318-clustered-thin`. A run-only thread runs it from a brief in `rows/X318/study/brief.md`.

**Other studies.** None reruns. `snmm-near-floor`'s two reported clustered cells move from 0.89 towards 0.95 and gate
nothing, so they take a row in `tests/canonical/recorded-before.md`. The `s2c` cells of `structural-nested-mean` do not
move (section 4 tests it). Check whether `blip-projection` or `refuter-calibration-longitudinal` fits a clustered SNMM. If
one does, it takes a row too.

## 6. Plots and assessment

No estimator, engine, target, option, result class, status, estimand or support-key value is added, so `KINDS` in
`tests/unit/_capability_sweep_support.py` and the plot result matrix gain nothing.

| operation | answer |
| --- | --- |
| plots of estimates and intervals | supported, unchanged: they read `ci`. A withheld estimate already draws as a point |
| band plot | unchanged: it already handles a fit with no band |
| `check_model` | unchanged: it has its own Hotelling reference and reads `pure_curves` |
| refuters, coverage studies, sensitivity | unchanged: they refit or read `ci`, `pvalue` and `reference_df` |
| assessment | unchanged: the thin-cell finding stands beside the longer interval |

## 7. Docs

- `docs/technical-reference/structural-dynamic-effects.md`: "Clusters" (lines 249 to 263) and "The reference"
  (265 to 275), the status table (291, 292), the witness table, the study list.
- `docs/technical-reference/inference.md`, "Few clusters": the SNMM exception.
- `docs/user-guide/`: every page that says a thin clustered interval is too short (grep `cluster` with `thin`).
- `method-evidence/snmm-near-floor.md` (recorded-before note), the new `method-evidence/snmm-clustered-thin.md`, the evidence
  page, the validation grid, the study registry and descriptions.
- `docs/roadmap.md` holds no entry for this row. The next release notes take a line, because intervals change.
- Run `python -m tests.docs_impact --worktree --body-file <draft body>` last.

## 8. Order of work

1. Base the branch on X231's merge (PR #1277). Do not start on code before it lands.
2. The closed form with its tests, then the loadings, then the stamp and the texts. Implementation review.
3. The study module, its design test and the sizing pilot. Design review. The run, in a run-only thread.
4. Registration, docs, docs review, PR.

X187 Part B edits clustered ATT and ATC variances in `I` and `C`. The two rows share files and not functions. Whoever
lands second merges main and reruns the targeted cluster tests.

X319 (the other clustered estimators) reuses `deciding_clusters_df` and waits for this row's study.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| Is `K_e < 3` too strict for an SNMM estimate? | keep it. The library applies the same line to every clustered estimate, and at `d` near 1 the 95% t quantile is about 12 |
| Should 3 to 5 deciding clusters carry the experimental label? | no, if `packed` passes: it measures about four, and the pilot covered 0.953 to 0.956 at three. If it is red, the label is the fallback, through a new plan revision |
