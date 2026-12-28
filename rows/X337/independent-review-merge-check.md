# X337 check of the independent review of the merge with X351

| finding | reported | verdict | checked severity | new or older | must close before |
| --- | --- | --- | --- | --- | --- |
| 1. The floor's groups depend on the coding of the basis | blocker | confirmed, and wider than reported | major | in X337's floor alone, not from the merge | the merge |
| 2. The quick root check accepts a score without a solution after a shift | blocker | confirmed | minor | in X337's root check, not from the merge | the merge, because the fix is small |
| 3. The warning of a separated fit blames the tolerance | minor | confirmed, at three more places | minor | X337 | the merge |

**Result: 0 blockers, 1 major, 2 minors.** [One patch](evidence-review/merge/fix.patch) closes all three. It applies to the branch head
`a40e3fc1`, where each finding still holds. No registered number that was compared changes. The patch changes estimates and labels outside those studies,
so a short repeat that reads only the patch is due ([below](#is-a-repeat-due)).

The report read `3267dcb4`. The two later commits do not touch the floor, the solvers or the warning.

## Finding 1: a level without a group

**The merge did not cause it.** `_outcome_floor.py` is the same file in the merge and in its first parent `70b16911`. Main before the change has a fixed
floor, which does not read the coding. X351's text does promise a fit that does not depend on the coding, and the merge states one
exception to it: a discrete column mixed into a continuous one.

**The reported example is unusual, but an ordinary coding has the same fault.** The floor reads the levels of each discrete column. A factor with three
levels is coded by two indicators, and their levels are {1}, {not 1}, {2} and {not 2}. The level left out is no group, although the
intercept is its mean. The package's own `Indicators` basis leaves out the first level. So the floor is not sized for that level.

**Size.** The law has a correct outcome model, a constant propensity that is wrong, and one level whose mean is lower than the others by a ratio.
All fits converge, and none in the table has a warning about few events in more than 2% of draws. 60 draws a row, so a coverage has a Monte
Carlo error of up to .06. The two codings share their draws.

| rows | ratio of the means | low level left out: bias, coverage | another level left out: bias, coverage | median move |
| --- | --- | --- | --- | --- |
| 400 | 20 | +.01 SD, .88 | +.02 SD, .88 | 0 |
| 400 | 200 | -1.74 SD, .45 | +.01 SD, .85 | 2.2 SE |
| 400 | 2,000 | -2.59 SD, .28 | -.09 SD, .90 | 2.6 SE |
| 2,000 | 20 | +.28 SD, .87 | +.28 SD, .87 | 0 |
| 2,000 | 200 | -.24 SD, .87 | +.03 SD, .92 | .33 SE |
| 2,000 | 2,000 | -5.57 SD, .00 | -.06 SD, .92 | 5.8 SE |

- **Binary outcomes move little.** With a conditional contrast on `Indicators`, a correct outcome model and a risk of .0005 in the low level, 24 draws
  of 50,000 rows moved by .0075 SE in the median and .04 SE at most. The few-events label differed in most of them.
- **The report's kind of mixing moves less, but not below .01 SE.** With V + W in place of V and every product in the model, a ratio
  of 200 moved the low mean by .56 SE in the median and 1.9 SE at most (400 rows), and by .42 and 1.4 SE (2,000 rows).
- **With both models wrong the coding matters more.** A linear outcome model with a wrong propensity moved a cell mean by about half a standard error
  at 600 rows and a mean of .02 against .2 and .4. Such an estimate is biased at either coding.

So the numbers do not support a limit of .01 SE, and a stated limit alone is not enough.

**Severity.** Major. The interval is wrong without a sign, on a default coding, and by the fault that this row exists to repair. It needs a wrong
propensity model and a level whose mean is far below the others, a ratio of 20 does nothing, and the fixed floor of main does not converge at all in
the cells with a ratio of 200 or more.

**Fix.** `design_levels` also adds the rows that agree in every discrete column, when there are at most 20 such cells. Both codings of the factor then give
the same mean within $10^{-9}$ SE, with the bias and coverage of the good coding. A design with one discrete modifier keeps its groups, so its fits
keep every bit.

**What stays open.** A column mixed into a continuous one still hides its levels, and with more than 20 cells the level left out is still no group. The patch
puts both cases, with their size, into the table row that stated the old limit. An invariant rule would have to read
the modifiers and not the design, for a coding that users rarely choose. I recommend the stated limit for these two.

## Finding 2: a dropped direction

The certificate solves its normal equations with a cutoff. After a shift the separating direction is small beside the others, the solve drops it, and the
residual still passes. All four solver settings then report convergence at the shifts 10, 100 and 1,000, on the report's input. With ordinary
weights it took a shift of 1,000 and predictions of $10^{-7}$.

**Severity.** Minor. I found no public fit that reaches it. The nearest natural case is a calendar year as modifier with a cell that costs nothing.
The estimator refuses that design as collinear before any targeting, with or without the patch.

**Fix.** The certificate refuses when its solve drops a direction that moves some row, and `separated_rows` decides. A column that exactly repeats others moves no row on its own, so
it is still certified without a linear program, which costs about a second at 100,000 rows.

**Whitened columns in both places would not close both findings.** They would close this one. The floor cannot use them, because whitening mixes the
columns and so hides every discrete level.

## Finding 3: the warning

The same text stands in the one-step walk, the bounded walk, the ruled Newton solve and the default Newton solve. The patch gives all of them one
sentence: the step has no finite solution, a combination of its columns separates the outcomes, and so many fitted values run to an end of the range.

## The new status rule at `a40e3fc1`

`stamp_inference` no longer lets `few_deciding_units_plugin` replace a status whose plug-in interval is not shown. The rule is right. The
other status shows a plug-in interval, and the standard error of a separated estimate leaves rows out. Unclustered estimates and replicate designs already
behave this way, and a contrast reads the earlier status of its inputs. Both cases of the new test fail without the rule.

One neighbour has the older order. `precedent_status` ranks few deciding units above a separated or constant cell, so a repeated fit whose draws hold both would
show the plug-in interval. I tried 15 fits with cells of two clusters. Six were refused and none of the others reached it. It does not hold the merge.

## The patch

| part taken out | tests that fail |
| --- | --- |
| the cells of the discrete columns | 3 of 3 on the level left out |
| the refusal of a dropped direction | 8 of 12, every shifted case |
| the exception for a repeated column | 1 of 1 |
| the warning of the one-step walk | 3 of 3 one-step cases |

The 11 test files on the floor, the coding, the stopping rules and failed steps pass with the patch (561 tests). In the `static` tier 11,949 tests pass and four fail. Two need
rows that a lean checkout leaves out. The other two fail at `a40e3fc1` as well, so the row must fix them before its CI can be green:

- `test_beta_quantile_sites.py`: `tests/studies/outcome_floor_targeting_pilot.py` calls a beta quantile directly.
- `test_study_seed_roots.py`: `ctmle-derivative` was regenerated and still shares the seed root 20263001 with `learned-rule-cvtmle`. The test asks for
  a fresh seed.

**Registered studies.** I read the working models of every study whose modules build one. Each uses constants or one modifier, except one family of
`projection-thin-cells`. So only that study can get new groups. The screen's fits of the same draws at `a40e3fc1` and with the patch:

| study | pairs of fits | identical rows | floors that differ |
| --- | --- | --- | --- |
| `projection-thin-cells` | 280 | 280 | 0 |
| `point-msm` | 65 | 65 | 0 |
| `projection-evidence` | 55 | 55 | 0 |
| `projection-methods` | 40 | 40 | 0 |
| `outcome-floor-targeting` | 48 | 48 | 0 |

`outcome-floor-targeting` was stopped after 48 of its fits. Its working model has only an intercept and the arm, so it gets no new group. The root check can change a
convergence flag and no estimate. It did not in these fits, and the other studies were not refitted for it. No study needs a rerun.

## Is a repeat due

Yes, a short one. [Early challenge](../../guide/early-challenge.md) asks for a repeat when a fix changes any estimate, interval, label or refusal, and
makes no exception for a patch taken unchanged. The groups change estimates, floors and the few-events label of models with two or
more discrete columns. The repeat reads only the patch, by someone who wrote neither the change nor the patch.

**Recommendation.** Take the patch unchanged, have it read once, then go on to the docs review, the full CI run and the merge.

Scripts: [reference_level.py](evidence-review/merge/reference_level.py) (finding 1) and [certificate.py](evidence-review/merge/certificate.py) (findings 2 and 3).
