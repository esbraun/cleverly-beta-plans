# X338 measurements, 2026-12-25

Sections 5 and 7 to 10 test the share rule of plan rev 4, which row X340 replaced. Their laws and coverages still hold. Section 11 measures the ratio, and section 12 repeats the census with it.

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

The rule here is the one of plan rev 1: shares over whole plans, and no retention.

Three registered studies that fit a working model over time under the default bound were replayed on fresh draws: `hazard-msm` (12 draws of each of 4 fits), `blip-projection` (6 draws of each of its 18 scenes) and `projection-thin-cells` of X319 (10 draws of each of its 7 longitudinal cells). None of their 60, 192 and 80 working-model fits clips more than 5%, and none admits a cumulative probability below .01. `few-cluster-longitudinal-msm` (X54 S-l3) was not replayed.

## 7. Which rows count

Section 2 calls `second` and `first` terms whose plans hardly clip. At the bound .15 the rule still withholds `second` in .855 and `first` in all of 200 fits, as it withholds their contrasts of means.

**Stratum terms** (`strat.py`, GLM learners, 4,000 rows; terms `S0, S1, always:S0, always:S1`; treatment is rare where S = 1).

| bound, P(S=1), shift | draws | term | clipped, whole plan | clipped, rows it reads | the whole-plan rule withholds | coverage of the intervals it keeps |
| --- | --- | --- | --- | --- | --- | --- |
| .06, .3, -1.6 | 800 | `always:S1` | .025 | .313 | 0 | .728 |
| same | 800 | `always:S0` | .025 | .012 | 0 | .950 |
| .06, .5, -2.0 | 400 | `always:S1` | .052 | .541 | .598 | .466 |
| same | 400 | `always:S0` | .052 | .012 | .598 (it covers .940 over all fits) | .925 |

**A loading that varies smoothly** (`smooth.py`, GLM learners, 4,000 rows). `lin`: terms 1 and V for each plan. `soft`: V cut in two by a steep logistic curve. "Share" is the plain share of the rows read, then the share weighted by the squared loading. "Kept" is the coverage of the fits at or under 5%, with their number.

| design, bound, a0, slope | draws | term | coverage | plain share, kept | weighted share, kept | larger of the two, kept |
| --- | --- | --- | --- | --- | --- | --- |
| lin, .1, .8, 1.2 | 400 | slope | .608 | .108, none | .042, .606 (343) | none |
| soft, .05, .4, 1.2 | 1,000 | high half | .773 | .025, .773 (1,000) | .188, none | none |
| soft, .05, .4, 1.2 | 1,000 | low half | .908 | .025, .908 (1,000) | .029, .907 (976) | .907 (976) |
| soft, .03, 0, 1.2 | 1,000 | high half | .890 | .006, .890 (1,000) | .043, .880 (676) | .880 (676) |
| lin, .07, .4, .8 | 600 | slope | .845 | .051, .840 (268) | .039, .838 (544) | .833 (258) |

The larger of the two withholds every fit of the two worst cases, and neither does it alone. Near and under 5% intervals still miss, whichever share is read: section 9.

**Correct nuisances** (`exact.py`: every variable discrete, every nuisance a cell mean). P(S=1) = .2, the row-wise rule, larger of the two shares.

| bound, a0, shift, rows | draws | term | clipped, whole plan | clipped, rows it reads | coverage | SE/SD | withheld |
| --- | --- | --- | --- | --- | --- | --- | --- |
| .08, -.15, .8, 12,000 | 400 | `always:S1` | .016 | .164 | .840 | .73 | 1.000 |
| same | 400 | `always:S0` | .016 | .000 | .943 | .97 | .003 |
| .085, -.15, .8, 8,000 | 400 | `always:S1` | .020 | .177 | .843 | .72 | .998 |
| same | 400 | `always:S0` | .020 | .003 | .955 | .98 | .048 |
| 1e-6, -.15, .8, 8,000 | 400 | `always:S1` | 0 | 0 | .940 | 1.00 | 0 |
| same | 400 | `always:S0` | 0 | 0 | .955 | .98 | 0 |
| .07, -.1, .9, 8,000 | 500 | `always:S1` | .015 | .167 | .780 | .65 | .992 |
| 1e-6, -.1, .9, 8,000 | 500 | `always:S1` | 0 | 0 | .924 | .93 | 0 |

The last law is thin without clipping, so the study uses the first.

## 8. The retention before a blip's visit (`ret.py`)

Censoring at visit 1 depends on W, treatment at visit 2 is a fair coin, 4,000 rows, two folds, 600 draws. Coverage is of the estimates' own mean. The visit's own cells clip in no fit.

| bound | retention clipped | `intercept`: coverage, SE/SD | `W`: coverage, SE/SD |
| --- | --- | --- | --- |
| .25 | .163 | .817, .69 | .902, .81 |
| 1e-6 | 0 | .947, .99 | .972, 1.00 |

**Which loading** (`kap.py`, the coefficient of W at visit 2). At bound .05, 150 draws: plain share .049; squared share .134 with the loading $G^{-1}\varphi w$ and .008 with $\kappa$ in it; coverage .880, SE/SD .82, against .920 with no clipping. At bound .04 on another law, 300 draws: .001 and .053, coverage .937. The loading without $\kappa$ is right in both. With $\kappa$ in the loading of the visit's own fit, 300 draws of the first law withhold the blip in every fit and show the inner coefficient in .547 of them, where it covers .909.

**A law with correct nuisances** (`blip_exact.py`, law H of the plan, 6,000 rows, 100 draws; coverage is of the truth).

| c0, visit 2 | bound | clipped, own cells | clipped, retention | `intercept`: coverage, SE/SD | `W`: coverage, SE/SD | withheld |
| --- | --- | --- | --- | --- | --- | --- |
| -1, coin | .35 | .015 | .441 | .740, .61 | .680, .52 | 1.000 |
| -1, coin | 1e-6 | 0 | 0 | .960, 1.03 | .950, 1.01 | 0 |
| 1.5, a2 = -1 | .35 | .428 | 0 | .850, .75 | .770, .62 | 1.000 |
| 1.5, a2 = -1 | 1e-6 | 0 | 0 | .960, 1.02 | .910, .89 | 0 |
| 1.5, a2 = -.5, 4,000 rows, 200 draws | default | 0 | 0 | .945, .98 | .955, .97 | 0 |

`few.py 5` shows that the truncation status hides the few-cluster status: with 5 clusters the mean reads `truncated_cumulative_plugin` at a clipping bound and `few_cluster_plugin` otherwise, and `design_status` is `None` in both.

## 9. Under the 5% line

With 2% of the rows clipped (`smooth.py`, `lin`, bound .04, a0 .4, slope 1.0) the slope term covers .834 at 4,000 rows and .844 at 16,000, and the contrast of the plan means, fitted without a working model, covers .896 and .912. With no clipping they cover .946 and .930 at 4,000 rows. The rule keeps all of them. The means' own line causes this, so row X340 holds it.

On another law the contrast of means that the rule keeps covers .758 at 16,000 rows (row X340).

## 10. Four plans on the discrete law (`four.py`, `means.py`, 12,000 rows)

The dose covers .910 at the bound .095 (400 draws), and .907 on the 343 fits at or under 5%. With a0 = -2.5 and shift 0 it covers .735 at the default bound and .830 with no clipping, because about one follower cell in a draw is empty.

With a0 = .4, no shift and 6,000 rows, only `never` clips more than 5% in every fit (200 draws).

| bound | `never` | dose | `first` | `second` | `always` |
| --- | --- | --- | --- | --- | --- |
| .12 | .860, withheld 1.000 | .840, withheld 1.000 | .950, withheld .450 | .980, 0 | .940, 0 |
| 1e-6 | .965 | .940 | .950 | .980 | .940 |

With the stratum shift of section 7 the unclipped `never` and dose cover .915 and .920, so that setting is too thin for a control of four plans.

## 11. The ratio of a coefficient (plan rev 5)

Code: cleverly-tmle `36e56a91`. The omitted curves are computed outside the library, from the retained steps and the retention. Two fits a draw, at the bound and at $10^{-6}$.

**The curve is linear in the cells' curves** (`identity.py`, 3,000 rows, observation weights). The largest difference between a coefficient's curve and the loaded sum of its cells' curves is 3e-14, on curves whose largest value is 4 to 77: `LTMLE` and `SDR` in sample and with two folds, and a one-step hazard fit with the identity and the logit link. The blip's shown curve, rebuilt from the same pieces as its omitted curve, has a mean of at most 2e-9 standard errors.

**Working models** (`msmr.py`, law F; 12,000 rows for two plans and 6,000 for four, unless stated).

| fit, bound | draws | term | coverage, unclipped | median $R$ (largest) | withheld |
| --- | --- | --- | --- | --- | --- |
| two plans, .08, in sample | 200 | `always:S1` | .840, .930 | .764 (.905) | 1.000 |
| same | 200 | `always:S0` | | 1.000 | 0 |
| two plans, .08, in sample, 16,000 rows | 200 | `always:S1` | .860, .960 | .764 (.897) | 1.000 |
| two plans, .08, five folds | 24 | `always:S1` | .875, 1.000 | .702 (.919) | 1.000 |
| two plans, .08, `SDR`, five folds | 24 | `always:S1` | .833, .958 | .692 (.873) | 1.000 |
| dummies, .12 | 60 | `never` | .900, .983 | .702 (.778) | 1.000 |
| same | 60 | `first`, `second`, `always` | .917, .950, .967, each the same | .998, 1.000, 1.000 (smallest .964, .993, 1.000) | 0 |
| dose, .12 | 60 | dose | .917, .983 | .775 (.837) | 1.000 |
| dose, .055 | 140 | dose | .950, .979 | .940 (.999) | .586 |
| dose, .05 | 60 | dose | .933, .967 | .966 (1.000) | .333 |

**Blips** (`blipr.py`, two folds, the coefficients of visit 2). "Cells only" is the median ratio when the retention is left out of the omitted curve.

| law, bound, rows | draws | term | coverage, unclipped | bias/SD | median $R$, cells only | withheld |
| --- | --- | --- | --- | --- | --- | --- |
| H, c0 -1, coin, .35, 12,000 | 60 | W | .750, 1.000 | .10 | .486, 1.000 | 1.000 |
| same | 60 | 1 | .833, .983 | -.17 | .573, 1.000 | 1.000 |
| H, c0 1.5, a2 -1, .35, 12,000 | 60 | W | .700, .950 | .01 | .640, .640 | 1.000 |
| same | 60 | 1 | .917, .933 | -.08 | .698, .698 | 1.000 |
| Q, .30, 8,000 | 70 | W | .186, .971 | 3.05 | .257, 1.000 | 1.000 |
| same | 70 | 1 | .657, .957 | -1.12 | .535, 1.000 | 1.000 |
| H, c0 -1, coin, .125, 12,000 | 260 | 1 | .950, .969 | | .95 to .96 | .423 |

On law Q the retention is clipped on .06 of the rows followed to visit 2.

**On the cut.** The shown intervals of the dose at .05 and .055, and of both coefficients of law H at .125 and at .13 (6,000 rows), 369 in all, cover .959. The unclipped fit covers .965 on the same draws.

**Few followers.** Law N (`kap.py`, bound .05, c0 .8, a2 1.8, 4,000 rows, 240 draws), coefficient W: .879 against .925. $R$ passes in 10 draws, which cover .700, and the unclipped fit covers .700 on them.

**The variance at the raw weights** was never under the one at the bound, in 2,980 readings of these laws.

**The coefficient of W that `node_fit(2)` shows** (`blipr.py`, `inner.py`).

The last column holds the ratio of plan section 2, with the raw retention in the rows and in the inverted matrix.

| cell | term | covers the blip's truth | covers its own mean | $R$ from its cells | $R$ with the retention (largest) | withheld |
| --- | --- | --- | --- | --- | --- | --- |
| H, c0 -1, coin, .35 | W | .983 | .983 | 1.000 | .871 (.919) | 1.000 |
| same | 1 | .983 | .983 | 1.000 | .975 (1.005) | .267 |
| Q, .30 | W | .557 | .957 | 1.000 | .497 (.806) | 1.000 |
| same | 1 | .829 | .943 | 1.000 | .764 (.967) | .986 |
| H, c0 1.5, a2 -1, .35 | W | .700 | .700 | .640 | .640 | 1.000 |
| K (constant retention .30), .45, 4,000 rows, 60 draws | W | .950 | | .988 | .985 | .050 |
| same | 1 | .917 | | .992 | .990 | .017 |

On law K the blip covers .800 and .750 (.967 and .900 unclipped) and is withheld in every draw. With the clipped retention left in the inverted matrix the inner ratio read .66 there, and withheld every sound interval ([review](../plan-review-5.md), finding 1).

**Rows.** At 6,000 rows the unclipped fit of law H covers .904 for W in 280 draws. At 12,000 rows it covers .938 in 260 draws.

## 12. Census with the ratio (`census_r.py`)

`g_bounds="auto"`. No scored row and no retention was clipped in any fit: `blip-projection` (3 draws of each of 18 scenes), `projection-thin-cells` (6 draws of each of its 7 longitudinal cells) and `hazard-msm` (6 draws of each of 4 fits). So every ratio is 1 there.

## 13. Commands of sections 11 and 12

`msmr.py OUT MODEL ENGINE FOLDS BOUND A0 SHIFT ROWS DRAWS SEED JOBS` and `blipr.py OUT LAW BOUND C0 A2 ROWS DRAWS SEED JOBS`. Seeds: two plans 91 to 94 (50 draws each), folds 84, `SDR` 83, dummies and dose at .12 81, dose at .055 86 and 87, at .05 83; law H at .35 87, at .125 85 (80 draws) and 101 to 103, at .13 83; law Q 72; law K 111 (c0 -.85); two plans at 16,000 rows 121 to 124; law N 61 to 64; law S 56. The draws are not kept.
