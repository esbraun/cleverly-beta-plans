# Fix-10 diagnosis

Recorded 2026-11-13 at cleverly-tmle main `0ffb28e5`.

## Symptom

X70 (plan rev 2.5, plans branch `claude/project-thread-tkiwcw`, `rows/X70/plan.md`) found that the
per-horizon hazard fit (`survival_model="hazard"`, `targeting="iterative"`) with `step_bound=` and
the default `step_search=True` settles at a relative score between 1e-9 and 1e-8 and reports
`converged=False` at the default `tol=1e-10`, although the estimate is right. X70 part (c) works
around it with `tol=1e-7` in `tests/unit/test_hazard_mtp.py` (branch `claude/x70-part-c`,
`SETTINGS`). X70 also saw one two-cause case reach 3.3e-5 (asked the X70 thread for the case).

## Cause

`_bounded_hazard_step` (`src/cleverly/longitudinal/hazard.py:1690-1727`) and the point fit's
`_bounded_step` (`src/cleverly/fluctuation/iterative.py:930-996`) take the step length as the
minimiser of the loss along the normalised score `d` over `[0, delta]`, by
`scipy.optimize.minimize_scalar(method="bounded", xatol=_STEP_SEARCH_XATOL)` with
`_STEP_SEARCH_XATOL = sqrt(eps) = 1.49e-8` (`iterative.py:927`).

Two limits stack:

1. `xatol` is absolute. Near the root the needed length `t*` is about `|s| / curvature`, so once the
   score is about 1e-8 the needed length is below `xatol`, and the search returns one of its own
   sample points instead.
2. Any minimiser found by comparing loss values is resolved at best to about
   `sqrt(eps) * sqrt(L / L'')`, because the loss changes by `L'' dt^2 / 2` while its value carries
   rounding of `eps * L`. A smaller `xatol` cannot fix this.

## Evidence

`rows/Fix-10/diag_step_search.py` (run from the cleverly-tmle root with `PYTHONPATH=.`) takes the
one-cause `survival_law()` of `tests/discrete_law_point_survival.py` (n = 32,768, three static arms)
with the wrong `ArmOnly` hazard learner, and calls `solve_per_horizon` with `step_bound=0.5`,
`tol=1e-10`, spying on each step. Output at max_iter 60:

| horizon | converged | iterations | final relative score | minimum |
| ---: | --- | ---: | ---: | ---: |
| 1 | yes, by luck | 34 | 4.3e-11 | 4.3e-11 |
| 2 | yes, by luck | 42 | 4.8e-11 | 4.8e-11 |
| 3 | no | 60 | 8.6e-9 | 1.0e-10 |

The relative score falls by a factor of 10 to 100 per iteration down to about 1e-8 (iterations 0 to
5), then wanders between 5e-10 and 1.3e-8. From then on the searched length is always one of the
values 6.939797e-09, 5.042552e-09, 9.256085e-09, 9.219042e-09 (the bounded search's own sample grid,
37 to 38 evaluations each), whatever the score. Through `LTMLE.fit` with max_iter 200 (scratch
`repro2.py`), horizon 3 needed 139 iterations, its last step landing by chance at 2.3e-12; horizon 1
with max_iter 200 in another run ended unconverged at 8.3e-10 after 200 iterations.

The point fit has the same floor: `tests/unit/test_step_bound.py:786-806`
(`test_the_search_reaches_the_tolerance_with_a_sufficient_iteration_budget`) pins that a default
walk may end unconverged with `1e-10 < relative < 1e-7` and needs `max_iter=1000`.

## Not the cause

- Steepest descent along the normalised score with an exact line search converges linearly over
  several targets; the early iterations show that rate (factor 10 to 100 per iteration), which
  continues below 1e-8 only once the length is resolved.
- The estimate is right: the stall sits at a score of 1e-8, which moves the estimate by about that.

## Where `step_bound=` runs in registered evidence

- `option-stopping-point` (`tests/studies/canonical_option_stopping_point.py:89-113`): point TMLE,
  `stopping="sample_size"`, `step_bound=0.05`. A declared rule stops far above the floor, so each
  step moves by at most about `xatol`.
- tmle3 parity fixture (`tests/canonical/option_fixtures/parity.py:285-337`): step counts equal,
  epsilon and estimates at 1e-6.
- No registered hazard study uses `step_bound=` (X70's pending ones do).
