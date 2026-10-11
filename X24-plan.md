# X24 plan: clustered intervals at unequal cluster sizes and at few clusters (rev 2)

Row: new beta row X24 (X18 part (g)). Contract source: `X18-plan.md` Section 1 (g) and its review
finding 5, the X24 section that `_x18_final_step.patch` writes into `docs/roadmap.md`, and the (g)
row of `docs/technical-reference/natural-extension-verdicts.md` in the X18 worktree.
Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x24` (branch `agent/beta-x24`, at
origin/main `6a55f038`). Implementation starts after RM36, X20, X18, F4, X23, F20 and X8 merge.

Rev 2 adopts all 11 findings of `X24-plan-review.md` and the orchestrator decision on finding 1:
**fix the clustered `cv_evaluation` variance in this PR, as its first commit(s), and refuse
one-cluster folds explicitly. There is no fallback to keeping a status.** "Review disposition" at
the end gives each finding.

Local source copies (plans dir, never commit), in `_x24_src/`:

| copy | pin | what it shows |
| --- | --- | --- |
| `ltmle/` | `ltmle_1.3-0.tar.gz`, SHA-256 `fb31d0dd...848aad`, the hash `tests/canonical/ltmle/Dockerfile` pins | `R/ltmle.R` lines 1025-1032 `HouseholdIC`: cluster **sums** times `J/n`. Line 1063 applies it. Line 1356 passes `n = length(object$IC)`, the cluster count. Lines 1442-1448 `GetPValue` and 1608-1616 `GetCI`: Student $t$ with $J-1$ df when $J<100$, normal otherwise |
| `tmle/` | `tmle_2.1.1.tar.gz` (the version `tests/canonical/tmle_mar/Dockerfile` pins) | `R/tmle.R` lines 1556-1640: `by(IC, id, mean)` then `var(.)/n.id`, so cluster **means**. Normal `qnorm` at line 1555 |
| `tmle3-ed72f8a.../` | the commit `tests/canonical/tmle3/Dockerfile` pins | `R/utils.R` lines 44-48: `by(IC, task$id, colMeans)`, so cluster **means**. Normal reference at line 59 |
| `_x18_drtmle.R` (existing) | `drtmle` 1.1.2 at `538a3a2` | no cluster argument |

Probes (plans dir): `_x24_timing.py` (fit cost), `_x24_cvfix_probe.py` and
`_x24_cvfix_probe_dgp.py` (rev 2: candidate fixes for finding 1). Logs are `_x24_cvfix_*.log` and
`_x24_cvc_*.log`. The review's probes are `_x24_review_cvprobe{,2,3}.py`.

---

## 1. Scope, contract, definition of done

### 1.1 Scope

| boundary | today | after X24 |
| --- | --- | --- |
| **(defect, first commit)** cross-fitted `TMLE` / `DRTMLE` with `id=` and `cv_evaluation=True` | the variance drops the between-cluster share of each fold's centred plug-in part. It reads about $(J_v-1)/J_v$ of it, where $J_v$ is the cluster count of fold $v$. Shipped at $J \ge 40$ with an interval (review probe: SE/SD 0.90 at J = 40, V = 10, the default fold count). One cluster in a fold crashes with a bare `ValueError` | the per-fold cluster variance is centred within the fold with `ddof=1` (2.0). A validation fold with fewer than 2 clusters is refused with `CapabilityError` before any learner |
| cross-fitted `TMLE` / `DRTMLE` with `id=` at unequal cluster sizes or weight masses, overall or within a reported stratum. The stacked report, `cv_evaluation=True`, `targeting_scheme="fold"` and `repeats` all count | `unequal_cluster_plugin`: no `ci`, `pvalue` or `std_error` | the ordinary `influence_curve` status. The status is deleted |
| clustered `TMLE` / `DRTMLE`, in sample or cross-fitted, and in-sample `LTMLE`, with fewer than 40 positive-mass clusters in the fit or in one reported stratum | `few_cluster_plugin` | an interval and a p-value on a Student $t$ reference with $J-2$ df, per estimate, when $4 \le J < 40$. `few_cluster_plugin` narrows to $J < 4$, a declared floor |

Baseline strata with `cv_evaluation=True` or `targeting_scheme="fold"` are refused today
(`tmle.py:1316-1322`), and X8 keeps the refusal. The fold-evaluated paths above therefore have no
stratum rows.

Out of scope, with the refusals unchanged: `CTMLE` with `id=` (F22), cross-fitted `LTMLE` with
`id=` (X25), treatment-stratified grouped folds, interference, and rows sampled after treatment.
A simultaneous band below 40 clusters becomes a new refusal (2.5).

### 1.2 Contract (the roadmap's X24 section, with the decisions this plan fixes)

| item | contract |
| --- | --- |
| base results | Wang, Park, Small and Li (2024), *JASA* 119(548): Assumption 1(b), the $\mu_I$ definition of Section 2, Section 4.2, and Theorem 4(b). Nugent, Marquez, Charlebois, Abbott and Balzer (2024), *Biostatistics* 25(3), Section 2.2, last paragraph: $t$ with $J-2$ df below 40 clusters. Benitez et al. (2023), Sections 3.1.2 and 3.2.1: the same $t$ rule, and the cluster-sum aggregation for a row-weighted estimand |
| step at unequal sizes | the cluster is the unit. $N_j$ is a bounded random cluster attribute (Assumption 1(b)). $\mu_I(a)=E\{\sum_j Y_{ij}(a)\}/E(N_i)$ is a ratio of two cluster-level means, so the delta method gives its curve. 2.2 shows that the shipped cluster-summed curve **is** that curve |
| step at few clusters | the $t_{J-2}$ reference adds no limit theorem, because its quantiles converge to the normal ones. The claim is "asymptotically valid, with a source-recommended finite-sample reference" |
| objection search | Park and Kang (arXiv:2110.07740): cluster averages equal row weighting only at equal sizes. That is an estimand choice, not a validity issue. Wang et al., **Section 5.1** (the paragraph after the method list): a variance factor $m/(m-5)$ and $t_{m-5}$, "where 5 is the number of adjusted baseline covariates". Wang et al., **Remark 3** (Section 4.2, after Theorem 4): "we recommend implementing machine learning algorithms when the number of clusters is sufficiently large, e.g., m = 100" and "With a small number of clusters, e.g., m = 20, we caution against using complex working nuisance models, and instead recommend parsimonious parametric nuisance models". These are finite-sample warnings. The studies measure them with parametric nuisances only, and the docs say so. Do not cite the Discussion's pointer "we stated in Remark 3", because that content is in Remark 4 (an internal mis-reference) |
| inherited conditions | independent clusters; a bounded random cluster size; no interference; remainder rates in the cluster count; row-level exchangeability given `W` (the cluster size enters only if it confounds, and then it must be a covariate); rows exist independent of treatment (Wang's enrolled-population analysis, $N=M$) |

| decision | rule (fixed here, before any study is declared) |
| --- | --- |
| degrees of freedom | $J-2$. $J$ counts the clusters with positive weight mass among the rows the estimate reads: the whole fit for a marginal estimate, the stratum rows for a stratum estimate. A derived estimate takes the **minimum** df of its inputs, with normal counting as infinity. Derived estimates are `smooth_contrast`, X20 `contrast` / `ratio_contrast` / `ratio` / `logistic_plugin`, and `median_estimates`. $J-2$ is the source-stated rule and it is conservative by one df against the one-sample classical $J-1$ (2.7) |
| where $t$ applies | $J < 40$ (`FEW_CLUSTER_THRESHOLD`, unchanged). At $J \ge 40$ the normal reference stays, bit for bit |
| minimum cluster count | $J \ge 4$, so df $\ge 2$. This is a declared floor. Below 4 clusters in the fit or in one reported stratum, the fit keeps `few_cluster_plugin`, one status per fit as today. Do not move the floor after any result |
| simultaneous band | none when any banded estimate carries a $t$ reference. No source gives a $t$-calibrated max-t |
| `plugin_interval` | follows the estimate's reference, so it equals `ci` on every inferential estimate. On a `few_cluster_plugin` fit every `reference_df` is `None`, so the diagnostic stays normal. This is a contract refinement (R6). Record it in the PR body and on the verdict page |
| contrast df | min of the inputs. This refines the contract's "its own cluster count". Record the refinement the same way |
| bootstrap below 40 clusters | an estimate with `reference_df` set publishes its bootstrap as a percentile **range** with a diagnostic note, never as a percentile CI (2.3) |
| small-sample variance factor | none. Wang's $m/(m-5)$ counts the covariates of a parametric working model (Section 5.1). `influence_variance` already applies $J/(J-1)$ through `ddof=1` |
| estimand | the row-weighted individual average $\mu_I$ with $N=M$. A user reaches the cluster average $\mu_C$ with `weights` $=1/N_j$. Study A measures both |

### 1.3 Definition of done (row-specific, plus the roadmap's general DoD)

- D0 (first commit or commits) the `cv_evaluation` cluster variance is fixed. One-cluster folds are
  refused before any learner. The fix has a nonzero witness and a mutation control. The row branch
  stays bit-identical. Study A carries the cell that measures the fix.
- D1 `unequal_cluster_plugin` is deleted from `InferenceStatus`, `NON_INFERENTIAL`, the docs and
  the tests. The cluster hook reads no size.
- D2 `ParameterEstimate.reference_df` exists. Every Wald interval, p-value, Wald statistic, tilt
  interval, omitted-variable limit and E-value interval reads it through one helper. A source-scan
  test forbids a second normal quantile.
- D3 the stamp point computes `reference_df` only for an inferential fit. A sweep test pins the
  **exact** value of every estimate: marginal $J-2$, stratum $J_s-2$, derived = min. It also pins
  `None` on every `few_cluster_plugin` fit.
- D4 nonzero witnesses and mutation controls (3.1) cover the $-N_j\psi$ ratio term, the fold
  centring, the $t$ quantile, the per-stratum count, the min rule, the 40 and 4 boundaries, the
  positive-mass count, and the bootstrap label.
- D5 Study A (gated) and Study B (reporting) are registered, run once, last, and committed with
  their pages. The red-cell owner texts are declared in this plan before the run.
- D6 docs, as listed in checklist step 14.
- D7 roadmap: the X24 row and section are deleted, F22 narrows, the X25 cross-reference is
  rewritten, and F28 is added. A red-cell owner row is added only if a red cell exists. The prose
  ledger is refreshed. The fast suite, ruff, mypy and `nox -s docs` pass.

---

## 2. Design

### 2.0 The `cv_evaluation` cluster variance (tier-a defect; the first commit or commits)

**Mechanism.** `_average_over_folds` (`tmle.py:4287-4355`) builds each fold estimate on the fold
rows. The fold curve is centred at the fold's own plug-in $\hat\psi_v$, so
$\sum_{i\in v}\{Q^*(a,W_i)-\hat\psi_v\}=0$ exactly. The cluster branch of
`cross_validated_variance` (`inference/cluster.py:236-246`) then sums $S_{vj}^2$ uncentred with
no small-sample factor. The plug-in part keeps $(J_v-1)/J_v$ of its between-cluster variance. With
rows as units $J_v=n_v$ and the loss is negligible. With clusters it is not.

**Candidates, measured on the same draws** (300 draws each; target `ey1`; logistic nuisances; the
cluster-level-covariate law has `W1` shared within a cluster and 30 rows per cluster, as in review
probe 2):

| law | J | V | old SE/SD | factor rule $J_v/(J_v-1)\sum S^2$ | **centred rule** $J_v\,\widehat{\mathrm{var}}_{\mathrm{ddof}=1}(S_{vj})$ |
| --- | --- | --- | --- | --- | --- |
| cluster-level covariate | 12 | 6 | 0.720 | 1.018 | **0.950** |
| cluster-level covariate | 12 | 2 | 0.894 | 0.979 | **0.959** |
| cluster-level covariate | 40 | 10 | 0.900 | 1.039 | **1.018** |
| `clustered_dgp(10, "binomial")` (residual cluster effect) | 12 | 6 | 1.107 | 1.566 | **1.076** |
| `clustered_dgp(10, "binomial")` | 40 | 10 | 0.995 | 1.149 | **0.977** |

**Decision: the centred rule.** For each fold,
$\widehat{\mathrm{Var}}_v = J_v\,\widehat{\mathrm{var}}(S_{vj};\,\mathrm{ddof}=1)/n_v^2$,
which is `influence_variance(ic[index], codes[index])` on the fold rows. The total is
$V^{-2}\sum_v\widehat{\mathrm{Var}}_v$. The factor rule over-covers by 15% to 57% when the cluster
effect sits in the residual part, because it inflates the uncentred residual part as well. The
centred rule is unbiased for both parts: the centring removes the fold mean of the residual, whose
expectation is zero under the pooled fluctuation, and `ddof=1` restores the centred plug-in part.
The docstring states this argument. It also states why the row branch keeps the uncentred second
moment: Zheng and van der Laan's construction, a loss of $1/n_v$, and the bit-identity of
`canonical_cvtmle` and `cvtmle_properties` (`tests/studies/cvtmle_properties.py:175`).
`_average_over_folds`'s docstring sentence "uses the uncentred fold second moments" gains "for
rows; the cluster branch centres within each fold".

**Refusal.** `TMLE._repeat_draws` realizes every draw before any learner. On a fit with
`cv_evaluation=True` and `id=`, check every realized or supplied draw. Every validation fold must
hold at least 2 distinct clusters. Otherwise raise `CapabilityError`:

> "cv_evaluation=True needs at least 2 clusters in every validation fold, because the
> fold-evaluated variance compares cluster totals inside each fold. This split puts {J} clusters
> into {V} folds, and fold {v} holds {J_v}. Request at most {J // 2} folds
> (CrossFitting(n_folds=...)), or use the stacked report (cv_evaluation=False,
> CrossFitting(fold_evaluation=False))."

`cross_validated_variance` itself raises `ValueError` with the same fact for a direct call.
`random_partition` gives near-equal cluster counts, so the condition is $V \le \lfloor J/2\rfloor$
for a generated split. A supplied plan is checked fold by fold.

**What it moves.** No registered study sets `cv_evaluation` with `id=`. The review grepped
`canonical_clustered_tmle.py` and `clustered_tmle_properties.py`. Checklist step 3 re-runs the grep
over `tests/studies/` after the merges. If the grep finds one, regenerate that study in this PR.
`CVTargeting` publishes the same variance, so it moves with the fix. The learned-rule path refuses
`id=`.

**Evidence.** A witness and a mutation control (3.1, `TestTheFoldEvaluatedClusterVariance`), and a
gated Study A cell at J = 40 and V = 10 on the cluster-level-covariate law (3.3). Study B adds a
`tmle_cv_evaluation` fit (3.4).

**Commit shape.** Commit 1 holds the fix, the refusal, the unit witness and mutation, the docstrings,
and the `cv-tmle.md` sentences on the variance. The unequal-size and few-cluster statuses are
unchanged in it, so commit 1 stands alone. The Study A cell lands with the study commit.

### 2.1 The estimand, precisely

`cleverly` fits row-level nuisances and reports the row mean of the targeted counterfactual
predictions. With independent clusters of random size $N_j$, that mean is
$\hat\psi = \sum_j A_j / \sum_j N_j$ with $A_j=\sum_{i\in j}\phi_i$, and it converges to
$E(A_j)/E(N_j) = \mu_I$. This is Wang et al.'s individual-average mean with $N=M$, so every row of a
cluster is in the analysed population. It is **not** $\mu_C = E(\bar Y_j)$. The two coincide at
equal sizes, or when $E\{Y(a)\mid N\}$ does not vary with $N$. A user passes `weights` $=1/N_j$ to
reach $\mu_C$: each cluster then carries unit mass, so the weighted row mean is
$\sum_j\bar Y_j/J$. The row-level $g$ is the same in both populations when $N$ does not confound.

At unequal sizes the pinned comparators disagree with each other:

| implementation | cluster aggregation | agrees with `cleverly` at unequal sizes | reference |
| --- | --- | --- | --- |
| R `ltmle` 1.3-0 | $\sum_{i\in j} D_i \cdot J/n$ (`HouseholdIC`), variance $/J$ | yes, algebraically identical | $t_{J-1}$ below 100 clusters |
| R `tmle` 2.1.1 | `by(IC, id, mean)`, variance $/J$ | no; cluster means, inconsistent for its own row-mean point | normal |
| R `tmle3` `ed72f8a` | `by(IC, id, colMeans)` | no; cluster means | normal |
| R `lmtp` 1.5.4 with `ife` 0.2.3 | cluster means (already recorded in `references.md`) | no | normal |
| R `drtmle` 1.1.2 | no cluster argument | n/a | |

The cluster-mean rule $\mathrm{var}_j(S_j/N_j)/J$ is therefore a real wrong implementation. 3.1 uses
it as a mutation control.

### 2.2 Unequal sizes: the shipped curve is the ratio-of-cluster-sums curve

Write the row curve as $D_i=\phi_i-\hat\psi$; every target builder already includes the
$-\hat\psi$ term (`targets/base.py:438-439`, `w * (y - psi)`). Then
$S_j=A_j-N_j\hat\psi$, and `influence_variance` gives
$J\,\widehat{\mathrm{var}}(S_j)/n^2$. That is the delta-method variance of $\bar A/\bar N$ at
$\mu_I$. Weighted rows give $S_j=B_j-M_j\hat\psi$, the delta method for a weighted ratio.

| path | point | variance | why it holds at unequal sizes |
| --- | --- | --- | --- |
| stacked CV-TMLE (the default) | the row mean of the stitched targeted predictions | `influence_variance(ic, cluster)` | the derivation above. Whole-cluster folds come from Wang Section 4.2's partition law, which already ships |
| `cv_evaluation=True` | $V^{-1}\sum_v\hat\psi_v$, each a within-fold ratio | the fixed rule of 2.0 | each fold is a ratio estimator linearized at its own $n_v$. The $n_v^{-2}$ factors handle unequal fold row counts, and 2.0 handles few clusters per fold |
| `targeting_scheme="fold"` | as shipped | as shipped | the same cluster-sum argument. Review probe 3: SE/SD 0.971 at J = 12, V = 6 |
| `DRTMLE` cross-fitted | the row mean | `make_estimate` | row-level estimating equations, summed within each cluster |
| `repeats > 1` | the median | the `median_estimates` rule | each draw's status, as at equal sizes |
| strata, in sample or stacked | the stratum ratio | `_stratum_estimates` embeds the curve times `n/n_s` and sums by the full cluster vector | the delta method with $M_j$ equal to the stratum rows of cluster $j$ (verified by the review) |

At equal sizes the $-N_j\psi$ term only shifts every $S_j$ by one constant, and `ddof=1` removes
that shift. The shipped equal-size study is therefore blind to a defect in this term, and the
nonzero witness in 3.1 is required.

Code changes in `inference/cluster.py`:

- `cluster_inference_status(cluster, *, strata=None, weights=None)` drops `cross_fit` and the
  size branch. It returns `few_cluster_plugin` only when `fewest_clusters(...) <
  MINIMUM_INTERVAL_CLUSTERS`.
- Update its callers: `TMLE._inference_status` (`tmle.py:685-714`) and LTMLE `_inference_status`
  (`longitudinal/estimator.py:1621-1650`).
- Keep `cluster_sizes`, `cluster_weight_mass`, `unequal_cluster_sizes` and `WEIGHT_MASS_RTOL`,
  because `_cluster_fact` in `estimators/base.py` prints the size and mass ranges. Rewrite their
  docstrings, which no longer describe a gate.

### 2.3 Few clusters: the $t$ reference

New pieces. Rename every caller in the same change and add no shim.

| piece | where | contract |
| --- | --- | --- |
| `MINIMUM_INTERVAL_CLUSTERS: Final[int] = 4` | `_inference_status.py`, beside `FEW_CLUSTER_THRESHOLD` | keep `FEW_CLUSTER_THRESHOLD` at 40 and rewrite its comment: below it an estimate takes a Student $t$ reference with $J-2$ df |
| `reference_quantile(alpha, df=None)` | `inference/delta.py` | `norm.ppf(1-alpha/2)` when `df is None`, otherwise `t.ppf(1-alpha/2, df)` |
| `wald_ci(estimate, std_error, alpha=0.05, *, df=None)` | `inference/delta.py` | replaces `normal_ci`, which `cleverly.inference` exports |
| df on the test statistic | X20 replaces `two_sided_pvalue` with `wald_statistic(value, null, std_error)` and adds `WaldTest` / `estimate.wald_test(null=)` | after the X20 merge, give the p-value path `df=None` (`wald_statistic(..., df=None)`, or the function X20 ships). `WaldTest` reads `estimate.reference_df`. If X20 has not merged, use `two_sided_pvalue(..., *, df=None)` |
| `cluster_reference_df(cluster, weights=None, rows=None) -> int \| None` | `inference/cluster.py` | the count of positive-mass clusters among `rows`. Returns `None` at 40 or more, otherwise the count minus 2. Only an inferential fit reaches it, so the count is at least 4. It asserts that |
| `ParameterEstimate.reference_df: int \| None = None` | `inference/influence.py`, under `Parameters` | "Degrees of freedom of the Student t reference of `ci`, `pvalue` and `plugin_interval`, or `None` for the normal reference" |
| `make_estimate(..., reference_df=None)` | `inference/influence.py` | for derived estimates that compute their own min |

`_wald_interval` and the p-value body pass `df=self.reference_df`. `spread_columns`, `to_dict`
(which adds `"reference_df"` only when it is set) and `__repr__` (`t(10) 95% CI`) follow.

**Assigning the df: one computation at the stamp point (finding 2).**

1. Builders record **which rows an estimate reads**, not a df. `_stratum_estimates`
   (`tmle.py:4069-4135`) returns `{name: stratum code}` beside its estimates, and
   `_retarget_detailed` collects the mapping. Every other estimate of the fit reads all rows. X8
   routes its stratified targets through `_stratum_estimates`; checklist step 3 re-checks this,
   including any DR-TMLE strata path.
2. At the one stamp point (`_retarget_detailed`, beside `stamp_inference`, and the two
   `CVTargeting` reports through `CVTargeting.stamped`), compute the df **only when the final
   status is `"influence_curve"`**: marginal `cluster_reference_df(cluster, w)`, stratum
   `cluster_reference_df(cluster, w, rows=strata == code)`. Under any other status, including a
   DRTMLE status resolved by precedence, every `reference_df` stays `None`. A fit with one stratum
   at $J_s=3$ therefore takes `few_cluster_plugin`, does not crash, and keeps normal diagnostics.
3. LTMLE: `_estimates` and `_msm_estimates` take the df from the status. It is `None` on a
   `few_cluster_plugin` fit and on any fit with 40 or more clusters, otherwise $J-2$
   (`longitudinal/estimator.py:1707, 1728, 1790`). The truncation-curve replay recomputes it, and
   `_fitted_replay_matches` compares it.
4. Derived estimates: `smooth_contrast` (`inference/results.py:155-196`), `median_estimates`, and
   X20's `ratio` / `contrast` / `ratio_contrast` / `logistic_plugin` take the min of their inputs
   at their own `make_estimate` call. An in-fit `rr` / `or` reads the same rows as its arm means,
   so the stamp gives it the marginal or stratum df directly.
5. `_average_over_folds` builds `ParameterEstimate` directly, and the stamp sets its df.

The stamp is the only setter on a fitted result. The sweep test (3.1) asserts exact values, so a
stratum builder that skips step 1 fails the test with $J-2$ in place of $J_s-2$.

**Consumers** (planning grep, corrected by review finding 9). Re-run after the merges:
`grep -rn "norm\.\(ppf\|sf\|cdf\)\|ndtr\|erfinv\|1\.96\|normal_ci\|two_sided_pvalue\|wald_statistic" src/`.

| consumer | change |
| --- | --- |
| `sensitivity/missingness.py:366` (`normal_ci(psi, std_error, alpha)`) | `wald_ci(..., df=estimate.reference_df)` |
| `sensitivity/omitted_variable.py:1217` (`norm.ppf(level)`) | `reference_quantile` with the estimate's df |
| `sensitivity/evalue.py` | every branch reads `estimate.ci` or a retargeted derived estimate that the stamp covers, so it follows automatically. Only the comments at lines 142 and 602 that name `normal_ci` change. The one-SE check in `_reject_unusable_baseline` stays |
| `variable_importance.py` | reads `estimate.pvalue`. Confirm that it computes no z of its own |
| `validation/refute.py` | `tolerance * std_error` heuristics with no quantile, so no change and no allowlist entry |
| `inference/multiplier.py:193, 301` | unchanged. The band refuses $t$ estimates |
| `validation/nuisance.py:227`, `datasets/synthetic.py:500`, `sensitivity/simulated_confounding.py:586`, `learners/screeners.py:95` (`stats.t.sf`, used for screening) | allowlisted in the source scan |

**Bootstrap label (finding 3).** Rule: an estimate's bootstrap is a diagnostic when
`not supplies_inference or reference_df is not None`. Put one helper, `bootstrap_is_diagnostic`,
in `influence.py`. Under it:

- `TMLEResult.summary` (`estimators/base.py:1448-1466`), the LTMLE summary and X20's LTMLE cluster
  bootstrap print "percentile range" with the new constant `T_REFERENCE_BOOTSTRAP_NOTE`: "a
  diagnostic; no result validates the cluster bootstrap below 40 clusters".
- `to_dict` publishes `bootstrap_sd` / `bootstrap_range_lower` / `bootstrap_range_upper`, as it
  already does for diagnostic statuses.

A test pins both outputs.

**Summary text**, as constants in `_inference_status.py`:

- `T_REFERENCE_NOTE`: "Intervals and p-values use a Student t reference with J - 2 degrees of
  freedom, because the fit reads {clusters} clusters with positive weight mass, fewer than 40
  (Nugent et al. (2024), Section 2.2). A stratum estimate uses its own cluster count. The df column
  gives each estimate's degrees of freedom. The registered few-cluster evidence uses parametric
  nuisance learners; Wang et al. (2024), Remark 3, caution against complex learners at about 20
  clusters."
- The summary table gains a `df` column only on such a fit.
- `NO_T_REFERENCE_BANDS`: "no simultaneous bands: the fit reads fewer than 40 clusters with
  positive weight mass, and it reports pointwise t intervals only."

### 2.4 Status record and the reopen route

Delete `unequal_cluster_plugin`. Narrow `few_cluster_plugin`; the registry test requires
"`F28 in docs/roadmap.md`" in the reason and "`F28 in the roadmap`" in the note.

- reason: "This fit reads fewer than 4 clusters with positive weight mass, in the fit or in one
  reported baseline stratum. Below 40 such clusters the package uses a Student t reference with
  J - 2 degrees of freedom, as Nugent et al. (2024), Section 2.2, last paragraph, recommend, and
  the package declares 2 degrees of freedom as its floor. The point estimate stands. The plug-in
  standard error of the reported curve remains as a diagnostic under plugin_std_error and
  plugin_interval, which use the normal reference. F28 in docs/roadmap.md records this floor and
  the open small-sample work."
- assessment_note: "the reported curve is a few-cluster diagnostic: no confidence interval or
  p-value is available for a fit with fewer than 4 clusters, and F28 in the roadmap is the
  condition that reopens it"
- `summary_label` ("normal-reference se"), `bootstrap_note` and `diagnostic_noun` are unchanged.
  `reopened_by="F28"`.

**New future investigation, F28. Finite-sample limits of clustered intervals** (findings 4 and 7).
The ID is unused in `git log -S` and in every in-flight plan. It follows the F27 precedent of an
owner row that states a finite-sample limit and no missing theorem.

| grid column | text |
| --- | --- |
| investigation | Finite-sample limits of clustered intervals |
| missing published result | a small-sample correction or reference for the cluster-summed TMLE curve, at few clusters, at unequal cluster sizes, and for the fold-evaluated variance at few clusters per fold. Fewer than 4 clusters is a declared floor (fewer than 2 degrees of freedom), not a missing theorem |
| current boundary | `few_cluster_plugin` below 4 positive-mass clusters. $t_{J-2}$ from 4 to 39. Fold-evaluated fits need 2 clusters per fold. The registered evidence uses parametric nuisance learners |
| details | F28 |

The F28 section contains that table, the Remark 3 caution, and the red-cell link.

### 2.5 Remaining refusals and exact messages

| request | raise | text |
| --- | --- | --- |
| `cv_evaluation=True` with `id=` and a validation fold of fewer than 2 clusters | `CapabilityError` in `_repeat_draws`, before any learner | 2.0 |
| `simultaneous_bands()` over any estimate with `reference_df` set | `CapabilityError` in `inference/multiplier.py`, after the status refusal and before the draw | "simultaneous_bands() has no joint result for an estimate with a Student t reference. The fit reads fewer than 40 clusters with positive weight mass, and no source read here gives a simultaneous band at that count. Report the pointwise intervals, which use the t reference." |
| the default band on such a fit (`TMLE` at `tmle.py:1514`, and the `LTMLE` equivalent) | none; the band is skipped | the summary prints `NO_T_REFERENCE_BANDS` |
| `ci` / `pvalue` / `std_error` below 4 clusters | `CapabilityError` through `refuse_inference` | the reason in 2.4 |
| `variable_importance` below 4 clusters | `CapabilityError` before the first fit | the same route, with the new reason |
| E-value two-arm contrast below 4 clusters | an `unavailable` row | the same route, with the new reason |

### 2.6 Identification sentence (X18 review finding 5) in `inference.md#clusters`

"The estimand is the row-weighted mean $\mu_I$ of Wang et al. (2024), Section 2, with every row of
a cluster in the analysed population. A row-level treatment keeps row-level exchangeability given
`W`. The cluster size enters only when it confounds, and then it must be a covariate. To estimate
the cluster-average mean $\mu_C$, pass `weights` equal to one over the cluster size."

### 2.7 Why these defaults

| choice | source and reason | rejected alternative |
| --- | --- | --- |
| $J-2$ df | Nugent et al. (2024), Section 2.2, and Benitez et al. (2023), 3.1.2 and 3.2.1, for cluster-randomized trials, which compare two groups of clusters (Hayes and Moulton's pooled two-sample $t$). A `cleverly` arm mean, or a row-level-treatment ATE, is a one-sample mean of $J$ cluster sums, so $J-2$ is conservative by one df there. It is uniform and stated by a source | $J-1$: the one-sample classical df, which `ltmle` 1.3-0 uses (`GetCI`). It is valid and less conservative. The package keeps the sources' $J-2$. $m-5$ (Wang Section 5.1) counts parametric covariates |
| threshold 40 | Nugent et al. (2024) give the only explicit threshold read. It keeps the normal intervals of the registered 200-cluster study bit-identical | every cluster count (Benitez): it would move `clustered-tmle` and RM36's clustered band cells with no source-stated gain |
| floor 4 | df $\ge 2$. $t_1$ has no finite mean. Study B measures $J=4$ | 3 ($t_1$, quantile 12.7) |
| min df for a derived estimate | the Welch-Satterthwaite df of a combination is never below its smallest input df. A same-fit contrast reads the same $J$ sums, so the min equals $J-2$ there | the union count of clusters read |
| centred fold variance (2.0) | measured calibration on both laws | the factor rule, which over-covers when the cluster effect is residual |

---

## 3. Evidence

### 3.1 Fast-tier tests (new)

`tests/unit/test_fold_evaluated_cluster_variance.py` (commit 1, finding 1):

| class | claim | nonzero witness | mutation control (must fail) |
| --- | --- | --- | --- |
| `TestTheFoldEvaluatedClusterVariance` | on a fixed table (12 clusters, 3 folds of 4) with a curve whose plug-in part is centred per fold, `cross_validated_variance(..., cluster)` equals $V^{-2}\sum_v J_v\,\mathrm{var}(S_{vj},\mathrm{ddof}=1)/n_v^2$ by hand | the new value exceeds the old uncentred rule by more than 20% on this table, and the gap shrinks as $(J_v-1)/J_v$ when the folds hold more clusters (two tables) | restore the uncentred sum |
| `TestTheRowBranchIsUnchanged` | `cluster=None` is bit-identical to the pre-fix arithmetic on three fixed curves (constants pinned from `6a55f038`) | | |
| `TestOneClusterFoldsAreRefused` | `cv_evaluation=True` with `id=`: J = 6 and V = 6, J = 4 and V = 5, and a supplied plan with one single-cluster fold. Each raises `CapabilityError` with the 2.0 text before any learner (a counting learner records 0 fits). J = 6 and V = 3 fits | | drop the check: the bare `ValueError` returns, and the test fails on the type |
| `TestTheFitVarianceCalibrates` | the cluster-level-covariate law at J = 40, V = 10, 60 seeded fits (cheap logistic). The mean fold-evaluated SE over the empirical SD lies in (0.85, 1.20). Seeds are fixed, and the margin is set from the probe's 1.018 | the old rule reads below 0.92 on the same fits (asserted) | the restored old rule fails the lower bound |

`tests/unit/test_cluster_ratio_variance.py` (unequal sizes):

| class | claim | nonzero witness | mutation control (must fail) |
| --- | --- | --- | --- |
| `TestTheClusterSumIsTheRatioDeltaMethod` | on a fixed table of 6 clusters with sizes 1 to 6 and $D=\phi-\bar\phi$, `influence_variance` equals $J\,\mathrm{var}(A_j-N_j\hat\psi)/n^2$ and equals the transcribed `ltmle` `HouseholdIC` rule (cite `R/ltmle.R` 1025-1032) | it differs by more than 10% from the cluster-mean rule (`tmle` 2.1.1, `tmle3`, `ife`) and from the uncentred rule $J\,\mathrm{var}(A_j)/n^2$. At equal sizes all four agree to 1e-12 | patch `cluster_module.cluster_sums` to cluster means |
| `TestTheFitCurveCarriesTheSizeTerm` | in-sample `TMLE`, stacked `TMLE` and cross-fitted `DRTMLE` on the informative law, J = 60, seed 20261010: `std_error**2` equals the hand variance from an **independently recomputed** curve $H(Y-Q^*)+Q^*(1,W)-\hat\psi$ built from the stored targeted predictions | the $N_j\hat\psi$ share of $\mathrm{var}(S_j)$ is above 5% on this law | the builder patched to add `psi` back |
| `TestTheRowWeightedFitTargetsTheIndividualAverage` | informative law, J = 400, seed 20261011, in-sample `TMLE` with the exact propensity, target **`ate`**: $|\hat\psi-\mathrm{ATE}_I| < 3\,\mathrm{se}$ and $|\hat\psi-\mathrm{ATE}_C| > 6\,\mathrm{se}$. The design separation is about $11\,\mathrm{se}$ (finding 11), so the 6-se bar leaves about 5 se of slack. With `weights=1/N_j` the two inequalities reverse | the truths differ by design | weights mutated to ones: the $\mu_C$ assertion fails |
| `TestUnequalSizesKeepTheInterval` | cross-fitted fits at unequal rows, unequal mass, unequal sizes within a stratum, `cv_evaluation=True`, fold targeting, `repeats=2`, and `DRTMLE` all take `influence_curve`, and `ci` answers | | restore the old size branch |

`tests/unit/test_few_cluster_reference.py` (the $t$ reference):

| class | claim | witness or control |
| --- | --- | --- |
| `TestTheReferenceQuantile` | at J = 12: `ci == psi ± t.ppf(0.975, 10)*se` exactly, the p-value is $2\,t_{10}.\mathrm{sf}(|z|)$, a ratio is exponentiated from the log scale, `plugin_interval == ci`, and `to_dict()["reference_df"] == 10` | the width ratio is 2.2281/1.9600. Mutations to df $J-1$ and to the normal reference fail |
| `TestTheBoundaries` | J = 39 gives df 37. J = 40 gives `None`, with `ci` bit-identical to `wald_ci(df=None)`. J = 4 gives df 2. J = 3 gives `few_cluster_plugin` | mutations `<` to `<=` at 40 and at 4 fail |
| `TestThePositiveMassCount` | two zero-weight clusters do not count | counting all labels fails |
| `TestTheStratumCount` | $J_s=8$ with $J=44$: the strata get 6 and the marginal gets `None`. $J_s=12, 20$ with $J=32$: 10, 18 and marginal 30 | the stratum mapping dropped: fails on the exact value |
| `TestAFewClusterStratumDoesNotCrash` | one stratum at $J_s=3$ and others at 10: `few_cluster_plugin`, no exception, every `reference_df is None`, normal `plugin_interval` | computing the df before the status check fails |
| `TestDerivedEstimatesTakeTheMinimum` | `smooth_contrast` of df 6 and 9 gives 6; of `None` and 6 gives 6. Also `rr` / `or`, `median_estimates`, and X20 `ratio`, `contrast`, `ratio_contrast`, `logistic_plugin` | a max rule fails |
| `TestEveryEstimateCarriesItsReference` | sweep every target kind a clustered `TMLE` / `DRTMLE` / `LTMLE` fit reports at J = 12 (the capability sweep's kind list), plus `retarget`, the truncation curve and `CVTargeting`. Assert the **exact** df of every estimate | |
| `TestBandsRefuseTheTReference` | the default band is skipped and the summary prints its line. An explicit `simultaneous_bands()` raises with the exact text | |
| `TestTheBootstrapIsADiagnosticBelow40` | J = 12 with `n_bootstrap=20`: the summary prints "percentile range" with `T_REFERENCE_BOOTSTRAP_NOTE`, and `to_dict` publishes the `bootstrap_range_*` keys. At J = 40 the output keeps "percentile CI" | the helper patched to read the status only fails |
| `TestTheConsumersReadTheReference` | at J = 12, the missingness tilt interval, the omitted-variable limits, `WaldTest` (X20) and the `variable_importance` p-values use $t_{10}$ | each consumer patched to `df=None` fails |
| `TestNoSecondNormalQuantile` | an AST scan of `src/cleverly` finds `norm.ppf/sf/cdf`, `special.ndtr/ndtri`, `erfinv`, `NormalDist` and a `1.96` literal only in `inference/delta.py` and the allowlist of 2.3 | a stray call in a temporary copy fails |

The shared law module `tests/studies/clustered_unequal_laws.py` holds the informative and
cluster-level-covariate laws and their truths. Both studies list it in their `modules`.

### 3.2 Existing tests to rewrite

- `tests/unit/test_cluster_status.py`: the module docstring; the RM20 unequal probe becomes a
  control that keeps its interval; the thresholds move to 4; mutations of the new rule.
- `tests/unit/test_longitudinal_cluster_status.py`: 39 clusters now give $t_{37}$, and 3 give the
  status.
- `tests/unit/test_inference_status_registry.py` and `tests/unit/_inference_status_support.py`
  (`ROUTES`).
- `tests/unit/test_simulation_summary.py`: the status names.
- `tests/unit/test_clustered_tmle_method_study.py`: text only.
- the doctests in `inference/cluster.py`.
- any test that pins `cross_validated_variance` with clusters (grep in checklist step 3).

### 3.3 Study A: `clustered-unequal-cvtmle` (gated)

| item | declaration |
| --- | --- |
| subject | stacked point-treatment CV-TMLE with `id=`. Five grouped folds from `random_partition`, `random_state=0` (the `clustered-tmle` convention; coverage is conditional on the split law). Outcome learner `LogisticRegression(C=1e6)`; exact propensity (`OracleTreatment`); `g_bounds` as in `clustered-tmle` |
| law | the `clustered_dgp(family="binomial")` mean and propensity, plus size terms. $N_j \sim$ Uniform$\{2,\dots,18\}$ (mean 10; finite support = Assumption 1(b)). $s(N)=(N-10)/\sqrt{24}$, and the logit adds $\delta\,s(N)+\gamma\,a\,s(N)$. $N$ does not enter the propensity |
| scenarios | `unequal_noninformative` ($\delta=\gamma=0$, so $\mu_I=\mu_C$). `unequal_informative` ($\delta=0.5$, $\gamma$ from the pilot rule). `unequal_informative_cluster_average` (the same draws, `weights=1/N_j`, truth $\mu_C$) |
| truths | an exact sum over $N$ and Gauss-Hermite tensor quadrature over the latent law of `clustered_dgp`. The implementer confirms that the three latents are independent. A unit test pins quadrature orders 40 and 60 agreeing to 1e-10 |
| pilot rule (declared before the run) | $\gamma$ is the smallest of $\{0.5,1,1.5,2\}$ with $|\mathrm{ATE}_I-\mathrm{ATE}_C| \ge 8\times$ the pilot empirical SD of the stacked ATE (200 draws, seed 20261012, J = 200). Record the pilot, seed and value in the law docstring. **If no value reaches 8 SD: stop and redesign the law before any registered run** (finding 11) |
| size | J = 200 clusters per draw, about 2,000 rows. `StudyRecord.n=2000` is nominal, and rows publish the realized `n` through `primary_rows(n=...)` (R4) |
| estimands, primary | `ey0`, `ey1`, `ate`; 800 replications per scenario |
| reference | none, so the equivalence artifact is empty. The survey in 2.1 is added to `method-benchmarking.md` |
| property `clustered_inference` (existing family, R = 2,400 each, `unequal_informative`) | three pairs: (`cluster_robust`, `iid_control`) on the stacked fit; (`cluster_robust_fold_evaluated`, `iid_control_fold_evaluated`) with `cv_evaluation=True`; (`cluster_robust_drtmle`, `iid_control_drtmle`) on cross-fitted `DRTMLE` (reduced learners as in the canonical DR-TMLE study; confirm). Rules: `_paired_cell_verdicts` |
| property `clustered_inference`, **fold-variance cell** (finding 1) | the pair (`cluster_robust_fold_evaluated_cluster_covariate`, `iid_control_fold_evaluated_cluster_covariate`) on the cluster-level-covariate law (`W1` shared within a cluster, 30 rows per cluster, logistic nuisances, J = 40, V = 10, the review probe law), R = 2,400, gated with the same rules. This is the shipped defect's configuration. The table in 2.0 predicts the new rule's SE/SD at about 1.02 |
| property `estimand_weighting` (new family, gated) | `individual_average`: the stacked ATE interval against $\mu_I$, with the coverage floor 0.90 (99% lower bound). `cluster_average_truth` (control): the same intervals against $\mu_C$, with the 99% upper bound below 0.50. `cluster_average_weights`: the `1/N` fit against $\mu_C$, floor 0.90. `individual_average_truth` (control): that fit against $\mu_I$, upper bound below 0.50 |
| property `cluster_aggregation_rule` (new, reported only, as the fold-policy family) | `cluster_sum` and `cluster_mean` SE ratios on the same curves |
| margins | `Margins()` defaults |
| budget | measured 0.054 s per stacked fit at J = 200. About 2,400 primary and 8 × 2,400 property fits: under 1 CPU-hour |
| red-cell policy (declared now, finding 4) | gated. If the first full run is red: stop and look for a defect. If one is found, fix it and regenerate. If none is found, re-declare `reporting` **before** any re-run, with owner **F28** under the owner text below. Never move a margin or a budget |

### 3.4 Study B: `clustered-few-cluster-tmle` (reporting, declared before the run)

| item | declaration |
| --- | --- |
| primary | in-sample `LTMLE` with one treatment node and `id=`, scenario `few_unequal_informative_j20` (Study A's informative law at J = 20), 1,000 replications. Reference: R `ltmle` 1.3-0 with `id=`, `variance.method="ic"`, a numeric `gform` holding the exact propensity, `gbounds=c(1e-8,1)`, and a main-terms `Qform` (the `tests/canonical/ltmle/run_study.R` conventions plus `id`). Estimand names follow `canonical_ltmle`. Point and SE pair exactly (`HouseholdIC`). The interval legs differ by a declared convention: $t_{J-2}$ here against `ltmle`'s $t_{J-1}$, so this package's coverage is never lower |
| property `few_cluster_reference` (new family) | fits: `tmle_crossfit` (5 folds; 4 at J = 4), `tmle_cv_evaluation` (V = 2 at J = 4, V = 5 otherwise, so every fold holds at least 2 clusters), `tmle_in_sample`, `drtmle_crossfit`, `ltmle_in_sample`. Crossed with J ∈ {4, 10, 20, 30} and sizes ∈ {`equal10` = `clustered_dgp(10, "binomial")`, `unequal_informative`}: 40 positive cells, target `ate` |
| pairing and seeds (finding 11) | the five fits of one (J, sizes) cell share each draw. The draw seed is `stream_seed(record, "few_cluster", f"{sizes}/J{J}", replicate)`. Declare these labels in `declared_cells()`; they are disjoint from Study A's labels |
| arms (one fit gives all three) | `t_reference` (positive): the 99% exact coverage lower bound is at least 0.90, and the bias lies within 0.25 empirical SD. `iid_t_control` (control): the same point estimate with the i.i.d. row SE and the same $t$ quantile must have an SE-ratio upper bound below 0.80. `normal_reference` (reported only): the cluster-robust SE with the normal quantile. Every cell also **reports** its SE ratio with its interval and its over-coverage against the 0.99 ceiling. At $t_2$ excess width is as likely as under-coverage |
| failures (finding 11) | a fit that raises or returns a non-finite estimate (for example a separated logistic outcome fit on 3 training clusters) counts as a failed replication. The study publishes the count in `failed_replicates` and never drops one silently. The framework's rule then applies: a missing replication is a schema failure. If a smoke run shows failures at J = 4, declare before the full run either `C=1e6` → `C=1e4`, or an `equal10`-only J = 4 cell. Choose before the full run and never after it |
| replications | 4,000 per cell. The coverage MC SD is 0.0034 at 0.95, and the 99% Clopper-Pearson half-width is about 0.009 |
| critical values | `control_row(critical=t.ppf(0.975, J-2))` per cell, and `norm.ppf` for `normal_reference` |
| budget | 160,000 fits at 0.012 s to about 0.2 s, plus R `ltmle` at 1,000 × about 0.3 s. About 3.5 CPU-hours, or 15 to 25 minutes on 16 cores. The Python and R phases run one after the other |
| reporting policy | `publication_policy="reporting"`. Cells **may read red**; the cells measure the result. Every red verdict is published and owned by **F28**. The owner row goes into the red-cell owners table only if a red row exists, because the ledger test also refuses an owner with no red row. No margin, budget, law or learner changes after any result is seen |

Red-cell owner row text, declared now for either study:
`F28` | "finite-sample limits of clustered intervals: the listed few-cluster, unequal-size or
fold-evaluated cells of `clustered-few-cluster-tmle` and `clustered-unequal-cvtmle`" |
"a published small-sample correction or reference for the cluster-summed TMLE curve, and a
registered study whose listed cells pass their existing margins at their existing budgets. A cell
at J = 4 can also close with a recorded finite-sample reading, as the RM18 owners do".

### 3.5 Run order and cost

1. Smoke both studies, disposable, at 20 replications per cell.
2. Run Study A, then Study B, once and last. Start only after every source change is final and
   the fast suite passes. Do not run the fast suite beside a regeneration.

The total is about 4.5 CPU-hours. `ParameterEstimate` gains a field. If any study cache pickles
results, bump its cache generation before the runs (memory: the cache-generation bump trap).

---

## 4. Ordered checklist

1. [ ] Wait for X8 to merge. Run `git fetch && git merge origin/main` into `agent/beta-x24`
   (memory: merge main first). Check that `cleverly.__file__` is under this worktree.
2. [ ] **Commit 1 (tier-a defect, 2.0).** Write the hash-verified backup first. Then:
   - fix the cluster branch of `cross_validated_variance` and update its docstring and the
     `_average_over_folds` docstring;
   - add the refusal in `_repeat_draws`;
   - add `tests/unit/test_fold_evaluated_cluster_variance.py` and prove its mutations one at a time;
   - update the `cv-tmle.md` sentence on the fold-evaluated variance.

   Run the fast suite, ruff and mypy, then commit: "Centre the fold-evaluated cluster variance
   within each fold".
3. [ ] Re-run the planning greps after the merge:
   - `unequal_cluster_plugin`, `few_cluster_plugin`, `FEW_CLUSTER_THRESHOLD`, `X24`;
   - `normal_ci`, `norm.`, `two_sided_pvalue`, `wald_statistic`;
   - `make_estimate(`, `ParameterEstimate(`, `_stratum_estimates`;
   - `cv_evaluation` under `tests/studies/` with `id`, and every test that pins
     `cross_validated_variance` with clusters.

   Update 2.3's builder and consumer lists with what X20 and X8 added.
4. [ ] `inference/delta.py`: add `reference_quantile` and `wald_ci`, and add the df to the p-value
   or `wald_statistic` path. Update `cleverly.inference.__init__`.
5. [ ] `influence.py`: the `reference_df` field, `make_estimate`, the interval and p-value bodies,
   `to_dict`, `__repr__`, `bootstrap_is_diagnostic`, and `median_estimates`. Apply the min rule in
   `results.py` `smooth_contrast` and in the X20 derived builders. Make `WaldTest` read the df.
6. [ ] `_inference_status.py`: delete `unequal_cluster_plugin` and narrow `few_cluster_plugin`
   (the 2.4 texts). Add `MINIMUM_INTERVAL_CLUSTERS`, `T_REFERENCE_NOTE`, `NO_T_REFERENCE_BANDS`
   and `T_REFERENCE_BOOTSTRAP_NOTE`.
7. [ ] `inference/cluster.py`: rewrite `cluster_inference_status`, add `cluster_reference_df`, and
   update the docstrings and doctests.
8. [ ] `tmle.py`:
   - the hook;
   - the stratum mapping returned by `_stratum_estimates`;
   - the stamp-time df under an inferential status only, including `CVTargeting.stamped`;
   - the default-band skip.

   Also update the `drtmle.py` docstrings. In `longitudinal/estimator.py`, update the builders,
   the replay comparison and the band skip. Update the summaries in `estimators/base.py` and the
   longitudinal summary: the `df` column, the notes and the bootstrap label.
9. [ ] Add the `multiplier.py` refusal. Update the `sensitivity/` consumers, the evalue comments,
   and confirm `variable_importance.py`.
10. [ ] Add the tests of 3.1 and rewrite those of 3.2. For every mutation proof, write a
    hash-verified backup first and run one mutation process at a time in this worktree.
11. [ ] Commit the X24 code: "Report clustered intervals at unequal sizes and on a t reference
    below 40 clusters".
12. [ ] Write the law module, the Study A and B modules, the `StudyRecord`s and the
    `descriptions.py` keys. Add verdict functions for the two new families. Reuse the `ltmle` R
    runner and Dockerfile in a new artifact directory. Run the $\gamma$ pilot and record it
    before the full run. Bump any cache generation.
13. [ ] Run `ruff format` and `ruff check` over the whole tree, mypy, and the fast suite.
14. [ ] Docs (D6):
    - `inference.md#clusters`:
      - the status table: drop the unequal row and narrow the few row;
      - a new table of where `reference_df` is set;
      - the 2.6 sentence;
      - the comparator table of 2.1;
      - the fold-evaluated variance;
      - the Remark 3 statement that the few-cluster evidence uses parametric nuisances;
      - line 225: "known over-refusal" becomes "known conservative reference".
    - `cv-tmle.md` grouped folds:
      - the four-condition row "equal cluster sizes and mass" becomes "a bounded random cluster
        size";
      - the few-cluster table and paragraph, with the parametric-learner statement;
      - the line-19 pointer;
      - the fold-evaluated variance and the refusal.
    - `scope-and-refusals.md` rows 63 and 64, and the new `cv_evaluation` refusal row.
    - `longitudinal-tmle.md` line 316.
    - `validation-methods.md` lines 1539, 1989 and 2016.
    - `point-treatment-tmle.md`, the weights, strata and clusters section.
    - `user-guide/data-design.md` line 44, and `results-assessment.md` lines 79-80 and 108.
    - `workflow.md` line 158.
    - `references.md`: the comparator aggregation audit with the 2.1 locators, and Wang Section
      5.1 and Remark 3.
    - `method-benchmarking.md`: the cluster comparator survey.
    - `architecture-invariants.md`:
      - every interval reads `reference_df` through `wald_ci`;
      - the stamp computes it only under an inferential status;
      - a future fold-evaluated stratum report must carry its stratum row set into
        `_average_over_folds` (finding 9).
    - The verdict page (g) row: verdict "shipped", owning row `[clusters](inference.md#clusters)`,
      the two contract refinements of finding 8, and the page's "ships now" sentence.
    - The study pages for A and B, `evidence.md`, `validation-grid.md`, and the technical-reference
      `index.md`.
    - `docs/examples/cross-fitting.ipynb`:
      - rewrite cell 22 (finding 10). The interval of 4 to 39 teams uses $t_{J-2}$, an interval
        needs at least 4 teams, unequal team sizes are supported, and a fold-evaluated fit needs
        2 teams per fold;
      - confirm that Step 8's 4-team fit does not set `cv_evaluation`;
      - re-execute the notebook, compare its outputs, and verify the gated stamp (memory: the
        nbconvert traps).
15. [ ] Roadmap:
    - delete the X24 grid row and the X24 section;
    - in the F22 grid row and section, remove the point-treatment boundary text and the "moved to
      X24" pointer, so F22 keeps C-TMLE only;
    - in the X25 section, change "inherits the rules of X24, so it cannot ship before X24" to
      "inherits the unequal-size, few-cluster and fold-variance rules of
      [clusters](technical-reference/inference.md#clusters)";
    - add the F28 grid row and section (2.4);
    - grep every `#x24-` anchor and every "X24" outside code comments.
16. [ ] Run `python -m tests.prose`, judge each finding, run `--update`, and record the `accepted:`
    reasons. Run `nox -s docs`.
17. [ ] Smoke both studies. Then run full Study A, then Study B, serially on all cores with nothing
    else running. Commit the artifacts as LF (the autocrlf trap) and verify the hashes.
18. [ ] Red-cell ledger: add the F28 owner row (3.4 text) only if a red row exists. Run
    `python -m tests.studies.evidence.document`, the fast suite again, and `nox -s docs`.
19. [ ] Open the PR per `docs/development/pull-requests.md`. Lead with the tier-a fix. List both
    studies and their regeneration commands, and record the contract refinements (finding 8).

---

## 5. Risks and open questions (with decisions)

- **R1. A forgotten estimate builder.** Resolved by finding 2: the stamp computes the df from the
  recorded row sets only, and the sweep test asserts exact values.
- **R2. In-flight merges add builders and consumers:** X20 (`ratio`, `contrast`, `ratio_contrast`,
  `logistic_plugin`, `WaldTest`, the LTMLE cluster bootstrap), X8 (stratified targets), and the
  X23 / F4 / F20 DR-TMLE missing-data paths with `id=`. Checklist step 3 re-greps them, and the
  sweep test covers every `make_estimate` site.
- **R3. The study framework's normal map** is a declaration screen only (verified). Study B passes
  its $t$ critical values to `control_row`.
- **R4. Random row count per draw.** If a check requires each row's `n` to equal
  `StudyRecord.n`, record the nominal 2,000 and declare the realized count as a configuration
  fact. Never fix the row total.
- **R5. Study B may read red.** The floor stays 4, and the policy is declared now: `reporting`,
  owner F28, and no re-run to buy a pass.
- **R6. `plugin_interval` follows the reference.** It shares a body with `ci`, and the studies
  read it. Accepted as a contract refinement (finding 8).
- **R7. Comparator parity at unequal sizes.** Only `ltmle` matches, and it does not cross-fit.
  Study B pairs it in sample. Study A records the survey, and the cluster-mean rule is a reported
  arm and a mutation control.
- **R8. Bounded cluster size is not checked**, because no source states a number. The summary
  prints the size range, and the docs state the condition.
- **R9. One status per fit.** A stratum with $J_s<4$ withholds every interval. F28 records it.
- **R10. Discontinuity at 40.** The $t_{38}$ quantile is 2.024, against 1.960 at 40 clusters. This
  is the source's rule.
- **R11. The notebook.** Rewrite cell 22 and re-execute (checklist step 14).
- **R12. The fold-variance fix and the equal-size study.** `clustered-tmle` is stacked and does not
  read `cross_validated_variance`, so it does not move. If the step-3 grep finds a clustered
  fold-evaluated study, regenerate it in this PR.
- **R13. Generality of the centred rule.** It was measured on two laws (2.0) and is gated in
  Study A on the defect's configuration. If that cell reads red, the Study A red-cell policy
  applies. The planner found no source for a clustered fold-evaluated variance. The rule is the
  cluster analogue of `influence_variance` applied within each fold, and the docstring states
  that argument.

---

## Review disposition

| finding | disposition | where |
| --- | --- | --- |
| 1 critical, `cv_evaluation` loses one cluster per fold | adopted, per the orchestrator: fixed in commit 1, with no fallback. The fix is **the centred rule**, not the factor rule. Probes on both laws show the factor rule over-covers (1.15 at J = 40 and 1.57 at J = 12 on `clustered_dgp`), while the centred rule reads 0.95 to 1.08 everywhere. One-cluster folds are refused with `CapabilityError`. The plan adds a witness, a mutation, a gated Study A cell and a Study B fit | 1.1, 2.0, 3.1, 3.3, 3.4, checklist step 2 |
| 2 df plumbing | adopted: builders record row sets; the stamp computes the df only under `influence_curve`; exact-value sweep; a $J_s=3$ test; LTMLE passes `None` | 2.3, 3.1 |
| 3 bootstrap label | adopted with the cheaper label route: `bootstrap_is_diagnostic`, the note constant, and a test | 2.3, 3.1 |
| 4 Study A owner | adopted: F28 widened to the finite-sample limits of clustered intervals, with the owner text written now | 2.4, 3.3, 3.4 |
| 5 Remark 3 | adopted: both sentences quoted, the parametric-learner statement added to the docs and the summary note, Section 5.1 locator | 1.2, 2.3, checklist step 14 |
| 6 X20 API | adopted: the df goes on X20's statistic path, `WaldTest` reads it, and the X20 builders take the min | 2.3, 3.1 |
| 7 df rationale | adopted: keep $J-2$; $J-1$ is described as the classical one-sample df that `ltmle` uses | 1.2, 2.7 |
| 8 contract departures | adopted: recorded in the PR body and on the verdict page | 1.2, checklist steps 14 and 19 |
| 9 consumer audit | adopted: evalue needs comments only, `refute.py` needs no change, the scan is widened, the strata table corrected, and an invariant sentence added | 1.1, 2.3, 3.1, checklist step 14 |
| 10 notebook | adopted: cell 22 is rewritten, and Step 8 is checked for `cv_evaluation` | checklist step 14 |
| 11 study details | adopted: the pilot fallback; the `ate` target with seed and margin (the bar is 6 se rather than 8, to keep slack); shared draws with declared `stream_seed` labels; failure counting with a pre-run choice; SE ratio and over-coverage reported; "may read red"; the cache-generation bump | 3.1, 3.3, 3.4, 3.5 |
| review decisions table | adopted in full (floor 4, band, `plugin_interval`, F28 as a future investigation with a declared floor, Remark 3 locator, R-items) | throughout |

No finding is rejected. One review suggestion is refined by measurement: finding 1 listed the
factor rule first. It is rejected in favour of the review's second option, centring, which the
probes show is calibrated on both laws.

---

## Orchestrator decision (2026-10-03, before any registered run): Study A law, option (a)

The declared pilot of 3.3 failed: no gamma in {0.5, 1, 1.5, 2} at delta = 0.5 reached 8 pilot SDs
(0.80, 0.52, 0.20, 0.11; `_x24_gamma_pilot.log`). The arm-by-latent coefficient 8 of
`clustered_dgp(binomial)` blurs arm 1 and dominates the SD. More generally, a size-driven gap and
the between-cluster SD both scale with the size effect, so gap/SD levels off near
sqrt(J) x const: 8 SD at J = 200 is near the ceiling for any size-informative law (probes in
`_x24_redesign_probe.log`, binary peak 6.4 SD, Gaussian 7.6 SD at gamma = 4).

Decision:
- Keep the binary outcome. The law keeps the `clustered_dgp(binomial)` propensity and main terms,
  drops the arm-by-latent effect modifier (coefficient 0 in place of 8), and sets delta = 1,
  gamma = -3. The cluster correlation of the curve then comes from the size-by-arm term and the
  shared latent: the IID-control SE ratio reads 0.59 in the probe (ceiling 0.80).
- Required separation: 4 pilot SDs (was 8). The `*_truth` controls need a 99% upper coverage bound
  below 0.50, which a separation of about 2.5 SD already gives; 4 keeps margin.
- Pilot record (declared rule, 200 draws, stream seeded from 20261012, J = 200, stacked ATE):
  delta = 1, gamma = -3: gap -0.2480, SD 0.0386, 6.42 SD; robust SE/SD 1.012, IID SE/SD 0.593,
  bias/SD +0.059. Alternatives measured: (1, -2) 5.69, (1, -4) 6.44 (bias/SD -0.13), (1.5, -2) 5.52.
- J stays 200 for Study A. Study B uses the same law (its unequal_informative cells).

## Implementer pre-run declaration (2026-10-03, before any registered run): Study B grid

Smoke (20 replications) and a failure probe (400 draws per size law at J = 4; 300 at J = 6 and
J = 10; `_x24_failrate.log`, `_x24_smoke_B.log`) found that at J = 4 between 0.25% and 9% of fits
cannot run on the draw itself (LTMLE: the outcome does not vary among one plan's followers;
fold-evaluated and cross-fitted TMLE: a training complement holds no outcome of one class). The
plan's two pre-declared remedies (C = 1e4, or an equal10-only J = 4 cell) do not repair a
degenerate draw, and the framework refuses a cell that lost a replication. Declared: the
`few_cluster_reference` grid is J in {10, 20, 30}; J = 10 showed no failure in 3,000 fits. The
floor of 4 stays a declared floor; F28 records that 4 to 9 clusters are unmeasured. Also: the
fold-variance pair of Study A targets `ey1` (pre-run probe of 60 fits: ey1 IID SE/SD 0.39 against
robust 1.14; for the ATE the IID control reads 0.96, so the pair could not discriminate).

## Orchestrator decision (2026-10-03, before any registered run): interval floor at 10

Acknowledged: the Study A law (option a), the fold-variance pair on ey1, and dropping J = 4 from the
Study B grid. The package does not ship an interval that no registered study measures, so the
inferential floor rises to the smallest measured count: `MINIMUM_INTERVAL_CLUSTERS = 10`. A fit
with 10 to 39 positive-mass clusters (in the fit and in each reported stratum) reports t(J - 2);
a fit with 4 to 9 takes `few_cluster_plugin`, whose reason names F28 as the owner of 4 to 9
clusters; below 4 is unchanged (`few_cluster_plugin`). Tests pin the exact status at 9 and the df
8 at 10; docs, the F28 section and grid row, the verdict page and the Study B declaration follow.

## Orchestrator decision (2026-10-03, before any registered run): fold-evaluated df

Adopted from the implementation review, finding 4: a fold-evaluated clustered estimate (the
`cv_evaluation=True` headline and every `CVTargeting.fold_evaluated` report) takes
`reference_df = min(J - 2, J - V)` below 40 clusters. The centred fold variance estimates one mean
per validation fold, so it has J - V degrees of freedom, the pooled within-group count (a
standard step). The review's probe (covariate law, 1,500 draws, ey1): at J = 10, V = 5, t(J-2)
covered 0.935 and t(J-V) 0.955; at J = 30, V = 10 the two agree. Stratum estimates are not
fold-evaluated (strata refuse cv_evaluation), so the per-stratum analogue min(J_s - 2, J_s - V)
applies only if that refusal is lifted. Study B's `tmle_cv_evaluation` t_reference cells measure
the rule (V = 5: df 5, 15, 25), and a reported arm `t_j_minus_2_reference` keeps J - 2 on the same
fits. Also adopted: the one-cluster-fold refusal covers `targeting_scheme="fold"`; the summary
notes are worded per estimate.

## Red-cell route applied to Study A (2026-10-03, after the first full run, before the re-run)

First full run: two gated red cells. (1) `clustered_inference` DR-TMLE pair: SE ratio 5.37
(0.97 to 18.8) from 2 of 2,400 fits whose curves reached 4.7e5 (replicate 718: SE 409). Defect in
the study declaration: the DR-TMLE fits used the exact-propensity bounds (1e-9, 1 - 1e-9) with a
fitted reduced treatment regression; fixed to the canonical DR-TMLE study's bound convention for
a fitted treatment regression, `G_BOUNDS = (0.01, 0.99)` (also in Study B, before its run). The
true propensity reaches 0.01 or 0.99 only at about 6.8 SD of its logit (post-run review L1).
(2) the fold-evaluated pair on the cluster-level covariate law (J = 40, V = 10, ey1): coverage
0.9325 (0.918 to 0.945) against the 0.92 calibration floor, SE ratio 0.981 (0.945 to 1.019)
inside its band. No package defect found: at 40 clusters the declared rule keeps the normal
reference, while that variance has J - V = 30 degrees of freedom (the review's finding-4 logic
would give t_30 there; the orchestrator's min(J - 2, J - V) was applied only below 40, as the
J - 2 rule is). Per the declared route the record switches to `reporting` with owner F28 before
the one re-run; nothing else changes. ORCHESTRATOR: if you want the J - V reference applied to
fold-evaluated estimates at 40 clusters or more, that is a rule change for a later item (F28).

## Orchestrator decision (2026-10-03, before the Study B re-run): LTMLE floor 20

Study A: the DR-TMLE bounds fix before the re-run stands; the fold-evaluated 40-cluster pair stays
red under F28, and the df rule does not change (that would buy a pass after a verdict). F28's
closing condition for it: "a fold-evaluated df rule t(min(J - 2, J - V)) at 40+ clusters with its
own registered study passes". Study B: the first full run lost 1 in-sample LTMLE fit in 4,000 at
J = 10 in each size law, and the summary refused before any verdict. Option (a), a pre-verdict
change: the J = 10 in-sample LTMLE cells leave the grid (Study B: 90 cells). Since no study then
measures in-sample clustered LTMLE at 10 to 19 clusters, the longitudinal inferential floor rises
to `MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS = 20`: an LTMLE fit below 20 positive-mass clusters takes
`few_cluster_plugin`; TMLE and DR-TMLE keep 10. Tests pin the status at 19 and df 18 at 20. The
declaration is committed before the one re-run of Study B.
