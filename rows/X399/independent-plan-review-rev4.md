# X399: reading of plan rev 4

2027-01-01, plan at 05638906, library at `ab7b9df6`.

**Verdict: clear, the plan and the study design. 0 blockers, 0 majors, 3 minors.** The build waits for X424. PAR and PAF both come back with one rule, the one of X424 rev 3 at its tilt. The fitted parts come from each solve's own targeted risk and response chance, as in my [targeted.py](https://github.com/esbraun/cleverly-beta-plans/blob/92424c8d4b9485fd06262dce9357f92331706a6f/rows/X424/independent-plan-review/targeted.py), and Codex matched its PAF bounds to that script on my draws. There the PAF of `ref_p2` goes from 280 to 330 of 330, and its restored intervals from 27 to 77 of 77.

**Ordinary fits** ([ordinary_tilt.py](independent-plan-review/ordinary_tilt.py)), which the plan does not try with more than one covariate. Three continuous covariates, PAF:

| law | tilt | fits | shown today: main and rev 4 cover | width of shown | withheld today: rev 4 covers |
| --- | ---: | ---: | --- | ---: | --- |
| 2,000 people, 2% events, good overlap | 1 | 50 | 50, 50 of 50 | 1.00 | none |
| same | 2 | 50 | 49, 49 of 50 | 1.00 | none |
| 500, 10%, good | 1 | 40 | 39, 39 of 40 | 1.00 | none |
| same | 2 | 40 | 40, 40 of 40 | 1.00 | none |
| 1,000, 10%, poor | 1 | 50 | 50, 50 of 50 | 1.00 | none |
| same | 2 | 40 | 40, 40 of 40 | 1.00 | none |
| same | −1 | 50 | 34, 34 of 35 | 1.00 (95% quantile 1.09) | **15 of 15** |
| 500, 5%, poor, 5 folds | 1 | 40 | 40, 40 of 40 | 1.00 | none |
| 2,000, 5%, poor, 5 folds | 1 | 40 | 39, 39 of 40 | 1.00 | none |

The restored intervals have a median length of .66, against .56 for those shown. So users get back intervals of a normal length there.

**Study design.** I ran the study's own cells on its smoke keys:

| cell | fits | PAR all | PAR restored | PAF all | PAF restored | should |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `slope` | 200 | 179 | 26 of 41 | 185 | 32 of 41 | fail on PAR |
| `rev3` | 200 | 200 | 47 of 47 | 175 | 22 of 47 | fail on PAF |
| `extrap_slope` | 200 | 120 | 0 of 80 | 119 | 0 of 80 | fail on PAF |
| `multi_logit` | 1,240 | .923 | 141 of 152 | .951 | 139 of 150 | restored .90 |
| `multi_tree` | 330 | 299 | 23 of 23 | 310 | 23 of 23 | restored .90 |

Each control fails where it must, by a clear margin. The plan worries that the tree cell may sit at .907, where its gate would pass only 69% of the time. In my fits no restored tree interval missed.

## Minors

1. Make `multi_tree` a reported cell. The rules say that no cell gates a learner, and the logistic cell keeps the gate for several groups and folds.
2. Add one law with continuous covariates to the tests, with the median width of shown intervals pinned to main's.
3. Overall PAR coverage in `multi` stays near .92. The misses are in groups with both outcomes, whose intervals are shown today and do not change. Name `poor_overlap` in the docs sentence on that limit.

The build comes back to me before the study starts.
