# X24 implementation review

Reviewer: implementation reviewer (high effort). Branch `agent/beta-x24` at `fc184413`, worktree
`cleverly-tmle-beta-x24`. Scope: X24's own commits `6c237420`, `bfd01601`, `d3891863`, `39c0ff87`,
`fc184413` (diffed as `0b1bd781..fc184413`; `085360f8` is a one-line roadmap edit). Studies are
declared, not run. Nothing in the worktree was edited. Probe scripts and logs are in
`cleverly-beta-plans/_x24_review_impl/` (`p1`-`p6`, `p4.log`).

Verdict: the core is sound. The fold-variance fix, the deletion of `unequal_cluster_plugin`, the df
plumbing, the band and bootstrap rules, and both study declarations hold up under probes. 230 tests
in the seven X24 modules pass at `-n 2`, and the prose-ledger test passes. Fix findings 1 to 4
before the declared runs, and 5 to 6 before the PR.

## What was verified (no finding)

| item | evidence |
| --- | --- |
| cv_evaluation fix: per-fold `influence_variance` = $J_v\,\mathrm{var}_{ddof=1}(S_{vj})/n_v^2$ | `cluster.py:263-280`. The hand test plus `test_cv_targeting.py::test_it_matches_a_longhand_cluster_aware_loop` and the singleton test both use curves that are **not** fold-centred, so they also kill the rejected factor rule $J_v/(J_v-1)\sum S^2$, not only the uncentred rule |
| no unclustered number moves | the `cluster is None` branch of `cross_validated_variance` is byte-identical to `0b1bd781`. The grep finds no study in `tests/studies/` that fits `cv_evaluation` with `id=` |
| one-cluster-fold refusal | `_preflight_cluster_validation_folds` runs in `_repeat_draws` before learners, for generated and supplied draws. Tests use a never-fit learner. The direct-call `ValueError` names the fold |
| `unequal_cluster_plugin` deletion | gone from `InferenceStatus`, `NON_INFERENTIAL`, src, tests, and docs except the roadmap (finding 6). `cluster_inference_status` reads no size. `test_cluster_ratio_variance.py` pins the ratio rule, R `ltmle` `HouseholdIC`, and a nonzero gap to the cluster-mean and uncentred rules at sizes 1-6. The fit-level test rebuilds the curve independently |
| df at the one stamp, inferential fits only | `stamp_inference` returns `reference_df=None` under any non-inferential status before it reads the reference. `make_estimate` also drops df under a non-inferential status. LTMLE gates `_reference_df` on `supplies_inference` |
| per-stratum $J_s-2$ | probe `p5`: in-sample, stacked and **DRTMLE** with strata at J=32 / small stratum 12 give marginal 30, strata 10 and 18. In-fit and stratum `rr`/`or` carry their stratum df. A small-minus-big stratum contrast takes 10 (min rule) |
| derived = min | `smooth_contrast`, `ratio_contrast`, `linear_functional` (so LTMLE `rmst`/`rmtl`/contrast/ratio), `median_estimates`. `logistic_plugin` is CTMLE-only (CTMLE refuses `id=`) |
| no normal quantile bypasses `reference_quantile` | AST scan (`TestNoSecondNormalQuantile`) plus my grep. The only other normal quantiles are the allow-listed `multiplier.py` (bands refuse t), `validation/nuisance.py`, `datasets/synthetic.py`, `simulated_confounding.py` and `screeners.py`. `missingness_tilt` and the omitted-variable limits and robustness values read the estimate's df. E-value branches read `estimate.ci` or a retargeted estimate. `variable_importance` reads `estimate.pvalue`. `validation/simulation.py` reads `plugin_interval` |
| floor 10, `few_cluster_plugin` below it, F28 owner | `MINIMUM_INTERVAL_CLUSTERS = 10`. The reason and the note name F28. Doctests pin 9 to the status and 10 to influence_curve. Tests pin the status at 9 and df 8 at 10. The roadmap F28 row and section exist |
| bootstrap as a range below 40 | `bootstrap_is_diagnostic` is the only rule. Both consumers (`bootstrap_line`, `to_dict`) use it. The derived bootstrap inherits it |
| default band skipped; explicit refusal | `TMLE` and `LTMLE` skip the band when `has_t_reference`. `simultaneous_bands()` raises `T_REFERENCE_BAND_REFUSAL` after the status refusal |
| truths | independent 80-node 3-D Gauss-Hermite agrees with the 1-D `quad` truth to 1e-16. Monte Carlo over 400,000 clusters agrees within MC error (2e-4). Gap $\mathrm{ATE}_I-\mathrm{ATE}_C=-0.2480$ |
| Study A | laws and the `equal10` = `clustered_dgp(10, "binomial")` match (propensity `0.3 W1 + 0.6 W2`, coefficient 8). 800 / 2,400 replications. The 4-SD pilot record (6.42 SD) is in the law module and a test. The fold-variance pair targets `ey1` on the covariate law at J=40, V=10. The gated red-cell route with owner F28 is declared in the docstring |
| Study B | J in {10, 20, 30}. 1,000 primary, 4,000 per property cell. `stream_seed(record, "few_cluster", f"{sizes}/J{J}", r)`. Five fits share each draw. Failures are counted into `failed_replicates`. The assertion `reference_df == J-2` runs on every fit. `reporting` policy, owner F28. The R runner pairs points and household SEs with a 1e-10 self-check. `declared_cells()` equals the published set at budget 2 (`test_clustered_unequal_study.py`) |
| notebook cell 22 | the rewrite states 40+ normal, 10-39 $t_{m-2}$, below 10 no interval, unequal sizes allowed, and 2 teams per fold. Step 8's 4-team fit sets no `cv_evaluation`. Outputs are unaffected (markdown only), but checklist step 14 still asks for re-execution |

## Findings

### 1. High: a hexadecimal float pin will meet the Linux CI trap

`tests/unit/test_fold_evaluated_cluster_variance.py:108-124` (`TestTheRowBranchIsUnchanged`)
asserts `cross_validated_variance(curve, indices) == float.fromhex(pinned)` with three literals
computed on Windows. The arithmetic is `np.sum(ic[index] ** 2)` over 10 to 25 rows. NumPy's
dispatched SIMD reduction can change the last bits between the Windows machine and the Linux
runner, which is the X23 / PR #261 trap that `AGENT-BRIEF.md` names.

Required fix: keep the bit-identity claim and make it platform-independent. Compare against an
inline replica of the pre-fix row arithmetic on the same machine,
`sum(float(np.sum(curve[i] ** 2)) / i.size**2 for i in indices) / len(indices)**2`, with `==`.
Alternatively, pin the literals with `rel=1e-12` in CI and keep a local-only exact check.

### 2. Medium-high: fold targeting with `id=` still crashes on a one-cluster fold

The new preflight runs only under `cv_evaluation=True` (`tmle.py:2771`). `targeting_scheme="fold"`
also builds per-fold estimates with a clustered variance (`_fold_estimates` → `make_estimate` →
`influence_variance` on the fold rows), and it crashes with the bare
`ValueError: need at least 2 clusters to estimate a cluster-robust variance` (probe `p1` / `p2`).
Example: `TMLE(targeting_scheme="fold")` at the **default** `n_folds=10` with 12 clusters, or at 5
clusters with `n_folds=5`. The crash already exists at `agent/beta-x8` (same traceback). X24
now ships fold-targeted clustered intervals at unequal sizes (`inference.md`, unequal-sizes
table), and plan 1.1 makes the one-cluster-fold crash a refusal. The fix covers only one of the
two fold-evaluating paths.

Required fix: run `_preflight_cluster_validation_folds` when `self.cv_evaluation or
self.targeting_scheme == "fold"`. Name the setting in the message, and give the remedy for fold
targeting (fewer folds, or `targeting_scheme="pooled"`). Add the case to
`TestOneClusterFoldsAreRefused` with a never-fit learner, and widen the `scope-and-refusals.md` and
`cv-tmle.md` refusal rows.

### 3. Medium: the summary prints a false count on a mixed-reference fit

`T_REFERENCE_NOTE` is formatted with the **whole-fit** positive-mass count
(`base.py`, `positive_mass_clusters(data)`). On a fit with 44 clusters and a 12-cluster stratum,
the summary prints "because the fit reads 44 clusters with positive weight mass, fewer than 40".
`NO_T_REFERENCE_BANDS` then prints "the fit reads fewer than 40 clusters" (probe `p6`). The
default band is also skipped for the marginal estimates, which keep the normal reference. That
choice is conservative and acceptable, but the stated reason is wrong.

Required fix: word both constants per estimate, for example "an estimate reads fewer than 40
clusters with positive weight mass (the fit reads {clusters}; the fewest in one reported stratum
is {fewest})". Alternatively, format with the smallest count that a t-reference estimate reads.
Add a summary assertion at J=44 with a 12-cluster stratum. The `LongitudinalResult` summary has
no strata, so it is unaffected.

### 4. Medium: the fold-evaluated variance has J - V degrees of freedom, not J - 2

The centred fold rule estimates one mean per validation fold. Its variance estimate therefore
carries about $\sum_v (J_v-1) = J-V$ degrees of freedom. The stamp gives every clustered estimate
$J-2$, including the `cv_evaluation=True` report and the `CVTargeting.fold_evaluated` report.
With $V>2$ the fold-evaluated reference is therefore anti-conservative. `inference.md` ("J - 2 is
conservative by one degree of freedom here") is false for this path. Probe `p4` uses the
covariate law, 1,500 draws, logistic nuisances, and target `ey1`. Its results:

| J | V | variance df $J-V$ | SE/SD | coverage $t_{J-2}$ | coverage $t_{J-V}$ | coverage normal |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 5 | 5 | 0.995 | 0.935 | 0.955 | 0.898 |
| 20 | 10 | 10 | 0.999 | 0.944 | 0.949 | 0.930 |
| 12 | 6 | 6 | 0.990 | 0.931 | 0.944 | 0.903 |
| 30 | 10 | 20 | 1.004 | 0.950 | 0.953 | 0.939 |

The MC SE is about 0.006. At J=10, V=5, and at J=12, V=6, the $t_{J-2}$ interval reads 2.4 to 3
MC SE below 0.95, and $t_{J-V}$ restores nominal coverage within MC error. The gap closes once
each fold holds 3 clusters (J=30, V=10), so the defect sits at 2 clusters per fold. This exact configuration is Study B's `tmle_cv_evaluation`
J=10 cell (V=5). It would probably still clear the 0.90 floor, so a gate would not show the gap.

Required fix, before the Study B run, because it moves the `tmle_cv_evaluation` cells: give the
fold-evaluated report `reference_df = min(J-2, J-V)`. The stamp knows the realized fold count, so
the change is local. The step is the textbook df of a pooled within-group variance, a standard
step under the eligibility policy. Pin it in `TestEveryEstimateCarriesItsReference` and in the
Study B assertion (`reference_df != clusters - 2` would need the fit-specific value). If the
orchestrator keeps $J-2$, record it as a declared departure. The record goes in `inference.md`,
the F28 section and the Study B declaration, and the "conservative by one df" sentence must be
narrowed to the stacked and in-sample paths.

### 5. Medium: `inference.md` names the wrong floor

`docs/technical-reference/inference.md:296-297`: "`FEW_CLUSTER_THRESHOLD` and
`MINIMUM_INTERVAL_CLUSTERS` ... hold the counts 40 and 4." The floor is 10 since `fc184413`.
Required fix: "40 and 10".

### 6. Medium (known, but blocking for the PR): the roadmap still describes the pre-X24 rules

`docs/roadmap.md` still has the X24 grid row (line 72), the X24 section (281 onward), and the
X25 row and section text "This item inherits the rules of X24" (73, 328-330). It also has the
link at line 1381 and the F22 grid row (124). The F22 row still says that unequal sizes take
`unequal_cluster_plugin` and that fewer than 40 clusters take `few_cluster_plugin`. Every other
page now states the opposite. The progress file defers this to after the X8 merge.

Required fix: do checklist step 15 (delete the X24 row and section, narrow F22 to C-TMLE, rewrite
the X25 sentence, grep `#x24-` and "X24") before the PR. Then rerun `python -m tests.prose
--update` and `nox -s docs`.

### 7. Low: stale `LTMLE.fit` docstring

`src/cleverly/longitudinal/estimator.py:2603-2606` says a fit "with fewer than
`FEW_CLUSTER_THRESHOLD` clusters ... reports no interval, p-value or standard error". Required
fix: below `MINIMUM_INTERVAL_CLUSTERS` it takes `few_cluster_plugin`, and from 10 to 39 it
reports Student t intervals with J - 2 df. The `inference_status` property docstring at 885-894
can stay.

### 8. Low: stale names and text left by the floor change and pre-run wording

- `test_cluster_status.py::test_four_clusters_keep_the_interval` and
  `test_longitudinal_cluster_status.py::TestFourClustersKeepTheLongitudinalInterval` now test 10
  clusters. Rename them.
- `clustered_few_cluster_properties.py` docstring, line 35: "at `t_2` excess width". The smallest
  df is now 8.
- `clustered_few_cluster_tmle.py`, the comment above `FITS`: "four cluster counts" should be
  three.
- `descriptions.py` hardcodes `(10, 20, 30)`. Read `CLUSTER_COUNTS`.
- The `few_cluster_reference` family text "a t reference ... keeps coverage" states a result
  before the run. Use the measured claim ("measures the coverage of ...").
- `base.py::_cluster_fact` docstring: "the size or active-cluster facts behind its status". Sizes
  no longer determine a status.

### 9. Low: the sweep does not exercise the LTMLE derived builders on a clustered fit

`TestEveryEstimateCarriesItsReference` sweeps fitted estimates. The min rule is unit-tested on
`smooth_contrast` / `ratio_contrast` / `median_estimates` and on the TMLE conveniences. The
clustered LTMLE `rmst` / `contrast` / `ratio` (X20) are not swept. They route through
`linear_functional` → `smooth_contrast`, so they are correct by construction. Suggested: add one
assertion `result.rmst(...).reference_df == 10` on a J=12 survival fit. This finding blocks
nothing.

### 10. Info: zero-mass clusters

The fold-count refusal and `influence_variance` count every label in a fold, including clusters
with zero weight mass. The df count excludes them. A fold of one positive-mass cluster plus one
zero-mass cluster passes the refusal, and its variance then reads one real total. This path is
pre-existing and an edge case. Record it under F28 or ignore it.

## Checks run

- `pytest -n 2 --dist loadgroup` on the X24 modules (`test_fold_evaluated_cluster_variance`,
  `test_cluster_ratio_variance`, `test_few_cluster_reference`, `test_cluster_status`,
  `test_longitudinal_cluster_status`, `test_clustered_unequal_study`, `test_cv_targeting`): 230
  passed.
- `tests/unit/test_documentation_prose.py`: 18 passed (ledger clean at HEAD).
- Probes `p1`-`p6` ran single-process.
