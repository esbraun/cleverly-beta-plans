# X387: independent review of the build

Read at `76cb648d` on `3433b5da`, with the repair `a4184d40` on `claude/project-thread-98a72d`.

**Verdict: clear after one repair. 0 blockers, 1 major (repaired), 0 minors.** The repair is the
reviewer's own commit, so it needs one reading before the study starts.

## The major

A one-visit fit (`TMLE`) scales the variance of each arm mean for the few rows behind it, and
labels a sparse arm `sparse_arm_plugin`, experimental. The build skipped that whole step for a
mean whose interval it restores (`estimators/_arm_leverage.py:1106`). So:

- In the six small laws with a sparse arm, all 532 restored means had lost the caution that the
  same fit carries without the level check, and read as plain `influence_curve`.
- The interval could be shorter than the ordinary one. It contained the ordinary one in .833 of
  the fits at n = 400, and in none at n = 1,000 with a 2% rule and a treated share of .95, or at
  n = 400 with one weight of 40. There the standard error was as low as .915 of the ordinary one.
- The documentation says the restored interval contains the ordinary one.

`a4184d40` applies the correction and the label first and adds the allowance after them. The
refutation and sensitivity checks still read the mean as it was before. The rerun of the same
laws gives containment 1.000 and the caution in 1.000 of the cautioned fits, and the smallest
ratio of standard errors is 1.024. Two visits never had
this fault, but the build withheld their mean again whenever the fit also had a sparse arm,
because it required the same status before and after. The repair accepts the sparse-arm label, so
these means are shown with their caution, as the ordinary fit shows them. In three laws of 80
people (`sparse2.py`, 483 such fits) the interval covered 1.000, against .926 to .961 for the
ordinary one. The study's own calculation
now starts from the corrected variance too, or cell 1 would have stopped on a mismatch. No cell,
gate, seed or count changed.

## What was checked

| check | script | result |
| --- | --- | --- |
| the public interval against the study's separate calculation, 150 draws in each of cells 1 to 8, on a root that no study uses | `cells.py` | 1,200 of 1,200 agree. Coverage is .967 or more in every cell with the allowance, and .527 to .980 without it |
| base against build on 80 random data sets and two engines | `same.py`, `cmp.py` | 59 estimates move, each the mean of a rule from withheld to shown. Every difference, every other mean and every refusal is identical. The point estimates do not move |
| restored against ordinary interval | `lev2.py`, `l2off.py` | contains it in every fit |
| faults in the repaired code | `mutations.py` | five of five caught: the skip put back, the sparse label refused, the corrected variance passed on to the other checks, the cross term dropped, the first visit left out of the plan mass |
| tests | | 60 in the level files, 117 on the arm correction and saving. Static tier: 12,436 passed. Two failed because the lean checkout has no rows of `continuous_time_longitudinal`. mypy clean |

The builder's seven faults were read, not run again.

## Which registered cells move

**None.** The change reaches only an exact `LTMLE` or `TMLE` mean of a known rule, with a yes/no
outcome, at most two visits, no clusters and a single split. `rows.py` finds rule means in 52 of
the 253 studies. That combination occurs in five: `deterministic-regimes`, `canonical-ltmle`,
`canonical-ltmle-crossfit`, `weighted-ltmle` and `weighted-ltmle-crossfit`. The X385 replay on
their full rows flagged none of their 143 entries. The flagged entries elsewhere are survival,
hazard or repeated outcomes, clusters, sequential regression or more visits, all outside the
change. Studies of differences and ratios read values that are identical. The capped spread
changes only a diagnostic of a withheld interval with fewer than six units, which no gate reads.
So no study reruns and `recorded-before.md` needs no row.

## Departures of the build

All accepted, except the skipped arm correction above. The local name `capped` and the page kept
outside the results grid until the study is registered are both right.
