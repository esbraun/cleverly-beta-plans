# X314 coupled outcome dispatch review, rev 12

Static review of library `0b96d4344a3..26a892ca2a3` against plans
`cc943352cb49`, [outcome scope](legacy-safety.md) and [finding 2](independent-plan-review-4.md).
**One major, no blocker.**

**Major. X141 source pin will fail.** `tests/unit/test_x141_p3_traced.py:21–35`
pins the full source of `_newton_logistic` via
`tests/diagnostics/x141_p3_c1/traced.py:218–225`. The signature and decisions
changed at `src/cleverly/fluctuation/iterative.py:1526–1597`. The traced copy
at line 89 still lacks `active`, now passed even for uncoupled ruled walks.
Synchronize the copy and its decision records before refreshing only this
pin, or keep the original pinned kernel intact with a separate coupled
solver. Retain the bitwise comparisons and note any shared test edit in the PR.

- `estimators/targeting.py:644–807,1052,1072,1227,1243,2045` covers initial
  and subsequent projection and mechanism fits and all eight reduction call
  sites including joint closing. Neither warning nor transaction state gates
  selection. Only unbounded relative iterative logistic last and best opt in.
  Plain, pooled, CTMLE, bounded, declared, linear and one-step paths retain
  dispatch. Existing reduction spies forward keywords and the public solver
  spy in `test_best_iterate.py:881` exercises bounded or one-step calls.
- Public `solve_fluctuation` and estimator signatures are unchanged.
  Module-exported `solve_submodel` gains the planned private keyword-only
  `_coupled=False` (visible on introspection). Existing calls remain valid.
- Invalid support raises before downstream use. Transactional reduction
  wraps numerical input errors with the cause and rolls back
  (`targeting.py:2371–2379`). Exact skipped-objective checks precede repricing
  (2057–2079). Unwrapped callers propagate errors.

No fits, tests, studies or fixtures. Gradient review is separate. The hold
and paired availability gate remain in effect.
