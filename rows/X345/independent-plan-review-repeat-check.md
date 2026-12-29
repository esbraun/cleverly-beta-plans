# X345: answers to the second round of the challenge (plan rev 7)

By the plan's session, 2026-12-29. The [report](independent-plan-review-repeat.md) read plans `71df8c71` and cleverly-tmle `3447345d`. No finding is disputed or downgraded. There is no third round.

**What was run again**, on Linux at that commit: `three`, `gains`, `st`, `reason`, `signed`, `repeat`, `tol`, `routes`, `events`, `border`, `patterns`, `fold`, `cluster`, `laws`, `nodes` and `cells`. The printed numbers are the same, except for scores near zero that differ in rounding. The other screening scripts (`cuts`, `pooled`, `extra`, `stored`, `records`, `summary`, `long`, `primary`, `registry`) were read, not run. No answer below rests on them alone: the build counts the exact events.

| finding | verdict | what rev 8 does |
| --- | --- | --- |
| Blocker: the calibration waiver rests on a false premise | confirmed: on a yes/no outcome main withholds `att[1]` and `atc[1]` when only arm 2 is constant, and the pair rule shows them | Section 5 no longer says that the rule only withholds. The coverage of these intervals was measured before the build, with the band and the cluster jackknife, in five settings (table in section 5): .944 to .956. T3 pins the gain, and the build counts gains and losses apart |
| Major: the study screen does not count the proposed events | confirmed: .00125 expected per 1,000 pairing draws and .0055 per 4,400 property draws of `st_known`, above the ceiling of .001 that rev 7 gave. None occurs | Section 5 calls the screen evidence from samples. The build freezes the baseline, evaluates the real masks on every primary and gated property draw, refits the hits with the finished code, and lists what it could not check as unresolved. [studies.md](studies.md) names the gaps of the screen and corrects its wording |
| Major: a discarded arm still supplies the failure message | confirmed: 134 times, while the kept arm passes in both folds. The signed correction reads 2 where 7 is right | Section 2.4 and T16: fold columns from `folds`, split standard and reduced scores, a joint check named as joint, magnitudes, and the location of the largest failure |
| Major: the repeated-outcome test asks three engines for unavailable fits | confirmed: both baselines and the Riesz fit refuse | Section 2.2a and T14: an end-of-study matrix for all, repeated outcomes for `LTMLE`, `SDR` and `IPSI`, a constant subset at one horizon only, and the g-formula exempt by name |
| Minor: scope and advice | confirmed | Sections 1, 2.1, 2.3 and 7, and line 18 |
| Minor: the diagnostic can change | confirmed: .06024 to .05902 | Section 1 and T9 name the source |
| Minor: equal within tolerance | confirmed | Section 2.2 and T2 |
| Minor: T9 needs the actual draws | confirmed | Section 2a point 3 and T9 |
| Minor: T14b can pass its mutation | confirmed | T14b, and T14a's row with a zero clever covariate |

"What checked out" is taken into section 3: lines 5, 12, 12a and 13.
