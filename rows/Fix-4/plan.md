# Fix-4 plan: clustered intervals (X54 parts (d), (f), (g); owner F28)

Rev 1, 2026-11-12. Code read at cleverly-tmle `1136744` (branch `claude/project-thread-91h5zs`,
equal to `origin/main`). Every `file:line` below is at that commit. The diagnostic scripts this
plan cites are in `rows/Fix-4/diag/`; section 2.3 gives their commands and outputs.

## Summary

| part | what ships | registered evidence | red cells it closes |
| --- | --- | --- | --- |
| (d) | every fold-evaluated estimate takes a Student $t$ reference with $J-V$ degrees of freedom at **every** cluster count, not only below 40 | `clustered-unequal-cvtmle` regenerated; the fold-evaluated covariate pair (40 clusters, 10 folds) re-run on a fresh stream, R = 4,000 | the two `clustered-unequal-cvtmle` F28 keys |
| (f) | no new point: the only fold aggregation without the ratio bias is algebraically the stacked point (section 2.2). `cv_evaluation=True` on a clustered fit whose positive-mass clusters differ in weight mass is refused before any learner, with an API redirection to the stacked report | refusal tests; the stacked cells of both clustered studies, which already pass | the three `tmle_cv_evaluation__unequal_informative__j*__t_reference` keys, by refusal of the configuration (open question Q1) |
| (g) | no variance change. The committed DR-TMLE cells do not reproduce under the shipped code (stale evidence, a defect found here); they are regenerated. The `few_cluster_reference` IID control reads the paired IID-to-cluster SE ratio | `clustered-few-cluster-tmle` regenerated; `few-cluster-cross-fitted-ltmle` re-summarized from its committed rows | the four `drtmle_crossfit__*__iid_t_control` keys |

Moved by (d) and regenerated here: `learned-rule-compositions` and `learned-rule-stacked` (their
200-cluster fold-evaluated fits move from the normal reference to $t_{190}$).

## 0. Sources read

| source | locator | what it gives | read how |
| --- | --- | --- | --- |
| cleverly-tmle code and tests | the `file:line` anchors in section 3 | current behaviour | read here |
| `docs/technical-reference/inference.md` | lines 322 to 380, "Few clusters" | the shipped reference table and its measured fold rule ($t_{J-2}$ 0.935 against $t_{J-V}$ 0.955 at $J=10$, $V=5$, 1,500 draws, an implementation-review measurement) | read here |
| `docs/technical-reference/cv-tmle.md` | lines 55 to 95 | fold evaluation as implemented: $1/V$ average, fold-normalised validation risks, centred cluster variance per fold, the stated ratio-bias mechanism | read here |
| `docs/technical-reference/dr-tmle/theorem.md` and `src/cleverly/estimators/drtmle.py:1-145`, `src/cleverly/inference/influence.py:1854-1934` | module docstrings | the reported DR-TMLE curve $D = D^* - D^*_Q - D^*_g$ and that both corrections vanish row by row at the true nuisances | read here (package statement only) |
| committed study artifacts | `tests/canonical/ltmle_few_cluster/`, `tests/canonical/clustered_unequal_cvtmle/`, `tests/canonical/learned_rule_compositions/`, `tests/canonical/learned_rule_stacked/`, `tests/canonical/few_cluster_crossfit_ltmle/` (`properties.csv`, `property-replicates.parquet`, `manifest.json`, `run.log`) | every measured number in this plan | read here |
| Nugent, Marquez, Charlebois, Abbott and Balzer (2024), *Biostatistics* 25(3):599-616, Section 2.2 | quoted in `src/cleverly/_inference_status.py:73-84` | the $J-2$ rule below 40 clusters, which this plan leaves unchanged | **not read here**; the plan relies on it only through the unchanged stacked rule |
| Zheng and van der Laan (2010, WP 273; 2011, *Targeted Learning*, ch. 27) | none | the original fold-evaluated CV-TMLE with weight $1/V$ | **not read here**. The plan uses only the package's own statement (`cv-tmle.md`). Q7 routes a read |
| Benkeser, Carone, van der Laan and Gilbert (2017), *Biometrika*, Theorem 1 | none | the DR-TMLE curve | **not read here**. This plan changes no DR-TMLE construction |
| Satterthwaite (1946) | none | an effective-df alternative for (d) | **not read**; the alternative is rejected on other grounds (section 1.2) |

No external source is cited for a claim this plan makes. The two results the plan rests on (the
$t_{J-V}$ reference under the normal one-way model, and the ratio-of-sums identity) are derived in
section 2 from standard steps: a finite partition, pooled within-group variance, and algebra on
empirical means.

## 1. Scope

### 1.1 What ships

1. **(d)** `ClusterReference.reference_df` gives every name in `fold_evaluated` the value
   $J-V$, with $J$ the positive-mass cluster count of the rows the estimate reads and $V$ the
   validation-fold count, at every $J$. Stacked, in-sample and stratum estimates keep the shipped
   rule ($J-2$ below 40, normal from 40). Since $V \ge 2$ on every fold-evaluated report
   (`tmle.py:2239-2244` refuses fewer than two realised folds), $J - V \le J - 2$, so the rule
   equals the shipped $\min(J-2, J-V)$ below 40 and extends it above.
2. **(f)** `TMLE(cv_evaluation=True)` (and `CrossFitting(fold_evaluation=True)` on the method
   layer) refuses before any learner when the fit declares `id=`, has no learned rule, and its
   positive-mass clusters differ in weight mass (row count when unweighted). Code
   `api_redirection`. The refusal also runs in `_retarget_detailed`, so a sweep that changes the
   weights cannot reach the configuration. Text in 1.3.
3. **(g)** No change to `DRTMLE`. The study harness changes: the `few_cluster_reference` control
   rule reads the paired ratio $\overline{SE}_{\text{IID}} / \overline{SE}_{\text{cluster}}$ of
   the same fits (section 2.3, 5.2), and both studies that read that rule are refreshed.
4. Evidence: the regenerations in section 5, the F28 red-cell keys removed as their cells pass or
   leave, the F28 row of the Red-cell owners table removed when no F28 key remains, and X54 parts
   (d), (f) and (g) leave the roadmap.

### 1.2 Refused in this plan (design forks not taken), with the reason

| option | reason it is not taken |
| --- | --- |
| a cluster-count cutoff for (d) (the $J-V$ rule only from 40 up to some bound) | it adds a discontinuity in the quantile at an arbitrary count. $t_{J-V} \to N(0,1)$ as $J \to \infty$ with $V$ fixed, so the rule needs no cutoff (2.1). Study cost is not a reason |
| a data-driven Satterthwaite df for the fold-evaluated variance | source not read; at 1 to 5 within-fold df per fold the plug-in effective df is itself very noisy and biased low; the classical $J-V$ count is exact under the normal one-way model and is measured calibrated at equal sizes |
| a row-weighted fold average $\sum_v (W_v/W)\hat\psi_v$ as a new "fold-evaluated" point | at the matching (unnormalised) fluctuation it **is** the stacked point, exactly (2.2). Shipping it under `cv_evaluation=True` would make the flag a silent alias of the default |
| the row-weighted average at the shipped fold-normalised fluctuation | it is the `pooled` plug-in that `result.cv_targeting` already reports. Its fluctuation solves the $1/V$ score, not its own, leaving $\sum_v (W_v/W - 1/V) P_{n,v} D_v$ unsolved (2.2). Asymptotically negligible, but it is neither the original construction nor a TMLE of its own aggregate |
| a size-balanced cluster partition | cannot balance 2 to 6 clusters per fold, and a partition chosen from the sizes, which carry the outcome on the informative law, is outside the split-independence argument the package states for its folds |
| a second-order (delta-method or jackknife) ratio-bias correction of each fold estimate | a non-TMLE adjustment of a TMLE point with no read source; to first order it reproduces the pooled ratio anyway (2.2) |
| a DR-TMLE variance that drops, shrinks or tests the correction terms when they look small | a pretest or shrinkage of $D^*_Q, D^*_g$ is data-adaptive selection and needs a new limit theorem for the one-wrong branch (`guide/science.md`, "Natural extensions") |
| a cross-product variance from two independently fitted reduced regressions | no read source and no limit result; halving the reduced-regression training rows also adds noise |
| a control redesign without regenerating the DR-TMLE cells | the committed DR-TMLE rows do not reproduce under the shipped code (2.3); no reading of them describes the shipped estimator |

### 1.3 User-facing refusal (part f)

Raised from a new `fold_evaluated_cluster_refusal(data, estimator)` (section 3.2) as
`CapabilityError.from_refusal(...)`.

```text
reason: RefusalReason.API_REDIRECTION
message:
  cv_evaluation=True averages the validation-fold estimates with equal weight 1/V. These
  {J} clusters differ in {size_noun} ({low} to {high}), so each fold estimate is a ratio of
  two cluster sums over the clusters of one fold, and the equal average carries a ratio bias
  about V times that of the pooled estimate. Relative to the standard error it shrinks only
  as V/sqrt(J), and it is largest when cluster size is related to the outcome. The only fold
  aggregation without that bias is the ratio of the pooled sums, which is the stacked report.
alternative:
  Use the stacked report (cv_evaluation=False, CrossFitting(fold_evaluation=False)). It
  estimates the same parameter, with one pooled fluctuation and the cluster-sum variance.
```

`{size_noun}` is `size` for an unweighted fit (`{low}`, `{high}` in rows) and `weight mass` for
a weighted one (masses printed to 3 significant digits). `{J}` counts positive-mass clusters.
No roadmap id: an `api_redirection` names a working call, not a gap.

### 1.4 Out of scope

- **Learned-rule fits** with `cv_evaluation=True` at unequal sizes. Their target is defined by
  the $1/V$ aggregation, $V^{-1}\sum_v \Psi_{d_{nv}}(P_0)$ (`interventions/learned.py:1-30`), so
  the stacked report is a different data-adaptive target and not a redirection. They keep the
  shipped `unequal_clusters` qualifier and the experimental label (`_support.py:730-735`). They do
  take the (d) reference.
- The `cv_targeting.fold_evaluated` diagnostic report of a fold-targeted fit with
  `cv_evaluation=False` at unequal sizes (its headline is the pooled value). Q6.
- The DR-TMLE linear-remainder exposure (`guide/linear-remainder-audit.md`): this row ships no
  new DR-TMLE interval and changes no DR-TMLE status. The registered DR-TMLE cells hand the
  estimator the exact propensity (H2), so they cannot see the term; that remedy belongs to the
  DR-TMLE contract work, not here.
- X54 parts (a), (b), (c), (e), (h), (i); the stacked $J-2$/normal rule; Fix-2's
  `clustered_regimens` cells of `clustered-cross-fitted-ltmle` (a different study from
  `few-cluster-cross-fitted-ltmle`); F28's future-investigation section (below 4 clusters).

## 2. Theory

Common setting. Clusters $j = 1, \dots, J$ are i.i.d. units $O_j = (N_j, (W_{ij}, A_{ij}, Y_{ij})_{i \le N_j})$
with row weights $w_{ij}$ (1 when unweighted). A row-weighted target such as the ATE is the
ratio of cluster means
$\psi_0 = E[\sum_i w_{ij}\{\bar Q_0(1, W_{ij}) - \bar Q_0(0, W_{ij})\}] / E[\sum_i w_{ij}]$,
identified under the shipped consistency, exchangeability and positivity conditions
(`inference.md:300-310`; `cluster.py:589-592`). Its cluster-level influence curve is
$S_j/E[M_j]$ with $S_j = \sum_i w_{ij}(D_{ij})$ and $M_j = \sum_i w_{ij}$, where the row curve
already carries $-\psi$ on every row; the shipped cluster variance is
$J\,\widehat{\mathrm{var}}(S_j)/n^2$ (`cluster.py:129-159`). The CV-TMLE remainder is the
fold-average product of the outcome and propensity errors (`cv-tmle.md:29`); no regression is
fitted on an estimated index, so **TMLE fold evaluation and the stacked report do not have the
linear-remainder form** (audit row "CV-TMLE", `guide/linear-remainder-audit.md`).

### 2.1 Part (d): the fold-evaluated reference

Estimator. Folds partition clusters, $J_v$ in fold $v$, $n_v$ rows. The fold-evaluated point is
$\hat\psi = V^{-1}\sum_v \hat\psi_v$ (`tmle.py:6505-6512`); its variance estimate is
$\hat\sigma^2 = V^{-2}\sum_v J_v s_v^2 / n_v^2$, $s_v^2$ the divisor-$(J_v-1)$ sample variance of
the fold's cluster totals $S_{vj}$ (`cluster.py:259-281`).

Reference. Take the normal one-way model: $S_{vj} = \mu_v + e_{vj}$, $e_{vj}$ i.i.d.
$N(0, \tau^2)$, equal $J_v = J/V$ and $n_v = n/V$. Then $\hat\psi - \psi \approx n^{-1}\sum_{v,j} e_{vj}$
is a function of the fold means $\bar e_v$; each $(J_v - 1)s_v^2/\tau^2 \sim \chi^2_{J_v-1}$,
independent of $\bar e_v$ and across folds, so $\sum_v (J_v-1)s_v^2/\tau^2 \sim \chi^2_{J-V}$ and
$(\hat\psi - \psi)/\hat\sigma \sim t_{J-V}$ exactly. That is the classical pooled within-group
count, built from a finite partition and a pooled variance only. Unequal $n_v$, $J_v$ or $\tau_v$
make it an approximation, as the shipped docstring says (`influence.py:475-480`). Under the
shipped cluster-as-unit asymptotics ($J \to \infty$, $V$ fixed) $t_{J-V} \to N(0,1)$, so the
rule changes no limit and needs no new theorem; it is the same reference at 40 clusters as at 39.
The shipped rule switches from $t_{J-V}$ at 39 clusters to the normal at 40: at $V=10$ that is
$t_{29}$ (2.045) to 1.960, a 4% jump in the half-width at no change in the variance's df. (d)
removes the jump.

Evidence it is needed. On the committed draws of the covariate pair (40 clusters, 10 folds,
R = 2,400), re-scoring the committed estimates and SEs with $t_{30}$ instead of the normal
quantile gives coverage 0.9425, 99% interval 0.9291 to 0.9541, against 0.9325 (0.9182 to 0.9450)
recorded (computed from `tests/canonical/clustered_unequal_cvtmle/property-replicates.parquet`;
command in 2.4). That re-score is a pre-declaration reading only; the registered evidence is a
fresh stream (5.1).

Linear remainder: no (above). Intervals ship wherever the fold-evaluated report ships today.

### 2.2 Part (f): no fold-evaluated point without the ratio bias, other than the stacked point

Write $A_{vj} = \sum_i w_{ij}\{\bar Q^*_v(1,W_{ij}) - \bar Q^*_v(0,W_{ij})\}$ and
$M_{vj} = \sum_i w_{ij}$ for cluster $j$ of fold $v$, $A_v = \sum_j A_{vj}$, $M_v = \sum_j M_{vj}$,
$M = \sum_v M_v$. The fold plug-in is the ratio $\hat\psi_v = A_v / M_v$ (weights renormalised
inside the fold, `tmle.py:5958-5962`).

1. **The bias.** $E[A_v/M_v] - \psi_0 \approx \{\psi_0 \mathrm{Var}(M_v) - \mathrm{Cov}(A_v, M_v)\}/E[M_v]^2 = O(1/J_v) = O(V/J)$,
   so $V^{-1}\sum_v \hat\psi_v$ carries $O(V/J)$ while the pooled ratio $A/M$ carries $O(1/J)$.
   Relative to the $O(J^{-1/2})$ standard error that is $O(V/\sqrt J)$. With equal cluster masses
   $M_v$ is fixed given $J_v$, and the bias vanishes. `tests/unit/test_fold_evaluated_ratio_bias.py`
   rebuilds the measured 0.61, 0.43, 0.32 SD from the law with no fit and finds none at equal
   sizes. A fit of the measured biases gives about $0.38\,V/\sqrt J$ SD on this law (0.386, 0.385,
   0.35 at $J$ = 10, 20, 30 and 0.376 at $J = 200$, unequal study).
2. **The identity.** Any aggregation $\sum_v c_v \hat\psi_v$ with $c_v = M_v/M$ equals
   $\sum_v A_v / M$, the row-weighted plug-in over all validation rows. When the fluctuation uses
   the unnormalised weights (`tmle.py:5476-5477` returns `data.weights` for the stacked report),
   that is exactly the stacked point. So the "cluster-size-weighted fold average" the roadmap
   names is the stacked point, with the stacked fluctuation.
3. **Mixed form.** At the shipped fold-normalised fluctuation (`tmle.py:5482-5490`, weight
   $n/(V W_v)$ per fold) the common $\epsilon$ solves $\sum_v V^{-1} P_{n,v} D_v = 0$. The
   row-weighted point then leaves $\sum_v (W_v/W - V^{-1}) P_{n,v} D_v$; each factor is
   $O_P(J^{-1/2})$, so the product is $o_P(J^{-1/2})$. It is asymptotically equivalent and it is
   the `pooled` report `result.cv_targeting` already carries (`tmle.py:5110-5122`), not a new
   construction.
4. **Matching variance.** $\sum_v (n_v/n)^2 \widehat{\mathrm{Var}}_v = n^{-2}\sum_v J_v s_v^2$ is a
   cluster variance centred at fold means. For the stacked point, whose curve is centred at the
   pooled $\hat\psi$, it discards $V-1$ degrees of freedom for nothing.
5. **Asymptotics.** With $V$ fixed, $W_v/W \to 1/V$ almost surely, and all three points share the
   influence curve $S_j/E[M_j]$. The equal average differs only by its $O(V/J)$ bias, so it is
   dominated in finite samples and equivalent in the limit.
6. **Other inputs.** Observation weights enter through $M_{vj}$ (the refusal reads weight mass).
   Strata: `cv_evaluation=True` with strata is rows-only (`tmle.py:752-757`; X28), so no clustered
   case arises. Missing outcomes: refused for `cv_evaluation=True` (`tmle.py:690-705`). `rr`, `or`,
   MSM: refused (`tmle.py:1915-1935`). ATT and ATC: the fold estimate's denominator is the fold's
   treated (or control) mass, random **even at equal cluster sizes** when treatment varies by
   cluster (Q2).

Conclusion. For a fixed target the equal-weight fold average at unequal cluster masses is
dominated by the stacked report at every $J$, and the only bias-free fold aggregation is the
stacked point. The best option on statistical merit is to refuse the configuration and redirect
(1.3). That is not an approximation to a different estimand: the alternative estimates the same
$\psi_0$. Linear remainder: no.

### 2.3 Part (g): what the DR-TMLE cells measure

Estimator and curve: cross-fitted `DRTMLE`, `reduced_crossfit="foldwise"`, reported curve
$D = D^* - D^*_Q - D^*_g$ (`influence.py:1864-1888`), cluster variance of $D$. Fold $k$'s reduced
regressions train on fold $k$'s **training** rows, about $0.8n$ (`reduced.py:1089-1092`,
`:1123-1135`), not on 20-row slabs: at $J = 10$, $V = 5$ that is 8 clusters, about 80 rows.

**Finding 1: the committed DR-TMLE rows are stale.** `clustered-few-cluster-tmle` ran at cleverly
0.1.2 (`tests/canonical/ltmle_few_cluster/run.log`, commit `6b704f5`). Refitting two of its
replicates under the shipped code with the study's own seeds reproduces the stacked `TMLE` bit
for bit and does **not** reproduce `DRTMLE`:

| draw | fit | shipped code: $\hat\psi$, SE | committed: $\hat\psi$, SE |
| --- | --- | --- | --- |
| equal10, J = 30, rep 2387 | `tmle_crossfit` | -0.12742, 0.069972 | -0.12742, 0.069972 |
| | `drtmle_crossfit` | -0.125239, 0.064096 | -0.117888, **1.626013** |
| equal10, J = 10, rep 149 | `tmle_crossfit` | -0.063962, 0.179937 | -0.063962, 0.179937 |
| | `drtmle_crossfit` | -0.009396, 0.282155 | -0.106847, **8.899822** |

The `clustered-unequal-cvtmle` DR-TMLE pair (cleverly 0.1.5) reproduces exactly (replicates 0
and 1). The committed few-cluster SE distribution is heavy-tailed: the mean SE ratio is 1.19,
1.14, 1.12 at equal $J$ = 10, 20, 30, but the median is 1.00, 1.03, 1.02 and the largest SE is
62, 33 and 19 empirical SDs; about 2% of draws have an SE above twice the median. The mean-based
SE ratio of both the cluster arm and the IID control is driven by that tail. A DR-TMLE change
between 0.1.2 and 0.1.5 moved this registered study without a regeneration. The science rules
make the regeneration this row's job ("Defects found along the way").

**Finding 2: under the shipped code the excess is correction noise, mostly row-level.** Fresh
draws (seeds 7,700,000 + 1000 J + r, not the study's streams) at the study's settings,
`diag/g_diag.py`:

| quantity (mean SE / the study's empirical SD of the DR-TMLE point) | J = 10, 369 draws | J = 30, 70 draws |
| --- | --- | --- |
| reported DR-TMLE cluster SE | 1.098 (median 1.054) | 1.022 |
| cluster SE of $D^*$ alone (reported curve plus the subtracted corrections) | 0.970 | 1.000 |
| stacked `TMLE` cluster SE (its own empirical SD) | 1.001 | 1.016 |
| DR-TMLE IID SE | 0.834 | 0.744 |
| paired IID / cluster, ratio of means | 0.761 | 0.728 |
| IID / cluster of $D^*$ alone; of the corrections alone | 0.743; 0.843 | n/a; 0.808 |

The empirical SD of the DR-TMLE point equals the `TMLE`'s on the same draws (0.145 against 0.150
at $J=10$), so the point is not more variable; the corrections add variance to the *estimate* of
the variance (mean cluster variance of the corrections 0.0077 against 0.0203 for $D^*$, with a
small negative covariance). They vanish at the truth, so this is finite-sample noise in the
reduced fits, and it shrinks with $n$ (1.10 to 1.02 from $J$ = 10 to 30; 0.995 at 200 clusters in
the unequal study). It errs wide. `reduced_crossfit="pooled"` is worse (max SE 5.04 in 260
draws). No code defect in the curve was found; the reported curve is the documented one.

**Consequence for the control.** The `iid_t_control` ceiling compares the IID SE with the
empirical SD (`property_verdicts.py:1951-1952`). Row-level correction noise inflates the IID and
the cluster variance by about the same absolute amount, so it moves IID/empirical (0.72 for `TMLE`
to about 0.79 to 0.83 for DR-TMLE at $J=10$) far more than IID/cluster (0.735 to 0.761). Under
the shipped code the old statistic would likely still read red at $J=10$ (upper endpoint about
0.82 at R = 4,000), and it would be red for a reason that is not clustering.

**The redesigned control and why it still targets its failure.** The control exists to show that
the law's clustering is strong enough that the interval's coverage depends on the cluster
aggregation (`clustered_few_cluster_properties.py:30-36`; `property_verdicts.py:1720-1723`). The
paired ratio $\overline{SE}_{\text{IID}}/\overline{SE}_{\text{cluster}}$ on the same fits measures
exactly how much the cluster aggregation changes this fit's variance. It fails when the law has no
cluster effect (ratio near 1) and when the cluster aggregation does nothing (ratio 1), and noise
that is not cluster-correlated pushes it **toward** 1, so a noisier curve makes it harder, not
easier, to pass. For any fit whose cluster SE is calibrated the two statistics agree (committed
rows: `TMLE` 0.734 against 0.721, LTMLE 0.714 against 0.708). What the old statistic adds beyond
clustering, the calibration of the cluster SE, is published on the positive arm's own SE-ratio
interval, which this plan keeps and narrates. The old IID/empirical ratio stays published on the
control row (`se_ratio`, `coverage`), unread by the verdict.

Linear remainder: DR-TMLE **has** the linear-remainder form in its one-wrong branches (audit).
This row ships no DR-TMLE interval change. The cells use the exact propensity, which is H2, so the
term is identically zero there; the non-H1 witness cells belong to the DR-TMLE contract remedy,
not to this row.

### 2.4 Diagnostic commands and outputs

Run from `/home/user/cleverly-tmle` with `PYTHONPATH=.`, `OMP_NUM_THREADS=1`, at most two
processes, each under 5 minutes. `OUT` sets where the arrays go (default `.`).

```console
# finding 2: J = 10 equal, 2 x 130 draws (242 s and 254 s), then 110 draws; J = 30, 70 draws (62 s)
python rows/Fix-4/diag/g_diag.py equal10 10 130 0
python rows/Fix-4/diag/g_diag.py equal10 10 130 1000
python rows/Fix-4/diag/g_diag.py equal10 10 110 5000     # extends the record with IID SEs per term
python rows/Fix-4/diag/g_diag.py equal10 30 70 5000
# finding 2, decomposition on the committed largest-SE draws (one fit each)
python rows/Fix-4/diag/g_tail.py
# paired control from committed rows of both few-cluster studies
python rows/Fix-4/diag/paired.py tests/canonical/ltmle_few_cluster/property-replicates.parquet \
    tests/canonical/few_cluster_crossfit_ltmle/property-replicates.parquet
```

Key outputs (pooled over runs):

```text
J10 (369 draws)  dr_se mean/emp 1.098 median 1.054 max 4.22 | dstar 0.970 | dr_iid 0.834 | tmle 1.001
                 paired iid/cluster 0.761 (bootstrap SE 0.0102 at 370; R=4000 upper 0.769)
J30 (70 draws)   dr_se 1.022 | dstar 1.000 | dr_iid 0.744 | tmle 1.016 | paired 0.728
g_tail rep 2387 (J30): shipped SE 0.0641, max|d_Q| 0.61; rep 149 (J10): shipped SE 0.2822,
                 g_r2 range -7.3 to 21.5, max|d_Q| 8.11 (the residual tail sits in D*_Q)
paired.py (committed rows, old code): drtmle equal j10 0.771 [0.745, 0.799], j20 0.749,
                 j30 0.745, unequal j10 0.720; every TMLE, LTMLE and cv_evaluation cell 0.59 to
                 0.76; few-cluster-cross-fitted-ltmle 0.62 to 0.66: all below 0.80
covariate pair re-score: normal 0.9325 [0.9182, 0.9450]; t30 0.9425 [0.9291, 0.9541]
learned-rule re-score (t190): compositions clustered__declared 0.9451 -> 0.9461;
                 stacked clustered__fold_evaluated 0.9433 -> 0.9451
```

The re-score commands are short pandas snippets over the named parquet files (estimate, truth and
std_error per replicate, coverage at the named quantile, exact Clopper-Pearson 99% interval). The
implementer re-runs them inside the design test (4.4) rather than trusting these numbers.

## 3. Code

### 3.1 Part (d)

- `src/cleverly/inference/cluster.py`: add `fold_evaluated_reference_df(cluster, validation_folds, weights=None, rows=None) -> int`
  next to `cluster_reference_df` (`:639-694`). It counts positive-mass clusters among `rows`
  exactly as `cluster_reference_df` does (`:681-685`) and returns `count - validation_folds`.
  It raises `ValueError` when `validation_folds < 2` or the result is below 1 (unreachable after
  the one-cluster-fold preflight, `tmle.py:4152-4190`, which keeps $J \ge 2V$). Numpydoc with an
  `Examples` block: `(40 clusters, V=10) -> 30`, `(12, 3) -> 9`, zero-weight clusters not counted.
  Add it to `__all__`.
- `src/cleverly/inference/influence.py:467-547` (`ClusterReference`): `reference_df` returns
  `fold_evaluated_reference_df(...)` for a name in `fold_evaluated` (with the stratum rows when
  the name is in `stratum_of`), and `cluster_reference_df(...)` otherwise. Delete the
  `min(df, df + 2 - V)` arithmetic at `:544-547`. Rewrite the class docstring (`:470-480`) and
  `with_fold_evaluated` (`:505-522`): "takes $J - V$ at every cluster count".
- `src/cleverly/estimators/tmle.py:5101-5106`: comment only ("$J - V$ at every count"). `base.py:367-405`
  (`CVTargeting.stamped`) needs no change.
- Texts that say a $t$ reference means fewer than 40 clusters:
  `src/cleverly/_inference_status.py:108-121` (`T_REFERENCE_NOTE`: "an estimate averaged over V
  cross-fitting folds takes J - V at every cluster count"), `:138-143` (`NO_T_REFERENCE_BANDS`:
  "an estimate of this fit uses a t reference, because it reads fewer than 40 clusters with
  positive weight mass or because it is averaged over cross-fitting folds"),
  `src/cleverly/_summary/vocabulary.py:592-597` (`NOTE_TEXTS["t_reference"]`, same two cases),
  `src/cleverly/inference/multiplier.py:193-201` (`T_REFERENCE_BAND_REFUSAL`, same two cases;
  roadmap id stays `F28`). The summary note is printed whenever any estimate has a df
  (`_summary/_estimates.py:158`), so a 200-cluster fold-evaluated fit now prints it, and its
  `{clusters}` clause must read correctly at $J \ge 40$.
- Behaviour that follows and must be pinned (4.1): a clustered fold-evaluated fit at
  $J \ge 40$ now skips its default simultaneous band (`multiplier.py:691`;
  `_summary/_estimates.py`), and its support kind becomes `wald_t` (`_support.py:1290`).
- `src/cleverly/_support_rows.py`: every row whose `splitting` holds `fold_evaluated` or
  `fold_targeted_evaluated` at `dependence="clustered"` adds `wald_t` to `kinds`. At `1136744`
  that is `T10` fold-evaluated (`:514-526`) and the learned-rule rows that cover the clustered
  200-cluster cells of `learned-rule-compositions` and the fold-evaluated report of
  `learned-rule-stacked`; grep for them. `support_cases.py:563-572` (`T10.fold_evaluated`, 200
  equal clusters) then classifies as before.

### 3.2 Part (f)

- `src/cleverly/inference/cluster.py`: add `unequal_positive_cluster_mass(cluster, weights=None) -> bool`:
  masses from `cluster_weight_mass` (`:414-433`) or row counts, zero-mass clusters dropped,
  unequal when `ptp > WEIGHT_MASS_RTOL * max` (`:411`). `unequal_cluster_sizes` (`:436-475`) is
  not reused because it reports unequal row counts even when weight masses are equal, which is not
  the bias condition.
- `src/cleverly/estimators/tmle.py`: a module-level `fold_evaluated_cluster_refusal(data, estimator) -> CapabilityError | None`
  returning the 1.3 refusal when `estimator.cv_evaluation and estimator.cross_fit`,
  `data.cluster is not None`, `estimator.learned_rule is None`, and
  `unequal_positive_cluster_mass(...)`. Call it in `_preflight_fit_configuration`
  (`:1915-1939`, beside `fold_evaluated_strata_refusal`) and in `_retarget_detailed`
  (`:4845-4850`). Both run before any learner on a fit.
- `tmle.py:741-772` (`cv_evaluation` parameter): one sentence on the refusal. `tmle.py:6468-6485`
  (`_average_over_folds` docstring): say unequal cluster masses never reach it.
- `src/cleverly/_support_rows.py:500-545`: `T10` fold-evaluated cells become the covariate pair;
  `T11` fold-evaluated limits drop the informative-size sentence (`:536`).
- `tests/studies/evidence/support_dispositions.py:315-355`: delete the four F28 dispositions
  (the covariate cell turns green; the three informative cells leave); `:85` delete `F28` from
  `FLAGGED_EXPERIMENTAL` when F28 has no red row.

### 3.3 Part (g)

- `tests/studies/evidence/property_verdicts.py:1915-1957`: the control branch reads a new
  `paired_se_ratio_interval(control_rows, positive_rows, ...)` (ratio of mean IID SE to mean
  cluster SE, replicates paired on `replicate`, percentile bootstrap with
  `margins.bootstrap_replicates` and the cell's existing seed). Pass when the upper endpoint is
  below `FEW_CLUSTER_IID_CONTROL_CEILING` (0.80, unchanged, `:1916`). Publish
  `paired_se_ratio`, `paired_se_ratio_ci_lower`, `paired_se_ratio_ci_upper`; keep `se_ratio` and
  its interval on the control row. Update `_few_cluster_rule` (`:2561-2582`) clause name and
  statistic; follow the schema and verdict-registry tests wherever new summary columns are
  declared.
- Docstrings: `clustered_few_cluster_properties.py:30-36`, `few_cluster_crossfit_properties.py`
  (module docstring), `clustered_few_cluster_tmle.py:20-24`.
- No change under `src/cleverly/estimators/`.

### 3.4 Study modules

- `tests/studies/clustered_few_cluster_tmle.py:78-144`: the grid omits `("tmle_cv_evaluation", "unequal_informative")`
  (both `PUBLISHED_CELLS` and `fits_at`-style selection need a size-law argument); the docstring
  (`:1-24`) records the refusal, the regeneration and its reason (Finding 1), and the paired
  control. `clustered_few_cluster_properties.py:156-175`, `:321-344`: the same omission in
  `declared_cells` and `generate_property_rows`.
- `tests/studies/clustered_unequal_properties.py:79-90`: remove the
  `("cluster_robust_fold_evaluated", "iid_control_fold_evaluated", "fold_evaluated")` pair and its
  `kind` branch (`:192-193`); give the covariate pair its own stream label
  (`_seed(CLUSTERED, "covariate_fold_evaluated_t_reference", r)`) and `replicates=4_000` on its two
  `PropertyCell`s; assert `estimate.reference_df == COVARIATE_CLUSTERS - COVARIATE_FOLDS` in
  `_pair_rows` for that kind, as `clustered_few_cluster_properties.py:256-259` does.
  `clustered_unequal_cvtmle.py:21-37` docstring and `PROPERTY_CELLS` (`:76-94`).
- `tests/studies/evidence/red_cells.py:589-611`: remove each F28 key whose cell passes or leaves;
  remove the `"F28"` entry when empty.

## 4. Tests (fast tier)

### 4.1 Part (d)

- `tests/unit/test_few_cluster_reference.py:482-527`: replace
  `test_forty_clusters_keep_the_normal_reference` by `test_forty_clusters_take_j_minus_v`
  (`(40, 5) -> 35`) and add `(200, 10) -> 190`; keep `(10,5)`, `(12,3)`, `(20,4)`, `(30,10)` and
  the two-fold case. The stacked `pooled` report at 40 stays `None`.
- **Nonzero quantile witness**: on the 40-cluster fit, `(ci_upper - psi) / std_error` equals
  `t.ppf(0.975, 35)` to 1e-12 and differs from `norm.ppf(0.975)` by more than 0.02. A df stamped
  but not used fails here.
- **Mutation control**: monkeypatch `fold_evaluated_reference_df` to return `None` at
  $J \ge 40$; the 40- and 200-cluster cases must fail. The existing
  `test_dropping_the_fold_rule_fails` stays.
- Positive-mass witness: 44 clusters, 4 with zero weight, `V=5` -> 35; a version that counts all
  clusters gives 39 and fails.
- Unit tests of `fold_evaluated_reference_df` for the guards (`V < 2`, result below 1).
- Summary and band: a 40-cluster fold-evaluated fit with two estimands prints the rewritten
  `T_REFERENCE_NOTE` and `NO_T_REFERENCE_BANDS` and builds no default band;
  `simultaneous_bands()` raises with the rewritten refusal text. A 40-cluster stacked fit builds
  its band and prints neither.
- Support: `support_cases` `T10.fold_evaluated` classifies `supported` with kind `wald_t`; a
  mutation that removes `wald_t` from the row's kinds turns it experimental.

### 4.2 Part (f)

- Pre-fit refusal pin (Definition of done): an unequal-size clustered fit with
  `cv_evaluation=True` raises `CapabilityError` with `reason == API_REDIRECTION`, the 1.3 message
  and alternative, **before any learner**: the learners are stubs whose `fit` raises.
- Equal sizes are not refused; equal row counts with unequal weight mass are refused (weight-mass
  branch of the text); unequal row counts with equal weight mass are not refused; a cluster of
  zero weight mass does not make sizes unequal. Each is a nonzero witness for one branch of the
  mask.
- The method layer: `CrossFitting(fold_evaluation=True)` with `id=` at unequal sizes refuses with
  the same refusal.
- `retarget` with weights that make masses unequal refuses.
- A learned-rule fit at unequal sizes is **not** refused and keeps the experimental label.
- **Identity witness** for the redirect claim: on an unequal-size clustered stacked fit (unequal
  sizes, so the equal average differs from it by more than 1e-3), recompute the per-fold row
  plug-ins from the targeted predictions and check $\sum_v (W_v/W)\hat\psi_v$ equals the stacked
  `psi` to 1e-12, and $V^{-1}\sum_v \hat\psi_v$ does not.
- `tests/unit/test_refusal_codes.py` and the refusal registry pick up the new refusal; the
  scope-and-refusals row (6) is checked by its own test.
- `tests/unit/test_fold_evaluated_ratio_bias.py`: keep the two law-only tests (about $V$ times the
  pooled bias; none at equal sizes), which back the refusal text. Delete the test that compares
  the oracle with the measured cells, which leave the grid.

### 4.3 Part (g)

- `paired_se_ratio_interval` on synthetic rows: equals `mean(iid) / mean(cluster)`; resampling is
  joint on `replicate` (a version that resamples the two arms independently gives a wider
  interval on positively correlated rows and fails a fixed-seed check).
- **Mutation control**: replace each cell's cluster SE by its IID SE in the committed rows; every
  control must fail (ratio 1).
- Verdict recomputation tests of both studies read the refreshed `properties.csv`.

### 4.4 Design tests (each study's own)

- `clustered-unequal-cvtmle`: the published set equals the declaration; the covariate pair's
  pass probability at R = 4,000 is computed in the test (5.1) and is at least 0.95 at
  $\rho = 0.98$; the pre-declaration re-score of the committed rows (normal 0.9325, $t_{30}$ 0.9425)
  is recomputed from the parquet and recorded as a constant with its tolerance.
- `clustered-few-cluster-tmle`: the unequal fold-evaluated cells are absent and the configuration
  refuses; the paired-control pass probabilities (5.2) are computed from the pilot rows.

## 5. Studies

All runs on the local 16-core queue after the Opus design review, headed "PRIORITY: fix study",
thread variables set to 1. Each study keeps its `reporting` policy (declared before any run; Q8).
Budgets use each study's last recorded wall time scaled to 16 cores, plus margin.

### 5.1 S1: `clustered-unequal-cvtmle`, regenerated (parts d and f)

- Law: unchanged (`clustered_unequal_laws.py`; informative and non-informative at 200 clusters;
  the cluster-level covariate law at 40 clusters of 30 rows).
- Cells: every retained cell keeps its seeds and reproduces deterministically (verified for the
  stacked and DR-TMLE pairs, replicates 0 and 1). Removed: the informative fold-evaluated pair
  (configuration refused; Q1). Re-measured on a **fresh stream**: the covariate pair
  `cluster_robust_fold_evaluated_cluster_covariate` (positive) and
  `iid_control_fold_evaluated_cluster_covariate` (control), `TMLE(cv_evaluation=True)`, 10 folds,
  `ey1`, reference $t_{30}$.
- Controls: the IID control targets "a cluster-level covariate makes row independence badly
  wrong"; committed SE ratio 0.345, so power is essentially 1. The paired coverage-gain clause
  (`_paired_cell_verdicts`) also passes with probability about 1.
- Replications and pass probability (positive rule: SE-ratio 99% interval in [0.93, 1.07] and
  exact coverage 99% interval in [0.92, 0.98], `property_verdicts.py:1658-1669`). Model: SE ratio
  sampling SD $0.707/\sqrt R$ (matches the committed interval), coverage $p = 0.945$ under
  $t_{30}$:

  | R | $\rho=1.00$ | 0.99 | 0.98 | 0.97 |
  | --- | --- | --- | --- | --- |
  | 2,400 | 0.975 | 0.939 | 0.811 | 0.576 |
  | 3,200 | 0.997 | 0.987 | 0.923 | 0.734 |
  | 4,000 | 1.000 | 0.997 | 0.971 | 0.842 |

  The committed ratio is 0.981 (0.945 to 1.019), and Jensen alone puts the mean SE of a
  30-df variance about 0.8% low. Declare **R = 4,000**: the smallest multiple of 400 with pass
  probability at least 0.95 at the planning ratio 0.98 (arm-pooled rule; the control passes with
  probability about 1). Fresh seeds are used because the re-score on the committed draws is
  already known; an unknown outcome is the stronger evidence.
- Declared red-cell reading: a red covariate positive cell whose 99% SE-ratio interval contains 1
  and whose coverage interval contains 0.95 is `finite-sample` and stays under F28 with that
  reading; any other red cell is a defect suspect and is diagnosed before anything else.
- Budget: last run 764 s on 4 cores (0.85 CPU-h); with the larger covariate pair, **2 CPU-h**.

### 5.2 S2: `clustered-few-cluster-tmle`, regenerated (parts f and g)

- Law and grid: unchanged except that `tmle_cv_evaluation` leaves the `unequal_informative` size
  law (12 cells: three counts by four arms). Same seeds for every retained cell, so the `TMLE`,
  `LTMLE` and equal-size fold-evaluated cells reproduce (verified for `tmle_crossfit`) and only
  the DR-TMLE cells change (Finding 1). R = 4,000 per cell (unchanged), primary 1,000 with the R
  `ltmle` comparator (unchanged).
- Controls: every `iid_t_control` reads the paired ratio under the 0.80 ceiling. It targets "the
  law's clustering does not change this fit's variance", and fails when the cluster aggregation is
  inert (4.3). Committed rows put every cell at 0.59 to 0.77 with upper endpoints at most 0.799
  (old DR-TMLE code); the shipped DR-TMLE gives 0.761 at $J=10$ equal (upper about 0.769 at R =
  4,000) and 0.728 at $J=30$. Pass probability above 0.99 for every cell except DR-TMLE equal
  $J=10$ and $J=20$, which the pilot below computes.
- **Pilot before the declaration** (separate stream `pilot`, not the study's): 400 draws of each
  DR-TMLE cell (two size laws by three counts) under the shipped code, to compute the positive
  arm's pass probability (coverage floor and bias margin) and the paired-control pass probability
  at R = 4,000. Required at least 0.90 for each positive cell. If a DR-TMLE positive cell falls
  short, stop and report to the row thread; do not change R, margin or law.
- Positive arms: unchanged rule (coverage 99% lower bound at 0.90, bias within 0.25 SD).
- Declared red-cell reading: a red DR-TMLE `iid_t_control` under the paired rule is a defect
  suspect (the paired ratio does not reward noise); a red positive arm with coverage consistent
  with 0.95 and an SE-ratio interval containing 1 is `finite-sample`; anything else is a defect
  suspect. The DR-TMLE positive arm's SE ratio is published and narrated as conservative
  correction noise when it exceeds 1 (2.3), not gated.
- Comparator: R `ltmle` 1.3-0 at the pinned commit and image (`tests/studies/canonical_ltmle.py`),
  primary phase only, unchanged. The R phase runs after the Python phases.
- Budget: last run 2,657 s wall on 16 cores (11.8 CPU-h including R); **12 CPU-h**. Pilot:
  **1.5 CPU-h** (cloud, background, or local).

### 5.3 S3 and S4: `learned-rule-compositions` and `learned-rule-stacked`, regenerated (moved by d)

- Why: their clustered fold-evaluated fits at 200 clusters in 10 folds move from the normal
  reference to $t_{190}$. Nothing else moves; same seeds, same laws, same R.
- Expected verdicts: unchanged. Re-scoring the committed rows: compositions `clustered__declared`
  coverage 0.9451 to 0.9461, its three controls rise by 0.002 to 0.003; stacked
  `clustered__fold_evaluated` 0.9433 to 0.9451. SE ratios do not move.
- Declared reading: any verdict change is a defect suspect, because the only change is a
  quantile 0.64% wider.
- Budgets: compositions 2,179 s on 4 cores (2.4 CPU-h), **3 CPU-h**; stacked 3,947 s on 4 cores
  (4.4 CPU-h), **5 CPU-h**.

### 5.4 S5: `few-cluster-cross-fitted-ltmle`, re-summarized (shared control rule)

- The control rule is shared (`property_verdicts.py:1919-1931`). The paired ratio is computable
  from the committed replicate rows (both arms share `replicate`): 0.623 to 0.655, all below 0.80,
  so no verdict changes. Re-run `summarize_properties` on the committed
  `property-replicates.parquet`, rewrite `properties.csv` and the generated page, and record the
  verdict-rule revision in `tests/canonical/provenance-revisions.md` without touching the
  recorded hashes. Budget under **0.1 CPU-h**. If the harness's integrity tests refuse a
  re-summary, regenerate it on the local queue instead (Q3).

### 5.5 Total

About **24 CPU-h**, roughly 1.5 h wall on 16 cores. Order: S1, S3, S4 and the S2 Python phases,
then the S2 R phase; S5 any time after the rule lands.

## 6. Docs

Rewrite only the text the change touches; then `python -m tests.prose`, judge each finding,
`python -m tests.prose --update`, record `accepted: <reason>` in `tests/prose-report.md`, and
`nox -s docs`.

| page | change |
| --- | --- |
| `docs/technical-reference/inference.md:322-380` | the table row for fold-evaluated estimates: $J-V$ at every count; the paragraph at `:360-364`; replace the "Prefer the stacked report" paragraph (`:366-369`) with the refusal; the band row (`:345-349`) names both cases |
| `docs/technical-reference/cv-tmle.md:55-95` | the $J-V$ sentence (`:74-76`), and replace the unequal-size table and "The fit keeps the interval" with the refusal and the identity of 2.2 |
| `docs/technical-reference/point-treatment-tmle.md:571` and `:1311-1316` | the refusal row; the learned-rule `id=` row keeps its experimental note and gains the $J-V$ reference at every count |
| `docs/technical-reference/scope-and-refusals.md:~147` | a new row: `cv_evaluation=True` with `id=` at unequal cluster masses, `api_redirection`, link to cv-tmle |
| `docs/technical-reference/method-evidence/clustered-few-cluster-tmle.md` | intro (`:5-6`), the control description, "Readings of the red cells" (`:168-176`) replaced by the regeneration reason (Finding 1), the conservative DR-TMLE SE reading and the refused cells; regenerate the generated blocks |
| `docs/technical-reference/method-evidence/clustered-unequal-cv-tmle.md:66-71` | the removed pair; the covariate pair at $t_{30}$; generated blocks |
| `docs/technical-reference/method-evidence/few-cluster-cross-fitted-longitudinal-tmle.md` | the control description (paired ratio) |
| `docs/technical-reference/method-evidence/red-cells.md`, `validation-grid.md` | regenerated from the artifacts; check that nothing hand-written names the removed cells |
| `docs/technical-reference/hard-stop-review.md:127` | F28 items: drop the fold-evaluated df rule, the fold-evaluated point and the DR-TMLE variance from the list |
| `docs/roadmap.md` | X54 (`:1224-1245`): delete rows (d), (f), (g) and say in the intro that they were delivered by this row. Fixes order table (`:41-50`): delete the "clustered intervals" row and renumber. Main-roadmap row (`:133`): tier "3". Tier legend (`:49`): delete the fix line. Red-cell owners: delete the `F28` row (`:532`) and paragraph `:475-478` once no F28 key remains; otherwise reword both to the cells that remain. F28 section (`:2618-2633`): drop "and X54 is the work that closes them" if no red cell remains. Future-investigations table row (`:208`) unchanged |
| `docs/roadmap-delivered.md` | X54 (d), (f), (g): where their record is (this PR, the two method-evidence pages, cv-tmle) |
| `tests/canonical/clustered_unequal_cvtmle/README.md`, `tests/canonical/ltmle_few_cluster/README.md`, `tests/canonical/few_cluster_crossfit_ltmle/README.md` | F28 sentences and the control description |
| docstrings | `cluster.py` module and new functions, `influence.py` `ClusterReference`, `tmle.py` `cv_evaluation`, the study modules |

`grep` checklist for the implementer: `X54`, `F28`, `min(J - 2, J - V)`, `min(J-2, J-V)`,
`FEW_CLUSTER_THRESHOLD`, `fewer than 40`, `cv_evaluation`, `fold-evaluated`, `ratio bias`,
`iid_t_control` across `docs/`, `src/`, `tests/`. The example notebooks that name X54
(`docs/examples/*.ipynb`) cite it for parts that stay; leave them unless a cell names (d), (f)
or (g).

## 7. Order of work, PR split, dependencies

1. (d) code and its tests (3.1, 4.1).
2. (f) refusal and its tests (3.2, 4.2).
3. (g) control rule and its tests (3.3, 4.3).
4. Study module edits and design tests (3.4, 4.4); smoke both regenerations at 2 replicates per
   cell; run the S2 pilot (5.2) in the background and record its numbers.
5. Docs except generated blocks; fast suite (`pytest -q -n auto --dist loadgroup`), ruff, mypy,
   `nox -s docs`.
6. Implementation review, then the Opus design review of S1 to S4 and the S5 re-summary.
7. Declaration commit; local queue items for S1, S2, S3, S4 (`TRACKER.md` "Study queue");
   S5 re-summary in the row thread.
8. Read and register; red-cell keys, owners table and roadmap edits; generated docs; PR.

One cleverly-tmle PR. The parts share files (`cluster.py`, `influence.py`, the two clustered
studies, `red_cells.py`, the roadmap) and the regenerations must run once, after all three
changes are in (`guide/studies.md`: run a long regeneration once, last). Dependencies: none.
Fix-2 owns `clustered-cross-fitted-ltmle`, which this row does not touch. The band-finite-sample
PR 2 may edit `multiplier.py`; rebase on it if it lands first (the `T_REFERENCE_BAND_REFUSAL`
text is the likely conflict).

## 8. Open questions, with recommended answers

| # | question | recommendation |
| --- | --- | --- |
| Q1 | (f) is closed by refusing the configuration, which removes 12 cells from the few-cluster grid (the three F28 keys among them) and the passing 200-cluster fold-evaluated pair from the unequal study. Is that acceptable under the red-cell rule, or should the configuration stay with its experimental label and the cells stay red under F28? | **Refuse.** The cells leave because the package no longer ships the configuration, which is a code change that improves what users get (the redirect gives a calibrated interval for the same parameter), not a relabelling. The alternative leaves a dominated estimator whose $J=10$ coverage lower bound is 0.894. Needs Eric's OK because cells leave a registered grid |
| Q2 | Should the refusal also cover clustered `att`/`atc` under `cv_evaluation=True` at **equal** sizes, whose fold denominators (treated mass) are random too? | **Yes**, with the same text naming the treated (or control) mass. No registered cell measures it, so no study moves; the theory in 2.2 applies unchanged. If the reviewer prefers a narrower row, leave it and add one sentence to cv-tmle.md |
| Q3 | The paired control changes a shared rule. Re-summarize `few-cluster-cross-fitted-ltmle` from committed rows, or regenerate it? | **Re-summarize** (no refit; every verdict stays green; recorded in provenance-revisions). Regenerate only if the harness refuses a re-summary |
| Q4 | Finding 1 shows a DR-TMLE change moved a registered study silently. Add a fast-tier reproduction spot check? | Not in this row: library versions float and a bitwise check would be brittle. Ask the coordinator to file a harness item ("refit two replicates per study and compare at a loose tolerance") in the fix table at the rank its harm sets |
| Q5 | Fresh seeds and R = 4,000 for the covariate pair, rather than the committed draws at R = 2,400? | **Fresh seeds, R = 4,000** by the design-test rule. Re-scoring the committed draws (0.9425) would only confirm a number already seen |
| Q6 | The `cv_targeting.fold_evaluated` diagnostic report of a fold-targeted (`cv_evaluation=False`) clustered fit at unequal sizes keeps the equal average. Leave it? | **Leave it** and say so on cv-tmle.md; the headline is the pooled value and the report is a diagnostic companion |
| Q7 | Source read for the local research thread? | Zheng and van der Laan (2011), *Targeted Learning*, ch. 27 (published locator): confirm the $1/V$ definition with the validation-sample empirical marginal, and whether unequal fold sizes or ratio parameters are discussed. Not blocking: the plan's claims rest on section 2's derivations |
| Q8 | After the fixes, should either clustered study become `gated`? | **No.** Keep `reporting`, as declared; a policy change is a separate declaration and buys nothing here |
| Q9 | Add a reported `d_star_reference` arm (cluster SE of $D^*$ without corrections) to the DR-TMLE cells, registering the diagnosis? | **No.** It needs a private accessor to the correction terms; the diagnosis stays in this plan and the method-evidence narration |
