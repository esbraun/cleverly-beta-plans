# X353 probe results

Code at cleverly-tmle `e5b8b2c1`. Sections 1 to 4 are of plan rev 1, sections 5 to 8 of rev 2. The scripts import each other from `/tmp/x353`; copy them there and run them with the venv of cleverly-tmle and `PYTHONWARNINGS=ignore`. "Today" is the shipped supplement. "Cap" is `p (1 - p)` with p at most 1/2, the form the scope proposes. "Reach" is the plan's rule with the mass read from the clever weights. "Plan" adds the mass read from the plug-in. "True mass" knows the mass.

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

Samples with an empty path at horizon 3, 1,000 fits each:

| p, q, h | samples | today | rev 2 |
| --- | ---: | ---: | ---: |
| .004, .05, .3 | 70 | .857 | .957 |
| .003, .2, .4 | 189 | .534 | .931 |
| .003, .15, .5 | 352 | .844 | .983 |
| .003, .15, .25 | 73 | .397 | .877 |
| .003, .2, .05 | 23 | .652 | .826 |
| .003, .2, 0 | 13 | 1.000 | 1.000 |

## 6. Which rule for unequal weights

`unequal.py`: 3,000 random laws each for a policy and a static plan, one visit, known treatment chances, 400 draws of the follower counts. Laws whose cell is without an event in fewer than .2% of samples are left out. The table is in the plan, section 2.2.

The width of the largest weighted error over the shipped limit, for log-normal weights of sd .3 / .6 / 1: 1.19 / 1.18 / 1.16 with 5 units, 1.15 / 1.31 / 1.43 with 20, 1.25 / 1.59 / 1.90 with 50, 1.55 / 2.38 / 3.43 with 300.

## 7. Pilots of the study

`laws2.py`, 1,000 fits a cell, seeds 31 to 37, read by `design.py 2400`. All labels. "Flagged" holds flagged cells and empty paths. SE over SD is the mean over the standard deviation, on the logit scale.

| cell | p, q, h (W = 1 / W = 0) | horizon | lost fits | `supported` | flagged | flagged: today | rev 2 | all: today | rev 2 | covered by one rule only: rev 2 / today | SE over SD today | rev 2 | length over today |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `primary` | .004, .05, .3 | 3 | 2 | 0.996 | 0.68 | .930 | .972 | .943 | .972 | 29 / 0 | 0.99 | 1.11 | 1.12 |
| `rare` | .003, .2, .4 | 3 | 2 | 0.972 | 0.82 | .735 | .957 | .778 | .960 | 182 / 0 | 0.81 | 1.21 | 1.69 |
| `rare_high` | .003, .15, .5 | 3 | 6 | 0.951 | 0.87 | .852 | .979 | .869 | .980 | 110 / 0 | 0.84 | 1.30 | 1.69 |
| `rare_mid` | .003, .15, .25 | 3 | 1 | 0.992 | 0.82 | .845 | .943 | .849 | .929 | 80 / 0 | 0.92 | 1.25 | 1.44 |
| `rare_low` | .003, .2, .05 | 3 | 2 | 0.999 | 0.99 | .973 | .991 | .971 | .989 | 18 / 0 | 1.91 | 2.56 | 1.43 |
| `rare_zero` | .003, .2, 0 | 3 | 1 | 1.000 | 1.00 | 1.000 | 1.000 | 1.000 | 1.000 | 0 / 0 | 8.87 | 11.76 | 1.42 |
| `unequal` | .004 / .06, .3 / .003, .3 / .002 | 1 | 0 | 0.947 | 0.29 | .663 | 1.000 | .812 | .910 | 98 / 0 | 0.79 | 1.18 | 1.60 |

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
