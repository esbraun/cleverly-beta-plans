Implement. 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 rev 9 independent B2 repeat

Reviewed plans `3aca8f43eff7..d5d3a459e0c0828e15a11606bb75c25403adea63`
against [finding 1 and its response](legacy-review-8.md). Scope is the
coupled log-ratio amendment in [the plan](plan.md) and
[the appendix](legacy-safety.md#coupled-log-ratio-coefficients) only.
Library `codex/x314-treatment` at `066b8519f642729dfc5b031375858b3c8d8740d5`.
Static review. The independent hold remains in force. No run or merge clearance.

| Claim | Verdict |
| --- | --- |
| A returned projection needs its own verdict | Verified. The relative score at effect_modification.py:784-824 is an absolute scaled moment maximum. The returned convergence criterion is inclusive at 1e-10. Checking both verdict and finite score, coefficients and factorization before use preserves the Newton trial rules and domain refusals. |
| The checks cover every projection in the alternation and stitching | Verified. estimators/targeting.py:971-1036 reads each stratum or fold before design construction and updated estimates before shift comparison. The separate stitched call at estimators/tmle.py:10637 through estimators/targeting.py:879-892 is covered. The stratified and folded controls are separate variants as required by targeting.py:974-975. |
| The final reader can fail independently | Verified. targets/base.py:644-655 dispatches to inference/influence.py:5938-5986, which projects afresh and currently discards the block solve status. The planned explicit context, checked factorization and per-block checks protect the dependent point and curve through publication while preserving the difference and ordinary working-model routes. |
| The control exposes the original defect | Verified analytically. For a unit intercept and equal .5 means the initial beta is zero, the moment is zero and the Jacobian is .25. Balanced labels within each arm give zero outcome score. A failed verdict at unchanged beta therefore defeats a shift-only check. The separate invalid-input and solve mutations, successful control and paired reporting-only failure cover the amended contract. See tests/unit/test_effect_modification_exact.py:285-286 for the supported basis. |

Finding 1 is resolved in the plan. No further findings or remedies.
