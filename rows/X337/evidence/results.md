# X337 pilot results

All on cleverly-tmle `9d282be4`, 2026-12-25. Bias is in units of the mean reported SE unless stated. "now" is the floor .0005 with ceiling .9995. "Tiny" is 1e-9. "Rule" is the floor of plan section 2.2 with the groups named in each table. The point pilots set the pair by patching `shrink_probabilities`; the hazard pilots patch `HazardInputs.bounds`, pool the arms, and keep the ceiling at .9995.

## Bias with the true outcome model and a wrong propensity (`gain.py`)

This script pools the arms. With the arms as groups the low-arm biases are the same to .1 SE ([check](../independent-plan-review-check.md), M5).

Low-mean-side arm first (`ey0`, `ey1`). 60 draws at n = 5,000, 10 at 50,000. The tiny floor stands for no floor.

| law | n | now | tiny | rule |
| --- | ---: | --- | --- | --- |
| cost, bounds 0 to 300,000 | 5,000 | -0.39, 0.03 | 0.00, 0.00 | 0.00, 0.00 |
| the same | 50,000 | -1.62, -0.18 | -0.41, -0.28 | -0.41, -0.28 |
| cost, bounds 0 to 1,000,000 | 5,000 | -7.29, 0.56 | 0.00, 0.00 | 0.00, 0.00 |
| the same | 50,000 | -23.3, 1.48 | -0.41, -0.28 | -0.41, -0.28 |
| cost, bounds 0 to 100,000,000 | 5,000 | 69.8, 71.2 | 0.00, 0.00 | 0.00, 0.00 |
| the same | 50,000 | 221, 225 | -0.42, -0.28 | -0.42, -0.28 |
| cost, low noise, 0 to 1,000,000 | 50,000 | -27.5, 3.15 | 0.03, 0.08 | 0.03, 0.08 |
| cost, half zeros, 0 to 1,000,000 | 50,000 | -15.9, 0.65 | -0.01, -0.36 | -0.01, -0.36 |
| binary, risks .0001 and .02 | 5,000 | 0.05, -0.19 | -0.06, 0.28 | 0.00, 0.00 |
| the same | 50,000 | 0.00, -1.34 | -0.30, -0.02 | -0.30, -0.02 |
| binary, risks .00001 and .2 | 5,000 | 0.04, -0.49 | -0.01, -0.32 | 0.04, -0.49 |
| the same | 50,000 | -0.14, -1.21 | -0.27, -0.67 | -0.23, -0.81 |

The values near .3 to .4 at 50,000 rows are shared by every floor on the same 10 draws: Monte Carlo error is about .32.

`arms.py`, arm risks .0002 and .02, n = 50,000, 30 draws, low-risk arm: now 2.99, pooled rule -0.02, per-column rule -0.03, tiny -0.07.

## Other routes, floor .0005 against tiny (`lt.py`, `haz.py`, `hz7.py`)

Treated arm first, then untreated.

| route | n | now | tiny | rule |
| --- | ---: | --- | --- | --- |
| point TMLE, iterative, in sample, cost to 1,000,000 | 5,000 | 1.36, -7.98 | 0.12, -0.26 | |
| point TMLE, one-step, the same | 5,000 | 1.36, -7.98 | 0.12, -0.26 | |
| single-visit `LTMLE`, the same | 5,000 | 1.12, -7.76 | -0.11, -0.19 | |
| hazard `LTMLE`, 6 visits, risks .0075 and .0046 | 20,000 | 0.51, -3.23 (8 draws) | -0.05, -0.35 (10 draws) | 0.02, -0.13 (8 draws) |
| the same | 5,000 | 0.32, -0.59 (30 draws) | | 0.05, 0.32 |

## Stability with 1-nearest-neighbour outcome models, right propensity (`stab.py`, `arms.py`)

SD of the estimate over its SD with today's floor.

| law | n | draws | tiny | rule |
| --- | ---: | ---: | ---: | ---: |
| binary, risk .0185, ATE | 1,000 | 300 | 1.236 | 1.000 |
| the same | 5,000 | 60 | 1.393 | 1.003 |
| the same | 20,000 | 24 | 1.275 | not run |
| arm risks .005 and .05, low arm | 4,000 | 150 | 2.175 | 1.000 |
| arm risks .001 and .05, low arm | 20,000 | 25 | 1.871 | 1.123 |

A forest, boosting and a GLM at n = 1,000 move the SD by 3% at most under the tiny floor (binary, risks .0185 and .436).

## The hazard walk with overfitting hazards, 6 visits, two folds

Runaway: a reported risk above .5 where the truth is below .11. Pairs of fits on the same draws.

| hazard learner, law | draws | now: runaway, converged | rule: runaway, converged | rule and likelihood check: draws, runaway, converged |
| --- | ---: | --- | --- | --- |
| tree, c = -5, n = 1,000 | 341 | 0, .78 | 1, .83 | 300, 0, .83 |
| tree, c = -7, n = 4,000 | 122 | 0, .19 | 1, .83 | 119, 0, .85 |
| 1-NN, c = -6, n = 2,000 | 204 | 0, .36 | 0, .85 | 201, 0, .86 |
| tree, c = -5, n = 4,000 | 99 | 0, .69 | 0, .89 | not run |

The two runaway seeds (836 and 116) converge at ordinary values with the check. `iterate="best"` does not help them. A lower floor, mean × .1/√E, had 17 runaways in 574 fits without the check. A probe that also raised the ceiling had 2 runaways that reported convergence.

## Real learners and the declared range (`learn.py`)

n = 3,000, linear fluctuation, bounds from 300,000 to 10,000,000,000. OLS, LassoCV and boosting give the same estimates to three decimals. The default library and a forest move by at most 1 in 1,250 to 1,950, with no trend. So the clip is the only part that reads the declared range.

## Added for rev 2

**The likelihood check** (`hz9.py`, `hz11.py`, `guard.py`, `guard2.py`; tree hazards, 6 visits, slack 1e-11). "Changed" counts fits that converge at .9995 without the check and move with it.

| check | law | draws | changed | runaway under the rule |
| --- | --- | ---: | --- | ---: |
| loss not above the previous step | c = -5, n = 1,000 and 4,000 | 244, 56 | 19 of 195 and 5 of 34, by up to .020 | |
| loss not above the initial fit | c = -5, n = 1,000 | 257 | 0 of 209 | 0 |
| the same | c = -7, n = 4,000 | 84 | 0 of 17 | 0 |

The seeds 836 and 116 converge at .128 and .098, and .021 and .023, with the second check. Converged share at c = -7: .20 at .9995, .87 under the rule.

**A common event under the floor of a cause 20 times rarer** (`hz9.py`, first check): 0 runaways in 244 and 56 draws; SD .0265 against .0257, and .0103 against .0109.

**Two-visit `LTMLE`** (`seq.py`), n = 5,000 and 40 draws, cost to 1,000,000, treated then untreated: now 1.15 and -16.09 SE, rule -.08 and -.05. With trees and a binary outcome of mean near .04 (n = 4,000, 60 draws) the rule and .9995 give the same SD to three decimals.

**Working model with an intercept** (`msmarm.py`), low-risk arm:

| risks, n, draws | now | pooled | by arm | tiny |
| --- | --- | --- | --- | --- |
| .00005 and .3, 200,000, 12 | 25.68, converged 0 | 2.34, converged 0 | -.19, converged .92 | -.05, converged 1.00 |
| .002 and .3, 50,000, 50 | .09 | .28 | .29 | .29 |

The .29 is shared by the tiny floor on the same draws.

**Walks with two causes** (`sep.py`, trees, 3 visits, n = 2,000): separable 84 draws, one-step 32 draws, no risk above .14, SDs within 5% of today's. The separable fits converge in 4% and 5% of draws, with or without the rule.

**1-NN, risk .001, low arm** (`arms.py`, by-arm floor): SD ratios 1.123 (25 draws), 1.093 (26) and 1.138 (26).

## Added for rev 3

**A rare first visit** (`early.py`, tree hazards, 4 visits, later hazard .05, horizons 1 and 4). Per-horizon fits use the likelihood check. One-step fits stop at 1,000 steps in both arms, because some need more than 20,000 at .9995 too. "Tenth" divides the rule by 10.

| algorithm | n, first hazard | floor | draws | largest risk at 4, now and new | SD ratio at 4 | SD ratio at 1 | converged, now and new |
| --- | --- | --- | ---: | --- | --- | --- | --- |
| per horizon | 3,000, .001 | tenth | 90 | .264, .268 | 1.00, 1.02 | 1.80, 1.39 | .18, .67 |
| per horizon | 12,000, .0003 | rule | 29 | .258, .258 | 1.00, .96 | 1.33, 2.17 | 0, .14 |
| one step | 1,000, .003 | tenth | 30 | .313, .309 | 1.00, 1.00 | 1.12, .94 | .47, .43 |
| one step | 2,000, .0015 | tenth | 18 | .253, .252 | .99, .98 | 1.75, 1.26 | .17, .33 |

No runaway. No one-step walk had a loss above its start at any step. The SD at horizon 1 rises because that estimate is pinned at the .0005 floor today: at .0003 its mean falls by .7 and 1.2 of today's SDs. Those cells have 2 to 6 events per arm.

**Two-visit 1-NN fits** (`seqknn.py`), SD ratio to .9995, treated and untreated, in blocks of draws:

| mean outcome near, n | draws | rule | 1e-9 |
| --- | ---: | --- | --- |
| .04, 4,000 | 60, 60 | 1.000 in all | .99, .98 and .97, .89 |
| .004, 10,000 | 30, 30 | 1.00, 1.00 and 1.00, 1.00 | .95, 1.17 and .94, 1.02 |

A rule, a stratum and a first visit that are rare inside common arms: see R1 of [plan-review.md](../plan-review.md).

## Added for rev 4

**First visit of cell D** (`h1.py`, true hazard, constant propensity, n = 20,000, 2,000 draws). Bias in SDs, treated and untreated:

| first-visit hazard | events | .9995 | rule |
| --- | --- | --- | --- |
| as piloted | 18.6, 3.9 | .28, -.77 | -.02, -.15 |
| three times | 56.5, 11.7 | .06, -.31 | -.01, -.04 |
| five times | 94.2, 19.7 | .02, -.12 | -.01, .00 |

The first row agrees with the plan review's own script (-.73 and -.13).

**Separable walk with a rare first visit** (`seph1.py`, trees, 3 visits, n = 1,500, first hazards a tenth of the later ones, horizons 1 and 3, floor at a twentieth of the rule): 170 draws, no risk above .14 with either floor. SD ratios .98 and 1.03 for the common cause at the last horizon, 1.17 and 1.21 for the rare cause.

## Added for rev 6

Rules: *plan* is rev 5. *Residual* adds the residual term. *Start* clips the start only, with the pair of the plan or with the residual term. All fits are from public `LTMLE`, except the one-step table.

**Two-visit `LTMLE`** (`seqrules.py`). ATE bias in SEs, and the share of node solves that converge:

| law | draws | now | plan | residual | start, plan | start, residual | 1e-9 |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| cost to 1,000,000, n = 5,000 | 288 | 8.00, .60 | .01, 1.00 | .01, 1.00 | .01, 1.00 | .01, 1.00 | .01, 1.00 |
| Y nearly fixed by W, n = 20,000 | 42 | 3.16, .45 | 3.16, .45 | .28, 1.00 | 1.61, 1.00 | .28, 1.00 | .28, 1.00 |
| rare (.0019), n = 20,000 | 120, in three blocks | .39 to .72, .79 | -.04 to .37, .96 | the same | -.07 to .33, 1.00 | the same | -.16 to .26, 1.00 |

SD of the untreated mean over today's: 1-nearest-neighbour blended with .1% of the truth, 237 draws: residual 1.000, start 1.002 (converged .96 and 1.00). Learners that memorize their own rows, no cross-fitting: 1-nearest-neighbour 1.007 (260 draws), tree 1.011 (346 draws). `se` is missing for draws whose mean lies outside the range; those enter the bias and not the mean SE.

**One-step solver** (`onestep.py`): cost, n = 5,000, 124 draws: untreated mean -7.51 SE now, -.20 under every rule and at 1e-9. Y nearly fixed by W, n = 100,000: 3 draws only, ATE 6.41 now, 2.54 plan, 1.02 residual, 1.02 at 1e-9.

**Hazard walks** (`hzrules.py`, per horizon, likelihood check):

| law | draws | residual against plan | runaways now, plan, residual |
| --- | ---: | --- | --- |
| trees, c = -5, n = 1,000 | 174 | identical | 0, 0, 0 |
| trees, c = -7, n = 4,000 | 154 | identical | 0, 0, 0 |
| in-sample trees, 3 rows a leaf, c = -5 | 34 | differ by at most .0011 | 0, 0, 0; converged 1.00, .88, .91 |
| in-sample trees, 1 row a leaf | 4 | floor 3e-7 | none converged under any rule |
| cell D (first visit five times), n = 20,000 | 39 | equal to two decimals | 0, 0, 0 |

Cell D, untreated risk at visit 6: -3.66 and -4.10 SE now, -.33 and -.57 under both rules (17 and 19 to 20 draws). Trees at c = -7: the mean risks move by .18, .05 and .05, .19 of today's SD (standard errors .04 to .08), and the treated SD rises by 23% to 27%; today 16% to 18% of these fits converge, against 70% to 75%.

**Ceiling .99995 with the likelihood check** (`HI=.99995`): c = -5, n = 1,000, 149 draws, no runaway, converged .62 against .74; c = -7, n = 4,000, 60 draws, none, .67 against .70. In the first law one fit at .9995 without the check ran to a risk of .98.
