# X403: the interval that one split of a repeated fit shows

Opened on 2026-12-30 from X310's repeat reviews ([closed row](../../archive/closed/2026-12-30-X310.md), `independent-review-3.md`, section 3). It predates X310 and holds at every fold count. No page recommends these intervals; a user must select one split to see them.

**What is wrong.** A fit with `repeats=R` reports the median over its splits, and the records of the single splits are public, each with an ordinary interval and p-value.

| record | what it shows |
| --- | --- |
| `result.repeats[r].estimates` of `TMLE`, `LTMLE`, `SDR`, `IPSI` | an interval that leaves out how far the estimate moves with another split. At 2 to 4 folds a fit of that one split is refused (X310), and the record shows its interval as `experimental` |
| the same record of a `TMLE` fit at five folds | the label of the median, for example `T05.binary`, which measured the median of three and not one split |
| `RepeatFit.inference` | the status and standard error of the same split |
| `BlipProjectionResult.node_fit(t)` and `node_fits` | an `LTMLE` fit of one split that feeds the projection, also at 2 to 4 folds |

X310 added docstrings and a line in the user guide that say so. An estimate that is printed alone gives no such warning.

**Constraint.** Covariances, contrasts, ratios, bands and the truncation replays read these records with their curves, so the library needs them whole. Main carries the label of the report onto them on purpose (`carry_support`, `_following_report`).

**Questions for the plan.**

1. Can the public record be a restricted view: marked as one split, no inference below the floor of five folds, and no label that only the median earned?
2. Which readers in the library, the tutorials and the plots use the public record, and what do they need from it?
