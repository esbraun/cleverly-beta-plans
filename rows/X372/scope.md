# X372 The hazard walk's default test reads the coding of a working model

Opened on 2026-12-28 from X351 ([archive](../../archive/closed/2026-12-28-X351.md)), whose independent review found it. Not triaged.

## Finding

`LTMLE(msm=, survival_model="hazard", targeting="one_step")` under the default test ends when the relative score of each coefficient's column is at most `tol`. That score reads the columns as coded. In a column such as `V + 1` the units without the feature enlarge the scale, so the unsolved equation of a rare group can fall below `tol`.

120 subjects, eight with the feature, no event among them, weight 0.001, `alpha=0.9999995`, at cleverly-tmle `f8088a90` and before X351 alike:

| feature coded | coefficient | verdict |
| --- | ---: | --- |
| 0/1 | 0.2170 | not converged |
| 1/2 | 0.0058 | converged, 0 steps |

The standard error is 0.90, so the estimate moves by 0.23 standard errors and nothing warns. It needs an event-free group, a weight far below the others and an `alpha` a thousand times closer to 1 than the default: with the usual weights or the usual `alpha` both codings read unconverged.

Script: [finished_hazard.py](evidence/finished_hazard.py) (`cell 0.001 0.9999995 0 relative`, then shift 1), with `finished_repro.py` beside it.

## What X351 did and left

Under a declared `stopping=` rule the walk no longer has this fault: `_TermRule._statistic` in `src/cleverly/longitudinal/hazard.py` reads a bound on the relative score of every column of every coding. X351 kept the default test bit for bit, because its plan promised that, and `docs/technical-reference/longitudinal-tmle.md` states the limit.

## Possible fix

Under the default test with `msm=`, accept a relative score at or below `tol` only when `_statistic` is at or below `tol` as well. It changes the verdict and the stop of such fits only, and may add a few steps to others. The default point solver has the lesser form of this: its inner exits read raw columns, so a design in very small units can end just short of `tol` and warn. Decide in triage whether that belongs here.
