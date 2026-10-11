# X24 plan review

Reviewer pass on `X24-plan.md` (clustered intervals at unequal cluster sizes and at few clusters).
Worktree read: `cleverly-tmle-beta-x24` at `6a55f038`. Sources read: `_x24_src/` (ltmle 1.3-0,
tmle 2.1.1, tmle3 `ed72f8a`), `_x18_wang.txt` and `_x18_wang.html` (PMC11795269),
`docs/references.md` (Nugent 2024 and Benitez 2023 entries), `_x18_final_step.patch` (the X24
roadmap contract), `X18-plan.md` (g), and `X18-plan-review.md` finding 5.

Probes written by this review (plans dir, never commit): `_x24_review_cvprobe.py`,
`_x24_review_cvprobe2.py`, `_x24_review_cvprobe3.py`. They were run with the worktree venv and
`PYTHONPATH=<worktree>/src`, and `cleverly.__file__` was checked to point at the worktree.

Verdict: **the plan is sound on unequal sizes and on the t reference, and it needs changes before
implementation.** Finding 1 is a shipped variance defect that the few-cluster lift would make much
worse. Findings 2 and 3 are design defects in the df plumbing and the bootstrap label.

---

## Verified claims (no change needed)

| claim | evidence | result |
| --- | --- | --- |
| in-sample and stacked variance is the ratio delta-method variance at unequal sizes | `influence_variance` = `n_c * var(S, ddof=1) / n**2` (`inference/cluster.py:131-153`). With $D_i=\phi_i-\hat\psi$, $S_j=A_j-N_j\hat\psi$. Linearize $\bar A/\bar N$ at $\mu_I$: $\hat\psi-\mu_I\approx (J\bar N)^{-1}\sum_j(A_j-N_j\mu_I)$, so the variance is $J\,\mathrm{var}(S)/n^2$ | correct |
| the $-N_j\psi$ term vanishes at equal sizes | at $N_j\equiv N$, $S_j=A_j-N\hat\psi$ shifts every sum by one constant, and `ddof=1` centering removes it | correct, so the equal-size study is blind to it, and the 3.1 witness is needed |
| stratum curves are right at unequal sizes | `_stratum_estimates` (`tmle.py:4069-4135`) embeds the within-stratum curve times `n / n_s` and sums by the full cluster vector. That is the delta method for the stratum ratio with $M_j$ = the stratum rows of cluster $j$ | correct |
| `ltmle` 1.3-0 agrees algebraically | `R/ltmle.R` 1025-1032 `HouseholdIC`: sums times `J/n`; 1063 applies it; 1356 `n = length(IC)` = J; 1442-1448 and 1608-1616: `t` with `n - 1` df below 100, normal otherwise. `var(S J/n)/J = J var(S)/n^2` | line numbers and algebra confirmed |
| `tmle` 2.1.1 and `tmle3` use cluster means and normal | `tmle/R/tmle.R` 1555 `qnorm`, 1566-1568 `by(IC, id, mean)`, `var/n.id`; `tmle3 R/utils.R` 44-48 `colMeans`, 59 `qnorm` | confirmed; at unequal sizes these are inconsistent for their own row-mean point, so the cluster-mean mutation control is a real wrong implementation |
| `plugin_interval` and `ci` share one body | `ParameterEstimate._wald_interval` (`influence.py:333-345`); `reported_inference` reads `plugin_interval` (`tests/studies/evidence/schema.py:46-76`) | R6 reasoning is correct |
| study framework normal map is a declaration screen only | `se_ratio_for_coverage` is called only by `Margins.__post_init__` (`registry.py:70`); `replicate_row` reads `reported_pvalue`; `control_row` takes `critical` | R3 decision holds |
| `targeting_scheme="fold"` at few clusters | probe 3, binary law with a cluster-level covariate, J = 12, V = 6, 300 draws: SE/SD 0.971 against 0.967 for stacked | no defect |
| F28 is unused | no `F28`/`F29` in any plan, the tracker, or the X18 patch | ID free |

---

## Findings

### 1. `cv_evaluation=True` loses one cluster per fold from its variance. Critical.

**Evidence.** In `_average_over_folds` (`tmle.py:4287-4355`) each fold estimate is built by the
ordinary target builder on the fold rows. Its curve is centred at the fold's own plug-in
$\hat\psi_v$, so $\sum_{i\in v}\{Q^*(a,W_i)-\hat\psi_v\}=0$ exactly. `cross_validated_variance`
then takes the uncentred second moment of the fold cluster sums with no small-sample factor
(`cluster.py:236-249`). The between-cluster part of the $Q^*(a,W)$ variance keeps only
$(J_v-1)/J_v$ of its size, where $J_v$ is the cluster count of fold $v$. With rows as units
$J_v=n_v$, so the loss is negligible. With clusters it is not.

Probe 2 uses a binary law with a cluster-level covariate (`W1` shared in a cluster), 30 rows per
cluster, logistic nuisances, 300 draws, target `ey1`:

| J | V | clusters per fold | stacked SE/SD | `cv_evaluation` SE/SD | prediction $\sqrt{(J_v-1)/J_v}$ on the Q part |
| --- | --- | --- | --- | --- | --- |
| 12 | 6 | 2 | 0.967 | **0.720** | 0.71 |
| 12 | 2 | 6 | 0.963 | 0.894 | 0.91 |
| 40 | 10 | 4 | 1.021 | **0.900** | 0.87 |

The J = 40, V = 10 row is **shipped today** with the `influence_curve` status. Ten folds is the
default. The `clustered_dgp` law does not show the defect, because its cluster effect enters the
residual part and not `W` (probe 1: ratios 1.03 to 1.09). This is why the shipped clustered study
cannot detect it. With one cluster per fold the fit crashes. The fold builder raises a bare
`ValueError("need at least 2 clusters ...")` from `influence_variance`. This happens at J = 6 and
V = 6, and the notebook's 4-team fit with `cv_evaluation=True` would do the same.

The plan's 2.2 row for `cv_evaluation=True` says "the $n_v^{-2}$ factors already handle" it. That
is true for unequal fold sizes and false for few clusters per fold.

**Required plan change.**
- Fix the cluster branch of `cross_validated_variance` in this PR (user policy: fix, do not defer).
  Choose one of these and justify it in the docstring.
  - Multiply each fold's cluster contribution by $J_v/(J_v-1)$. This is conservative on the
    residual part, which the pooled fluctuation does not centre.
  - Centre the fold sums at the pooled point. This restores the between-fold component.
- Leave the unclustered branch bit-identical. `canonical_cvtmle` and `cvtmle_properties` read it
  (`tests/studies/cvtmle_properties.py:175`). State that the row-unit loss is $1/n_v$.
- Refuse $J_v<2$ with a `CapabilityError` that names the fold and cluster counts. Do not let the
  bare `ValueError` through.
- Add a nonzero witness: a cluster-level-covariate law where the old rule's SE/SD is below 0.85
  and the new rule's is within the calibration band. Add a mutation control: restore the old
  rule and the test fails.
- Evidence: Study A adds a gated `cv_evaluation` cell on a cluster-level-covariate law at J = 40,
  V = 10. The shipped defect lives there. Study B adds a `tmle_cv_evaluation` fit to
  `few_cluster_reference`.
- Before any edit, grep `tests/studies/` for clustered `cv_evaluation`. This review found none:
  `canonical_clustered_tmle.py` and `clustered_tmle_properties.py` do not set it. If the grep
  holds, no registered study moves. If one does, regenerate it.
- Fallback, which the orchestrator decides **before** any run: keep `cv_evaluation=True` with
  `id=` at `few_cluster_plugin` below 40 clusters, and still fix the J ≥ 40 rule.

### 2. The df plumbing crashes on, or mislabels, non-inferential fits. Major.

**Evidence.** Plan 2.3 step 1 calls `cluster_reference_df(..., rows=index)` inside
`_stratum_estimates` for every stratum, and that function raises `ValueError` below 4. Take a fit
with one stratum at $J_s=3$. Its status is correctly `few_cluster_plugin`, but the builder crashes
before the status is stamped. A stratum at $J_s \ge 4$ on such a fit gets a $t$ `reference_df`.
That contradicts the plan's own rule that a `few_cluster_plugin` fit keeps the normal diagnostic
reference (1.2 `plugin_interval` row). Step 2 fills `reference_df` regardless of the final status.
`DRTMLE._inference_status` (`drtmle.py:547-577`) can resolve to another non-inferential status by
precedence, and the fill would still stamp a $t$ reference there. The "fill `None` with the fit
df" heuristic also hides a missed stratum builder: it gets $J-2$ instead of $J_s-2$, and the guard
cannot see it.

**Required plan change.**
- Builders record **which rows an estimate reads**, for example the stratum code. They do not
  record a df.
- Compute the df at the single stamp point (`_retarget_detailed`, beside `stamp_inference`, and
  `CVTargeting.stamped`). Compute it only when the final status is `"influence_curve"`. Under any
  other status every `reference_df` is `None`.
- `cluster_reference_df` returns `None` at 40 or more clusters. Below 4 it is never reached.
- `TestEveryEstimateCarriesItsReference` asserts the **exact** value of every estimate
  (marginal $J-2$, stratum $J_s-2$, derived min), not only its presence.
- Add a test: one stratum at $J_s=3$ gives `few_cluster_plugin`, no crash, and every
  `reference_df is None`.
- LTMLE step 3 passes `None` on a `few_cluster_plugin` fit.

### 3. The cluster bootstrap becomes a "percentile CI" at 4 to 39 clusters. Major.

**Evidence.** `TMLEResult.summary` (`estimators/base.py:1448-1466`) labels the bootstrap of an
inferential estimate "percentile CI". It prints "percentile range" with `bootstrap_note` only
under a non-inferential status. Today `few_cluster_plugin.bootstrap_note` reads "no result
validates the bootstrap coverage of a clustered fit with few clusters". After X24, a J = 4 fit
with `n_bootstrap` prints a percentile CI. That CI comes from at most 35 distinct cluster
multisets, and no study measures it. X20 (f) adds the LTMLE cluster bootstrap with the same
labelling rule (X20-plan line 377). The plan never mentions the bootstrap.

**Required plan change.** On an estimate with `reference_df` set, print the bootstrap as a
percentile range with a new note constant. A possible wording: "a diagnostic; no result validates
the cluster bootstrap below 40 clusters". Add a test. Alternatively, add a bootstrap arm to
Study B. The label is the cheaper choice and is recommended.

### 4. Study A's red-cell route names the wrong owner. Moderate.

**Evidence.** Plan 3.3 sends a red Study A run, with no defect found, to `reporting` with owner
F28. F28 (2.4) is about fewer than 4 clusters and small-sample corrections. Study A runs at 200
clusters and carries the unequal-size claim. A red cell there is not an F28 subject.

**Required plan change.** Declare now, before any run, an owner whose text covers it. One choice
is to widen F28's grid row to "finite-sample limits of clustered intervals: unequal sizes, few
clusters, and fold-evaluated variance". The other is a dedicated owner row. The red-cell-owner
test requires the row to exist only when a red cell exists, so write both texts in the plan now.

### 5. Wang et al. Remark 3 also cautions against complex learners at 20 clusters. Moderate.

**Evidence.** The PMC HTML labels the paragraph "Remark 3." It is in Section 4.2, after Theorem 4.
The text is: "we recommend implementing machine learning algorithms when the number of clusters is
sufficiently large, e.g., m = 100 ... With a small number of clusters, e.g., m = 20, we caution
against using complex working nuisance models, and instead recommend parsimonious parametric
nuisance models". Study B uses parametric learners only, so its evidence does not cover the
default learner library at 4 to 39 clusters.

**Required plan change.**
- Quote both sentences in the objection search.
- `inference.md#clusters` and the few-cluster table in `cv-tmle.md` must state that the registered
  few-cluster evidence uses parametric nuisance learners, and must cite Remark 3.
- Put the $m/(m-5)$ and $t_{m-5}$ locator at Section **5.1** (Simulation design, the paragraph
  after the method list), not "Section 5".

### 6. The X20 API collision is not resolved. Moderate.

**Evidence.** X20 replaces `two_sided_pvalue` with `wald_statistic(value, null, std_error)`. It
adds `WaldTest` / `estimate.wald_test(null=)` and `result.ratio(...)` built by `make_estimate`
(X20-plan lines 110, 120-144). Plan 2.3 defines `two_sided_pvalue(..., df=)`.

**Required plan change.** After the X20 merge, define the df at `wald_statistic(..., df=None)`.
`WaldTest` reads `estimate.reference_df`. `ratio`/`contrast`/`ratio_contrast` take the min rule
at their own `make_estimate` call. Add these to `TestDerivedEstimatesTakeTheMinimum` and
`TestTheConsumersReadTheReference`.

### 7. Degrees of freedom: keep $J-2$, but correct the rationale. Minor.

**Evidence.** Nugent et al. (2024) Section 2.2 and Benitez et al. (2023) give $J-2$ for
cluster-randomized trials. In that setting the effect compares two groups of clusters. Hayes and
Moulton use a pooled two-sample $t$. A cleverly arm mean, or a row-level-treatment ATE, is a
one-sample mean of $J$ cluster sums. Its classical df is $J-1$, which is `ltmle`'s choice. So
$J-2$ is conservative by one df for those estimates, and exact in the two-arm cluster-level
sense.

**Decision.** Keep $J-2$ for every estimate. It is source-stated, uniform, and conservative.
Rewrite the 2.7 "rejected alternative" cell. $J-1$ is the one-sample classical df that `ltmle`
uses, so it is not "implementation only, no source". The package keeps the sources' more
conservative $J-2$.

**Per-stratum $J_s-2$ and the min rule for derived estimates: sound.** A stratum estimate's
variance comes from the $J_s$ clusters with rows in the stratum. For a combination of estimates,
the Welch-Satterthwaite df is never below the smallest input df. A same-fit contrast reads the same
$J$ sums, so min equals $J-2$ there. Min is therefore conservative.

### 8. Record the departures from the X18 contract. Minor.

**Evidence.** The X24 roadmap contract (`_x18_final_step.patch` lines 271-276) says "a contrast
uses the degrees of freedom of its own cluster count" and "`plugin_interval` keeps the normal
reference". The plan changes the first to the min rule. It refines the second: normal on a
`few_cluster_plugin` fit, and equal to `ci` on an inferential one.

**Decision.** Both changes are accepted. R6 is right: one body serves `ci` and `plugin_interval`,
and the studies read `plugin_interval`. Record both as contract refinements in the PR body and on
the verdict page's (g) row.

### 9. Consumer audit corrections. Minor.

- `sensitivity/evalue.py`: every branch reads `estimate.ci`, or a retargeted derived estimate
  that the stamp covers (lines 564-602). No df needs to be passed. Only the comments at 142 and
  602 that name `normal_ci` change. Remove "the Gaussian branch passes the reference arm's df"
  from 2.3. The `_reject_unusable_baseline` check (`psi <= std_error`) is a one-SE heuristic and
  stays.
- `validation/refute.py` thresholds are `tolerance * std_error` heuristics (default 3.0). They do
  not use a quantile, so they need no change and no allowlist entry.
- The source scan must also forbid `norm.cdf`, `special.ndtr`/`ndtri`, `erfinv`, and a `1.96`
  literal outside `delta.py`. Allowlist `learners/screeners.py:95` (`stats.t.sf`, screening) if the
  scan also covers `t.` calls.
- 1.1 lists strata with `cv_evaluation=True` and `targeting_scheme="fold"`. Both are refused
  today (`tmle.py:1316-1322`), and X8 keeps them refused. Correct the table. Add one sentence to
  `architecture-invariants.md`: a future fold-evaluated stratum report must carry its stratum
  row set into `_average_over_folds`.

### 10. Notebook prose. Minor.

`docs/examples/cross-fitting.ipynb` cell 22 says: "The interval uses a normal reference, not a
$t$ reference. Declare at least 40 teams for an interval. ... For a cross-fitted interval, the
teams must also hold equal numbers of patients." All three sentences become false. Checklist
item 13 re-executes Step 8 only. Add a rewrite of cell 22, and confirm that Step 8's 4-team fit
does not use `cv_evaluation`. Its four realized folds hold one team each (finding 1).

### 11. Study design details to declare before the run. Minor.

- **Pilot fallback.** Declare what happens if no $\gamma\in\{0.5,1,1.5,2\}$ reaches 8 pilot SDs.
  Recommended: stop and redesign before any registered run.
- **`TestTheRowWeightedFitTargetsTheIndividualAverage`.** Name the target `ate`. For `ey0` only
  $\delta$ separates $\mu_I$ from $\mu_C$. At J = 400 the separation is about $8\sqrt2\approx11$
  SD, so the 8-se assertion leaves about 3 se of slack on one seed. State the seed and margin.
- **Study B pairing and seeds.** Say whether the four fit types in one (J, sizes) cell share draws.
  Recommended: yes, through one `stream_seed` label per cell and replication. Declare the
  `stream_seed` labels.
- **Study B failures.** At J = 4, an unpenalized logistic outcome fit on 3 training clusters can
  separate. Declare how a failed or non-finite fit is counted (published count, never dropped
  silently).
- **Study B reporting.** Report SE ratio and over-coverage beside the 0.90 floor. At $t_2$ the
  likely failure is excess width, not under-coverage. Replace "expected red by design" with "may
  read red". The cells measure the result, and the plan should not predict it.
- **Cache generation.** `ParameterEstimate` gains a field. If any study cache pickles results,
  bump its generation (memory: cache-generation bump trap).
- Replications, MC error (0.0034 coverage SD at 4,000), the margins, the `ltmle` pairing
  (`variance.method="ic"`, $t_{J-1}$ against $t_{J-2}$, never lower coverage), and the budgets
  are adequate. Study A's 800/2,400 match the `clustered-tmle` convention.

---

## Decisions on the plan's open questions

| question | decision |
| --- | --- |
| unequal sizes already correct | **yes** for in-sample, stacked, fold targeting, DR-TMLE, repeats, and strata (verified table). **No** for `cv_evaluation=True` with few clusters per fold. That defect exists at the shipped J ≥ 40 too (finding 1) |
| estimand | $\mu_I$ with $N=M$ is right. `weights = 1/N_j` reaches $\mu_C$. Each cluster then has equal mass, and the row-level $g$ is the same in both populations when $N$ does not confound. Keep the 2.6 sentence |
| df | $J-2$ (finding 7). Per stratum $J_s-2$. Derived estimates take the min. All sound |
| $m/(m-5)$ | rejection upheld. The count is the parametric covariates of Wang's working models (Section 5.1). The package already applies $J/(J-1)$ through `ddof=1` in `influence_variance` |
| minimum J | **4**. The X18 contract fixed it, it gives df ≥ 2, and Nugent states no lower bound. Do not move to 10 after any result. Publish the J = 4 cells under `reporting` |
| band below 40 | accept: no band when any banded estimate has a $t$ reference. No source gives a $t$-calibrated max-t |
| `plugin_interval` | accept the refinement (finding 8) |
| F28 | accept as a future investigation, not a beta row. Rephrase the boundary. Below 4 clusters is a **declared floor** (df < 2), not a missing theorem. The genuine open item is a small-sample correction or reference for the cluster-summed TMLE curve. If finding 1 takes the fallback, add the fold-evaluated variance at few clusters per fold. The F27 precedent (an owner row that says "no missing result; finite-sample limit") fits |
| Wang locator | **"Remark 3" is correct.** The HTML label "Remark 3." precedes the $m=100$ / $m=20$ paragraph in Section 4.2, after Theorem 4. The paper's Discussion says "we stated in Remark 3 that only the cluster-average treatment effect is identifiable". That content is in Remark 4 ("If the observed cluster size M < N ..."), an internal mis-reference. Do not cite the Discussion's pointer |
| R1, R2 | replace the "fill None" design with stamp-time computation (finding 2). Keep the re-grep after the X8/X20/F20/X23 merges |
| R3, R4, R7, R8, R9, R10, R12 | agree as written |
| R5 | minimum stays 4. The reporting policy is declared now |
| R11 | also rewrite cell 22 (finding 10) |
