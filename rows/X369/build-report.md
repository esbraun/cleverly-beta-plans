# X369 build report

Built from [plan](plan.md) rev 6 on 2026-12-30. cleverly-tmle branch `claude/project-thread-bt78xb`, head `9f9899c2`, merge base with main `3896fb6b`. Read the change with `git diff 3896fb6b...9f9899c2`.

The [independent review](independent-review-check.md) led to repairs after this report, at `b620886c`.

## What changed

- `LTMLE(cluster_variance="jackknife")`: each refit takes the policies that the folds of the full fit got. The fitting step no longer runs in a refit.
- An estimate that reads a policy fitted at a visit with categories says in its support reason, and once in the summary, that near a tie of two policies the interval can cover less. The label stays `experimental`.
- Several splits given to `refit` are refused for a fold-average target under either variance, before the step runs, and for the jackknife of any plan before any learner. Before, the jackknife read the first split only.

## Departures from the plan, for the reviewer to judge

1. The sentence on ties reads `data.node_kind(time) != "continuous"`. The trial patch used `is_continuous_node`, which raises at a visit that holds a category and a dose. Such a mixed visit now carries the sentence.
2. The stored draw (`result.repeats[0]`) and the copies inside a contrast (`components`) carry it too, each by its own interval.
3. The refusal of several supplied splits also covers `replicate_variance="refit"`. That covariance reads the first split only as well.
4. The tests are a module of their own, `tests/unit/test_cluster_jackknife_fitted.py`, at five folds and 15 clusters, since main refuses one split of two to four folds (X310).

## Checks

| check | result |
| --- | --- |
| T1: refits equal refits by hand that call the step again | equal in every bit, on weights, survival, competing risks, repeated outcomes, one visit and a vector visit |
| four wrong indices of the held policies (fold, visit, regimen, first fold only) | each fails T1 |
| fits of static and constant-step plans against main, both variances | equal in every bit (measured at `b9b651de` against `efd57bf0`) |
| T8, class `TestTheLimitNearATie`, and T9, class `TestSeveralSuppliedSplits` | pass |
| new module, 35 tests | pass |
| related modules after the merge of main | 579 pass |
| static tier after the merge | 12,260 pass |
| mypy, ruff | clean |
| docs build with `-W` | clean at `a5522776`; not repeated after the merge of main |

Not run here, left to CI: the whole fast suite, `test_capability_row_sweep.py`, and `test_longitudinal_mixed_node.py::test_every_reader_of_a_mixed_node_result_returns_or_refuses`, which takes over 100 seconds on main too.

No study reruns. The fits of `few_cluster_floor_ltmle` have no fitted policy, and its result stands.

## For the pull request

- Release note: the cluster jackknife of a fitted policy can get much narrower. Near a tie of two policies it can cover less than before: 89% where it covered 96%.
- Shared tests edited: the spies in `test_fitted_policy.py`, `test_mtp_joint_tuning.py` and `test_mtp_tuned_caps.py` take the optional argument `held`.
- Name the refusal for `replicate_variance="refit"` and its test, `test_several_supplied_splits_refuse_the_refit`.
- `tests.docs_impact` lists six pages that the change does not touch. Read each before waiving it: `technical-reference/index.md`, `technical-reference/point-treatment-tmle.md`, `user-guide/estimands.md`, `user-guide/longitudinal-estimators.md`, `user-guide/longitudinal.md`, `user-guide/policies.md`.
- After the independent review: a cross-fitting split given to `refit` is refused for `replicate_variance="refit"` on `LTMLE` and on `TMLE`. Tests: `test_supplied_splits_refuse_the_refit` (it replaces `test_several_supplied_splits_refuse_the_refit`) and `test_a_cross_fitting_split_given_to_refit_refuses_the_replicate_refit`.
- One more shared test edited: `test_design_width_longitudinal_sites.py` lists the new step `without_policy_tie`.
