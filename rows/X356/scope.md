# X356 A doubly robust projection depends on the coding of its basis

Opened on 2026-12-28 by [X351](../../archive/closed/2026-12-28-X351.md), whose route check found it. Not triaged.

## Finding

`DRTMLE(effect_modification=)` changes with the units of the modifier at default settings.
[drtmle_coding.py](evidence/drtmle_coding.py), 600 rows, difference scale, in sample, the slope per
standard deviation of one modifier at cleverly-tmle `581e1a3a`:

| coding of the modifier (mean, SD) | slope | warning |
| --- | ---: | --- |
| 0, 1 | 1.05244 | none |
| 50, 10 | 1.05222 | none |
| 0, 1,000 | 1.05240 | the alternation ran out of rounds |

The likely cause, not checked: the reduced regressions are fitted for one basis column at a time, so another basis fits other regressions.

## What to settle

1. The cause, and the size of the effect against the standard error on harder laws and under each `guard`.
2. The repair: fit the reductions in a basis built from the design, or state the dependence. A repair changes estimates, so the row is statistical.

X351 leaves `DRTMLE` alone and gives a helper that builds such a basis.
