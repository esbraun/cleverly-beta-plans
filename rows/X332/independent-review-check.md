# X332: check of the independent review of the change

Reviewed change: cleverly-tmle `9d282be4...78037984`. No later commit on the branch touches `src`, so every finding is judged at `78037984`. A session that did not write the change checked them.

**One real blocker: B2 with M2.** Fits that ran before the change now stop with an error, because a rule cannot be learned without one pair of folds. It reaches further than the review says: the default rule with the default outcome library stops on 300 rows with 5 cases. The repair is small and was tried.

**B1 is not a defect.** The fit that it describes is refused, before and after the change.

**No standard error of an ordinary fit is wrong.** In my own simulation the term does what the plan says.

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| **B2** | a fit crashes when a pair cannot be fitted | **confirmed, and wider than stated**: 148 of 996 small fits | blocker | **blocker** | in part: the plan asks for a fallback, but for two kinds of error only | before the merge |
| **M2** | the check of a pair misses an absent arm | **confirmed**: a crash, or a term from rules that saw no treated row | major | **blocker**, same repair | in part: checked for the plug-in rule only | before the merge |
| M1 | a stacked difference over splits keeps the first split's means | confirmed; the interval moves by at most 2% of its length | major | minor | no; older than the change | with B2 |
| M3 | the training rows of all pairs are held at once | confirmed: 951 MB at 100,000 rows and 50 folds, 37 MB at 10 | major | minor | no; the memory check is known to skip learned rules | with B2 |
| B4 | a dropped contrast regains its term in another contrast | partly confirmed: the contrast is right, one sentence is not | blocker | minor, text | no | with B2 |
| B5 | the MOVER containment test leaves out a counterexample | partly confirmed: the example is right, no curve in a real fit came near it | blocker | minor, a test and a sentence of the plan | in part: the rare-outcome example is known | with B2 |
| B3 | a zero curve drops the term of a learned value | confirmed for a record built by hand only | blocker | nit | no | with B2, one line |
| m1 | the rare-level test plants its error | confirmed; the real case works | minor | nit, a test | believed closed | with B2 |
| B1 | pair fits read the outcomes of both folds through the scale | **not a defect** | blocker | none | no | none |

**Scope conflict on the optimal rule's value:** not a finding. The brief was wrong, and the plan governs.

---

Method: fits through the public API at the merge base, at `78037984` and with the tried fix, on the same data. "The base" is `9d282be4`.

## B2 and M2. A pair that cannot be fitted stops the fit

**Confirmed. Blocker.** The plan (2a.2) wants such a fit to keep today's interval, with a warning. That happens for a `DataError` or a `CapabilityError` raised inside the guarded block. Two kinds of error escape:

- errors raised before the block: the pair's subset and its inner split;
- a plain `ValueError`, which a split, the package's own Super Learner and scikit-learn raise on too few rows, clusters or cases.

996 small fits, of which 787 run at the base:

| | run | stop |
| --- | ---: | ---: |
| `78037984` | 639 | **148** |
| with the tried fix | 787 | 0 |

Examples. Every one runs at the base:

| fit | at the base: value, SE, interval | now |
| --- | --- | --- |
| **default rule, default outcome library, 300 rows, 5 cases, 5 folds** | .0293, .0122, .013 to .065 | `ValueError`: the rarer class has only 1 member |
| blip rule, 24 rows, 3 folds | .443, .192, .147 to .785 | `DataError`: subset has 8 rows |
| blip rule, 29 rows, 3 folds | .493, .189, .181 to .811 | `DataError`: subset has 9 rows |
| blip rule, 300 rows in 3 clusters, default folds, stacked | 1.125, .137, -.61 to 2.86 | `ValueError`: needs at least 2 clusters |
| EP rule, 300 rows in 6 clusters, 3 folds | 1.100, .140, .654 to 1.547 | the same |
| blip rule, 200 rows, about 2% treated, 5 folds | .727, .107, .460 to .959 | `ValueError`: only one class |
| plug-in rule by arm, lasso with 5-fold tuning, 40 rows, 3 folds | runs | `ValueError`: 5 splits, 3 samples |

**How natural.** The treated rows lie in exactly two folds in 21% of samples of 500 rows with 1% treated and 5 folds, and in 12% of samples of 1,000 rows with .5% treated and 10 folds. The first example uses the package's defaults except for the treatment model, and its interval has the ordinary inference status.

**A wrong term, not only a crash.** A tree as treatment model accepts one class. With 5 treated rows of 300, some pairs' rules saw no treated row, and the fit still added a term: the SE went from .123 to .136 with no warning. The label should name the missing covariance.

**The preview** of the fit count stops too, for few clusters.

**Fix, tried.**

- A pair's `ValueError` is a pair that cannot be fitted. `DataError` and `CapabilityError` are both one. Any other exception still propagates.
- The subset, the inner split and the prediction move inside the guarded block.
- The rule learners first run the check that the plug-in rule already has: every arm and outcome class, on rows of positive weight. The preview runs it too.

All 148 fits run again, and value, SE and interval equal the base's. No other fit changed.

The review's own fix (guard every stage, check minimum counts) does not help the first example. The default library's error is a plain `ValueError`, and no count known in advance foresees it.

**Test.** Five fits (24 rows, 3 clusters, an absent arm with a logistic model and with a tree, 5 cases with a Super Learner) and one rule that cannot predict. All fail on `78037984`.

**Words to change with it.** Plan 3.1 names two kinds of error. The new reference page says "a pair whose remaining rows lack an arm or an outcome class"; add too few rows, clusters or cases for a learner.

**Left as it is.** For a Super Learner that fails on a pair, the preview still counts the pairs' fits, so it is too high.

## M1. Repeated splits of the stacked report

**Confirmed. Minor.** With 3 splits the direct difference stores the first split's two means: .453 and .494 where .436 and .494 are reported. The difference then falls back to a symmetric interval. `result.contrast()` on the reported means gives another one.

80 differences, 40 samples of 200 rows, a binary outcome:

| | base | `78037984` | with the fix |
| --- | ---: | ---: | ---: |
| largest gap in SE | 0 | 0 | 0 |
| length, direct over contrast | .77 to 1.01 | .98 to 1.03 | 1.00 |
| largest shift of an end, share of the length | 9% | 2% | 0 |
| largest gap in the p-value | .064 | .006 | 0 |

**Why minor.** The estimate and SE are right, both intervals are valid forms, and the fault is older than the change, which makes it smaller. The review's worst case, the means of split one used by MOVER, needs equal differences in all splits.

**Fix, tried.** The two means are averaged over the splits as the difference is. They must be paired by name: where the rule copies the comparator in one split, the difference is 0 and the stored order can be reversed. A first version without that stopped an existing fit.

**Test.** Over 3 splits the stored means equal the reported ones, and the direct interval equals the contrast's.

## M3. Memory

**Confirmed. Minor.** Peak of the support check, blip rule:

| rows, folds | `78037984` | with the fix | stored rules |
| --- | ---: | ---: | ---: |
| 100,000, 10 | 37 MB | 8 MB | 1 MB |
| 100,000, 20 | 146 MB | 10 MB | 2 MB |
| 100,000, 50 | **951 MB** | 11 MB | 5 MB |

**Why minor.** It is small at 5 to 20 folds. With 50 folds the 1,225 rule fits are the larger cost. The memory check does not cover learned rules, which is known and written down.

**Fix, tried.** Each pair's rows are found when they are needed. The test bounds the peak at 20 folds.

## B4. A dropped contrast plus its comparator

**Partly confirmed. Minor, text.** It arises in real fits: the rule copied "treat all" in 129 of 240 samples of 400 rows, and in 24 of those the covariance was positive. One of them:

| | value | SE |
| --- | ---: | ---: |
| D, the rule minus "treat all" | 0 | 0 |
| K, "treat all" | .553 | .0356 |
| the learned value | .553 | **.0626** |
| `contrast(D + K)` | .553 | **.0626** |
| the same sum from the joint matrix | | .0356 |

**The contrast is right.** D + K is the learned value, and it reports that value's own SE. The review's fix would make the same quantity read .0356.

**What is wrong** is the sentence "a variance read from the matrix is never below the one a contrast reports". It fails when a selected difference was dropped.

**Fix, tried.** The docstring names the exception. The new sentence in the inference reference needs it too. A test pins the sum.

## B5. Containment under MOVER

**Partly confirmed. Minor.** The arithmetic is right: the lower limit moves from -.38502 to -.38454. The whole interval is still longer.

- **Is the claim still made?** Not in the code. The newest reference page limits it to symmetric scales, which is right. The plan's section 2 still says it for means of .1 to .9, without a condition on the correlation.
- **Does it occur?** The example has SEs of .05 and .10 at a mean of .12 and a correlation of -.5. In 96,000 random inputs with sampling errors of 200 to 5,000 rows, an end moved inward only at 200 rows with a correlation below -.5: in .1% of those, by at most .2% of the length. In real fits the two curves correlate at .14 to 1.00, also with a very strong effect.
- **The rare-outcome test shows nothing.** The review is right. In its 20,000 inputs no side is ever shorter. The plan promised to pin the known example, and no test does.

**Fix, tried.** The containment test states its range of correlations. The review's example and the known rare-outcome example (-.31378 to -.31587) are both pinned. Add the condition to the plan.

## B3. A zero curve on a learned value

**Confirmed for a record built by hand. Nit.** The covariance of .02 is dropped as the review says. I could not reach it from a fit:

- It needs a curve that is 0 on every row. Fitted risks of a binary outcome stay inside .0005 to .9995, so the curve keeps a small variance and the term stays.
- An arm with one outcome value has its interval withheld in any case.

**Fix, tried.** One condition: only an estimate with a comparator can be dropped. One test.

## m1. The rare level of an EP rule

**Confirmed. Nit.** The test plants its error before the curve is fitted. The real case works at `78037984`: with a level in two folds only, the curve fit raises, the fit keeps its interval and the warning names the pair. The new test does this without a planted error, and passes on both versions.

## B1. The outcome scale

**Not a defect.** A cross-fitted fit of a continuous outcome needs a declared `q_bounds`. Without it the package refuses, for the reason that the review gives. That rule is older than the change. Pair rules exist in cross-fitted fits only, so their scale never reads the sample.

**Checked.** I replaced every outcome in folds 0 and 1 by random values, for the plug-in, blip (linear and tree) and classification rules with a penalized outcome model. The rule learned without those folds did not change in any row. The other pairs' rules did. A measurement of the effect on the covariance therefore does not arise.

## My own look

**Coverage with no effect**, 1,000 rows, 300 draws, standard error about .013 to .02:

| report | | with the term | without | squared error over variance, with and without |
| --- | --- | ---: | ---: | --- |
| fold-evaluated, 10 folds | value | .970 | .907 | .84, 1.31 |
| | against none | .950 | .873 | .83, 1.27 |
| | against all | .927 | .837 | .86, 1.36 |
| stacked, 5 folds | value | .960 | .910 | .94, 1.37 |
| | against none | .970 | .910 | .89, 1.28 |
| | against all | .950 | .873 | .90, 1.31 |

- **Weights with strata**, both reports: points equal those without the term, and every variance is the curve's plus the added part.
- **Saved and reloaded results** give the same intervals and the same contrast.
- **A missing outcome** is refused for a learned rule, as before.
- **Time.** With the default library, 200 rows and 10 folds, a fit went from 27 to 139 seconds. That is the 45 more fits that the plan states.

## Recommendation

- **Before the merge:** B2 with M2. The rest is small and in the same patch.
- **Text that the patch does not hold:** plan 2 and 3.1, and the two reference sentences named under B2 and B4.

**No repeat of the review is needed after this fix.** Fits that stopped now report the base's numbers under the existing label, and the tests compare them. The interval of a stacked difference over splits becomes equal to that of `result.contrast()`, which a test holds. No standard error of a fit that has all its pairs moves. A repeat is due if the row instead changes what a dropped contrast reports, as the review asks in B4.

## Tests on the scratch copy

- Nine of the new tests fail on the reviewed source and pass with the fix. The others hold facts that were already true.
- The three modules of the change pass (112 tests), and so do the modules on split means, the stacked report, contrasts, the bound and its limits, the optimal rule's compositions, learners, strata, compositions, EP, arms, planned fits and the companion fits.
- Lint and format pass.

## What was not checked

- The registered study, the full suite, the type check, the docs build and the notebooks.
- Parallel workers in the fallback.

The tried fix is `fix.patch`, against `78037984`. The probes are beside it.
