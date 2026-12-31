# X361 An arm mean of DR-TMLE with declared probabilities undercovers with flexible reduced regressions

Opened on 2026-12-28 by [X359](../../archive/closed/2026-12-30-X359.md). **S1** as of 2026-12-30. [The new spline screen](probes/findings.md) reaches `supported` fits. The table below records the original S2 screen.

## Finding

With `treatment_probabilities=` the regression `g_r2` estimates zero, so equation (10) moves the outcome regression along noise. For an arm-mean contrast with tree reductions the interval is then far too short. [armmean.py](evidence/armmean.py) at cleverly-tmle `6c3037aeb`: law `two`, a wrong outcome regression, in sample, 1,000 rows, 200 draws, nominal 0.95:

| guard | trees, 40 rows a leaf: coverage, SE over spread | cubic |
| --- | --- | --- |
| both (default) | **0.690**, 0.54 | 0.980, 1.11 |
| `("g",)` | **0.795**, 0.67 | 0.965, 1.01 |
| `("Q",)` | 0.945, 0.99 | 0.945, 1.01 |
| none (TMLE) | 0.925, 0.95 | 0.925, 0.95 |

Every fit passes `score_check`, or all but 1%.

### The label

[armlabel.py](evidence/armlabel.py), same commit, default guards, 1,000 rows, 200 fresh draws a row, the library's own interval and label. Monte Carlo error is 0.034 for the trees and 0.017 for the supported fits.

| law, outcome | regressions | label | fits | coverage |
| --- | --- | --- | --- | --- |
| `strong`, binary | trees | `experimental` (row D06.qg, in sample with a learner outside the Donsker classes) | 200 | **0.635** |
| `two`, binary | trees | `experimental`, same reason | 200 | **0.655** |
| `strong`, `two`, continuous | trees | `experimental` (no registered study) | 200, 200 | **0.700**, **0.700** |
| `strong`, `two`, binary | cubic | `supported` | 174, 173 | 0.948, 0.965 |
| the same | cubic | `experimental` (few effective rows) | 26, 27 | 1.000, 0.963 |
| `strong`, `two`, continuous | cubic | `experimental` (no registered study) | 200, 200 | 0.980, 0.980 |

Cross-fitting satisfies the Donsker gate, but no registered row covers a cross-fitted fit with declared probabilities, so tree fits read `experimental` there too ([armlabel_routes.py](evidence/armlabel_routes.py)), with `reduced_crossfit="foldwise"` and `"pooled"` and at every guard. Their coverage was not measured.

## What to settle

1. Whether (10) should be left out for arm means with declared probabilities, as X359 does for projections. The registered known-mechanism study is calibrated with cubic regressions, and there (10) also narrows the interval (spread 0.090 against 0.107), so the change has a price and moves registered cells.
2. Whether the shift form of X359's plan, section 2, fits arm means.
3. The same with an estimated mechanism, whose interval is shown for arm means.
4. The form of X359's plan rev 4 (the ordinary TMLE minus one term of known mean zero, no equation (9) or (10)), with `Q_r` read at the nearest training index of the arm. A cubic reduction read at a site without one arm is extrapolated; for projections that cost up to 0.09 of coverage. Not measured for arm means.
5. The label: the Donsker gate admits a spline reduction with any number of knots. For a projection, 100 steps at 1,000 rows read `supported` and cover 0.78 to 0.84. Not measured for arm means.
