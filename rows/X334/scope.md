# X334 Shorten the asymmetric interval of a contrast between two nearly equal means

Opened on 2026-12-25 by [X331](../../archive/closed/2026-12-28-X331.md) (its `independent-plan-review-check.md`), "Existing behaviour of the library found on the way", item 1. Triaged on 2026-12-27, below.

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

## Triage

Checked on 2026-12-27 at cleverly-tmle `0c2e4d0b`. **S1**: the filed finding is only half of it. The interval can also be too short on one side, and then a `supported` 95% interval misses far too often.

**Why.** Each limit reads one arm's lower half-width and the other arm's upper one. With z the critical value, s the arms' SE, sd the SE of the difference and p the mean, each lower limit's distance is, to second order,

`z sd sqrt((1 - rho^2) + (rho - kappa)^2)`, with `rho = (s1 - s0) / sd` and `kappa = z s^2 (1 - 2p) / (p (1 - p) sd)`.

The upper distance has `rho + kappa`. When the two means share most of their curve, `kappa` is not small. If the larger mean also has the larger SE, the lower limit moves in toward the estimate while the upper one moves out. The total length then looks normal, which is why the first table shows a ratio of 1.00.

**Package fits** ([triage_package.py](evidence/triage_package.py)). Known treatment chance .5, odds times 2 against the natural course, 20,000 rows, risks .0091 and .00091 (about 100 events). The row is `T31.incremental` and the label is `supported`. Over 400 fits the interval covers **.86**, with every miss on the lower side. The Wald interval of the same fits covers .94.

**Grid** ([grid.py](evidence/grid.py), then [grid_reachable.py](evidence/grid_reachable.py)). 1,184 laws of a tilt against the natural course with a known mechanism, 20,000 draws each, at least 5 expected events in each arm and odds from .5 to 2. MOVER covers under .93 at 42 of them, and Wald at 85, but MOVER falls much lower (.823 against .912). At 499 laws MOVER is over 1.5 times as long as Wald.

| rows | events, treated and untreated | treated | odds | MOVER | Wald | length, MOVER over Wald |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 20,000 | 60 and 6 | .5 | 2 | .823 | .948 | 1.14 |
| 1,000 | 60 and 6 | .5 | 2 | .846 | .944 | 1.10 |
| 20,000 | 200 and 47 | .3 | 1.25 | .869 | .953 | 1.18 |

Corrected on 2026-12-28. The first version of this table had laws with almost no events in one arm, whose interval the package withholds, and a curve for the natural course that a known mechanism does not have.
