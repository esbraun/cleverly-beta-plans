# X359 The alternation of a doubly robust projection is unstable

Opened on 2026-12-28 by [X356](../X356/plan.md). Not triaged. Suggested S1 if the coverage below holds up in a triage run, since that interval is shown; S2 otherwise.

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

## The shown interval

With a declared mechanism the interval is reported. [cover.py](../X356/evidence/cover.py): `V`, `W` independent normals, basis `(1, V, W)`, an outcome regression that omits `VW`, in sample, nominal 0.95, coverage of the three coefficients:

| fit | rows (draws) | coverage | mean SE over SD |
| --- | --- | --- | --- |
| `DRTMLE` projection, cubic reductions | 1,000 (40) | 0.93, 0.78, 0.78 | 5.4, 4.0, 5.2 |
| | 4,000 (40) | 0.93, 0.98, 0.83 | 1.6, 1.8, 1.5 |
| linear reductions | 1,000 (40) | 0.95, 0.88, 0.95 | 0.96, 0.68, 0.78 |
| | 4,000 (40) | 1.00, 0.85, 0.93 | 1.3, 0.87, 0.89 |
| trees, 40 rows a leaf | 1,000 (40) | 0.45, 0.80, 0.63 | 0.38, 0.57, 0.58 |
| TMLE projection | 1,000 (40) | 1.00, 0.95, 0.95 | 1.1, 0.90, 1.1 |
| `DRTMLE` arm-mean contrast, cubic; linear; trees | 1,000 (60) | 0.97; 1.00; 0.78 | 1.0; 1.1; 0.62 |

The draws are few: a cell at 0.95 has a standard error of 0.034. Linear reductions are not consistent on this law, and the docs say that the variance is then misstated. The cubic ones are closer, and the mean standard error there is several times the spread, so single fits carry a very large one.
The registered study covers one law, with 4,000 rows, two terms and cubic reductions, and is calibrated there.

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
3. Whether the shown interval holds at more laws than the registered one, and if not, which fits must withhold it until the loop is repaired.
4. Whether the tree case, which arm means share at 1e-4, belongs here or is a property of trees.
