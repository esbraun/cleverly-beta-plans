# Declared before the draws: does an open refit make the shown standard error wrong?

The review of plan rev 1 stands: a jackknife must describe the estimate that is reported, so the measure
is the sampling spread of that estimate and not the standard error of a solved fit. The rule under test (rule 5)
keeps the user's controls and centre and withholds an interval when a refit is open: it has no finite-solution
status (separation) and did not converge. Item 3.5 of X369's plan is the wider form: any flag on any refit.

With the default controls rule 5 takes nothing that main shows: D1 of [declared-settle.md](declared-settle.md) ran this
check on 648 fits. What is not known is whether the intervals it takes under other controls are wrong.

[small.py](small.py), main at `2e70534f`, 400 samples from seed 46000, all settings on the same samples:

| law | settings |
| --- | --- |
| A: point ATE, JK1, 20 groups of 15, 45% events | default; step bound .1 with 5 steps; step bound 1e-5 with 1 step; step bound .05 with 20 steps under `relative`, `sample_size`, `scaled_var` |
| B: as A, outcome model shrunk (C=.04) | default; step bound .1 with 5 steps |
| C: point ATE, JK1, 20 groups of 48, 6% events | default; `submodel_alpha=.99` |
| D: `LTMLE` jackknife, 8 clusters of 12, rates .05 and .32 | default; node bound .03 |

For each setting and estimate, among the intervals main shows: the group rule 5 takes and the group it keeps, how many X369's
item takes, the RMS standard error over the RMS deviation from the setting's mean estimate, and coverage of the truth beside the
default fit's on the same samples. A group is **unsound** when the ratio is under .90 or its coverage is more than .03 under the
default fit's there. Groups under 40 intervals are not judged.

**Decision.** Rule 5 becomes the plan when the judged groups it takes are unsound for more than half of the intervals it takes.
Otherwise it takes sound intervals, as the first rules did, and the row closes with a documented limit.
