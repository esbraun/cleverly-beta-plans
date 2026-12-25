# X340 plan review 6

**Verdict: amend, then a short repeat review of the answer to finding 1.** $R=0$ at a raw 0 is the right choice. The code applies it on every route that I ran, and cell Z1 can fail for its stated reason. One claim that supports the answer to question 4 of section 2a is wrong: a gated cell of a registered study reads the shipped band, not the plug-in coverage, and its module now raises.

Plan read: rev 7 at plans commit `dcf996322`. Code: branch `x340-r0` at `163a4c32`, against `467d1647`. Date: 2026-12-25. Only the changes of rev 7 and what they touch were reviewed.

**Counts: 0 blockers, 1 major, 6 minor, 3 nits.**

Compute: about 15 minutes, one single-threaded process at a time. Scripts were scratch under `/tmp/x340-review6`. The missing part of the census `results.md` is known and is not a finding.

## Was review 5 closed?

| finding of review 5 | verdict |
| --- | --- |
| 1, blocker: both stand-ins are too large with a tree | closed. The stand-in is gone from the code, and Z1 withholds every one of 1,053 draws |
| 2, major: no raw-zero gate can fail | closed. A rule that skips the rows with a raw 0 makes the Z1 gate red (design test, run). By the rates of review 5 the rule of rev 6 (.95 shown) is red too |
| 3, minor: Z2 is not the law of review 4 | closed, Z2 is gone |
| 4, minor: a second status passes the model check | closed (table below) |
| 5, minor: the harmful case has no bias | closed in the plan and on the docs page |
| 6, minor: the pilot decides less than the plan says | closed for the decisions and the .943 floor. The joint pass probability is still missing (finding 7) |
| 7, minor: missing tests | closed for the three that it named. Others are still missing (finding 7) |
| 8, nit: the reference of the *tree* rows | closed |

## Verified claims

| claim | verdict |
| --- | --- |
| Section 5a, registered table, all eight rows, and the total of 1,190 | reproduced with `regtable.py` |
| Section 5a, thin-cell table, the 16 rows from the census files | reproduced with `advr.py`. The two rows of law Z agree with review 5 |
| A raw 0 withholds each estimate that reads it | true on a lone follower with a raw 0 at three folds: hazard one-step, per horizon, trimmed, `ModifiedPolicy`, `Stochastic`, two causes, separable; iterated mean with static plans, a policy and two treatment nodes; `SDR`; two repeats. Every level and contrast that reads the row has $R=0$ |
| An estimate that does not read the 0 is left alone | true for the other arm, and for a policy that gives the observed arm probability 0. One exception (finding 4) |
| Derived contrast and `ratio()` with a raw 0 | $R=0$ and withheld |
| The limit argument | sound for a follower with a nonzero residual |
| Z1 on new draws | 150 draws: .847, reference .960, all withheld. 903 more draws of the clipped arm: .818, all withheld, each with a raw 0. The 5% line withholds 2 of the 1,053, so the gate of .99 shown has room |
| R4: .52 of draws hold a raw 0; .904 against .865 | the numbers agree with section 5a. New draws: 31 of 60 hold one |
| `check_model` keeps the condition of main | same statistic, p-value or refusal on 28 of 28 draws: seven settings with in-sample and five-fold fits and with clusters. 12 of the 28 are refused. A second status still stops it (shipped test, run) |
| `plugin_interval` and `plugin_std_error` are the shown numbers | equal on one estimate that keeps its interval |
| Cells, bounds, rows, draws, roles and gate lines of the module | agree with section 5, R4 and law Z included |
| The refit replicate variance is not hurt by zero-weight rows with a raw 0 | such a fit refuses learners that can predict 0, on both routes |
| Tests of the design file, the hazard file and the three new ones of the model check | 51 pass |
| Section 8, interface for X338 | agrees with `omitted_curve` and `omitted_ratio` in the code |

## Findings

### 1. Major. A gated band cell does not read the plug-in coverage, and its module raises under the new rule

Section 2a, question 4, accepts the lost intervals because "their gates read the plug-in coverage over all draws, which does not move". Section 5 says that the changed modules read `plugin_interval`, "so that a later rerun runs". Neither holds for `longitudinal-repeated-crossfit`.

- The cell `s_ltmle__simultaneous_band` is a positive gated cell on `law_s`. It covers the six risks and three contrasts at horizons 1 to 3, with 8,000 rows and 2,400 draws (`BANDS` and `FIT_SETS` in `longitudinal_repeated_crossfit_properties.py`).
- It goes through `joint_coverage_rows` (`tests/studies/evidence/simultaneous.py`), which reads the **shipped** band. The library builds that band over the estimates that supply inference. When one is withheld, the band has fewer members, and `set(bands.bands) != set(names)` raises an `AssertionError`.
- **Run.** I fitted the first 16 draws of the registered stream of `band_s`. Draw 2 clips .8% of a row set, and two estimates have $R$ of .72 and .74. The band has 7 members and `fit_set_rows` raises "the s_ltmle band covers ...". The 5% line would show this draw. The shares of section 5a for the same law (.035 at its primary setting) also imply that many of the 2,400 draws raise. One is enough to stop the run.
- The committed verdict stands, because nothing that shipped then has moved. But the gate describes a band that the library no longer builds on these draws: the shipped band leaves the withheld estimates out.
- By the plan's own words, "a gate that reads the shown intervals ... still reopens the plan". This gate reads the shown band.

**Remediation.** Decide what this gate should read, and state it in section 5. I recommend the plug-in band over the declared family: rebuild it with `simultaneous_bands` over all names when the only reason for the smaller family is `truncated_cumulative_plugin`, count those draws, and say in the page's note that the library shows a band over fewer estimates there. Add a test on draw 2 of `band_s`. Then search all users of `joint_coverage_rows` for cells in which the census finds a withheld estimate, and correct the sentence in section 2a.

### 2. Minor. The answer to question 4 meets its own stop rule and leaves out gated cells

- The answer ends: "a census cell that the ratio withholds for another reason and that covers, still reopens the plan". The plan's table has one. On `law_s` the ratio alone withholds 28 of 1,600 draws for each of two estimates, and they cover 1.000. The answer accepts "a raw 0 or the ratio" a few lines earlier, so the two sentences disagree.
- The answer counts "three registered cells" and "3% to 13%". The census file also lists `three_arm_t3`, the gated calibration cell of `point-treatment-survival-crossfit`: .15 of 20 draws hold a raw 0 for the gated contrast (arm 2 against arm 0). It also lists `weighted_learners` of `weighted-ltmle-crossfit` (.05), a positive cell gated on bias. Section 5a mentions other cells only by a pointer.

**Remediation.** State the stop rule with a size, for example "in more than 5% of the draws", and say that `law_s` was read and accepted at .0175. List every gated cell with a withheld estimate, with what its gate reads, and drop the word "three" where it means all of them.

### 3. Minor. The pages do not say what section 2a says they will

Section 2a says that "their pages say that the shipped rule withholds these intervals". Section 5 gives a note only to "a cell whose page says that its intervals are shown". I searched the pages of the three studies: none speaks of a shown or withheld interval. By section 5 none gets a note, so the promise of section 2a is not kept.

One page is also wrong. `eliminated-competing-events.md:43` says "The cumulative bounds, 0.001, never bind on these laws". The census finds up to .031 of a row set clipped in `ltmle_time_varying_crossfit`, and .104 of the draws hold a raw 0 that the bound replaced. The sentence is true of the true probabilities, not of the cross-fitted ones.

**Remediation.** Make the condition in section 5 "a cell in which the rule withholds an estimate that the 5% line showed". Give each such page the note with its share, and correct the sentence on the bounds.

### 4. Minor. The two engines treat a raw 0 differently from each other and from the plan

- **Weight 0.** On a hazard fit a row with observation weight 0 and a raw 0 withholds every estimate of its arm, although the estimate does not read the row. I gave the lone follower weight 0: the hazard fit has $R=0$, and the iterated `LTMLE` and `SDR` fits have $R=1$. `filed_omitted` tests the clever weight and not the observation weight.
- **Residual 0.** Section 3 says that a scored follower with a raw 0 gives `inf` "whatever its residual". `_excess_term` returns 0 where the term is 0, so on the iterated mean and `SDR` a residual of exactly 0 lets the row through. I checked this by a direct call of `omitted_curve`. The hazard route gives `inf` there. I found no natural fit in which it changes a status.

**Remediation.** Decide the rule once: a raw 0 counts when the row has positive weight and a nonzero policy numerator, whatever its residual. Pass the weights to `filed_omitted`, and test the factor and the numerator in `omitted_curve` in place of the whole term. Add both cases to test 8.

### 5. Minor. A raw 0 at two visits gives a numpy warning and a `NaN`

Test 8 promises "No warning from numpy". On the shipped test's own frame (`_zero_fit`, two visits) the fit raises `RuntimeWarning: invalid value encountered in add` from `sequential.py`, for `LTMLE` and for `SDR`. A cumulative 0 at visit 1 is also 0 at visit 2. Two residuals of opposite sign then give `inf` minus `inf`. In that fit 5 rows of the `LTMLE` curve and 10 of the `SDR` curve are `NaN`, not infinite as the docstring says. The ratio is still 0, so no status is wrong. The test does not see it, because `_quiet` hides all warnings and `_check_zero` asks only that some row is infinite.

**Remediation.** Set the rows with a raw 0 to `inf` once, after the sum, as `filed_omitted` does. Run the fit of test 8 with `RuntimeWarning` as an error, and assert that no entry is `NaN`.

### 6. Minor. The message to the user gives the remedy that does not work

Section 2 says that for a raw 0 "a lower bound does not help, and the reason text and the docs say so". Only `longitudinal-tmle.md` says so. In the status record `plain_reason` says "Lower a bound that clips, or add data" and then "use a smoother learner". `alternative` says only "lower it (g_bounds='auto' or a smaller lower limit)", and `reason` does not name the 0. The user guide says that a smoother learner helps, but not that a lower bound does not. With a raw 0 each refit at a lower bound is withheld again.

**Remediation.** Add to `plain_reason`, to `alternative` and to the user guide that at a `bound_ratio` of 0 a lower bound changes nothing.

### 7. Minor. Tests that sections 4 and 5 promise and the branch does not have

`progress.md` says that the library change is written "with its tests (sections 3 and 4)". I read the new test files against section 4. These are missing:

- **Section 5:** the joint pass probability, "which must reach .90". The design test does not compute it. The answers to review 5 list what the design test holds and leave this out without saying so.
- **Test 3:** the cells of a working model on a hazard fit. Only the iterated-mean route is there.
- **Test 5:** a coefficient's `bound_ratio` of `None` on a clipping `msm=` fit, and the jackknife fit.
- **Test 7:** the comparison with main, bit for bit, on one fit of each engine.
- **Test 8:** a 0 at a retention node on a hazard fit, equality of estimates and standard errors with main, and a raw 0 on a trimmed fit.
- **Test 11:** a restricted mean, a transformed contrast, an unchanged `TMLE` contrast, and the control that decides the status after `_derived_support`.
- **Test 12:** the check "returns the test it returns today, bit for bit". The code asserts only that it was tested. My 28 draws agree with main.

**Remediation.** Add them in step 3 of section 8, or take them out of the plan with a reason. Correct `progress.md`. The joint probability must exist before the design review.

### 8. Nit. The census table labels all arms of `cumulative-bound-rate` as `auto`

`results.py` groups by cell, draw and estimate, and takes the largest share over all fits. The row `c1_is__ltmle__never5__auto` shows .072 clipped and .67 withheld by the 5% line. The committed readings give at most .0059 clipped under `auto`, and in 40 new draws the 5% line withholds none. The number comes from the arm with the bound .01. A reader could take it as a loss under the default bound. Group by bound too, or say that the row is the largest over the arms.

### 9. Nit. The docs page says too much about logistic regression

`longitudinal-tmle.md` says "A logistic regression predicts a tiny number in its place, which also gives an $R$ near 0". The plan says this of a **saturated** one. It also needs no penalty: with one indicator per cell and an empty cell of 300 rows, scikit-learn's default penalty gives a probability of about .01, not a tiny number. The sentence also works against the advice to use a smoother learner. Write "an unpenalized logistic regression with a term for each cell".

### 10. Nit. A leftover of rev 6

`fit_mechanism` in `sequential.py` still assigns `mechanism = Mechanism(...)` and returns it. That was needed for the stand-in. Section 3 says that this function does not change. Restore the direct return.

## Checks with no finding

- **The choice of $R=0$.** The cost is stated in the plan and on the docs page, and the rejected alternatives each have a law or a reason. Option 1 of review 5 is marked as not measured, which is honest.
- **`auto` on `law5` at 32,000 rows, in sample.** In 40 draws the ratio is under .95 in 2 and 3 draws for the two gated estimates. The gates of `cumulative-bound-rate` on coverage, bias and SE read all draws, so they do not move. Its `trigger` and `floor` gates do depend on the status, and section 5 says so.
- **The full-refit bootstrap study.** Its cross-fitted cells hold raw zeros, but the 5% line already withholds both gated estimates, and its gates read the bootstrap interval.
- **Reading a red cell, sizes and pilot rules.** The plan and the modules agree.

Not checked: raw zeros on fold-average plans, learned rules, working-model cells and the backward pass by a run (their code was read), `cumulative-bound-rate` at five folds, and the draws and cost of the cells other than Z1 and R4.
