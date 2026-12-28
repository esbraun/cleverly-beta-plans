# Support registry figures that batch L found out of date

Batch L read the support registry against the registered records and did not edit it. X364 owns
these edits. Each line gives the registry's figure, then the registered one.

| row | figure | registry | registered |
| --- | --- | --- | --- |
| D01 | coverage lower limits | .8864 to .9385 | .8921 to .9428 |
| D01 | SE ratios | .9888, .9671 | .9901, .9730 |
| D02 | treatment-correct SE ratio | .9998 | 1.0022 |
| D02 | calibration coverage | .9300 to .9597 | .9321 to .9614 |
| D02 | calibration SE ratio | .9258 to 1.0123 | .9281 to 1.0148 |
| D02 | n = 500 SE ratio | .9888 | 1.0021 |
| D03 | truth failures | two | one |
| D03 | V=2 coverage | .9000, .9388 | .9400, .9692 |
| D03 | SE ratios | .9902, .9505, .9364, 1.0627 | .9963, .9630, .9504, 1.0977 |
| D03 | calibration coverage | .9069 to .9380 | .9372 to .9626 |
| D03 | calibration SE ratio | .9294 to 1.0112 | .9592 to 1.0438 |
| D03 | reported efficiency | 1.0296 to 1.0653 | 1.0626 to 1.0999 |
| D09 | F4 check | failure | pass |
| D09 | coverage | .9287 to .9537 | .9305 to .9552 |
| D09 | SE ratio | .9294 to 1.0000 | .9334 to 1.0043 |
| D09 | efficiency | .9980 to 1.0008 | 1.0023 to 1.0051 |
| C02.greedy | coverage limits | .8965 to .9627 | .9118 to .9720 |
| C10.in_sample | coverage | .9263, .9318 | .92875, .9365 |

The builder read these figures from the committed records. Read each one again before you edit the
registry.
