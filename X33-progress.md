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
| (e) SDR windows, (d) SDR trim | X4 | X4 adds the SDR call sites |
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
