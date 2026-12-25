# X340 measurements, 2026-12-25

Code: cleverly-tmle `36e56a91`. Every draw is fitted at its bound and again at $10^{-6}$. A cell rests on 30 to 300 draws, so one coverage has a Monte Carlo error of .015 to .04. [table.txt](table.txt) holds every cell, printed by `read.py`: the columns `wh/kept` give the share withheld and the coverage of the fits kept, under the shipped rule (`T1`, which includes T2 under `auto`) and under three cuts of $R$.

$R$ is the reading of plan section 2: the SE of the curve at the bound, over the root of the squared SE and the squared mean of the same curve at the raw weights.

## 1. Pooled over 71 estimates of 30 configurations with a numeric bound

Only estimates whose unclipped fit covers at least .925 (`pool.py`, 10,940 intervals from 4,660 draws, up to three correlated ones a draw).

| $R$ | intervals | clipped fit covers | unclipped fit, same draws |
| --- | --- | --- | --- |
| under .60 | 1,765 | .758 | .961 |
| .60 to .75 | 1,560 | .849 | .951 |
| .75 to .85 | 1,203 | .910 | .951 |
| .85 to .91 | 1,060 | .914 | .941 |
| .91 to .95 | 1,097 | .941 | .948 |
| .95 to .98 | 1,118 | .953 | .955 |
| .98 to 1 | 1,172 | .945 | .947 |
| 1 (nothing clipped) | 1,965 | .949 | .949 |

| rule | shows | shown intervals cover | unclipped, same draws | withheld ones cover |
| --- | --- | --- | --- | --- |
| 5% of rows (today) | .621 | .909 | .948 | .874 |
| $R \ge .91$ | .489 | .947 | .950 | .846 |
| $R \ge .95$ | .389 | .949 | .950 | .861 |

Where the 5% line fires and $R \ge .95$, 788 intervals cover .951 (.956 unclipped). Where the line is silent and $R < .95$, 3,322 cover .867 (.946).

The configurations were chosen to be hard, so the shares are not rates of ordinary use.

## 2. Cells that decide the design

| law | bound, rows | estimate | clipped | coverage, unclipped | SE/SD | median $R$ | withheld today | withheld at .95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D, p .05, g .1 | .05, 64,000 | always | .001 | .783, .933 | .63 | .672 | 0 | 1.00 |
| same, `SDR` | | always | .001 | .825, .938 | .65 | .674 | 0 | 1.00 |
| same, five folds | | always | .001 | .817, .933 | .63 | .586 | 0 | 1.00 |
| G, wrong outcome model (q .5), a0 .4, slope .8 | .04, 16,000 | never | .018 | **.388**, .938 | .81, bias -1.97 SD | .396 | 0 | 1.00 |
| same | | contrast | .018 | .600, .938 | .80, bias 1.38 SD | .470 | 0 | 1.00 |
| G, a0 1.0, slope 1.2 | .04, 16,000 | contrast | .041 | .710, .940 | .59 | .363 | .02 | 1.00 |
| F, cell means | .25, 4,000 | contrast | .279 | .833, .953 | .69 | .713 | 1.00 | 1.00 |
| F | .15, 4,000 | contrast | .129 | .940, .953 | .86 | .882 | 1.00 | 1.00 |
| F | .12, 4,000 | contrast | .073 | .955, .960 | .94 | .940 | .97 | .69 |
| F | .10, 4,000 | contrast | .045 | .943, .947 | .98 | .983 | .55 | .09 |
| D, p .2, g .7 | .37, 4,000 | always | .614 | .947, .950 | 1.02 | .976 | .95 | .09 |

With correct cell means for the nuisances, $R$ is close to SE/SD. With a GLM outcome model that is nearly right it lies below SE/SD (law G, a0 .4, slope 1.0: .69 against .84), because the model carries information from other rows into the clipped ones.

So a count of rows fails in both directions: .1% clipped can miss, and 61% clipped can cover.

## 3. The default bound

The new reading adds almost nothing to the shipped rule under `g_bounds="auto"`: over 8 configurations it withholds at most .03 of the fits that T1 and T2 show. On `law5` at 8,000 rows T2 already withholds all.

## 4. Working-model coefficients (`msmp.py`)

$R$ of a coefficient, from its own curve and no count of rows or loadings.

| law | bound | coefficient | coverage, unclipped | median $R$ | withheld at .95 |
| --- | --- | --- | --- | --- | --- |
| F, strata | .08 | `always:S1` | .870, .940 | .770 | .99 |
| F, strata | .08 | `always:S0` | .980, .980 | 1.000 | 0 |
| G, linear modifier, slope 1.0 | .04 | slope term | .820, .967 | .497 | 1.00 |
| G, linear modifier, slope .8 | .07 | slope term | .807, .953 | .462 | 1.00 |
| G, soft strata, slope 1.2 | .03 | high half | .873, .927 | .689 | .98 |

It separates the two strata of X338's finding 8 and withholds the smooth modifiers of its finding 9.

## 5. Where the reading is weak

- **Few followers in the clipped cells.** Law D at 16,000 rows has about 8 followers in its rare cell. The unclipped fit covers .860 there, the clipped one .750. The .21 of the fits that the cut shows cover .651, and the unclipped fit covers .651 on the same draws, because a draw with few or no followers in the cell reads $R$ near 1. The reading sees followers only.
- **Near the cut.** Law G with q .5, estimate `always`, .1% clipped: median $R$ .898, coverage .875 (.950 unclipped). The cut shows .30 of the fits, 24 of them, which cover .833.

- **On the cut.** Five configurations with median ratios of .92 to .97 (law F at .12; law G with a0 0 and slope .2 or .3, a wrong outcome model, bounds .10 and .11): 1,128 shown intervals cover .942, the unclipped fit .948 on the same draws. 11 are lost and 5 gained.
- **A derived contrast** (`shared.py`, written by the plan review: law D with p .2, g .12, a shared covariate of effect 24, bound .04, 16,000 rows, 100 draws). Median ratio .965 for `always`, 1 for `never`, .681 for the contrast. Both levels pass in .88 of the draws, and there the contrast covers .818 (.955 unclipped).

## 6. Routes

`hz.py`: the score term of a hazard fit is linear in the inverse mechanism to $10^{-15}$, so the reading of a hazard fit is a second evaluation of that term. No coverage was measured on a hazard fit.

## 6a. Boosted learners (`hgb.py`)

Law G with a0 0 and slope .5, `LTMLE`, five folds, 4,000 rows. Histogram gradient boosting for every nuisance (60 trees of depth 3, rate .08, 40 rows a leaf). Few draws, so this shows only how often each rule withholds.

| bound | draws | contrasts that clip | withheld by the 5% line and the second trigger | withheld by $R$ |
| --- | --- | --- | --- | --- |
| `"auto"` | 40 | .075 | .05 | .05 |
| .02 | 20 | .55 | 0 | .20 |

At .02 the contrast covers .95 over all 20 draws, and 1.00 unclipped. The default learners were not measured: 12 draws did not finish in the time given.

## 7. Commands

`probe.py OUT LAW ENGINE FOLDS BOUND ROWS DRAWS SEED key=value`, with `exactp.py` (law F), `cellp.py` (law D) and `msmp.py` (coefficients) alike. `hgb.py` takes the same arguments, with the seed 1. The first column of [table.txt](table.txt) holds the arguments from ENGINE to ROWS and the keys. The seed is 1, except 7 for `G tmle 1 .02 8000` and `MSM G .03 4000 a0=-1`, and 5 for the last twelve lines. `law5p.py OUT LAW ARM ROWS DRAWS FOLDS` seeds draw s with 9,000,000 + s. The draws are not kept.
