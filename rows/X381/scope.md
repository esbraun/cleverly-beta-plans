# X381 scope

**Problem.** `assess_score` gives a wrong calibration, with an interval and no warning, when the score is in extreme units. The calibration should not depend on the unit: the intercept keeps its value and the slope scales. For a 0/1 score it holds from 2e-10 to 3e9, up to a small drift, and fails at 1e-10 and below and at 1e10.

Found by [X343](../../archive/closed/2026-12-29-X343.md) while its tests met `tests/unit/test_score_silent_cells.py`. The numbers are the same on cleverly-tmle main `15be3f69`. The data are `frame(pattern(1_200, 0.0, 1.0))` of that module, with `S` multiplied by the unit. The slope and its standard error are read back in the unit 1.

| unit | intercept (SE) | slope (SE) |
| --- | --- | --- |
| 1 | .1633 (.0393) | .1077 (.0553) |
| 1e-8 | .1650 (.0395) | .1076 (.0556) |
| 1e8 | .1700 (.0403) | .0989 (.0563) |
| 1e-10, 5e-11 | .2189 (.0278) | .0002 (.0003) |
| 1e10 | 0 (0) | .2689 (.0393) |

**Likely cause.** Not confirmed. The pooled fluctuation of the score takes the columns `(1, s)` in the units of the data, and a rank rule drops the small one. The drift at 1e-8 and 1e8 also says that the stopping rule reads the units.

**Where.** `score_assessment` and `_corrected_scores` in `src/cleverly/effect_curves.py`, and the fluctuation they call.

**First step.** Fit the calibration on a score of unit length and scale back, then ask for equal results over all units. `assess_score` with several scores in different units needs the same check.

**After it.** `test_the_unit_of_a_score_moves_no_label_of_its_calibration` accepts two statuses in the extreme units because of this bug. Make it strict again.

**Severity.** S1. At every unit tried (1, 1e8, 1e10, 5e-11) the assessment and each of its estimates read `supported`, and no warning appears. At 1e-10 the interval of the slope excludes the right value by hundreds of standard errors. The [severity rule](../../external-review/external-follow-up-audit.md#9-severity-and-confidence) has no discount for rare inputs, but the order of work can have one: a score needs values near 1e-10 or 1e10, such as a raw time stamp in nanoseconds or an unscaled density. Until the fix, a user can rescale the score.
