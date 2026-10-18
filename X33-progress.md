# X33 progress (cloud session 7ib1e3)

Work branch `claude/project-thread-7ib1e3` in both repos. Plan: `X22-plan.md` Part II (rev 2).
X33 is planned to start on the main that contains X22. X22 waits on X32, and X14 and X4 are
not merged. So the session builds the parts that need none of them first, as X30 and X14 did.

## Implementation (cleverly-tmle)

| commit | part | content |
| --- | --- | --- |
| 44576ebc | (d) | `Targeting(ratio_trim=)` and `LTMLE(ratio_trim=)`: `longitudinal/ratio_trim.py`, the implied-mechanism composition with `g_bounds`, the `trimmed_ratio_plugin` record (six fields pinned), the support column `share_trimmed`, R-d1, R-d2, `_POINT_LONGITUDINAL_ONLY`, F30 in the roadmap. `tests/unit/test_longitudinal_ratio_trim.py` (29 tests) |
| 8a792e05 | (e) | `LongitudinalTreatment(markov_order=)`: windows in `LongitudinalData.history_design` and `sequential.outcome_design`, frames unchanged, R-e1, R-e2, R-e3 (held design without time-varying covariates), `markov_restriction(k)` text pinned. `tests/unit/test_longitudinal_markov_order.py` (48 tests) |
| c11759da | (j) | `ModelSpec(hazard_pooling=)` and `LTMLE(hazard_pooling=)` for the censoring mechanism: `longitudinal/pooled_hazards.py`, R-j1, the point refusal. `tests/unit/test_longitudinal_pooled_censoring.py` (12 tests) |
| bf503969 | merge | origin/main with X4 (SDR) and IPSI |
| f8e22f3a | (d), (e), (j) on SDR | `SDR(ratio_trim=)`: each partial weight is the product of trimmed per-node ratios (`sdr.trimmed_factors`), every fold at the pooled threshold. `IPSI` refuses `ratio_trim=` (`IPSI_RATIO_TRIM_REFUSAL`). SDR Markov witnesses and the per-fold pooled censoring fit |
| 4ca0fe0f | merge | origin/main with X41 (sequential baselines): the baselines refuse `ratio_trim=` and `hazard_pooling="pooled"` (`BASELINE_RATIO_TRIM_REFUSAL`, `BASELINE_HAZARD_POOLING_REFUSAL`); the pooled censoring branch keeps `censoring_models` aligned by node |
| 01a0dc03 | merge | origin/main with X22, X14, RM42b, X26, X40, X43, X44, X58 and later rows. The Markov window keeps main's mixed-node and dose-probe outcome blocks (`_policy_block`). `ParametricGFormula` refuses `markov_order=` (`GFORMULA_MARKOV_REFUSAL`) and, through the baseline class, `ratio_trim=` and pooled hazards |
| 4bbc528b | (e) | `markov_restriction(k)` enters `Identification.model_restrictions` for a design with `markov_order=` |

Exact laws used:

- (d) the two-node SMART law of `tests/unit/_known_mechanism_support.py`, with declared mechanisms.
- (e) two three-node binary laws in `tests/unit/_markov_law_support.py` (N = 2 * 4^7 rows,
  P_n = P_0): `markov1` (every nuisance reads the order-1 window) and `one_family` (mechanisms
  read the order-0 window, Y reads L1). Order 1 returns the truth on `markov1` through each
  family alone; order 0 misses it. Order 0 returns the truth on `one_family` through the
  mechanisms; the outcome regressions alone miss it.

## Waiting on other rows

| item | waits on | reason |
| --- | --- | --- |
| (i) node bounds | X22 | the bounded fluctuation composes with X22's `stopping`, `iterate` and `step_bound`, and its root-check failure uses X22's failure reporting. Building it before X22 would rewrite the solver twice |
| (e) restriction text in `Identification.model_restrictions` | X22 | X22 adds the field. The text exists as `markov_restriction(k)` and is pinned |
| (e) R-e3 for `survival_model="hazard"`, (i) and (j) on hazards | X14 | X14 adds the hazard model |
| fixtures `lmtp_trim.json`, `lmtp_history.json`, `survtmle_pooled.json` | the study queue | R runs. The cloud proxy denies CRAN, so the survtmle source cannot be read here. The fixtures are written with the study, after X22 |
| hex pins, A/B replay, `survival-node-bounds` | X22 | II-3.1 pins on the post-X22 main |

## Deviations from the plan

1. **R-d2 raises `MethodConfigurationError`, not `CapabilityError`.** `TMLEMethod.estimator_kwargs`
   raises `MethodConfigurationError` for every other point-treatment refusal, and the generic
   `_POINT_LONGITUDINAL_ONLY` message uses it too. The text is the plan's.
2. **The `trimmed_ratio_plugin` status is fit-level.** A fit takes it when any regimen's trimmed
   share is above 0, as II-2.1 step 5 says. On the SMART law a trim of `never` moves only
   non-follower entries and leaves that estimate unchanged; it still takes the status.
3. **A trim at a zero threshold is refused.** When `Q_q = 0` every ratio would be zero, so the
   fit raises `DataError` with the share of zero entries. The plan does not name this case.
4. **No Hoffman et al. (2024) quote in F30 or the docs.** arXiv is blocked by the proxy, so the
   quote could not be checked. F30 cites the remainder argument only.
5. **(e) mutation "static blocks kept on an IRLS learner" is a column-set check.** A kept static
   block is constant among the followers, and the learner wrapper drops constant columns before
   any fit. A mutant that keeps static blocks gives a bit-identical IRLS fit, so no fit can see it.
   The exact column tests pin that a static node adds no block.
6. **(e) rule nodes include point-mass policy nodes.** A policy node resolved as a rule
   (`Plan.point_mass_nodes`) adds its block in the window, as a rule node does.
7. **(j) declared retention.** A node whose retention the design declares keeps the declared
   value, and its rows stay out of the pooled fit. The plan does not name this case.
8. **(j) without censoring** the option changes nothing until X14 adds the hazards it also pools.
9. **SDR trim threshold.** Every cross-fitted fold trims its own mechanism's ratios at the one
   pooled out-of-fold threshold, as `lmtp` does. A fold's transform then reads its held-out rows
   through that one number, as a continuous node's bin edges already do in X4. A threshold from
   each fold's training rows would keep the transform fixed given the training rows. It was not
   chosen: the trimmed fit reports no interval, the two thresholds converge to the same `Q_q`,
   and only the pooled one matches `lmtp::cf_sdr` with fold-free ratios. That match is inferred from the source; the `lmtp_trim.json` fixture will check it.
10. **`IPSI` refuses `ratio_trim=`.** The plan names LTMLE and SDR only. An IPSI tilt node has no
    per-node density ratio in its weight.
11. **A tuned plan's training transform is trimmed at the same threshold.** On a cross-fitted
    population-target plan (X40), SDR's training transform reads the fold map's own numerator.
    Its partial weights take `min(r, Q_q)` of that map's ratios, at the one pooled threshold.
12. **The parametric g-formula refuses `markov_order=`.** Its simulation models read the full
    history, so a window would not reach them. The refusal is `api_redirection` and names the
    estimators whose node models read the window.
13. **Node bounds ship for the iterated mean first.** Bounded hazards need a new parametrisation of
    the hazard walk, and competing causes need their own treatment. Eric decides the scope on the
    thread card. Until then `node_bounds=` with `survival_model="hazard"` refuses with roadmap X78.

## A/B replay (II-B6), 2026-10-17

`replay --all --replicates 20 --jobs 3`, threads pinned to 1. Side A: main 1b7dfb7e (worktree, PYTHONPATH). Side B: branch 1722aa9a (worktree, PYTHONPATH). Both exit 0. `compare A B --rtol 0`: exit 0, "compare: equal" over 89 studies. The X33 defaults leave every registered study bit-identical.
