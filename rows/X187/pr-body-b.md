<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqQsJe4E9CEAsTh16KV3QRYM)_

## What this changes

X187, part B (EFA-003). A clustered variance re-centres each cluster total on the cluster's share of the
estimate's centring mass, the `c` in its curve `phi - c psi`. Several estimates read another estimate's
mass, or counted clusters they do not use. Each one now reads its own. No point estimate moves. Read
`src/cleverly/inference/cluster.py` first, then `ClusterReference` in `src/cleverly/inference/influence.py`.

| clustered estimate | what it read before | what it reads now |
| --- | --- | --- |
| every baseline-stratum estimate | the whole sample's mass | the stratum's rows |
| a stratum, or a fit with weight-0 clusters (the calibration slope of `nuisance_models()` included) | the count of every cluster in the data | the count of the clusters the estimate reads |
| ATT on three or more arms, marginal or in a stratum | the rows of every non-reference arm | the rows of its own arm, in the stratum if there is one |
| ATT and ATC with `conditional_form="known_score"` | the arm's rows | the weight times the declared propensity |
| a contrast of estimates with different masses | the first input's mass | each input's own mass, so its variance is the quadratic form of `covariance()` before the arm leverage factors |
| sensitivity limits: omitted variable, marginal bounds, missingness tilt | one mass per row | the estimate's mass, except the omitted-variable limits of a fold-evaluated estimate without a learned rule, which do not change |
| projection bands, the IPTW table, `check_model`, the influence plot note, repeated-fit bands | one mass per row, or none | the estimate's mass |

**Also fixed: fold-evaluated clustered fits.** The stored variance and `covariance()` could disagree when
clusters differ in row count: 0.0439 against 0.0398 on a test case. Each fold-evaluated estimate now reads
its own mass inside each validation fold, and carries the per-cluster terms that its variance,
`covariance()` and contrasts share. This changes `cv_evaluation=True` fits with weights and unequal rows,
with only the ATT or ATC, or with a weighted learned rule. An unweighted learned rule changes only in
`covariance()`. It also changes the ATT, ATC and weighted estimates in the
fold-evaluated report of a `targeting_scheme="fold"` fit. The refusal of unequal masses excludes none of these.
These standard errors move either way, usually by a few percent, and by more at very uneven clusters: down
23% in one sample with 2 to 38 rows a cluster. An ATT or ATC in that report reads `nan` when one cluster holds
all of its arm in a fold.

**How far intervals move.** In a paired probe of in-sample fits, the mean standard error rose by 1% to 4%
where strata hold whole clusters (15 or 30 clusters a stratum), and by 0.0% where strata divide clusters.
Single fits can move either way,
and a stratum of a few very unequal clusters can move much more: one with 5 clusters gained 53%.

## Evidence

- `tests/unit/test_cluster_centring.py` (new) checks each mass against the curve it centres, each stratum
  against the same curve on its own clusters, and each contrast against the quadratic form. It scans the
  package for a clustered variance with no mass. Mutation controls restore each defect and fail.
- About 160 modules that read clusters ran locally. CI runs the rest.
- One draw of each of the 378 fit, option and law combinations of `few_cluster_point_estimands`, before and
  after: every point estimate, df and status is identical, and only `stratum_*` standard errors move.

**Studies.** None is regenerated here. Every clustered path this changes was looked up in `tests/studies`:

| changed path | studies that reach it |
| --- | --- |
| clusters with baseline strata | `few_cluster_point_estimands` only. Its rerun was already pending, and the ledger row and page now name this change |
| three-arm ATT or ATC with clusters | none |
| known-score ATT or ATC with clusters | none |
| a contrast of clustered estimates with different masses | none |
| clusters of weight 0 | none |
| sensitivity limits, `check_model` or `rank_exposures` with clusters and unequal mass | none |
| repeated clustered fits with weights, an ATT or an ATC | none |
| fold-evaluated fits with unequal cluster rows | learned-rule studies, unweighted: the stored variance is unchanged, and none calls `covariance()` or `contrast()`. No study reads the fold-evaluated report of a `targeting_scheme="fold"` fit with clusters |

**Shared tests edited.** No threshold, floor, seed or skip changes.

- Expected values follow the new rule: `test_effective_clusters.py` (counts the clusters read, with the old
  count as a mutation), `test_clustered_cross_fitted_ltmle.py`, `test_omitted_variable_standard_error.py`,
  `test_omitted_variable_plugin_limits.py`, `test_projection_compositions.py`,
  `test_calibration_slope_rule.py` (weight-0 clusters leave the count).
- Test doubles take the new argument: `test_arm_label_invariance.py`, `test_structural_model_check.py`,
  `test_fold_evaluated_cluster_variance.py`, `test_replicate_weights.py`, `test_learned_rule_bound_limits.py`,
  `test_band_t_reference_design.py`, `test_omitted_variable_plugin_design.py`.
- `test_cluster_centring.py` adds its own allow-list of readers that need no mass, each with a reason.

## Docs

Updated `docs/technical-reference/inference.md`, `cv-tmle.md`, `conditional-effects.md`,
`point-treatment-tmle.md`, `structural-dynamic-effects.md`,
the `few-cluster-point-estimands` page, `docs/architecture-invariants.md` and the rerun ledger.

Docs-waiver: docs/api/plotting.md: it lists the plots, and the influence plot's inputs and output keep their form
Docs-waiver: docs/technical-reference/adaptive-iptw.md: it states the cluster as the unit and links the inference page for the variance
Docs-waiver: docs/technical-reference/replicate-weights.md: a replicate variance takes no centring mass, so its numbers do not move
Docs-waiver: docs/user-guide/conditional-effects.md: it describes the reference and labels of clustered fits, which do not change
Docs-waiver: docs/user-guide/longitudinal-estimators.md: it does not describe the clustered variance of the model check
Docs-waiver: docs/user-guide/assessment.md: it reads the calibration slope and does not describe its cluster count
Docs-waiver: docs/user-guide/plots.md: it does not describe how the influence plot scales a clustered variance
Docs-waiver: docs/user-guide/results-assessment.md: it does not describe the clustered variance or its new private terms
Docs-waiver: docs/user-guide/sensitivity.md: it does not describe the standard error of a clustered limit
Docs-waiver: cluster_scores: an internal argument between the band builder and the multiplier draws

The next release notes should say which clustered standard errors move, from "What this changes".

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes: targeted modules ran locally, CI runs the rest
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4adPEiBKQTVZKLi2eg
