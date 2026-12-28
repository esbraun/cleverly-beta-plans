# X343 independent plan review, repeat: check

Plan rev 6 at plans `46e79d95`, report at `b7298fd1`, library at `018cb821`. All four findings are factually right.

**No blocker. One major, three minor. The major is wider than the report says, and one clause closes most of it.**

| # | finding | verdict | reported | checked | new or older | close before |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | a silent score slope still gets a supported interval | confirmed, and not only for scores: a longitudinal dose has it too | blocker | **major** | the interval is older, on main; the plan's claim to close it is new | code |
| 2 | the score probe uses a fixed weight of 2 | confirmed for the probe; the plan's text has the exact loading | major | minor | new, probe only | code |
| 3 | the hazard probe reads rounding against another size | confirmed; no loading falls between the two cuts | minor | minor | new, probe only | code |
| 4 | the census has two sampling instructions | confirmed | minor | minor | new, text | the census |

## 1. A silent top group that the leading set does not isolate

**Reproduced.** Seeds 7 and 16 give estimates of -.121 and -.121, the intervals of the report, a share of 0 under the plan's rule and the label `supported`. Both miss.

**Why.** The leading set holds .9 of a side's sum of squared loadings. When the top group holds less than that, the set takes in low rows, their outcomes vary, and the rule sees no silence. In the report's law the high scores hold .82.

**Does the plan claim it?** Yes, in effect. The opening says that the row "closes it for every working-model and projection coefficient". Section 2.3 limits the leading set to high doses with "the others near 0", but section 2a (3) does not name this miss. Its case (d), doses spread to .1, is one that the rule mostly catches.

**What main does.** The same: it shows every one of these intervals. The plan makes nothing worse. It leaves a part of the defect open.

**How common, and how the intervals cover.** `score.py`, 2,000 rows, 24 high scores, five folds. "Silent" means no event in either arm. It happens in .153 of the draws of every row here (.169 by the law). All fits are shown today.

| low scores up to, risk there | risks of the high scores | draws | shown today | shown by the plan | silent and still shown | plan plus the clause below shows |
| --- | --- | --- | --- | --- | --- | --- |
| .02, .4 (the plan's law) | .02, .12 | 1,500 | .823 | 276: 1.000 | 0 | 276: 1.000 |
| .10, .4 | .02, .12 | 600 | .933 | 255: .973 | 0 | 109: .991 |
| .12, .4 | .02, .12 | 600 | .955 | 559: .955 | 74: .811 | 109: .991 |
| .15, .4 (the report's law) | .02, .12 | 1,500 | .960 | 1,500: .960 | 230: .900 | 276: .978 |
| .25, .4 | .02, .12 | 600 | .960 | 600: .960 | 93: .946 | 133: .947 |
| .13, .1 | .02, .12 | 800 | .915 | 796: .915 | 115: .565 | 147: .993 |
| **.13, .05** | .02, .12 | 1,500 | .855 | 1,491: .857 | **225: .267** | 303: .993 |
| .20, .05 | .02, .12 | 800 | .909 | 800: .909 | 117: .598 | 173: .994 |

The Monte Carlo error is .005 for the 1,500 fits of the report's law and .020 for its 230 silent ones. The report's two seeds are therefore a mild case: intervals of that law cover .960, and silent ones .900. The low scores there carry real noise that covers for the missing part. With a rare outcome elsewhere they do not, and a silent fit covers .27.

**Not only scores** (`wide_dose.py`). `LTMLE(msm=)`, two nodes, model 1, d, v, 2,000 rows, 48 high doses of .9 to 1, the others spread evenly to .3, 800 draws a law. The plan withholds none of these fits.

| risk at dose v | shown today and by the plan | silent, all shown | plan plus the clause: withheld | kept |
| --- | --- | --- | --- | --- |
| .03 + .06v | .889 | 93: .161 | 93: .161 | 707: .984 |
| .05 | .897 | 235: .664 | 235: .664 | 565: .995 |
| .3 - .25v | .945 | 177: .831 | 177: .831 | 623: .978 |

**Severity.** Major. It is not a blocker: the idea works, no interval gets worse than on main, no registered or planned gate passes for a wrong reason, and the fix is one clause. It is not minor either: an ordinary score or dose with a few high values and a rare outcome gets an interval that covers far below .95, sometimes under `supported`. This is the same rating as E1 of the first check, which was the same defect at a lower spread.

**The smallest fix that works.** When the leading set varies, look at a separated top group too:

> On each side, order the entries by |l|. Take those above the first gap at which the next loading is at most half of the last one. If this group has at least three entries, holds at least half of the side's sum of squared loadings, and has one outcome value, it is silent. Its variance counts as that of a silent leading set, and the excess and the noise of the block are read from the rest of the leading set.

- **Good fits.** Over 20,096 score fits on 25 laws it withholds 0 of 4,797 varying ones, as the plan does. On the plan's own group, dose, projection, survival, hazard, `SDR`, `IPSI` and blip laws (`loss.py`, 400 to 500 draws each) it changes no decision. With a lognormal modifier it adds 2 of 497, 2 of 487 and 4 of 483.
- **What it costs.** Intervals with one silent arm go too, as they do in the plan's own score law. On the report's law it withholds 1,224 of 1,500, which cover .956. With low scores to .25 it withholds 467 of 600, which cover .964. With low scores to .5 it withholds none. Section 1 of the plan must say so.
- **What it still misses.** A chain of middle scores without a gap. With ten scores between .13 and .9 and a risk of .05 elsewhere, it keeps 308 of 800, covering .977, and shows 7 of 117 silent fits.
- **The numbers in it.** On the law with .13 and .05, a gap of .3 and one of .7 withhold the same number (321 of 400, no varying fit). On each lognormal law .3 adds no fit and .7 adds 17 to 27. The .5 is a choice on these laws, and the two new cells check it.

Alternatives measured: a leading set of .5 beside the .9 withholds 129 more fits of a rare outcome on a lognormal modifier, covering .930, 144 more on a normal modifier, covering .951, and 88 of 315 varying `IPSI` fits. All entries within .8 of the largest loading does the same, with 38, 61 and 100. The gap is what spares the good fits.

**If the clause is not taken**, the gap must be a stated limit: section 2a (3) and the docs name it with the numbers above, a test pins it, and "every" goes from the opening. That is honest, but it leaves an S1 defect open that a small clause repairs. I recommend the clause.

## 2. The fixed weight in the score probe

Reproduced: weights from 1.546 to 3.230 on seed 0. The constructed fit has a share of 0 with the probe's loading and .4598 with the exact one.

The slip has no effect on the published numbers. On the plan's score laws with 2,000 rows and five folds the two loadings give the same decision in every fit. Over all 25 laws they differ in 23 of 20,096, and all of these sit where the high scores hold close to .9 of a side. Section 2.2 already defines the loading without the weights, and code row 10 builds the record from the real fluctuation. No library code would inherit the slip, so this is minor.

The "good fit newly withheld" is the written rule at its edge: each arm's one event was placed in a row moved to the cut, and in one arm the score was moved to .725, outside the law. No varying fit of any law was withheld. It is case (j) of section 2a (3).

**Fix.** In `probes/routes.py` take the loading from the calibration basis and carry the silent parts by the fitted weights, as the report shows. The published counts at 2,000 rows stand. Keep the boundary case as a test of the score route.

## 3. The rounding reference

Reproduced: 58.49 against 88.62 for v less vh. Over 480 contrasts of 120 fits (`rounding.py`) the ratio of the two runs from .77 to 1.86. No loading lies between the two cuts. Every loading that is not exactly 0 is above 1.8e-4, against cuts near 1e-7. No decision can move.

**Fix.** Use the plan's coefficient-wise size in `probes/hz.py`, and add v less vh to the rounding test.

## 4. The census

Confirmed. Section 2a (4) counts the first 400 fits that main shows, section 5.2 says 400 replicates. The two differ in practice: `rows_binary` withholds .46% of its attempts, so 400 attempts hold a withheld one with probability .84.

**Fix.** In section 5.2: "in the order of the study's seeds, until main has shown 400 intervals of each gated estimate".

## Changes to the plan

1. Section 2.2: the clause on a separated top group, with its two constants in code row 13. Section 2.4: the two alternatives above. Section 1: the cost.
2. The opening and section 2.3: drop "every", and say that a top group is found when it holds .9 of a side, or half of it above a gap. Section 2a (3): the chain without a gap, with a test and a line in the docs.
3. Section 4: tests for seeds 7 and 16 of the report's law, and for one silent and one varying dose fit with the others spread to .3. All silent ones are shown without the clause.
4. Section 5.1: two cells with decision, coverage and control gates. `score_spread` has low scores to .13 and a risk of .05 there (.855 today, .993 kept). `dose_spread` has 48 high doses, the others to .3, and a risk of .03 + .06v (.889 today, .984 kept).
5. The corrections of findings 2, 3 and 4.

The census of section 5.2 must run with the clause in the rule.

## Hold and repeat

**No hold is due**, because no blocker is left.

**One more review is due if the clause is adopted, and only on the clause.** [Early challenge](../../guide/early-challenge.md) asks for a repeat when a fix changes what is withheld or changes a study, and this does both. It sets no fixed number of repeats, but the repeat reads only the fix: the clause, its two constants, its tests and the two cells. Findings 2, 3 and 4 need none. If the gap is stated as a limit instead, the corrected text closes the finding and no repeat is due.

The shared helpers (code rows 1 and 13) and the record of the loadings do not depend on the clause and need not wait.

**Not checked.** The clause was measured in sample with the plan's probes, and with five folds for scores only. Clusters, survey weights, several horizons with spread doses, and the registered studies were not run with it.

## Remediation in plan rev 7

| finding | answer |
| --- | --- |
| 1 | the clause is adopted: "A separated top group" in 2.2, its two constants in code row 13, the alternatives in 2.4, the cost in section 1, the miss (k) in 2a, six tests, and the study cells `score_spread` and `dose_spread`. The opening no longer says "every". It was also run with survey weights, clusters and two horizons (`probes/wide.py`). With two horizons most fits with one silent node stay shown, which is the miss (i), and the plan gives the numbers |
| 2 | adopted: `probes/routes.py` reads the loading from the calibration basis and carries the silent parts by the fitted weights. The boundary case is a test |
| 3 | adopted: `probes/hz.py` takes the coefficient-wise size, and $v - vh$ is in the rounding test |
| 4 | adopted, in the words of the check |

All probes were run again with the clause.
