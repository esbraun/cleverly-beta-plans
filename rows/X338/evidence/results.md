# X338 measurements, 2026-12-25

Code: cleverly-tmle `482e8188` (PR 1316, X319), so the leverage correction is already on. Coverage is of a 95% interval. "SE/SD" is the root-mean-square reported SE over the spread of the estimates. Each number rests on 200 to 1,000 draws, so a coverage has a Monte Carlo error of .01 to .025.

## 1. The finding, on the X54 law (`clip.py`)

`k3_l2_censored_end`: three visits, censoring, `g_bounds=(0.1, 1)`, in sample. The model has one dummy per plan, so the coefficient `always` is exactly the contrast of always against never.

| data | term | draws | clipped rows | coverage of the truth | coverage of its own mean | SE/SD | the same contrast without `msm=` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2,000 independent rows | always | 1,000 | .77 | .801 | .801 | .64 | interval withheld in 100 of 100 fits |
| 2,000 independent rows | first | 1,000 | .77 | .785 | .783 | .62 | withheld in 100 of 100 |
| 40 clusters of 40 | always | 500 | .78 | .826 | .820 | .66 | withheld in 50 of 50 |
| 40 clusters of 40 | first | 500 | .78 | .762 | .762 | .62 | withheld in 50 of 50 |

Bias is under .03 SD, because the outcome models are right. The SE is what fails.

## 2. Engines and bounds (`plans.py`)

Two visits, binary outcome, four plans, GLM learners, 4,000 independent rows. `dose` is the slope on the number of treated visits. `a0` sets how rare treatment is.

| fit | bound | a0 | clipped rows of `always` | `always`: coverage, SE/SD | `dose`: coverage, SE/SD | `second`, whose plans hardly clip |
| --- | --- | --- | --- | --- | --- | --- |
| LTMLE in sample | .15 | -.9 | .36 | .785, .64 | .780, .64 | .973 |
| LTMLE, five folds | .15 | -.9 | .36 | .782, .64 | .780, .64 | .970 |
| SDR, five folds | .15 | -.9 | .36 | .795, .65 | .795, .65 | .970 |
| LTMLE in sample | .05 | -.9 | .05 | .922, .91 | .925, .91 | .970 |
| LTMLE in sample | auto | -.9 | 0 | .968, 1.07 | .968, 1.07 | .970 |
| LTMLE in sample | **auto** | -2.2 | .08 | .829, .68 | .829, .68 | .977 |
| LTMLE in sample | .25 | 0 (16,000 rows) | .20 | .800, .70 | .805, .70 | .850 (clips 47%) |

The last `auto` row shows that the default bound reaches the gap too, when a plan is rare.

## 3. The registered fit of row G19 with a larger bound (`g19.py`)

2,000 rows, 400 draws, coefficient `duration`: bound 1e-8 .943, .1 .787, .2 .608, .3 .472. With 1e-8 it reads `supported`. With a fixed bound above .01 the support label is `experimental`, and its text names the remainder.

## 4. Blip projections (`blip.py`)

300 draws of the law of section 2, a0 = -.9, two folds. Coefficient of W at the first visit: .830 (SE/SD .71) with bound .25, and .950 (1.03) with auto. The others cover .937 to .947 with bound .25.

## 5. The candidate rule (`plans.py`, `loading.py`)

The status rule of the plan means, applied to each coefficient with the plans that it reads.

| law | coefficient | withheld | coverage of the intervals it keeps | coverage of those it withholds |
| --- | --- | --- | --- | --- |
| auto, a0 = -2.2 | always, dose | 100% | none kept | .829 |
| auto, a0 = -2.2 | first / second | 0% | .953 / .977 | none withheld |
| .05, a0 = -.9 | dose | 37% | .942 | .937 |

**A plan that a coefficient reads only a little.** `always` clips; the model gives it the projection weight omega. "Loading" is the mean absolute weight of the plan in the coefficient, over the largest plan's.

| bound, a0, rows | link | loading of `always` | clipped rows of `always` | coverage today | SE/SD |
| --- | --- | --- | --- | --- | --- |
| .04, -2.0, 4,000 | identity | 1 | .37 | .553 | .38 |
| .04, -2.0, 4,000 | identity | .46 | .37 | .677 | .51 |
| .02, -2.0, 4,000 | identity | .21 | .15 | .885 | .84 |
| .04, -2.0, 4,000 | identity | .14 | .37 | .915 | .91 |
| .06, -2.0, 4,000 | identity | .095 | .55 | .940 | .95 |
| .04, -2.0, 4,000 | identity | .058 | .37 | .953 | 1.02 |
| .02, -2.6, 8,000 | identity | .047 | .44 | .917 | .89 |
| .1, -2.0, 4,000 | identity | .047 (`first` clips too, .37) | .77 | .930 | .90 |
| .04, -2.0, 4,000 | logit | .036 (`first`) | .37 | .955 | 1.08 |

Loading does not separate the intervals that miss from the others: .047 misses on one law and .058 is fine on another. Two weighted shares were tried and both failed:

- the clipped share times the loading, cut at 5%: keeps 98% of the fits in the .21 row, where coverage is .885;
- the same with each plan's share of the variance at the unclipped weights: still keeps 28% of them, covering .875.

## 6. Registered studies that would meet the rule (`census.py`)

Three registered studies that fit a working model over time under the default bound were replayed on fresh draws: `hazard-msm` (12 draws of each of 4 fits), `blip-projection` (6 draws of each of its 18 scenes) and `projection-thin-cells` of X319 (10 draws of each of its 7 longitudinal cells). None of their 60, 192 and 80 working-model fits clips more than 5%, and none admits a cumulative probability below .01. `few-cluster-longitudinal-msm` (X54 S-l3) was not replayed.
