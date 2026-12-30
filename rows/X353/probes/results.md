# X353 probe results

Code at cleverly-tmle `e5b8b2c1`. Sections 1 to 4 are of plan rev 1, sections 5 to 8 of rev 2 and 3. The scripts import each other from `/tmp/x353`; copy them there and run them with the venv of cleverly-tmle and `PYTHONWARNINGS=ignore`. "Today" is the shipped supplement. "Cap" is `p (1 - p)` with p at most 1/2, the form the scope proposes. "Reach" is the plan's rule with the mass read from the clever weights. "Plan" adds the mass read from the plug-in. "True mass" knows the mass.

## 1. A supported fit, by the units of its smallest event-free cell

`sup.py`: `LTMLE(survival_model="hazard", targeting="iterative")`, three treatment nodes, 2,000 rows, 3% dropout a visit, correctly specified logistic learners. The policy "draw at node 1, then keep" treats with chance q. A share p of the rows is treated. The hazard is h among the treated and .1 off treatment. Risks at three horizons, estimates labelled `supported` only, Wald intervals. `none` is a fit with no event-free cell.

`p .003, q .2, h .4, g_bounds .001`, 400 fits (columns without the plan's rule) and 250 fits (all rules):

| units | estimates (400 fits) | today | cap | reach | true mass | estimates (250 fits) | today | cap | reach | plan | true mass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 221 | .557 | .833 | .833 | 1.000 | 145 | .600 | .848 | .848 | .910 | 1.000 |
| 2 | 126 | .817 | .897 | .921 | 1.000 | 80 | .825 | .900 | .925 | .975 | 1.000 |
| 3 | 97 | .866 | .887 | .938 | 1.000 | 49 | .857 | .898 | .939 | 1.000 | 1.000 |
| 4 to 5 | 57 | .895 | .895 | .930 | .982 | 38 | .947 | .947 | .974 | 1.000 | 1.000 |
| none | 672 | .874 | .874 | .874 | .874 | 425 | .906 | .906 | .906 | .906 | .906 |

The default `g_bounds`, `p .02, q .3, h .7`, 300 fits: today .857 with one unit (63 estimates) and .917 with two (48).

Three more laws, `g_bounds .001`:

| p, q, h | fits | one unit: today, cap, reach, plan | two units | all: today, cap, reach, plan | mean width over today, plan |
| --- | ---: | --- | --- | --- | ---: |
| .002, .15, .25 | 300 | .566, .867, .872, .923 | .858, .897, .929, .955 | .816, .897, .910, .927 | 1.62 |
| .002, .15, .5 | 300 | .600, .833, .837, .978 | .745, .858, .894, 1.000 | .765, .864, .881, .955 | 1.76 |
| .003, .2, .05 | 250 | .862, .897, .897, .966 | 1.000 in all | .983, .984, .987, .993 | 1.36 |
| .004, .05, .3 | 300 | .679, .802, .802, .802 | .967, 1.000, 1.000, 1.000 | .904, .918, .921, .921 | 1.07 |

The number of units left at a late node depends on the earlier events, so a row of the table by units selects on the outcome. The "all" column does not.

## 2. On the shipped logit interval

`logit.py`: the shipped interval of a risk is on the logit scale. Its coverage for the first three laws of the last table is .823, .779 and .976 today and .914, .957 and .985 with the plan's rule. Among the flagged estimates: .800, .679 and .984 today, .942, .983 and .994 with the plan.

`gate.py`: the same at horizon 3 alone, all labels.

| p, q, h | fits | flagged share | flagged: today, plan | all fits: today, plan | SE over SD: today, plan |
| --- | ---: | ---: | --- | --- | --- |
| .002, .15, .25 | 291 | .87 | .774, .944 | .780, .928 | .84, 1.36 |
| .002, .15, .5 | 293 | .89 | .870, .996 | .881, .993 | .81, 1.54 |
| .003, .2, .05 | 250 | 1.00 | .968, .988 | .968, .988 | 1.83, 2.45 |
| .004, .05, .3 | 300 | .62 | .882, .930 | .910, .940 | .98, 1.12 |

## 3. Laws with known weights

`emul.py`: a level with a fixed number of rows (1 to 30), 1 to 3 visits, hazards .02 to .9, plus independent noise. 2,206 laws, 20,000 draws each, Wald.

| rule | lowest coverage | laws under .90 | under .93 | width over the true SD: median, 95% point |
| --- | ---: | ---: | ---: | --- |
| no supplement | .000 | 864 | 1,121 | .93, 1.02 |
| today | .000 | 322 | 460 | 1.03, 1.61 |
| cap | .878 | 7 | 50 | 1.20, 2.30 |
| reach (chosen) | .886 | 4 | 39 | 1.23, 2.52 |
| joint reach of all cells | .886 | 4 | 38 | 1.27, 2.72 |
| reach times the later survival | .886 | 5 | 55 | 1.14, 1.83 |

At a level of one row and one visit with hazard .5, today covers .000 and the reach 1.000. The laws left under .90 have 8 to 15 rows with few events and mostly no event-free cell (flagged in 3% to 45% of draws), or 3 rows.

`emul_logit.py`: the level is a share of the estimate and the interval is on the logit scale. 1,260 laws each, 5,000 draws.

| share, risk of the rest | today: lowest, laws under .93 | cap | reach |
| --- | --- | --- | --- |
| .3, .2 | .000, 275 | .891, 31 | .891, 22 |
| .3, .8 | .000, 305 | .892, 21 | .894, 15 |
| .5, .8 | .015, 294 | .890, 17 | .894, 13 |

## 4. Other routes

`routes2.py` patches [proto.py](proto.py) onto the package.

| route | what was seen |
| --- | --- |
| `static_it`: iterated mean, one static decision, 400 rows, 3% treated, hazard .5, 250 fits | every estimate reads `experimental`. With one unit .565 today and with the plan (23 estimates), with two .75 and .75. The followers have few events before the thin node, and that error is not the node's |
| `three`: three levels held over three visits, a policy with 20% on a level that 1% took, 160 fits, `targeting="iterative"` | contrast with one unit .636 today, .727 with the plan (11 estimates); without a flag .925 |
| the same with `targeting="one_step"` | reads `supported` in the 3 fits run; a longer run did not finish in its time limit |
| `rule`: treat if V = 1, 1% treated there, 160 fits | no cell is flagged, because other rows of the level have events. The contrast covers .619. The rule's followers with V = 1 number about four. This is [X357](../../X357/scope.md), not this row |
| `cluster`: 60 clusters of 20, 25 fits | no cell flagged; coverage .933 |
| `static_it` with 150 rows, hazard .05, 500 fits | flagged cells have 21 units or more: .903 today and with the plan, same width to three digits |

## 5. Unequal shares, and paths with nobody left

`laws2.py R seed n q1 q0 p1 p0 h1 h0` with [proto2.py](proto2.py), the rule of plan rev 2. The design of section 1, with the policy share q, the treated share p and the treated hazard h depending on W. Shipped logit interval. "Path empty" is a sample in which nobody is left at risk on a path that the policy uses. Only estimates that read `supported`.

The law of the plan review: q .3 and .003, p .005 and .06, h .3 and .01, 2,000 rows, 300 fits.

| horizon | samples | estimates | no supplement | today | rev 2 |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | flagged cell | 43 | .000 | .674 | 1.000 |
| | none | 241 | .830 | .830 | .830 |
| 2 | flagged cell | 103 | .660 | .748 | .951 |
| | none | 181 | .823 | .823 | .823 |
| 3 | flagged cell | 172 | .651 | .727 | .884 |
| | none | 112 | .741 | .741 | .741 |

The plan review's own rule, the largest weighted error, gave .955, .881 and .838 for the flagged cells on other samples of this law. At 4,000 rows (300 fits) the flagged cells cover 1.000, 1.000 and .979 (7, 27 and 48 estimates) and .000, .815 and .938 today. The rest covers .88 to .90.

A milder law, q .2 and .02, p .01 and .05, h .1 and .02 (300 fits): flagged .987 to 1.000, today .947 to 1.000.

**Rev 3** ([proto3.py](proto3.py), [laws3.py](laws3.py)) orders the cuts by weight and sets the empty paths by followers.

The shares swapped, q .6 and .15, p .3 and .004, h 0 and .4 (cell `swapped`), horizon 1, flagged estimates: today .000, rev 2 .000 (56 of 300 fits), rev 3 1.000. By hand ([claim.py](claim.py)), one visit, shares .5 and .2, treated .3 and .003, hazards 0 and .3: rev 2 misses .405.

A path held only by units of weight 0: q .2 and 0, p .005 and .1, h .4 and .1, 198 fits. No follower left at horizon 2 / 3: 18 / 60 samples, today .222 / .517, rev 3 .944 / .783. The rest: .806 / .804.

A treatment with three levels held over three visits, a policy with 20% on a level that .6% took, hazard .4, 10% dropout ([held.py](held.py)), 149 fits of 1,000 rows, all `experimental`. Paths without a follower at horizon 3: 8 samples, 1.000 today and with the rule. Event-free cells at horizons 1 to 3 (18, 66 and 119 samples): today .611, .652, .739, with the rule .889, .848, .941. (Read again with [proto6.py](proto6.py), which counts a path without a follower only when it has mass.)

Samples with an empty path at horizon 3, 1,000 fits each, with [proto6.py](proto6.py). Only paths with mass count: a path after a hazard held at 1 has none.

| p, q, h | samples | today | rule |
| --- | ---: | ---: | ---: |
| .004, .05, .3 | 36 | .972 | .972 |
| .003, .2, .4 | 59 | .627 | .864 |
| .003, .15, .5 | 81 | .864 | .951 |
| .003, .15, .25 | 32 | .656 | .875 |
| .003, .2, .05 | 17 | .882 | 1.000 |
| .003, .2, 0 | 13 | 1.000 | 1.000 |

## 6. Which rule for unequal weights

[order.py](order.py) gives the table of the plan, section 2.2. [infl.py](infl.py) gives the length when all hazards are equal and weights vary smoothly. `unequal.py`: 3,000 random laws each for a policy and a static plan, one visit, known treatment chances, 400 draws of the follower counts. Laws whose cell is without an event in fewer than .2% of samples are left out. It compares the weighted worst case: policy laws over .03: one limit 160, cuts by share 21, weighted worst case with weights C 52, with the share as weight 88. Static plans, `supported` misses only: one limit 96, weighted worst case 27. Its printed line for static cuts by share cuts ties in arbitrary order and means nothing.

The width of the largest weighted error over the shipped limit, for log-normal weights of sd .3 / .6 / 1: 1.19 / 1.18 / 1.16 with 5 units, 1.15 / 1.31 / 1.43 with 20, 1.25 / 1.59 / 1.90 with 50, 1.55 / 2.38 / 3.43 with 300.

## 7. Pilots of the study

`laws3.py`, 1,000 fits a cell, seeds 31 to 37 and 61, read by `design3.py 2400`. All labels. "Flagged" holds flagged cells and empty paths. SE over SD is the mean over the standard deviation, on the logit scale.

| cell | p, q, h (W = 1 / W = 0) | horizon | lost fits | `supported` | flagged | flagged: today | rev 3 | all: today | rev 3 | covered by one rule only: rev 3 / today | SE over SD today | rev 3 | length over today |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `primary` | .004, .05, .3 | 3 | 2 | 0.996 | 0.68 | .930 | .972 | .943 | .972 | 29 / 0 | 0.99 | 1.11 | 1.12 |
| `rare` | .003, .2, .4 | 3 | 2 | 0.972 | 0.82 | .735 | .957 | .778 | .960 | 182 / 0 | 0.81 | 1.21 | 1.69 |
| `rare_high` | .003, .15, .5 | 3 | 6 | 0.951 | 0.87 | .852 | .979 | .869 | .980 | 110 / 0 | 0.84 | 1.30 | 1.69 |
| `rare_mid` | .003, .15, .25 | 3 | 1 | 0.992 | 0.82 | .845 | .943 | .849 | .929 | 80 / 0 | 0.92 | 1.25 | 1.44 |
| `rare_low` | .003, .2, .05 | 3 | 2 | 0.999 | 0.99 | .973 | .991 | .971 | .989 | 18 / 0 | 1.91 | 2.58 | 1.44 |
| `rare_zero` | .003, .2, 0 | 3 | 1 | 1.000 | 1.00 | 1.000 | 1.000 | 1.000 | 1.000 | 0 / 0 | 8.87 | 11.86 | 1.43 |
| `unequal` | .004 / .06, .3 / .003, .3 / .002 | 1 | 0 | 0.947 | 0.29 | .663 | 1.000 | .812 | .910 | 98 / 0 | 0.79 | 1.18 | 1.60 |
| `swapped` | .3 / .004, .6 / .15, 0 / .4 | 1 | 0 | 0.992 | 0.20 | .005 | 1.000 | .708 | .909 | 201 / 0 | 0.71 | 1.02 | 1.66 |

By horizon:

| cell | horizon | flagged | flagged: today | rev 3 | not flagged | all: today | rev 3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `primary` | 1 | 99 | 0.919 | 0.970 | 0.915 | 0.916 | 0.921 |
| `primary` | 2 | 331 | 0.888 | 0.934 | 0.934 | 0.919 | 0.934 |
| `primary` | 3 | 681 | 0.930 | 0.972 | 0.972 | 0.943 | 0.972 |
| `rare` | 1 | 120 | 0.492 | 0.908 | 0.887 | 0.840 | 0.890 |
| `rare` | 2 | 447 | 0.700 | 0.917 | 0.922 | 0.823 | 0.920 |
| `rare` | 3 | 819 | 0.735 | 0.957 | 0.972 | 0.778 | 0.960 |
| `rare_high` | 1 | 98 | 0.296 | 0.878 | 0.854 | 0.799 | 0.856 |
| `rare_high` | 2 | 503 | 0.606 | 0.920 | 0.951 | 0.777 | 0.936 |
| `rare_high` | 3 | 863 | 0.852 | 0.979 | 0.985 | 0.869 | 0.980 |
| `rare_mid` | 1 | 242 | 0.909 | 0.971 | 0.882 | 0.889 | 0.904 |
| `rare_mid` | 2 | 556 | 0.890 | 0.955 | 0.867 | 0.880 | 0.916 |
| `rare_mid` | 3 | 819 | 0.845 | 0.943 | 0.867 | 0.849 | 0.929 |
| `rare_low` | 1 | 732 | 0.999 | 0.999 | 0.872 | 0.965 | 0.965 |
| `rare_low` | 2 | 953 | 0.973 | 0.991 | 0.822 | 0.966 | 0.983 |
| `rare_low` | 3 | 993 | 0.973 | 0.991 | 0.600 | 0.971 | 0.989 |
| `rare_zero` | 1 | 999 | 1.000 | 1.000 | nan | 1.000 | 1.000 |
| `rare_zero` | 2 | 999 | 1.000 | 1.000 | nan | 1.000 | 1.000 |
| `rare_zero` | 3 | 999 | 1.000 | 1.000 | nan | 1.000 | 1.000 |
| `unequal` | 1 | 291 | 0.663 | 1.000 | 0.873 | 0.812 | 0.910 |
| `unequal` | 2 | 605 | 0.788 | 0.947 | 0.739 | 0.769 | 0.865 |
| `unequal` | 3 | 842 | 0.739 | 0.875 | 0.671 | 0.728 | 0.843 |
| `swapped` | 1 | 202 | 0.005 | 1.000 | 0.886 | 0.708 | 0.909 |
| `swapped` | 2 | 566 | 0.792 | 0.996 | 0.753 | 0.775 | 0.891 |
| `swapped` | 3 | 846 | 0.826 | 0.940 | 0.838 | 0.828 | 0.924 |

## 8. Which registered studies carry a flagged cell

`replay.py`: the committed seeds of each study's first draws, counting fits whose supplement is not empty.

| study and scenarios | draws each | with a flagged cell |
| --- | ---: | ---: |
| `hazard-mtp`: levels, two Gaussian doses, vector | 12 | 0 |
| `point-survival-hazard`: survival, competing | 12 | 0 |
| `point-survival-curve`, cross-fitted curve | 10 | 0 |
| `survival-dr-tmle`: the hazard LTMLE arm, 1,000 rows, estimated and known treatment | 12 | 0 |
| `survival-ctmle`: the hazard LTMLE arm, 2,000 rows | 6 | 0 |
| `eliminated-competing-events`: three scenarios | 12 | 0 |
| `ltmle-survival`, `ltmle-competing` | 12 | 0 |
| `hazard-multinode`: `base` and `four`, with the rule of rev 2, so that empty paths count | 34, 26 | 0 |
| `hazard-msm`, `separable-effects`, the subject arm of `survival-dr-tmle` | 12 | never ask for a supplement |
| `point-survival`, its policies, its cross-fitted form: each scenario | 8 | 0 |
| `ltmle-survival`, `ltmle-competing`, cross-fitted | 6 | 0 |
| `hazard-multinode` with rev 3's key set: `base` and `four`, further samples | 34, 25 | 0 |

`few-cluster-longitudinal-designs` does have flagged cells ([few5.py](few5.py), 40 samples a design, in sample, known treatment). Ratio of the standard error of the rule to today's among flagged estimates, without and with the cuts by cluster total:

| design, clusters | flagged estimates | median, cuts by row | median, with cluster cuts | largest, both |
| --- | ---: | ---: | ---: | ---: |
| `k2_l2_none_survival`, 7 | .018 | 1.07 | 1.08 | 1.20 |
| `k2_l2_censored_survival`, 7 | .028 | 1.06 | 1.10 | 1.68 |
| `k3_l2_none_survival`, 9 | .026 | 1.09 | 1.09 | 1.52 |
| `k2_l3_none_competing`, 9 | .140 | 1.08 | 1.13 | 2.67 |
| `k3_l3_none_survival`, 16 | .101 | 1.26 | 1.26 | 3.79 |
| `k3_l3_censored_survival`, 40 | .030 | 1.42 | 1.42 | 2.82 |

`boundary-node-ltmle`, `interior_n200`, 300 paired fits ([bn3.py](bn3.py)), horizon 4:

| estimate | flagged | SE over SD today | rev 3 | with cuts only every factor 1.5 / 2 | coverage today, rev 3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| always | .487 | 1.360 | 1.750 | 1.665 / 1.631 | .957, .957 |
| never (primary) | .110 | .956 | .980 | .974 / .973 | .923, .927 |
| contrast | .547 | 1.222 | 1.507 | 1.443 / 1.419 | .953, .953 |

## 9. The chance before the bound (plan rev 4)

[proto4.py](proto4.py) and [laws4.py](laws4.py) order by the treatment chance before `g_bounds`, count a path once and give one cut to a drawing node of the iterated mean. On 80 fits of each of the seven pilot laws with a true hazard above 0 (240 estimates a law, the seeds of section 7) no standard error changes, so section 7 stands for rev 4. `boundary-node-ltmle` ([bn4.py](bn4.py), 300 fits): SE over SD 1.753, .980 and 1.509, coverage .957, .927 and .953.

| law | fits | horizon | flagged | today | rev 4 | not flagged |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| `GB=.05 INT=1`, q .2, p .04 / .004, h 0 / .5: two groups under the bound, all samples, `experimental` | 250 | 1, 2, 3 | all samples | .288, .384, .660 | .412, .604, .888 | |
| `TL=1 INT=1`, the law of `swapped`, treatment model without W | 200 | 1 | 38 | .000 | .000 | .494 |
| `STATIC=1`, p .3 / .004, h 0 / .4 | 500 | 2 | 89 | .461 | .472 | .808 |
| | | 3 | 214 | .393 | .491 | .485 |
| `STATIC=1`, p .3 / .01, h 0 / .2 | 200 | 2 | 49 | .980 | 1.000 | .929 |
| | | 3 | 92 | .957 | .978 | .896 |

The `STATIC=1` and `TL=1` rows are `supported` estimates only. Over all reported estimates of the law .3 / .004: flagged .72 and .58 today, .81 and .71 with the rule, not flagged .66 and .44.

Estimates that the package withholds, because no follower has had an event yet, are left out: 1% to 23% on the static laws.

Standard error over today's in flagged samples, at the study's horizon (rev 3 pilots), median and 95% point: `primary` 1.10, 1.52; `rare` 1.39, 3.84; `rare_mid` 1.24, 2.85; `rare_high` 1.51, 3.42; `rare_low` 1.18, 2.68; `rare_zero` 1.19, 2.73; `unequal` 2.50, 8.45; `swapped` 4.03, 7.39.

## 10. After the independent challenge (plan rev 6)

The scripts of the check are in [evidence-review](../evidence-review/run.sh). [proto6.py](proto6.py) replaces `proto5.py` there under that name.

**Clusters.** [cluster_laws.py](cluster_laws.py) `30000`: random laws of one visit, clusters that fail together, two to four groups (3 to 500 clusters, 1 to 60 rows a cluster, equal weights or 1 to 30), hazards 0 or .003 to .9, known masses. The chance of no event is exact. 12,075 laws show no event in at least .2% of samples. A miss is a hidden error above R, and the allowance is .025.

| cuts | worst miss | laws over .03 | over .05 | worst where every group at risk has 20 clusters or more (4,201 laws) |
| --- | ---: | ---: | ---: | ---: |
| by row only | .770 | 502 | 367 | .454 |
| with cluster totals | .025 | 0 | 0 | .025 |

The reach is 1.15 times as long in the median and 4.47 at the 95% point.

**The static cell** `static_late` (`laws5.py`, seed 81, 1,000 fits, no lost and no withheld fit): always treated, 2,000 rows, treated .3 / .004 by W, treated hazards .15, 0, 0 / .02, .4, .4 by visit.

| horizon | flagged | today | rule | not flagged | all: today | rule |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | | | .866 | .866 | .866 |
| 2 | 294 | .255 | 1.000 | .857 | .680 | .899 |
| 3 | 664 | .672 | .881 | .753 | .699 | .838 |

At horizon 2: 252 of the flagged estimates read `experimental` and 42 `supported` (today .290 and .048). Bias -.24 SD. SE over SD .62 today and 1.32 with the rule. Median ratio of the standard errors 4.7. The 300 fits of the check (seed 73) have 74 flagged samples, .257 and .973, 62 of them `experimental`.

**The other eight pilots** were run again with `proto6.py` and give the numbers of section 7 at the gated horizon. [joint6.py](joint6.py): the whole study passes with probability .94 (primary .946, `rare_mid` .990, the others 1.000).

## 11. After the second round of the challenge (plan rev 7), on cleverly-tmle `3447345d`

[proto7.py](proto7.py) adds no cell without a follower, keeps the shipped loading for the cells of X347 and for cells without a follower, and gives the rule for unseen histories (X355) today's variance. `laws7.py` is `evidence-review/laws5.py` with the statuses.

**Statuses.** [cmp.py](cmp.py) `40`: 40 fits of each of five laws, 1,800 estimates, today's form against the rule on the same draw. No status, label or estimate differs, no standard error is smaller, and 512 are larger. These are estimates of the fit. For contrasts built later (`_analytic_variance`) a fresh check forced the cut-off between the two standard errors: with today's variance in both places no status moved, plain, with `id=`, the jackknife, and linearized and refitted replicate weights. With `DECIDE=new`, where X355 reads the new standard error, one estimate changes from `unseen_history_plugin` to `supported` ([flip.py](flip.py)).

**The scripts of the second round** with this prototype: in `threshold.py` every status and number is today's at all eight shares, 0.011 to 0.018. In `limits.py` the fixture gives risk 0, `out_of_range_plugin` and .0094714, as today. In `readers.py` the band and the matrix are as today.

**Clusters.** [cluster_laws.py](cluster_laws.py) `60000 1`, groups of 1 to 500 clusters, 28,792 laws: cuts by row alone miss over .03 in 1,023 laws and at worst .861. With cluster totals 0 laws and at worst .027. The reach is 1.08 times as long in the median and 4.11 at the 95% point. `60000 3`, as in section 10: 24,198 laws, 982 and 0, worst .811 and .025.

**Pilots**, 1,000 fits a cell, the seeds of section 7, 81 for `static_late` and 39 for the new `primary` ([joint7.py](joint7.py)). `light` is the primary of rev 6. "Withheld" is a share of the fits; the other columns hold shown estimates.

| cell | horizon | withheld | flagged | flagged: today | rule | not flagged | all: today | rule | SE over SD today | rule |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `primary` | 3 | 0 | 161 | .950 | .950 | .945 | .946 | .946 | 1.00 | 1.00 |
| `light` | 3 | .038 | 634 | .926 | .972 | .972 | .942 | .972 | .98 | 1.09 |
| `rare` | 3 | .084 | 734 | .734 | .963 | .972 | .781 | .965 | .82 | 1.20 |
| `rare_mid` | 3 | .064 | 755 | .848 | .943 | .867 | .851 | .928 | .91 | 1.22 |
| `rare_high` | 3 | .078 | 779 | .851 | .982 | .985 | .871 | .983 | .87 | 1.32 |
| `rare_low` | 3 | .041 | 952 | .974 | .991 | .600 | .972 | .989 | 1.97 | 2.63 |
| `rare_zero` | 3 | .013 | 986 | 1.000 | 1.000 | | 1.000 | 1.000 | 8.93 | 11.80 |
| `unequal` | 1 | 0 | 291 | .663 | 1.000 | .873 | .812 | .910 | .79 | 1.18 |
| `swapped` | 1 | 0 | 202 | .005 | 1.000 | .856 | .684 | .885 | .66 | .96 |
| `static_late` | 2 | .021 | 294 | .255 | 1.000 | .883 | .695 | .918 | .64 | 1.38 |

- The withheld estimates by reason: `static_late` 21 of 21 for truncated weights (estimates .56 to .61, truth .28). Truncation takes 13 of 38 in `light`, 30 of 84 in `rare`, 34 of 64 in `rare_mid`, 8 of 78 in `rare_high` and 24 of 41 in `rare_low`, and X355 the rest.
- X355 withholds most samples with an empty path. In 27 samples it shows an estimate with a positive unseen share, and all 27 cover today. On three harder laws, 110 fits each, a fresh check saw 27 more, with coverage of .95 to 1.00. So the cell without a follower of rev 2 to 6 has nothing left to repair.
- `swapped` covers 24 samples fewer than in section 7, today and with the rule, all without a flagged cell. The library changed between the two runs; the cause was not looked for.
- Whole study .98. An added standard error ten times as large passes the ceiling of 2 in no resample.
- Another primary, .01, .1, .2, covers .929 and passes its floor with .91 only. It was dropped for that reason.

**A rule that does not draw** ([rulegap.py](rulegap.py), 300 fits): treat when V is 1, 4% of these are treated, 10% dropout a visit. Every estimate reads `experimental`. By followers left with V = 1 (0, 1, 2, 3 or more) the coverage is .40, .07, .56, .77 at horizon 1, .47, .70, .82, .84 at 2 and .72, .82, .96, .91 at 3. No cell is event-free, because others with the same treatment have events. This is X357's subject.
