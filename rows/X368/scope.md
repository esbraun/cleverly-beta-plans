# X368 The learner diagnostics stop on a policy visit followed by a dose visit

Opened on 2026-12-28 from the [independent review](../X362/independent-review.md) of X362. This page gives the finding and its limits. It is not a plan.

## Finding

`result.diagnostics.learners()` raises `ValueError: zero-size array to reduction operation maximum which has no identity`. The fit itself returns. `nuisance_models()` and `run_all()` stop in the same way on `LTMLE`, the only estimator I ran them on.

| visit 1, visit 2 | `LTMLE` and `SDR`, one fold | four folds |
| --- | --- | --- |
| modified policy, then `Shift` | **stops** | **stops** |
| `Stochastic` policy, then `Shift` | returns | returns |
| fixed level, then `Shift` | returns | returns for `LTMLE`, `SDR` not run |
| `Shift`, then modified policy | returns | not run |
| modified policy at both visits, no dose | returns | not run |

A modified policy, then a visit with a level and a dose, gives a `CapabilityError` that names the visit. I did not check whether that refusal is intended.

Rank S3: a diagnostic stops without a usable message, and no number is wrong. It needs no fitted policy and is not caused by X362.

## Reproduction

[evidence/probe.py](evidence/probe.py), run as `probe.py LTMLE 1`, about a minute. Its output on main `59921343` is [here](evidence/output-main-59921343.txt). The four-fold runs were stopped by a time limit, so the output lacks their last cases.

## Where it stops

`PairBuilder.step` (`src/cleverly/validation/_weight_longitudinal.py:1590`), called by `cumulative_rows` (`:1702`). A dose visit has no matrix of level probabilities, so `reader.matrix(t)` has 0 columns there, and the maximum over the columns fails. The per-visit loop of the same file skips a visit with 0 columns (`IW_NO_LEVELS`, about `:961`). The cumulative loop has no such guard.

## Scope

In: the cumulative member on a plan with a dose visit, for both estimators, and why the table's other rows do not reach the line. Out: the balance table, which is [X367](../X367/scope.md).

Not settled: whether the cumulative member should be left out with a reason, as a visit with no levels is, or should use the dose visit's own ratio.
