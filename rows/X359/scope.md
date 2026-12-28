# X359 The alternation of a doubly robust projection is unstable

Opened on 2026-12-28 by [X356](../X356/plan.md). **Triaged on 2026-12-28: S2** ([Triage](#triage)). The plan is [plan.md](plan.md).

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

## An unsolved alternation shows its interval

With a declared mechanism the interval is reported, also when the alternation stops without solving its equations. [cover.py](../X356/evidence/cover.py): `V`, `W` independent normals, basis `(1, V, W)`, an outcome regression that omits `VW`, in sample, 40 draws, nominal 0.95.
Coverage of the three coefficients by the plain Wald interval, split by `score_check` in the [repeat review of X356](../X356/plan-review-r2.md) (finding 14):

| reductions, rows | `score_check` fails | all | where it passes | where it fails |
| --- | --- | --- | --- | --- |
| cubic, 1,000 | **31 of 40** | 0.93, 0.78, 0.78 | 1.00, 0.89, 1.00 | 0.90, 0.74, 0.71 |
| cubic, 4,000 | **18 of 40** | 0.93, 0.98, 0.83 | 0.95, 1.00, 0.86 | 0.89, 0.94, 0.78 |
| linear, 1,000 | 2 of 40 | 0.95, 0.88, 0.95 | 1.00, 0.92, 0.97 | 0, 0, 0.5 |

- In the first cell 30 of 40 records carry `failure="max_iter_reached"`, 2 fits raise a convergence warning, and the interval is shown in about 9 of 10. The interval as the library reports it, with its own corrections, covers 0.92, 0.78, 0.80 where shown.
- The mean standard error of the cubic cells is 1.5 to 5.4 times the spread, so a few fits carry a very large one. Trees with 40 rows a leaf cover 0.45, 0.80, 0.63, and the arm-mean contrast shares part of that (0.78 in 60 draws).
- On the same draws the TMLE projection covers 1.00, 0.95, 0.95, and the arm-mean contrast of `DRTMLE` 0.97 (cubic) and 1.00 (linear).
- Limits: a cell at 0.95 has a standard error of 0.034. Linear reductions show no fault within that. "Cubic" sets two of the three reduced learners, and the residual learner stays linear, while the registered study sets all three. That study covers one law with two terms at 4,000 rows and is calibrated there.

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
3. Whether a guarded fit whose record has `failure` set, or that fails `score_check`, must warn and withhold its interval. This can ship before the loop is repaired.
4. Whether the tree case, which arm means share at 1e-4, belongs here or is a property of trees.

## Triage

At cleverly-tmle `6c3037aeb`, by [measure.py](evidence/measure.py) ([output](evidence/results.txt), and the [rule](evidence/severity-rule.txt) fixed before the deciding run).

- **Label.** A fit that fails `score_check` already reads `experimental` and names the unsolved equations. Fits with a continuous outcome or trees read `experimental` too. What can read `supported` is an in-sample fit with a binary outcome, declared probabilities and linear or cubic reductions that solved.
- **Those cover near 0.95.** Law `strong`, 2,600 fresh draws: 0.942, 0.920, 0.932 at 1,000 rows (878 intervals) and 0.926, 0.959, 0.967 at 4,000 (338). The TMLE projection covers 0.94 to 0.95.
- **Not solving is not what loses coverage.** Failing fits cover 0.958, 0.941, 0.943 at 1,000 rows, the passing ones 0.937, 0.926, 0.933. The losses come from equation (10), which has nothing to correct when the probabilities are declared, and which solved fits carry too. The 40 draws above did not show this: over 193 intervals the cubic cell at 1,000 rows covers 0.964, 0.907, 0.896.
- **The questions above.** 1: the loop follows collinear columns (its unsolved equation is (9) in nearly every failing fit). 2 and 4: the plan drops the loop for projections. The tree case belongs here for projections, and arm means go to [X361](../X361/scope.md). 3: no.
