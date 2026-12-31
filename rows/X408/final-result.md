# X408: result of the final test

2026-12-31. **Passed. Every limit of [plan section 4](plan.md) is met.** One run, started once and never restarted, on one machine, with the three commits the plan names. Read by the row's reviewer from the archived rows, not only from the summary.

| part | required | found |
| --- | --- | --- |
| A: decision against the independent count | 0 differences in 24 cells of 2,000 accepted paths | 0 in 288,000 decisions. No path was passed over for an empty set |
| B, iterated means: main twice, build once | 400 samples, gaps of at most 1e-9 and 1e-12 relative | 400, every gap exactly 0 |
| B, hazard | 60 samples, gaps of at most 1e-9 | 60, every gap exactly 0 |
| both kinds of sample, and changed and retained results, for each method | at least one | iterated: 282 full, 118 not, 1,526 changed, 4,848 retained. Hazard: 43 full (26 plans exempt), 17 not, 87 changed, 881 retained |

All 19 stages ended with code 0 under one run identifier. The base rows carry revision `3992d44c`, the build rows `041d4896`.

## What the rule costs and leaves, in part A

Intervals before any library safeguard, 48,000 per function, all from samples in which every follower had an event. No limit applied to these numbers.

| function | intervals that cover | withheld, missed | withheld, covering |
| --- | ---: | ---: | ---: |
| total at visit 2 | 0 | 48,000 | 0 |
| total minus the control's total | 45,128 (94.0%) | 0 | 0 |
| restricted mean to 3 | 42,762 (89.1%, lowest cell 58.5%) | 0 | 0 |
| difference of restricted means | 45,217 (94.2%) | 0 | 0 |
| one cause at visit 2 | 44,997 (93.7%) | 0 | 0 |
| first cause plus .9 of the second | 16,831 (35.1%) | 31,169 | 16,831 |

The rule removes the false total and keeps the differences. It is a guard and gives no coverage guarantee: a retained restricted mean can still miss, as the documentation says.

Archive: `x408/final/single.tgz` in the project's shared files, SHA-256 `9b6d0104918afec632cdff521f1cf7741437dd6e10c5b330bec5fc854fc1830d`.
