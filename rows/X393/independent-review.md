# X393 independent review of the build

**Verdict: merge after one short reading.** 0 blockers, 0 majors, 4 minors, all repaired in cleverly-tmle `f3b98af6`. That commit was written by the reviewer, so somebody else reads it first.

Read: `828d34e3...2189f0ed`, the [plan](plan.md) rev 3 and the [build report](build-report.md). Scripts: [independent-build-review](independent-build-review/).

## What I checked

| point | result |
| --- | --- |
| The rule | I wrote the rule again from section 2 of the plan and counted the refits it matches. The count in the warning equals mine in 204 fits on ten settings, 80 of them with a warning. One more setting, competing causes with hazards, was too slow for more than one fit and gave no warning in either |
| Numbers | estimates, standard errors, intervals, statuses, labels, failure lists and earlier warnings have the same digest on base and build in all 205 fits ([output](independent-build-review/compare_own.txt)). On the base the column `mismatch` counts the fits that should warn and do not |
| Settings | rare outcomes in one or both arms, a cluster of weight zero with gamma weights, an outcome in units of 0 to 1000 with an upper bound, a bound at either of two nodes, survival by iterated means and by hazards, competing causes on the grid 2, 3, 6, bounds that never bind |
| Workers | the variance routines get the same triples in the same order. The text is built after the exception handler, so a refit that raises or has no followers adds nothing |
| Tests | 30 passed on Linux. Two mutations of my own that drop or fail the matched refits are caught. Two others were not, see minor 3 |
| Departures in the report | sound. The shorter message, all applicable bounds, the horizons of a hazard record and the fold-dependent policy are what the plan's review asked for |
| Studies | none names node bounds with a refit variance. No rerun and no entry in `recorded-before.md` |
| Documentation | the three false sentences are gone, both leaks are stated, and the page says that silence does not show a right standard error. The three waivers are true |

## Minors, repaired

1. **The horizon was an index.** `horizons=` takes grid times on data with a time grid. On the grid 2, 3, 6 the warning said "horizon 3" for the horizon 6, and 3 is another horizon of that fit. It now gives the grid time. Other warnings of `estimator.py` (unseen histories, follower limits) print the index too, on main already.
2. **The list of hazard bounds had no limit.** Three visits gave 470 characters, and each bound adds about 60. It now stops after ten, as the other warnings of the module do, and says how many are left. `result.config.node_bounds` has them all.
3. **No test covered the cause or the node of an iterated mean.** Reading another cause's bound, or any node, passed all 30 tests. The code was right. A new test on two causes and a grid fails for both.
4. **The page said "horizon index"**, which goes with 1.

## Reading of the repair

A second reader cleared `f3b98af6`: 0 blockers, 0 majors, 2 minors. Closed since: the wording for one bound left over, and tests in which the horizon, the bound's time and the bound's values differ. Seven mutations of the warning text each fail one of the two new tests ([script](independent-build-review/mutate_own.py)).
