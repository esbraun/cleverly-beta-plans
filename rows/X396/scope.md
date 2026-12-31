# X396: AdaptiveIPTW contrasts of two policies miss the hidden variance

Opened on 2026-12-30, found while [X384](../X384/scope.md) was ranked again.

**What is wrong.** X334 (`8269e88d63:rows/X334/plan.md`) repairs the interval of a contrast of two policies that differ on few rows. Its build `61b1a14a` (cleverly-tmle PR 1361) puts a policy record on the means of `TMLE` and the longitudinal estimators. The means of `AdaptiveIPTW` have none, and the contrast has no variance added. It also keeps its label, although X334's plan (section 3, item 2) says that a difference without a record reads `experimental` and that no such route may be `supported`. With a declared treatment chance and a fixed-basis reduced regression the contrast matches the rows `AI.known_regimes.targeted` and `AI.known_regimes.targeted.repeated`.

**Evidence** ([adaptive_median.py](evidence/adaptive_median.py), [output](evidence/adaptive_median.txt)), 600 fits each, on that build. "Treat only in S" against "never treat". 4,000 rows, S is 5%, chance of treatment .1, risk .2 outside S and .1 in S at either level. About 2 events are expected among the 20 treated rows of S.

| splits | label | covers |
| ---: | --- | ---: |
| 1 | `supported` in all 600 | .860 |
| 5, median | `supported` in all 600 | .862 |

The Monte Carlo error is .014. The fault is not one of the median: one split has it too. The library's main branch builds the interval the same way, by reading. It was not run there.

**Severity: S1.** A `supported` interval covers .86 with no warning.

**Questions for the plan.**

1. Can X334's build take the route in before it merges? Its rule is ready, and the records need the same chances, predictions and residuals. If not, the label must at least turn `experimental` there, as X334's plan asks.
2. Which residual and weight enter the record under `form="targeted"` and `form="one_step"`? The reduced regression adds a second part to the curve.
3. Which other estimators report a contrast of two policies without a record? List them by a scan of the support rows and not by hand. `G41.ltmle_repeated_classifier` was not checked.
4. The repeated fit needs X384's answer as well.

## Decided on 2026-12-30

X334 takes the label: these contrasts read `experimental` there before its merge (review (`8269e88d63:rows/X334/build-review-flag.md`), finding 5). This row keeps the interval, and `supported` comes back with it. With the label in place the finding is no longer a `supported` interval that misses.

- **Question 1:** the interval does not go into X334. The rule adds a sound part at two of three laws ([aiptw_rule.py](evidence/aiptw_rule.py), 400 fits each, 4,000 rows): .980 from .828 at the law above and .978 from .902 where S has a small part with a high risk. With a risk of .3 in S the normal interval covers .918 without the part and .920 with it, so the skew-widened t must be tried too.
- **Question 2 is open.** That trial reads the residual from each policy's weighted mean and has no predictions, so the third set of cuts is empty.
- **Question 3:** a scan of the 215 support rows that can hold two policies finds no other `supported` route without a record, beside medians. Eight rows could not be read (list (`8269e88d63:rows/X334/build-review-flag.md`)). `G41.ltmle_repeated_classifier` has a continuous outcome, which the rule does not cover.
