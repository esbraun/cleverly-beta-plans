# X352 Repair the ratio of two policies that differ on few rows

Opened on 2026-12-28 by X334 (`8269e88d63:rows/X334/plan.md`), whose search found it. Not triaged.

## Finding

A risk ratio of two policies that agree on most rows takes the Wald interval on the log scale. The outcomes in the rows where the policies differ decide it, and their skewness is not corrected. Numpy draws of the influence curve, 6,000 a law (cells.py (`8269e88d63:rows/X334/evidence/cells.py`)), over 4,074 laws. Samples in which one side of those rows shows a single outcome value are left out of the table. With them the lowest coverage is .449, because the curve holds nothing of that side's variance. X334 adds a bound on it for the difference only.

| expected outcomes of the rarer kind, smaller side | laws | lowest coverage | laws under .93 |
| --- | ---: | ---: | ---: |
| .75 to 1.5 | 897 | .833 | 84 |
| 1.5 to 3 | 783 | .856 | 41 |
| 3 to 5 | 474 | .878 | 146 |
| 5 to 8 | 447 | .889 | 93 |
| 8 to 12 | 291 | .909 | 42 |
| 12 to 20 | 369 | .920 | 20 |
| over 20 | 813 | .931 | 0 |

The difference of the same two policies, on the skew-widened t of X334, covers .937 or more at every law.

## What to settle

1. Whether package fits show the same, and under which label.
2. Whether the skew-widened t of the log curve, with the added variance of X334, repairs it. That changes an interval, so the row is statistical.
