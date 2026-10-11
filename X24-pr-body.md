## What this changes

This change delivers roadmap row X24, clustered intervals at unequal cluster sizes and at few clusters, which closes X18 part (g). It also fixes a shipped defect in the fold-evaluated clustered variance. Read `src/cleverly/inference/cluster.py` and the "Clusters" section of `docs/technical-reference/inference.md` first.

### The fold-evaluated clustered variance (defect fix)

- `cv_evaluation=True` with `id=` took the uncentered second moment of each fold's cluster totals. Each fold curve is centered at the fold's own plug-in, so the rule kept only (J_v - 1)/J_v of the between-cluster variance. At the default ten folds over 40 clusters the SE/SD read 0.90.
- `cross_validated_variance` now takes the centered `ddof=1` variance of the cluster totals inside each fold. The row branch is unchanged, bit for bit.
- A validation fold of one cluster now raises `CapabilityError` before any learner, under `cv_evaluation=True` and under `targeting_scheme="fold"`. Before, the fit crashed with a bare `ValueError`.
- No registered study fitted `cv_evaluation` with `id=`, so no committed artifact moves.

### Clustered intervals

| setting | before | after |
| --- | --- | --- |
| cross-fitted `TMLE` or `DRTMLE` at unequal cluster sizes or weight masses | `unequal_cluster_plugin`, no interval | the ordinary status. The status is deleted |
| 10 to 39 positive-mass clusters (20 to 39 for `LTMLE`) | `few_cluster_plugin`, no interval | a Student t interval and p-value with J - 2 degrees of freedom (Nugent et al. (2024), Section 2.2) |
| fold-evaluated report below 40 clusters | | t with min(J - 2, J - V) degrees of freedom |
| fewer than 10 clusters (20 for `LTMLE`) | `few_cluster_plugin` | `few_cluster_plugin`. Each floor is the smallest count that a registered study measures. F28 owns the counts below |

- The cluster total of every curve is A_j - N_j psi, the delta-method curve of the row-weighted mean. So unequal sizes need no status. `tests/unit/test_cluster_ratio_variance.py` checks this against R `ltmle`'s `HouseholdIC` and against the cluster-mean rule of R `tmle` and `tmle3`.
- `ParameterEstimate.reference_df` holds the degrees of freedom. The one stamp in `TMLE._retarget_detailed` sets it from the rows each estimate reads, and only under an inferential status. A stratum estimate reads its stratum. A derived estimate takes the smallest value of its inputs.
- Every interval, p-value, Wald test, missingness tilt and omitted-variable limit reads the reference through `wald_ci`, `wald_statistic`, `reference_quantile` or `one_sided_quantile`. `wald_ci` replaces `normal_ci`. An AST scan forbids a second normal quantile.
- A t estimate skips the default band, `simultaneous_bands()` refuses it, and its bootstrap prints as a percentile range. The summary prints a `df` column and a per-estimate note.
- X24 leaves the roadmap. F22 keeps C-TMLE only, X25 inherits the shipped rules, and the new F28 holds the finite-sample limits.

Contract refinements against the X18 contract, recorded on the verdict page:

- A derived estimate takes the smallest degrees of freedom of its inputs.
- `plugin_interval` follows the reference of `ci` on an inferential fit, and stays normal on a `few_cluster_plugin` fit.

## Evidence

| study | policy | truth | paired | properties | red owner |
| --- | --- | --- | --- | --- | --- |
| `clustered-unequal-cvtmle`, no comparator | reporting | 9/9 | none | 10/12 | `F28` |
| `clustered-few-cluster-tmle`, R `ltmle` 1.3-0 with `id=` | reporting | 6/6 | 3/3 | 49/56 | `F28` |

- `clustered-unequal-cvtmle` draws 200 clusters of size 2 to 18. The stacked, fold-evaluated and DR-TMLE cluster-robust pairs calibrate (SE ratio 0.997, 1.018, 0.996), and their IID controls read 0.59 to 0.60. Each estimand-weighting fit covers its own estimand (0.950 and 0.953) and misses the other (0.000).
- The red cell of that study is the fold-evaluated pair at 40 clusters in 10 folds: coverage 0.9325, with lower endpoint 0.918 against the 0.92 floor. The rule keeps the normal reference there, and the variance has J - V = 30 degrees of freedom. F28 closes it when a fold-evaluated rule t(min(J - 2, J - V)) at 40 or more clusters passes its own registered study.
- `clustered-few-cluster-tmle` pairs in-sample `LTMLE` with R `ltmle` at 20 clusters. The estimates agree within 4e-9, and the household standard errors are the same quantity. Its seven red cells are three fold-evaluated bias cells at informative sizes (0.61, 0.43 and 0.32 SD, a ratio bias with 2 to 6 clusters per fold) and four DR-TMLE IID controls. The fold-evaluated report takes the equal 1/V average of fold ratio estimates, so it carries about V times the stacked bias. `tests/unit/test_fold_evaluated_ratio_bias.py` rebuilds that bias from the law with no fit. The DR-TMLE cluster SE overstates the empirical SD by 12% to 19%, so the IID SE crosses the 0.80 ceiling although it stays 23% to 28% below the cluster SE. `cv-tmle.md` and `inference.md` now recommend the stacked report at outcome-related cluster sizes. F28 gives each group its own closing condition.
- Pre-run decisions are recorded in the plan and in the study modules.
  - The Study A law dropped the arm-by-latent term, because the first pilot rule could not reach 8 SD.
  - The Study B grid starts at 10 clusters. Its LTMLE cells start at 20: the J = 10 LTMLE cells were dropped after a full run that produced no verdict, because it lost 1 LTMLE fit in 4,000 per size law. The decision was recorded before the re-run, and the package LTMLE floor rose to 20.
  - The fold-variance pair targets `ey1`.
- Study A's first run found a study defect: its DR-TMLE fits used exact-propensity bounds with a fitted reduced regression. The fit now uses the canonical DR-TMLE study's bound convention for a fitted treatment regression, (0.01, 0.99). The true propensity reaches those bounds only at about 6.8 SD of its logit. The record moved to `reporting` before the one re-run, as declared. Both studies then ran under the declared run form, and Study A's rerun reproduced every result file byte for byte.
- `ClusterReference.stratum_of` takes a default factory, so the package imports on Python 3.11. Thirteen source mutations each fail their test. Exact-value tests pin the df of every estimate kind, the 9/10, 19/20 and 39/40 boundaries, and the fold rule at four (J, V) pairs.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes: `pytest -q -n auto --dist loadgroup`: 15608 passed, 230 skipped
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

Each study regenerates with its declared run:
`python -m tests.canonical.clustered_unequal_cvtmle.regenerate --output <scratch> --jobs 16` and
`python -m tests.canonical.ltmle_few_cluster.regenerate --output <scratch> --jobs 16`.
No other registered study moved. The fold-variance fix touches only the clustered branch, and no registered study fits `cv_evaluation` with `id=`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
