# X380: the test of the second rule

Written and pushed on 2026-12-30 before any of these draws was made. The first rule failed its own test ([confirmation.md](confirmation.md)).

**The rule** ([proto2.py](probes/proto2.py)). The symmetric root of the first rule, with its factor held at 10 in place of 5. The share `s` of an estimate's
working variance that the cap takes out is put back: its standard error is divided by `sqrt(1 - s)`. The interval is withheld when `s` is over 10%, or, as on main, when over
1% lies in directions that one unit sets alone. Both constants were chosen on the draws of the first two sweeps, where this rule meets all four clauses: worst fall of coverage .0040, at most
.63% withheld, largest standard error 9.4 times the median in an identity design. So a pass there says nothing, and these margins are not wide.

**Designs** ([confirm2.sh](probes/confirm2.sh)), 4,000 draws each, draw numbers from 30,000. No sweep of this row has used any of the six longitudinal designs.

| fit | design | clusters |
| --- | --- | --- |
| cross-fitted, estimated, identity | `k2_l2_censored_survival`, unequal | 10 |
| the same | `k3_l2_censored_survival`, unequal | 12 |
| cross-fitted, known, identity | `k3_l3_none_survival`, equal | 18 |
| cross-fitted, estimated, identity | `k2_l3_none_competing`, unequal | 18 |
| cross-fitted, estimated, logit | `k3_l2_none_competing`, unequal | 18 |
| cross-fitted, estimated, log | `k3_l3_censored_end`, unequal | 10 |
| point fit, stacked folds, known, `msm_identity` | `unequal_share` | 8 |
| point fit, stacked folds, estimated, `msm_logit` | `unequal_arms` | 8 |

The counts are 18 where a trial of 12 draws (numbers from 90,000, only the number of fits read) refused most fits at 12 to 14. The two point designs were read before at 6 to 10 clusters, on 12 draws
each with other numbers.

**Clauses.** Limits 1, 2 and 4 are those of the first test. Each is read in every design against the fits of `main`, over the intervals that main shows:

1. The coverage of each coefficient falls by at most .005. With 4,000 draws the noise of such a difference is about .0015.
2. At most 1% of the intervals shown today are withheld.
3. In the identity-link designs no standard error passes 10 times its median. In the point design with the identity link, which the first test did not have, an error whose first-order value also passes
   10 times its own median does not count, since no correction makes it.
4. No more standard errors pass 30 times their median than on `main`.

A design needs 2,000 fits to be read. **If any clause fails in any design, this rule stops too**, and the row goes to a fresh planner. Nothing is redrawn, moved or left out after reading.

## Result

**The rule failed.** Read once, on 2026-12-30, with all eight designs complete. Every design had more than 2,000 fits. Nothing was redrawn, moved or left out.

| clause | verdict | designs over the limit |
| --- | --- | --- |
| 1, coverage falls by at most .005 | **fails** in 2 of 8 | `k3_l3_censored_end` -.0065, `k3_l3_none_survival` -.0057 |
| 2, at most 1% newly withheld | **fails** in 3 of 8 | `k3_l2_censored_survival` 1.32%, `k3_l3_censored_end` 1.25%, `k3_l3_none_survival` 1.16% |
| 3, no error over 10 times the median, identity link | **fails** in 2 of 5 | `k3_l2_censored_survival` 3 errors, up to 53.7 times; `k3_l3_none_survival` 4 errors, up to 34.2 times |
| 4, no more over 30 times than on main | passes in all 8 | |

Both point designs pass every clause. All failures are in designs with three periods.

`main` in these draws: up to 162 shown errors over 30 times the median in one design, and a root mean square standard error of up to 274 times the standard deviation of the estimates. So the defect is
much larger than the scope says.

```text
ltmle_cross_fitted_estimated_identity k2_l2_censored_survival unequal40 10: 3878 of 4000 fits
main           max  107.6 jumps 88/39/11 (over 10 where the first-order one is not: 39) withheld 0.00% coverage 0.952-0.961 largest fall +0.0000 ratio 1.19-2.52
none           max    3.2 jumps 0/0/0 (over 10 where the first-order one is not: 0) withheld 0.00% coverage 0.933-0.948 largest fall -0.0202 ratio 0.94-0.97
(0.01, 0.1)    max    7.7 jumps 6/0/0 (over 10 where the first-order one is not: 0) withheld 0.10% coverage 0.951-0.963 largest fall -0.0019 ratio 1.03-1.15 newly shown 0

ltmle_cross_fitted_estimated_identity k2_l3_none_competing unequal40 18: 2719 of 4000 fits
main           max  306.6 jumps 300/136/43 (over 10 where the first-order one is not: 136) withheld 0.00% coverage 0.945-0.970 largest fall +0.0000 ratio 1.55-7.10
none           max    4.4 jumps 0/0/0 (over 10 where the first-order one is not: 0) withheld 0.00% coverage 0.933-0.957 largest fall -0.0202 ratio 0.95-1.05
(0.01, 0.1)    max    8.5 jumps 18/0/0 (over 10 where the first-order one is not: 0) withheld 0.48% coverage 0.945-0.969 largest fall -0.0039 ratio 1.05-1.31 newly shown 0

ltmle_cross_fitted_estimated_identity k3_l2_censored_survival unequal40 12: 3096 of 4000 fits
main           max 11864.7 jumps 638/373/162 (over 10 where the first-order one is not: 373) withheld 0.00% coverage 0.961-0.987 largest fall +0.0000 ratio 16.41-274.27
none           max    4.1 jumps 0/0/0 (over 10 where the first-order one is not: 0) withheld 0.00% coverage 0.943-0.974 largest fall -0.0238 ratio 0.96-1.09
(0.01, 0.1)    max   53.7 jumps 35/3/2 (over 10 where the first-order one is not: 3) withheld 1.32% coverage 0.961-0.984 largest fall -0.0039 ratio 1.13-1.87 newly shown 0

ltmle_cross_fitted_estimated_logit k3_l2_none_competing unequal40 18: 2292 of 4000 fits
main           max  185.9 jumps 207/111/27 (over 10 where the first-order one is not: 111) withheld 0.00% coverage 0.952-0.976 largest fall +0.0000 ratio 1.16-4.96
none           max    2.4 jumps 0/0/0 (over 10 where the first-order one is not: 0) withheld 0.00% coverage 0.937-0.964 largest fall -0.0173 ratio 0.94-1.03
(0.01, 0.1)    max    8.5 jumps 4/0/0 (over 10 where the first-order one is not: 0) withheld 0.13% coverage 0.951-0.975 largest fall -0.0027 ratio 1.01-1.17 newly shown 0

ltmle_cross_fitted_estimated_log k3_l3_censored_end unequal40 10: 3587 of 4000 fits
main           max 1122.4 jumps 524/252/103 (over 10 where the first-order one is not: 250) withheld 0.00% coverage 0.945-0.979 largest fall +0.0000 ratio 8.74-26.41
none           max   13.3 jumps 57/4/0 (over 10 where the first-order one is not: 0) withheld 0.00% coverage 0.906-0.958 largest fall -0.0476 ratio 0.89-0.97
(0.01, 0.1)    max   14.3 jumps 128/9/0 (over 10 where the first-order one is not: 5) withheld 1.25% coverage 0.942-0.979 largest fall -0.0065 ratio 1.32-1.48 newly shown 0

ltmle_cross_fitted_known_identity k3_l3_none_survival equal40 18: 2349 of 4000 fits
main           max  364.7 jumps 592/335/139 (over 10 where the first-order one is not: 335) withheld 0.00% coverage 0.964-0.976 largest fall +0.0000 ratio 4.31-24.67
none           max    9.0 jumps 2/0/0 (over 10 where the first-order one is not: 0) withheld 0.00% coverage 0.937-0.953 largest fall -0.0282 ratio 0.94-0.98
(0.01, 0.1)    max   34.2 jumps 20/4/1 (over 10 where the first-order one is not: 4) withheld 1.16% coverage 0.958-0.971 largest fall -0.0057 ratio 1.12-1.46 newly shown 0

point:tmle_stacked_estimated:msm_logit unequal_arms cl 8: 4000 of 4000 fits
main           max   15.0 jumps 5/1/0 (over 10 where the first-order one is not: 1) withheld 0.00% coverage 0.969-0.985 largest fall +0.0000 ratio 1.04-1.17
none           max    6.0 jumps 1/0/0 (over 10 where the first-order one is not: 0) withheld 0.00% coverage 0.949-0.977 largest fall -0.0232 ratio 0.83-0.92
(0.01, 0.1)    max   15.4 jumps 5/1/0 (over 10 where the first-order one is not: 1) withheld 0.00% coverage 0.969-0.985 largest fall +0.0000 ratio 1.04-1.17 newly shown 0

point:tmle_stacked_known:msm_identity unequal_share cl 8: 3999 of 4000 fits
main           max   39.5 jumps 5/2/1 (over 10 where the first-order one is not: 2) withheld 0.00% coverage 0.935-0.954 largest fall +0.0000 ratio 1.00-1.24
none           max    4.0 jumps 0/0/0 (over 10 where the first-order one is not: 0) withheld 0.00% coverage 0.911-0.934 largest fall -0.0362 ratio 0.76-0.91
(0.01, 0.1)    max    6.6 jumps 3/0/0 (over 10 where the first-order one is not: 0) withheld 0.04% coverage 0.935-0.954 largest fall -0.0003 ratio 1.00-1.06 newly shown 0
```

## What the failures share

Found after the reading ([why2.py](probes/why2.py)), so it is a lead and supports no rule.

- In the two worst draws (33467 and 33547 of `k3_l2_censored_survival`) the error is 42 and 56 times the first-order one with a capped share of 0. The factor there is under 10 in every direction, so no cap near 10 acts.
  A bound on the unit's matrix in the basis of the pull does not bound the standard error of a coefficient. The likely reason, not checked: a large score in one direction
  leaks into a coefficient that hardly reads that direction. A bound would then have to hold for each coefficient.
- Without any correction no error passes 10 times its median in the five identity-link designs. In `k3_l3_censored_end`, log link, 4 of the 9 large errors are first-order ones.
- Clause 1 compares with `main`, whose coverage is raised by its oversized errors. Under the second rule the lowest coverage of a coefficient is .935, in the point design where main has .935 too, and .942 in the longitudinal
  ones. Whether clause 1 should read the nominal level instead is a question for the next plan, to be settled before its draws. It does not change the verdict here: clauses 2 and 3 fail without it.

