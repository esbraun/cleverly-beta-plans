# X345 probe results

Run on 2026-12-25. *Main* is cleverly-tmle `467d1647`. *Prototype* is a local merge of X337 (`6d0e6ed6`) and X336 (`2ad10a22`) with [prototype.patch](prototype.patch), switched on by `X345=1`. The prototype covers the point-treatment check only.

## 1. A cost arm that is all zero, main

[cost_arm.py](cost_arm.py), 480 draws of n = 1,000. The table is in [scope.md](../scope.md): `att` and `atc` cover 0 of 190, and read `supported` when asked for alone.

## 2. Routes

[routes.py](routes.py), one draw of n = 1,500, constant 0 or 5, bounds 0 to 100. "Shown" means that an interval is given.

| route | main, cost, constant 5 | main, yes/no, constant 0 | prototype, cost, constants 0 and 5 |
| --- | --- | --- | --- |
| `TMLE`: `ate`, `att`, `atc`, `ey0` | shown, **supported** | withheld | withheld |
| `TMLE`: `ey1` | shown | shown | shown |
| in sample, repeats, fold-evaluated | shown | withheld | withheld |
| stratum with a constant arm | shown | withheld there only | withheld there only |
| point tilts, regimes, three arms, missing outcomes, clusters | shown | withheld | withheld |
| `msm` with a two-valued modifier; projection with one constant cell | shown | withheld where read | withheld where read |
| direct effect, arm constant in the whole sample | shown | withheld | withheld |
| direct effect, arm constant only at the fixed level | shown | **shown** | shown (not in the prototype) |
| `DRTMLE` | shown (constant 0) | not run | withheld (constant 0) |
| Riesz ATE | not run | not run | withheld (constant 5) |
| `AdaptiveIPTW`, declared mechanism | shown | **shown** | not in the prototype |
| mediation | shown | **shown**, supported | not in the prototype. X337 refuses the fit when the constant is an end of the range |
| `LTMLE`, `SDR` | shown; withheld for constant 0 | not run | not in the prototype |
| external-control ATMLE | shown | not run | shown (not in the prototype) |
| `assess_score` | shown, **supported** | X336 withholds it | shown (not in the prototype) |

A first prototype only dropped the yes/no condition. It left `att` and `atc` shown: they have no `bounds` on a cost and record no reads, so the check never reaches them. The patch records their two arms.

## 3. Coverage of the other routes when the arm never varies, main

[other.py](other.py): n = 600, arm 0 costs 100 plus a rare large cost of mean 2, arm 1 costs 100 plus 5 on average. 92 of 150 draws have a constant arm 0.

| route | estimate | coverage | mean SE |
| --- | --- | --- | --- |
| `LTMLE`, one node | `ate_regimen` | .000 | .21 |
| | `ey_regimen` of the constant regimen | .000 | .00 |
| | `ey_regimen` of the other | .946 | .21 |
| mediation, natural | direct effect, total effect | .000, .000 | .24, .21 |
| | indirect effect (reads arm 1 only) | .935 | .12 |
| ATMLE | `ate` | .000 | .23 |
| `assess_score` | `calibration[(intercept)]`, `supported` | .000 | .29 |
| | `calibration[z]` | .989 | .41 |

[cde.py](cde.py): direct effect at `M = 1`, yes/no outcome, n = 1,000, risk .02 in arm 0 at that level. In 27 of 600 draws arm 0 has no event there. All 27 show an interval for `ey0`, which covers 0 of 27.

## 4. Registered laws

`h2_const` (`tests/studies/small_sample_laws.py`) gives the probability that an arm of H2's stratum 2 is constant: at most 4.4e-16 at n = 2,000. H2 is the cost law with a point mass at 0 that `small-sample-wald` and `asymmetric-wald` register.

## 5. Tests on the prototype

765 passed and 2 failed in the modules on constant folds, score labels, outcome floors, status registry, skewed intervals, strata, multiple arms, fold policy, bands and working-model cells, with the refit and constant tests of replicate weights. The 2 failures are X337's `test_an_effect_among_the_treated_beside_a_free_arm_reads_experimental`, which pins the interval that this row withholds.

## 6. Cost

[perf.py](perf.py), one million rows: the arm check takes .045 s with `numpy.unique` and .011 s with a comparison to the first value. The pattern scan of a working model with a continuous modifier takes .57 s without a limit and .001 s with one.

## 7. Probes for plan rev 2

[mixed.py](mixed.py), `LTMLE` of a yes/no outcome at one node, n = 300, under a dynamic rule that treats one row in ten. Risk .015 untreated and .15 treated, 1,320 draws. In 152 draws the untreated rows have no event. 20 of these are withheld already as out of range, and the other 132 show an interval. The patch gives the constant level a cell of the shipped boundary-node supplement.

| draws | without the cell | with it |
| --- | --- | --- |
| 132 with a constant level | 1.000, mean SE .0103 | 1.000, mean SE .0166 |
| 1,166 with none in the untreated level | .954, mean SE .0134 | .955, mean SE .0141 |

The spread of the estimate over all draws is .0135. Two earlier laws (n = 300 with risks .01 and .3, n = 600 with .005 and .02, 660 draws each, one row in two and about one in seven treated) agree: at least .973 without the cell and .993 with it on the constant draws. Here the cell is cautious and no draw needed it, because the constant level held about 135 rows and little of the variance. Section 8 has laws where it is needed.

[regimen_msm.py](regimen_msm.py): `LTMLE(msm=)` over two regimens, where "never" has one outcome value. At 5 inside the range both coefficients read `few_deciding_units_plugin`. At 0, an end of the range, the fit is refused. That holds for two regimens only. With four regimens nothing withholds: 20 of 20 constant draws show both coefficients and cover 0 ([review2/msm.py](review2/msm.py)).

`TMLE` with a constant arm on the prototype (cost 5 in arm 0): `truncation_curve()` shows no interval at any bound, and `refute()` runs and reads `descriptive`, as for a yes/no outcome.

## 8. The supplement for a level with few units

[small_level.py](small_level.py) (6 to 30 units) and [review2/small.py](review2/small.py) (1 to 3): `LTMLE` of a yes/no outcome at one node, n = 300, a known stochastic regimen, `m` treated rows, untreated risk .1. Only draws in which all treated rows have the same outcome.

| m | treated risk | share treated by the regimen | draws | covered without the cell | with it | mean SE without | with |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | .5 | .5 | 60 | 0 | 0 | | |
| 2 | .5 | .5 | 35 | 0 | 18 | | |
| 3 | .5 | .5 | 19 | 0 | 11 | | |
| 6 | .22 | .5 | 46 | 0 | 46 | .009 | .101 |
| 6 | .22 | .8 | 46 | 0 | 46 | .004 | .161 |
| 10 | .14 | .5 | 51 | 0 | 51 | .009 | .075 |
| 10 | .3 | .5 | 34 | 0 | 34 | .009 | .075 |
| 20 | .075 | .5 | 49 | 1 | 49 | .009 | .044 |
| 20 | .14 | .5 | 45 | 0 | 45 | .009 | .044 |
| 30 | .05 | .5 | 40 | 11 | 40 | .009 | .031 |
| 30 | .095 | .5 | 35 | 0 | 35 | .009 | .031 |

At 1 to 5 units the bound exceeds 1/2, and `h(1-h)` is then not the largest variance.
