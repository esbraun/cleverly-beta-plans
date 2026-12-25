# X331: check of the independent review of the change

Reviewed change: cleverly-tmle `102bf605...9b09bc6b`. Review: independent-review.md. A session that did not write the change checked its nine findings.

**No blocker. One major, 1, must be fixed before the merge.** A sweep over weight caps that names only the contrast with the best rule loses the label `experimental`. The older code does the same, but the change promises that every such fit reads `experimental`.

**The interval, the p-value and the side of the allowance are right.** I found no wrong number in 2,546 estimates (see "My own look"). Five of the other findings are text, one is a test, and two are small code changes.

**One patch holds an answer to all nine. A repeat of the review is not needed after it.**

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | a retarget of the contrast alone reads `supported` | **confirmed with real fits** | blocker | **major** | no. The plan says that the label "is there too" | before the merge |
| 2 | the control for a double allowance passes without its mutation | confirmed | blocker | minor, test only | no | before the merge |
| 3 | evidence pages say that unmeasured gates still pass | partly confirmed: no run measured it, but the recorded rows support the conclusion | blocker | minor, text | in part: the size of the EP reading was stated | before the merge |
| 4 | the accuracy claim lacks a condition | confirmed | blocker | minor, text | yes: the plan states the condition and the page dropped it | before the merge |
| 5 | a shared regret does not cancel | confirmed; conservative and documented | major | minor | yes (implementation review, 11) | a sentence now, code can wait |
| 6 | the text on the p-value drops a condition | confirmed; no real fit reaches it | major | nit, text and test | yes (plan check, 2) | with 1 |
| 7 | the summary hides an allowance of 0 | confirmed | major | minor | no | before the merge |
| 8 | the end of an interval without spread can reject itself | confirmed for made-up estimates; no real fit found | minor | nit | no | with 1 |
| 9 | the record names the reversed contrast the wrong way round | confirmed; older than the change | minor | nit, text | no | with 1 |

---

Code: `9b09bc6b`, compared with `102bf605`. Method: fits through the public API, the tests with their mutations, and the committed rows of the older studies. No registered study and no full suite was run. "SE" is the reported standard error.

## 1. The contrast alone reads `supported`

**Confirmed. Major.** 2,000 rows, two covariates, `Static(1)` beside the optimal rule, fold-evaluated, estimated treatment probabilities:

| call | estimate | interval | p-value | label |
| --- | ---: | --- | ---: | --- |
| the fit | 0.0439 | 0.0146 to 0.0741 | 0.0033 | `experimental` |
| retarget of `ate_optimal_rule` alone | 0.0439 | 0.0146 to 0.0741 | 0.0033 | **`supported`**, row `T44.fold_evaluated` |
| retarget of `ey_optimal_rule` alone | 0.5699 | 0.5404 to 0.5999 | 0 | `experimental` |
| retarget of `ate_optimal_rule` alone, `102bf605` | 0.0439 | 0.0146 to 0.0732 | 0.0033 | `supported`, the same row |

| fit | contrast alone, `102bf605` | contrast alone, `9b09bc6b` | tried fix |
| --- | --- | --- | --- |
| fold-evaluated, estimated probabilities, either direction | supported | **supported** | experimental |
| stacked report, either direction | supported | **supported** | experimental |
| beside the natural course, both reports | supported | **supported** | experimental |
| known probabilities | experimental | experimental | experimental |

The first three rows are direct retargets. In a sweep I also tried weights, strata, clusters, the in-sample fit, a rule learner and fold targeting. All of those read `experimental` before and after.

- **A documented call reaches it.** `result.diagnostics.truncation_curve(bounds=[0.01], estimands=["ate_optimal_rule"])` prints the interval with no `support` column, which is how that table shows a supported row. The default call names every estimate and keeps the label.
- **It is a hole and not the contract of the retarget.** The docstring leaves out the conditions a caller must pass, the arm leverage correction and the label of sparse arms. This label comes from the support key. The sweep passes the conditions, and the label is lost all the same, because the key reads the requested names and not the fit's declaration.
- **What the label would cover.** On a law with a very small effect (blip .05 W1, 1,500 fits of 2,000 rows) the contrast covers .901, and .827 on `102bf605`. Every fit read `experimental` and every retarget `supported`, with the same interval.

**Why major and not a blocker.** The fit itself and the default sweep carry the right label, and the hole is older than the change. It is a condition of the merge, because "every fit reads experimental" is the decision that this change carries out.

**Fix, tried.** The family reads the estimator's declaration, so any retarget of such a fit keeps it. A known regime retargeted alone then also reads as it does in its fit. **Test.** Five kinds of fit, every reported name alone, by retarget and by sweep. All five cases fail on `9b09bc6b`.

## 2. The control for a double allowance

**Confirmed. Minor, test only.** The check compares a one-sided 95% limit with the end of a two-sided 95% interval.

| on the test's own fit | upper limit | end of the interval |
| --- | ---: | ---: |
| level .95, no mutation | 0.6029 | 0.6134 |
| level .975, no mutation | 0.6134 | 0.6134 |

With a mutation that does nothing the control still passes.

**Why minor.** The rule itself is tested. When I let the code add the allowance twice, four cases of the neighbouring test fail.

**Fix, tried.** Level .975, and the check must pass once before the mutation. With a mutation that does nothing the new control fails, as it should.

## 3. The evidence pages

**Partly confirmed. Minor, text.** The reviewer is right that no run measured these gates. The EP cells were recorded at 16,000 rows and read again at 2,000 with 100 draws, and the diagnostic has no cell for the omitted-variable limits.

The conclusions hold on better evidence than the pages give. I read the committed rows again with a fixed allowance added to the upper end:

| recorded cell | recorded coverage | allowance read, SE | coverage with it (99% upper end) | allowance at which the gate changes, SE |
| --- | ---: | ---: | --- | ---: |
| EP rule, default sieve | .947 | .35 | .965 (.970) | .92 |
| EP rule, declared sieve | .947 | .35 | .966 (.970) | .88 |
| optimal value | .949 | .10 | .956 (.961) | .86 |
| compositions, nine positive cells | .937 to .950 | .10 | .945 to .956 (at most .961) | .78 or more |
| optimal value, control with a small SE | .882 | .10 | .892 (.899) | .40 |
| compositions, controls with a small SE | .868 to .881 | .10 | .879 to .891 (at most .899) | .38 or more |
| two-sided limits, upper end of S7 | .941 | .10 | .954 (.962) | .82 |
| default level, upper limit of S7 | .937 and .934 | .10 | .948 and .951 (.955) | above .30 |
| the control read at level .85 | .828 | .10 | .857 (.864) | above .30 |

The EP allowance at 16,000 rows should be smaller than at 2,000, because the regret shrinks faster than the SE. This reading uses symmetric intervals and one allowance for every draw, so it is a check and not a measurement. For the limits it reads up to .006 high before any allowance.

**No committed gate is read against the new interval.** The tests recompute the verdicts from recorded rows. A result that only moves in its numbers stands by the project's own rule, with a row in the ledger, and all six studies have one.

**Recorded numbers that no longer describe the shipped interval:** the coverage of the optimal value and its contrasts in `learned-rule-optimal-value`, `learned-rule-optimal-compositions` (all but the in-sample cell), `learned-rule-ep` and `learned-rule-ep-declared`, and of the upper limit of S7 in `learned-rule-ovb-limits` and `ovb-limit-default-level`. Each page says so at its top. The user guide marks .949 and 93.4% as read before the change.

**Fix, tried.** The four pages and the ledger now say that no run measured it, and call the gain an estimate. The diagnostic could also hold the reading above. That can wait.

## 4. The accuracy claim

**Confirmed. Minor, text.** The page asks for a bounded density of the effect at 0. The plan asks for a density that is flat over a few s around 0. Exact values for one spread s:

| effects spread evenly over | mean regret, s | mean estimate, s | estimate over regret |
| --- | ---: | ---: | ---: |
| .99 to 1.01 s (the review) | .159 | .103 | .65 |
| .5 to 1.5 s | .148 | .102 | .69 |
| -.25 to .25 s | .054 | .117 | 2.15 |
| -1 to 1 s | .129 | .113 | .87 |
| -3 to 3 s | .083 | .079 | .95 |
| -10 to 10 s | .025 | .025 | 1.00 |

**Why minor.** No label, limit or gate uses the claim, and the page says next to it that the estimate can be far off and that the interval can miss when effects are small.

**Fix, tried.** The condition of the plan is back, with the value at an effect of one s, and the text says that these values hold s fixed.

## 5. A shared regret

**Confirmed. Minor.** The difference of the two optimal contrasts, against the same difference written from the values:

| 2,000 rows | interval | p-value |
| --- | --- | ---: |
| difference of two contrasts | -.0583 to .0291 | .533 |
| one call on the three values | -.0573 to .0281 | .503 |

| 20 fits each | added to the length, SE | longer by |
| --- | ---: | ---: |
| 2 covariates | .17 | 4% |
| 20 covariates | .92 | **23%** |

**Why minor.** It only makes an interval longer, it is documented, and it needs a contrast of contrasts. The same question asked in one `result.contrast()` call has an allowance of exactly 0.

**Fix, tried.** The page now names that call. Carrying the identity of each regret through strata, folds and splits is a larger change and can wait.

## 6. The p-value and the interval

**Confirmed. Nit.** The constructed MOVER case gives an upper end of .0209 and p = .364 at .022, as the review says. The older interval has the same gap: its end is .0159 and p is .364 at .017. On real fits I found no case.

The second point is also right: a null outside the range has p-value 0 only with an allowance above 0. The text did not say so.

**Fix, tried.** Both conditions are in the two pages. The test first asserts that the intervals are nested over 60 levels, which the plan had asked for. They are, on all twelve scales.

## 7. An allowance of 0

**Confirmed. Minor.** An outcome model that never uses the treatment, 400 rows, value only: the interval is .477 to .609, the allowance 0 and the unsettled share 100%. The summary says nothing about either. A lasso with a strong penalty gives the same.

**Why minor.** The estimate still reads `experimental`, another note says that every row gets the same treatment, and `estimate.regret` holds the share. But the plan promises both numbers, and here the 0 says least.

**Fix, tried.** The note appears whenever the allowance or the share is above 0: "0, unsettled on 100% of the rows". **Test.** The existing case, and a fit of the value alone. It fails on `9b09bc6b`.

## 8. An interval without spread

**Confirmed for estimates made by hand. Nit.** At 42 of 792 ends the p-value was 0 in place of 1. It needs an SE of 0 and an estimate that is not 0. The fits with an SE of 0 have a rule that copies its comparator, and their estimate is 0, where nothing rounds.

**Fix, tried.** The null is compared with the finished ends. **Test.** 99 values, both ends, and the next number outside each end. It fails on `9b09bc6b`.

## 9. The reversed contrast

**Confirmed. Nit.** With `reference="learned rule"` the record says "the optimal value minus the value of a comparator" for `ate_optimal_rule[always 1 vs learned rule]`. Its sign and its allowance are right. `102bf605` has the same sentence.

**Fix, tried.** "The difference, in the order its name gives". Tests for both directions.

## My own look

Six samples of two outcome kinds, two levels (.05 and .20) and six settings: known regimes, the reversed reference with the natural course, weights with the stacked report, clusters, strata, and two splits. Each was read directly, through ratios, odds ratios, differences and a nonlinear contrast, and through transforms, one of them decreasing.

| check | cases | failures |
| --- | ---: | ---: |
| the interval contains the one without the allowance | 2,546 estimates | 0 |
| p below the level exactly when the null is outside | 110,606 nulls | 0 |
| the allowance is on the side of the optimal value | every value and contrast | 0 |
| the band moves by the allowance of its side | every stratified fit | 0 |

The band refuses the other settings, as before. With an SE of 0 the interval and the p-value agree, apart from the rounding of 8.

## Recommendation

- **Must be in the merge:** 1, with its test.
- **In the same patch, all small:** 2, 3, 4, 7, and the text or one line for 5, 6, 8 and 9.
- **Can wait:** cancelling a shared regret in code (5), and the reading of the committed rows in the diagnostic (3).
- **Is a repeat needed? No.** The patch moves no estimate, SE or interval. It changes a label only from `supported` to `experimental`, and a p-value only at the end of an interval whose SE is 0. Tests that fail on `9b09bc6b` settle both.

## Tests

- The 100 tests of the allowance pass with the patch. Eight fail with the new tests on the old code.
- 22 modules on learned rules, support keys, limits, summaries and refutation: 5,779 passed and one failed. It asserted the sentence of finding 9. The patch changes it, and it passes.
- After the last edit eight modules were run again, with the checks of prose and links: 12,708 passed.
- Formatting passes, and so does the type check of the four changed files. Lint gives one error, in a file that the patch does not touch, with and without it.

## What was not checked

- The registered studies, the full suite, the docs build and the tutorial.
- The new interval's coverage beyond the 1,500 fits of finding 1. That is for the study of plan section 5.
- The EP allowance at 16,000 rows.
- The wording on small effects, which is still open.

The tried fix is `fix.patch`, against `9b09bc6b`.

The tried fix is [fix.patch](evidence-review/fix.patch), against `9b09bc6b`.
