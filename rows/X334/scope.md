# X334 Shorten the asymmetric interval of a contrast between two nearly equal means

Opened on 2026-12-25 by [X331](../X331/independent-plan-review-check.md), "Existing behaviour of the library found on the way", item 1. Not triaged.

## Finding

The MOVER limits of a contrast (`mover_ci`, `src/cleverly/inference/influence.py`) combine two asymmetric arm limits. When the two means have a correlation near 1, their asymmetry does not cancel and the interval is far too wide. Coverage is safe. Power is lost, on a row that reads `supported` (`T31.incremental`).

## Evidence

The check's simulation: known mechanism, in sample, 1,000 rows, 1,500 fits.

| tilt against the natural course | coverage, MOVER | coverage, Wald | length, MOVER over Wald |
| --- | ---: | ---: | ---: |
| odds x1.05 | .9993 | .9600 | 1.83 |
| odds x1.1 | .9893 | .9607 | 1.27 |
| odds x1.25 | .9647 | .9600 | 1.05 |
| odds x2 | .9613 | .9593 | 1.00 |

At 300 rows and x1.05 the test of no effect rejects in .15 of fits against .97 for Wald.

## What to settle

1. Which contrasts reach it, and how often.
2. Whether another combination of the arm limits, or the Wald interval near correlation 1, keeps coverage and the length.
3. Whether the limits can stop widening as the level rises (check, finding 2: seen on hand-built moments only).
