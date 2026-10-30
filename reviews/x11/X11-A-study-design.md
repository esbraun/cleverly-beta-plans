# X11 PR A study design: `learned-rule-compositions`

Declared on cleverly-tmle branch `claude/project-thread-6siw1b` at 544435c, before any registered
run. Modules: `tests/studies/learned_rule_compositions.py`,
`tests/studies/learned_rule_compositions_properties.py`,
`tests/studies/_learned_rule_compositions_law.py`, run form `tests/canonical/learned_rule_run.py`
(RM30). Design constants are checked in `tests/unit/test_learned_rule_compositions_design.py`.

## Subject and cells

`TMLE(learned_rule=LearnedRule(), n_folds=10, cv_evaluation=True, g_bounds="auto")`, RM30 learners.

| scenario | law | setting | n |
| --- | --- | --- | --- |
| `fold_targeted` | RM30 `non_exceptional` | `targeting_scheme="fold"` | 2,000 |
| `weighted` | RM30 `misspecified_limit`, w = 1 + 1.5·1{W1 > 0} | `weights="w"` (known) | 2,000 |
| `clustered` | `non_exceptional` + u ~ N(0, 1.5²) per cluster, 200 clusters of 10 | `id="cluster"` | 2,000 |
| `clustered_few` (property only) | as `clustered`, 30 clusters of 34 | `id="cluster"`, t reference df = min(J−2, J−V) = 20 | 1,020 |

Truth per replication (rule L4): refit each fold's learner on the fit's training rows with its
(normalised) weights through `fit_on_rows`, require the fit's rule on every validation row, and
integrate the weighted value E[w Q̄0(d, W)]/E[w] on 4,001 points of W1 per W2. Clustered Q̄0 is
the marginal over u by 64-node Gauss-Hermite quadrature.

## Families and replicates

| family | cell | replicates | role |
| --- | --- | --- | --- |
| primary | three scenarios | 4,000 each | framework defaults (coverage floor) |
| `interval_calibration` | `{fold_targeted,weighted,clustered}__declared` | 8,400 | positive, band [0.93, 1.07] SE ratio and [0.92, 0.98] coverage |
| | `__shrunken_se_control` (SE × 0.70), `__noise_control` (one bound unit) | derived | must fail |
| | `clustered__row_variance_control` (row-level SE, clusters ignored) | 8,400 | must fail |
| | `clustered_few__declared` | 8,400 | positive, t(20) interval |
| | `clustered_few__{shrunken_se_control,noise_control}` | derived | must fail; noise bound 1.616137 (clusters of 34), t(20) critical value |
| `targeting_necessity` | `fold_targeted__{targeted,untargeted}` with `drop_w1_learner()` | 2,655 | RM30 pattern, displacement 0.5 |

Weights carry no coverage control (plan R1); W-k1 and W-k5 unit witnesses carry the weighting.

## Efficiency bounds (noise-control scale only)

From the declared learner's population projection by quadrature (`population_rule`):
fold_targeted 0.664438, weighted 0.715236, clustered 1.021125. The clustered value is the
cluster-level SD sqrt(Var D + 9 Cov) with curve-scale ICC 0.144 (`cluster_covariance`). The row
SD 0.674 left the 600-draw pilot's clustered noise control at SE ratio 0.84; the cluster bound
puts it near 0.71, like the other two.

## Sizing (deviation D1 from plan section 3)

Pilot: 4,000 draws per calibration positive, `SeedSequence([20263099, cell, draw])`, script
`scripts/X11-A-calibration-pilot.py`. No failures, no solver warnings.

| cell | SE ratio | coverage | bias | row-SE control ratio |
| --- | --- | --- | --- | --- |
| fold_targeted | 0.9953 | 0.9465 | −0.00021 | |
| weighted | 0.9836 | 0.9468 | −0.00072 | |
| clustered | 1.0123 | 0.9500 | 0.00005 | 0.671 |
| clustered_few | 0.9785 | (t) | 0.00041 | |

The plan named the arm-pooled predictive rule. Its exchangeable-arm model reads the spread of
four distinct settings as between-arm noise (tau 0.023) and accepts no R up to 40,000
(family-wise 0.936). D1: each positive is predicted from its own pilot ratio (normal with the
pilot SD 1.0692/sqrt(8,000)); R is the smallest multiple of 400 with family-wise ≥ 0.95 and each
cell ≥ 0.90: R = 8,400 (family-wise 0.950; per cell 0.999, 0.987, 0.994, 0.970; 8,000 gives
0.944). Necessity keeps the RM30 2,655 (600-draw pilot: untargeted bias 1.5 own SDs).

## Other deviations

- D2 (impl review finding 3, design review finding 2): SupportKey had no cluster-size axis.
  `point_key` now adds the qualifier `unequal_clusters` to a learned-rule fit whose clusters
  differ in size, so the study's equal-size clustered row never covers unequal sizes (unit test
  `test_unequal_cluster_sizes_carry_their_own_qualifier`; arm fits keep their shipped key). Plan
  decision 2 is carried out as written.
- D3: few-cluster df is 20 (10 folds), not 25; the plan's example used 5 folds.

## Design review

`X11-A-study-design-review.md`: APPROVE WITH CHANGES. Findings 1 (few-cluster controls), 2
(D2), 3 (harness unit witnesses), 4 (per-arm rule moved to `mtp_study_tools.per_arm_replicates`)
and 5 (seed comment) are fixed on the branch before the run. Nits 6 and 7 go to the evidence page.
Nit 8: the pilots ran on Python 3.13.17 and numpy 2.5.4, not the rule-L7 runtime, so the timing
is indicative only.

## Run

Pinned runtime of rule L7 (Python 3.13.7, numpy 2.4.6, scipy 1.18.0, pandas 3.0.5, sklearn 1.9.0,
joblib 1.5.3), threads 1 per library:
`python -u -m tests.canonical.learned_rule_compositions.regenerate --jobs <nproc --all> --output <empty scratch>`.
About 48,000 fits at roughly 0.24 s of wall time per fit on 4 cores (pilot), so about 3.2 hours on
4 cores.
