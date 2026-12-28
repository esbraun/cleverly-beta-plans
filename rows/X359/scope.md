# X359 The alternation of a doubly robust projection is unstable

Opened on 2026-12-28 by [X356](../X356/plan.md). Not triaged. Suggested S2: the fit reads as converged, and its number depends on rounding.

## Finding

A guarded `DRTMLE(effect_modification=)` fit can move by a standard error when its mechanism changes by 1e-12 on the logit. An arm-mean fit moves by about 1e-12.
[jitter.py](../X356/evidence/jitter.py) ([output](../X356/evidence/results.txt)) at cleverly-tmle `581e1a3a`: 600 rows, in sample, 5 draws, basis `(1, V)`, moves in standard errors (median, largest):

| fit | change of 1e-12 | change of 1e-4 |
| --- | --- | --- |
| arm mean, both guards (10 draws) | up to 2e-12, 1e-11 | trees 1e-1 to 2e-1, **4**; linear 2e-4, 1e-3 |
| projection, guard `("Q",)`, linear | 1e-2 to 1e-1, **0.4**, every fit "tolerance" | 4e-2 to 6e-2, 0.4 |
| projection, both guards, linear | 5e-4 to 2e-2, **1** | 2e-3 to 3e-2, **7** |
| projection, guard `("g",)`, linear | up to 5e-12, 2e-11 | 4e-4, 2e-3 |
| projection, any guard, trees | up to 2e-12, 6e-12 | 6e-2 to 6e-1, 1 |

## Likely cause of the linear case

Equation (9) tilts the mechanism along `Q_r,j / g` for each arm and term. With reductions linear in `g`, these four columns span three functions, `1/g_1`, `1/g_0` and 1. The bounds of `g` break the collinearity at a few rows. That leaves a direction with a singular value near 1e-5
([trace.py](../X356/evidence/trace.py)). Newton then takes coefficients of 1e7 along it and moves `g` by up to 0.28, after rounds in which the tilt had settled. The registered study uses cubic reductions and shows it only faintly: 3e-4 of a standard error at a change of 1e-6.

## Tried

[ranked.py](../X356/evidence/ranked.py) drops directions by eigenvalue, and directions whose score is already negligible. With both, linear reductions:

| guard | change of 1e-12 | change of 1e-4 |
| --- | --- | --- |
| `("Q",)`, 8 draws a law | 2e-12 to 9e-12, 4e-3 | 1e-4, 6e-3 |
| both, 5 draws a law | 3e-12 and 2e-3, 0.4 | 3e-4, 0.6 |

That is a large gain under guard `("Q",)`, but most of those fits then exit on "stall" instead of "tolerance". With both guards large moves remain, so equation (10), whose covariate vanishes at a correct mechanism, needs its own answer.

## What to settle

1. Whether the loop has several solutions, or one that it fails to reach.
2. A solve of equations (9) and (10) that never follows a direction whose score is negligible, with a bound on what that leaves in the influence curve.
3. Whether the tree case, which arm means share at 1e-4, belongs here or is a property of trees.
