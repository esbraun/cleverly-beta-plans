# X345 Withhold the interval of an estimate that reads an arm whose cost never varies

Opened on 2026-12-25 from finding T1 of the [third X337 implementation review](../../archive/closed/2026-12-29-X337.md). Checked on cleverly-tmle main `467d1647`.

## Finding

When every row of one treatment arm shows the same outcome, the data say nothing about that arm's spread, and the plug-in standard error leaves it out. For a yes/no outcome every estimate that reads the arm withholds its interval (`constant_arm_cell_plugin`). The check runs for a yes/no outcome only (`src/cleverly/estimators/tmle.py:11219`). For a cost with a control arm that is all zero, the interval is shown.

## Severity

S1. On main, `att` or `atc` asked for alone reads `supported` under row T02.continuous, with a coverage of 0.

## Evidence

[probes/cost_arm.py](probes/cost_arm.py): 480 draws of n = 1,000, `q_bounds=(0, 3000)`, default folds, linear outcome model. The cost has mean 5 in arm 1. In arm 0 it is positive with probability .002 and then has mean 1,000, so the true control mean is 2 and every true effect is 3. One draw was refused because a cost lay outside the declared bounds.

| arm 0 | draws | estimate | coverage | mean estimate | mean SE |
| --- | --- | --- | --- | --- | --- |
| all zero | 190 | `att` | .000 | 5.01 | .19 |
| all zero | 190 | `atc` | .000 | 4.98 | .21 |
| all zero | 190 | `ate` | .137 | 3.50 | .17 |
| all zero | 190 | `ey0` | .000 | 1.50 | .05 |
| has a cost | 289 | `att` | .979 | 1.81 | 2.59 |

`ate` and `ey0` sit on the targeting floor (.0005 of the declared range), which [X337](../../archive/closed/2026-12-29-X337.md) removes. X337 withholds them when the constant is an end of the range, and labels `att` and `atc` experimental. It leaves their intervals.

A constant inside the range is shown as well: with arm 0 at 5 in every row and bounds 0 to 100, `ey0` reads 5.000 with a standard error of 0.

## Why no open row covers it

- X336 ([PR 1333](https://github.com/esbraun/cleverly-tmle/pull/1333), in main): score calibration of a yes/no outcome, and empty arms under replicate weights.
- [X343](../../archive/closed/2026-12-29-X343.md): longitudinal working models under a linear link.
- [X327](https://github.com/esbraun/cleverly-beta-plans/blob/1d7f3c3b926cde32cde52e436c9c4214b039aa89/rows/X327/scope.md): structural nested means only.
- X319 (closed): projection coefficients that few rows decide.

## First step

Map every estimator that reads an arm of a continuous outcome, then plan on top of X336 and X337.
