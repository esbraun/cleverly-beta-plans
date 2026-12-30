# X352: check of the second and last independent round

Checked: the [second round](independent-plan-review-repeat.md) on plan rev 9 (`d906dc4cdb3f`), commit `01b4095c`. The session that wrote the plan made this check. The scripts behind the report's figures are lost, so every figure used here comes from a new script in [evidence-review/repeat/](evidence-review/repeat/), on X334's build `61b1a14a`. The plan is not amended yet.

**Result: both blockers and all four majors are confirmed, two of the majors with a lower severity. The first blocker is an error of wording. The second is a real gap of the rule, on a `supported` route.**

| finding | their rating | verdict | checked severity | must close before code |
| --- | --- | --- | --- | --- |
| 1 Slopes (1, 1) for the mediation differences and in T9 | blocker | confirmed, three places | blocker, text only | yes |
| 2 The natural-course record with missing outcomes, and tilts | blocker | confirmed in the code and in package fits | blocker | yes |
| 3 The larger of two readings is no bound | major | confirmed | minor: a limit to state | yes, as text |
| 4 The flag costs more than .004 | major | confirmed | major, as a claim | yes, as text |
| 5 One-name covariance of a median, and contrasts of derived estimates | major | confirmed | major | yes |
| 6 `paf_median` cannot see the first split reported in place of the median, and the joint chance | major | confirmed | minor | yes |

B2 of the first round is closed, as the report says.

## 1. Slopes

Section 3, item 5 says "slopes 1 and 1" twice and T9 once. Everywhere else rev 9 carries signs, so a build that follows the text adds the two weights in place of subtracting them. The evidence is not affected: `mediation.py` and `mediation_incremental.py` subtract inside. **Repair:** (1, -1) in three places.

## 2. Missing outcomes

`paf` and `par` with missing outcomes read `supported` (row T25). The build confirms both faults. The stored chance is already multiplied by the chance to be observed: over the levels it sums to .59 and .77 in one fit. And the observed mean has a targeting step of its own, so its residuals differ from those of the arm.

Package fits, 2,000 a law, all `supported` ([missing.py](evidence-review/repeat/missing.py), [output](evidence-review/repeat/missing.txt)). "Two residuals" is the repair that the report asks for: the treatment chance kept apart, and each residual with its own load, added before squaring.

| rows, chance of treatment, risks, observed (untreated, treated) | read | today | nothing added | rev 9 | two residuals |
| --- | --- | ---: | ---: | ---: | ---: |
| 3,000, .04, .05 and .05, .9 and .7 | `paf` | .893 | .959 | .959 | .997 |
| | `par` | .896 | .959 | .960 | .997 |
| 4,000, .04, .03 and .08, .95 and .5 | `paf` | .913 | .943 | .943 | .997 |
| | `par` | .911 | .936 | .936 | .996 |
| 4,000, .03, .05 and .15, .9 and .7 | `paf` | .936 | .978 | .979 | .979 |
| 3,000, .3, .1 and .2, .9 and .7 | `paf` | .953 | .956 | .956 | .956 |

So the record of rev 9 gives almost none of the added part where it is needed: in 5% of the fits at the first two laws its standard error is under .46 times the repaired one. The repair works at all four laws. The numbers are for fits in sample with a yes/no covariate.

**Tilts.** The two residuals of the report come out of the library's own function (1.90 and .15). `finish` in `_tilt_targeting.py` gets means and curves and not the solves behind them, so it cannot form the record that rev 9 asks for. The credit of the second term, which a missing row has too, is not specified. No coverage was measured with a tilt.

## 3. The readings and few shared followers

[exact.py](evidence-review/repeat/exact.py) counts every outcome of the report's law. Today's figure agrees to all five places. The others differ by at most .003, and the scripts of the report cannot be compared.

| risks shared, level 1, level 0 | today | rev 9 | report's rev 9 |
| --- | ---: | ---: | ---: |
| .50, .10, .80 | .750 | .922 | .925 |
| .45, .05, .80 | .743 | .911 | .911 |

The reason is few shared followers. On a grid of 1,392 laws rev 9 is under .93 at 162 laws with 1 to 5 of them (lowest .759, with one), at 2 with 8 (.924), and at none with 12 or 20. Today's interval is under .93 at 632. In package fits of such a law with about 3 followers, where their number is random, rev 9 covers .950 and today's interval .614 ([few_shared.txt](evidence-review/repeat/few_shared.txt)). That is the limit that rev 9 already names, "few rows". Section 2 says that the two readings "bound the same uncertainty". That is true to first order only, and the plan must say so.

The report's idea is a real gain at little cost: where a shared level shows one value, take the change of the log ratio itself and not its first-order size. On the grid 54 laws stay under .93 in place of 164, with .884 the lowest, and the intervals are shorter at the three laws of the report. It is one formula for the shared group. It was not tried on fits, with several strata or with the other groups, so it is an option and not part of the needed repair.

## 4. The flag

Confirmed from the plan's own output: `empty_shared` covers .9785 with T on every fit and .9715 with the flag, .007 less. In exact counts of the report's third law the loss is .0095. On the grid it is over .004 at 268 of 1,392 laws and at most .058, at a law with one shared follower. The sentence in section 2a.1 compares the worst laws of a set. It holds for that and not for a single law. **Repair:** give the loss by law. The limit stays, because a ratio and a difference must follow one rule. Rev 9 with the flag still holds today's interval on every sample, so it never covers less.

## 5. Repeated fits and derived contrasts

The arithmetic holds ([routes.txt](evidence-review/repeat/routes.txt)): .0541 for the log ratio, .07 for `paf` against .05 for the curve alone, .28 for the contrast of the two against .20. `median_covariance` has its own call to the median rule, so it must read complete variances too. Today the two agree to the last digit.

A contrast of two derived estimates, such as `paf` and `par`, is accepted with one split and with three. It reads `experimental`, has no added part and does not say so. The same holds for a difference of two policies set against a mean, so X334 has this gap too. **Repair:** one helper for both median routes, with a test. For contrasts of derived estimates the small form is a stated limit in the docs and a reason on the estimate. Collapsing the gradients is a feature.

## 6. Study

The first split alone covers 1.0000, like the median, for `paf` and for `par`, 1,000 fits ([median2.txt](evidence-review/repeat/median2.txt)). The two intervals do differ: the first split's length is .87 to 1.39 times the median's in 90% of the fits. So T5 can see the swap and coverage cannot. **Repair:** T5 gets the mutation, and the cell claims only that the part reaches repeated fits.

`par` at `paf_median` now has a pilot: .878 today and 1.000. With it the joint figure is .979 as before, so "at least .98" was rounded up. It becomes "about .98, a forecast". The outcome model of `empty_shared` is misspecified on purpose, because its treatment odds ratios differ by stratum, and section 5 must say so. The known law still identifies the means, since the treatment model is right.

## Size of the repair

| part | work |
| --- | --- |
| Findings 1, 3, 4 and 6 | text of the plan, one mutation in T5 |
| Finding 5 | one sentence in item 6, one test, one stated limit |
| Finding 2 | section 2 defines the record with two residuals and the treatment chance apart, item 1 of section 3 and the reference in `ratio_hidden.py` follow, T12 gets unequal residuals with missing outcomes, and the study gets a cell with missing outcomes |
| Finding 2, tilts | specify the credit with the tilted residual and pass both solves on. Or leave the tilted bounds of `par` and `paf` with missing outcomes on the skew-widened t with nothing added, and say so. Not measured yet |

No search has to be repeated, and no result of rev 9 without missing outcomes changes. The tilted record is the one open design question.

## Answer in rev 10

| finding | where in the plan |
| --- | --- |
| 1 | section 3 item 5 (twice) and T9 |
| 2 | section 2, "The attributable fraction and risk" and "Tilted bounds"; section 2a.1, "Missing outcomes and tilts"; section 3 item 3; T12; the cell `paf_missing` |
| 3 | section 2, "The shared rows are one group"; section 2a.3, first item. The option of the actual log-ratio change is not taken |
| 4 | section 2a.1, "What the flag costs a ratio" |
| 5 | section 3 item 6; T5, T11 and T13 |
| 6 | T5; section 2a.3; section 5, "Nuisances" and "Sizes" |

The tilted bounds are measured, so the open question of the last table is closed: the added part is formed with the two solves of the tilt.
