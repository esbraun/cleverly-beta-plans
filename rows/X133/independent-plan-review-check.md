# X133: check of the independent plan review

Reviewed: [plan.md](plan.md) rev 9. Review: [independent-plan-review.md](independent-plan-review.md). Two sessions that did not write the plan checked its fifteen findings, one the statistics and one the library.

**No blocker. Six majors. No false level was found. The check recommends to park the row rather than build it as planned.**

| # | finding | reviewer | severity here |
| --- | --- | --- | --- |
| M5 | with five folds and ordinary learners the test almost never speaks | major | **major**, decides the row |
| B3 | the printed rejection claims more than it shows | blocker | **major** |
| B2 | targeting starts from shrunk outcome predictions, and the plan reads the unshrunk ones | blocker | **major** |
| B4 | a missing treatment and cell L4 cannot be fitted | blocker | **major** |
| M1 | the study places its null at another SE than the fit reports | major | **major** |
| M6 | the gates would mostly fail a correct method | major | **major**, study only |
| B1 | the fold limit in the proof is misstated; the level holds | blocker | minor |
| M2, M3, M4, M7, M8 | see the parts | major | minor |
| m2 | near-singular user bases | minor | minor |
| m1, m3 | see the parts | minor | nit |

**The product decision.** At 5,000 rows with five folds, through the public fit, the test rejected none of 100 boosting fits (bias 1.7 SE, coverage .54), none of 24 forest fits (4.4 SE, .08) and none of 60 main-terms fits (11.6 SE, 0). In the best case it needs a bias of 2.6 SE for power .8 there. Whether to park, to build a reduced form or to run the pilot that could reopen it is the project owner's decision.

---

## Part 1. Statistics and the product decision

Checked against cleverly-tmle `eccc61e2`. No library code of the row exists. **SE** is the reported standard error. **CS** is the Cauchy-Schwarz product that the null bounds. **Coverage** is that of the fit's own 95% interval.

| # | finding | verdict | reviewer | here | known before |
| --- | --- | --- | --- | --- | --- |
| B1 | the fold limit in the proof is false | partly confirmed: the stated limit is wrong, the level holds | blocker | minor | partly: the plan says the jackknife doubles the degenerate part and names the case where the linear part is small. It still states a standard normal limit |
| B3 | a rejection overstates what it falsifies | confirmed, with a public fit that is always rejected and has no bias | blocker | **major** | partly: the plan disclaims the TMLE's bias and coverage. The printed sentence still claims the argument is falsified |
| M2 | the support checks select false rejections | confirmed as arithmetic. The rate is high only where almost no fit is read | major | minor | no |
| M4 | the Gram bound does not cover a dictionary chosen on the same rows | partly confirmed: a gap in the text. The bound holds with room | major | minor | partly: the plan calls the leverage limit a guard, not a proof |
| M5 | five folds are useful in fewer cases than claimed | confirmed, and worse than the review says | major | **major** | partly: the five-fold numbers and the blindness to curved errors are in 2a.1. The numbers with ordinary learners are not |
| M6 | the gates can fail a correct method | confirmed, and worse: the study's own law sits at nominal | major | **major** (study only) | partly: the plan re-sizes from a pilot. Its expected rates are wrong |
| M7 | the controls reuse tuning laws and miss failure modes | partly confirmed: three small gaps, two points without effect | major | minor | partly: an earlier review measured P2 with the right denominator |
| m1 | 0.41 is rounded the wrong way | confirmed | minor | nit | yes: an earlier review gives 0.414 |

**No blocker. No false level was found. The problem is use: on the learners that people run, the test almost never speaks.**

**Recommendation: do not build the row as planned. Park it.** One pilot can reopen it (see "Decision"). The case for building rests on ridge fits with a very heavy penalty, whose errors are linear, the one shape that the five-fold dictionary can see.

### What must be closed before code starts

1. Section 9.1: the product decision, with the table under M5. The project owner should make it. The log records that it was made without the owner and on the ridge numbers.
2. Section 2.5, step 3: the spline size must back off. As written, five covariates at 50,000 rows and five folds get no spline at all (M5).
3. Sections 2.2 and 3: the printed sentence (B3).
4. Section 2.4: the proof (B1), the Gram condition (M4) and the statement that the level is over all calls (M2).
5. Before the study is declared, not before code: section 5's sizing and the meaning of a red fold cell (M6, M7).

### How it was checked

The statistic is the pilot's closed form, checked against an independent batch version. Fits with learners ran through the public estimator with the plan's default dictionary and its final check from the pilot. The cited theorems, conditions and variance estimator of arXiv 2306.10590 were read from its TeX source. arXiv 1904.04276 was not read, and the sign erratum of the first paper was not rechecked. No registered study was run. The learner cells have 14 to 100 fits each, so a rejection share of 0 there means "below about 0.04 to 0.2".

### B1: the limit is misstated, the level holds

**The source.** Theorem 3.1 of arXiv 2306.10590 gives normality for the dictionary size `k` going to infinity and a *consistent* bootstrap variance. The plan uses a fixed `k` as well, and a jackknife that is not consistent when the degenerate part dominates. So the citation does not carry over, as the review says.

**A proof that works.** Write `L_v` for the SD of the linear part of fold `v` and `√k/n` for the order of its degenerate part. Pass to subsequences.

- *`k` bounded, `n·L_v` bounded.* Then `T_v`, its mean and `ŝ_v` are all of order `1/n`, far below `δ·SE`.
- *`k` bounded, `n·L_v` unbounded.* The linear part dominates, the jackknife is consistent, and the limit is standard normal. If any such fold exists, its `ŝ_v` also dominates the `1/n` terms of the other folds. If none exists, the test cannot reject.
- *`k` unbounded.* The degenerate part is itself asymptotically normal. The jackknife counts it twice, so the limit is normal with SD between 0.71 and 1.
- *Slack.* The gap between a fold's `CS` and its projected mean only helps. A fold with a mean of the other sign has slack of at least twice that mean.

In every case each outward tail is at most `α/(2K)` in the limit, so the union bound gives the level. The proof needs `Var(Y | R = 1, W)` and `1 − e(W)` bounded away from zero. The plan has only the first.

**Simulation**, `δ` = 0.75, two-sided 5% rule, both tails counted:

| law | rows | 2 folds | 5 folds |
| --- | --- | ---: | ---: |
| the review's: errors at the boundary, both invisible to the dictionary | 500; 5,000; 50,000 | 0; 0; 0 | 0; 0; 0 |
| one fold carries the whole product, the others have no error | 500; 5,000; 50,000 | 0.0006; 0.0010; 0.0021 | 0; 0; 0.0001 |
| the same, the others with a large invisible outcome error | 500; 5,000; 50,000 | 0.0001; 0.0003; 0.0001 | 0 |
| the same, the others with a large invisible propensity error | 500; 5,000; 50,000 | 0.0003; 0.0006; 0.0006 | 0 |
| one of two folds without error, 25 columns | 5,000 | 0.0003 | |

(40,000 draws a cell, 8,000 at 50,000 rows, 3,000 in the last line.) In the degenerate fold the standardized statistic has SD 0.50 with one column and 0.70 with 25. Exceedances of 2.24 are at most 0.0001. So the jackknife's upward bias does make the test conservative.

**Severity: minor.** The claim is right and its proof is short. The docs would print the present one.

**Change.** Replace "`→ N(0, 1)`" in 2.4 with the four cases, and add the second variance condition.

### B3: what a rejection may say

**The arithmetic is right.** For an ATE, `Σ w CS_v ≤ 2BΠ`. So a rejection at `δ` = 0.75 gives `BΠ > 0.375 SE`.

**What the plan prints:** "The product-rate argument for this interval, with delta = {δ}, is falsified for this {K}-fold fit." For a one-step estimator that is fair: the argument is the bound itself. The paper goes from the finite-sample null to the rate "by convention", which the plan does not say. For a TMLE the sentence is not true, because the interval belongs to a targeted fit whose own product can be zero.

**Example through the public default fit.** 5,000 rows, five folds, true treatment probability 0.5, the treatment model returns 0.35, and the outcome model is 0.4 SD too high in both arms.

| | value |
| --- | ---: |
| CS | 9.3 SE |
| projected product | 9.4 SE, over a threshold of 4.0 |
| rejected | 100 of 100 fits |
| bias of the TMLE | −0.08 SE |
| coverage | 0.94 |

Targeting removes any outcome error that is a combination of the inverse weights, so a wrong level is removed whole. Such errors occur: a classifier trained with balanced classes, or an outcome fit that shrinks the treatment effect.

**What a rejection may claim:** the errors of the *initial* fits, multiplied and summed over the arms, are larger than `δ` SE. It may not claim that a rate fails, that the interval's argument fails, or that the TMLE is biased.

**Severity: major.** The shipped sentence is false for an ordinary call. The repair is wording. The scope's second gate asked for more than this wording gives, so the owner must accept the smaller claim.

**Change.** Print: "Rejected at alpha = 0.05: the errors of the initial outcome and treatment fits, multiplied and summed over the arms, exceed {δ} SE. A bound of {δ} SE on the bias cannot be taken from these fits. Targeting may have removed some or all of that bias." Remove "falsified" and add the example to the docs.

### M2: selection by the support checks

**Reproduced.** Exact enumeration of the review's design gives 51.3%, 11.7% and 2.9% at 340, 350 and 360 rows. The availability is 0.00017, 0.0012 and 0.0061. With the design's own SE the first two are 62% and 15%.

**How natural is it?** Not very. It needs two folds, a tolerance of 0.1 SE (the plan discusses 0.5 to 1), an outcome model that is wrong by 0.4 on a probability, and a sample where one call in 160 to 6,000 is read. On the same design `δ` = 0.75 gives 0.4%, 0.06% and 0.01%.

**At the plan's default tolerance, on the boundary of the null** (`δ` = 0.75, intercept dictionary, 200,000 read fits a cell):

| folds, treated | rows | availability | rejected among read fits, outcome error 0.1; 0.2; 0.4 |
| --- | ---: | ---: | --- |
| 2, 50% | 350 | 0.001 | 0.002; 0.011; **0.146** |
| 2, 50% | 360 | 0.006 | 0.001; 0.003; **0.038** |
| 2, 50% | 380 | 0.066 | 0.0003; 0.0005; 0.0043 |
| 2, 50% | 400 | 0.28 | 0.0001; 0.0001; 0.0010 |
| 2, 5% | 3,800 | 0.10 | 0; 0.0001; 0.0009 |
| 5, 50% | 940; 1,000 | 0.007; 0.28 | 0; 0 |
| 5, 10% | 4,800; 5,000 | 0.06; 0.27 | 0; 0 |

Wherever at least 5% of calls are read, the conditional rate is at most 0.0043 (0.0083 at `δ` = 0.1).

**Severity: minor.** **Change.** Say that the level is over all calls, a refusal counting as no rejection. Report availability and the rate among read fits in L5 and L6.

### M4: Gram concentration

**The gap is real, the conclusion is not in doubt.** At a fixed law the number of covariates is fixed and a spline has at most 10 columns, so the default dictionary has bounded size. Its columns come from finitely many choices of covariates and from piecewise cubics with sample-quantile knots, a class over which second moments converge uniformly. The eigenvalue ratio in 2.4 does not depend on how the columns are scaled or combined.

**Measured** (16 draws a design, dictionary chosen on the rows that estimate the Gram matrix). The bound needs a ratio of at least 0.414. The smallest was 0.71:

| rows | folds | covariates | smallest ratio | mean columns |
| ---: | ---: | --- | ---: | ---: |
| 5,000 | 5 | 200 uniform | 0.81 | 12 |
| 5,000 | 2 | 20 uniform | 0.71 | 21 |
| 5,000 | 2 | 20, correlation 0.7 | 0.73 | 21 |
| 5,000 | 2 | 20 lognormal | 0.95 | 1 |

A user basis is the real gap: `k log k ≤ m` is a limit at one sample size, not the rate condition. The leverage limit also forces `k ≤ 0.07 m`, which keeps the ratio near 0.54 or more in the random-matrix approximation.

**Severity: minor.** **Change.** One paragraph with this argument, "a fixed number of covariates" in the claim, and for `basis=` the condition that leverage times `log k` goes to zero.

### M5: the product decision

**1. The best case.** Errors that are proportional and fully inside a two-column dictionary, an ATE, half treated, `δ` = 0.75. The table gives the bias in SEs that the test detects with probability 0.5 and 0.8, and the coverage left at that bias. "Error ratio" is the imbalance of the two errors relative to the best balance.

| folds | error ratio | 1,000 rows | 5,000 rows | 50,000 rows |
| ---: | ---: | --- | --- | --- |
| 5 | 1 | 3.6; 4.3 (0.05; 0.01) | 2.2; 2.6 (0.39; 0.27) | 1.4; 1.5 (0.71; 0.66) |
| 5 | 3 | 5.0; 6.1 (0; 0) | 2.9; 3.4 (0.17; 0.07) | 1.7; 1.9 (0.62; 0.54) |
| 5 | 10 | 12; 15 (0; 0) | 6.2; 7.7 (0; 0) | 2.8; 3.3 (0.20; 0.09) |
| 2 | 1 | 1.9; 2.3 (0.53; 0.36) | 1.4; 1.6 (0.71; 0.63) | 1.1; 1.2 (0.81; 0.79) |
| 10 | 1 | 6.9; 7.9 (0; 0) | 3.7; 4.2 (0.04; 0.01) | 1.9; 2.1 (0.50; 0.44) |

This is a formula. It agrees with simulation to within 0.11 in power on four cells, where the simulation is usually a little higher. The review's own cells are reproduced: 0.57 against 0.62, and 0.87 against 0.85.

At 1,000 rows and five folds an ATE is never read: both arms need 100 rows in folds of 200. It becomes readable at about 1,100 rows with half treated, and later otherwise.

**2. Ordinary learners, five folds, the default dictionary.** "Smooth" is the pilot's own law. "Hard" has ten uniform covariates, two interactions and stronger confounding.

| law | learner | rows | bias, SE | coverage | projected product, SE | threshold | rejected |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| hard | the package's default library | 2,000 | 2.8 | 0.25 | 0.05 | 1.3 | 0 of 24 |
| hard | boosting, the library's settings | 5,000 | 1.7 | 0.54 | 0.16 | 2.0 | 0 of 100 |
| hard | random forest | 5,000 | 4.4 | 0.08 | 0.11 | 1.9 | 0 of 24 |
| hard | main-terms regression | 5,000 | 11.6 | 0 | 0.22 | 1.9 | 0 of 60 |
| hard, binary outcome | boosting | 5,000 | 1.0 | 0.82 | 0.11 | 2.0 | 0 of 60 |
| hard | boosting | 50,000 | 5.3 | 0 | 0.13 | 1.5 | 0 of 20 |
| smooth | main-terms regression | 5,000 | 2.4 | 0.30 | 0.11 | 1.5 | 0 of 60 |
| smooth | main-terms regression | 20,000 | 4.7 | 0 | 0.05 | 1.2 | 0 of 40 |
| smooth | main-terms regression | 50,000 | 7.3 | 0 | 0.05 | 1.1 | 0 of 20 |
| hard | main-terms regression | 50,000 | 37 | 0 | 9.2 | 2.6 | 20 of 20 |

**Why.** At five folds the budget usually leaves the intercept and linear columns. A main-terms regression has already fitted those, so its errors are nearly orthogonal to them. Boosting, forests and the library leave interactions, which no additive dictionary contains. A ridge fit with a penalty of 0.05 per row leaves a large linear error, which is what 2a.1 shows. So the power table describes the one kind of learner that the dictionary fits.

**A defect in step 3.** `q` is the largest spline size that the *budget* allows. If that size misses step 1, the covariate goes straight to linear and no smaller spline is tried. With five covariates at 50,000 rows and five folds, `q` = 10 has an outcome count of 95 against 178 needed, while `q` = 6 has 205. The dictionary is then linear only. With back-off the smooth law's main-terms fit is rejected in 30 of 30 fits at 20,000 rows and 16 of 16 at 50,000. At 5,000 it is still 0 of 40.

**3. With the true shape of the error as the dictionary**, which no user has: at 5,000 rows and five folds the forest is rejected in 16 of 16 (bias 4.2), boosting in 0 of 60 (bias 1.7, coverage 0.55), and smooth main-terms in 0.12 of fits (bias 2.3, coverage 0.35). At 50,000 rows boosting is rejected in 12 of 12 (bias 5.5). So a better dictionary brings back the disasters, not the cases with moderate loss.

**Decision.**

- *Build as planned: no.* At 5,000 rows it is silent for every ordinary learner tried, down to coverage 0. A non-rejection is likely to be read as comfort whatever the text says.
- *Reduced form: possible, not recommended now.* Only `basis=`, no default dictionary, the B3 wording, five folds. It drops steps 2 to 4. But a user who can name the missing terms can add them to the learner.
- *Park: yes.* The statistic is sound and the derivation is worth keeping.

**What would reopen it.** One pilot, before any library code: five folds, the default library, boosting, a forest and main-terms regression, at 5,000 and 20,000 rows, on at least three laws that were not used to choose the rules. Build if the default dictionary, with back-off and any new columns, rejects at least half of the fits in most cells where coverage is 0.5 or less, and at most 5% where the null holds. Interactions do not fit the budget at 5,000 rows and five folds: about 12 columns are allowed, and ten covariates have 45 products. So a pass at 5,000 is unlikely.

**Severity: major.** It decides the row.

### M6: the gates

**The review's probabilities are right**, all of them: 0.986 for L1; 0.297 and 0.662 for L2; 0.662 and 0.945 for L9.

**The study law is at nominal, not below it.** The plan adds the same multiple `t·h` to the outcome on the [0, 1] scale and to `1/g`. The outcome range is 24, so the outcome error is 24 times the other: 0.67 SD against 0.028 at 5,000 rows. The linear part then dominates and the jackknife is consistent.

| cell | plan expects | measured | passes at that rate |
| --- | --- | ---: | ---: |
| L1, 5,000 | 0.003 to 0.010 | 0.0134 (0.0122 with 25 columns) | 0.93 |
| L2, 5,000 | 0 to 0.0010 | 0.0027 | 0.44 |
| L2, 50,000 | 0 to 0.0010 | 0.0024 (0.0022 with 31 columns) | 0.36 |
| L9, 5,000 | 0.0005 to 0.003 | 0.0058 | 0.58 |
| L9, 50,000 | 0.0005 to 0.003 | 0.0049 | 0.71 |

(10,000 to 60,000 draws a cell with linear columns, 5,000 and 6,000 with splines.) **The five gates pass together about 6% of the time for a correct method.** The plan says above 0.97. Its design test should notice and raise `R`, but at L2 a pilot of 2,000 draws holds about five events.

**Can a red cell mean what the plan says?** No. "A red L1 to L9 means the shipped level claim is false" does not hold for the fold tails: the combined rate on this law is near 0. It holds for L5 to L8 and C1 to C4. In the other direction the fold gates do work: at twice nominal, L1, L2 and L9 all fail with probability above 0.99.

**Severity: major for the study, no effect on the code.** The study as written would most likely stop a sound method.

**Change.** Size at nominal: 40,000 draws for ten folds (0.98), 24,000 for five (0.995), 16,000 for two. State the expected rates as nominal. A red fold cell stops the study and is diagnosed. Only a red combined cell says that the level claim is false.

### M7: the controls

| point | result |
| --- | --- |
| the laws that chose the final check also test it | right. L7 and L8 are regression tests of known failures. The plan should say so and add laws not used in the search |
| P2's 3% has another denominator | right about the print, no effect: an earlier review measured 1 of 319 and 8 of 386 among exceedances |
| L5 and L6 can pass by refusing | right in principle. In 2,000 draws each, none was refused or blocked. Add a floor on the share read |
| M2's 0.13 comes from another mutation | right about the source, no effect: dropping only the unseen events also gives 0.1315 |
| the reacting learner sees its own evaluation rows | right. A learner that reads only its training rows gives 0.0025 combined (4,000 draws), against the plan's 0.0033 |
| 2,000 pilot draws at a tail of 0.0025 expect five events | right. See M6 |

**Can each cell fail for the right reason?** M1, M2 and M3 can. L7 and L8 can. L5 and L6 cannot show the support check, as the plan says. P1 and P3 show power only for learners with errors that the dictionary contains.

**Severity: minor.** **Change.** Add two fresh laws, an availability floor of 0.9 in L5 and L6, the learner that reads training rows only, and a P cell with an ordinary learner.

### m1: the cutoff

The cutoff is `√2 − 1` = 0.41421. At 0.412 the multiplier is −1.037, so the statement "at least 0.41" is false between 0.41 and 0.4142. **Nit.** Write `√2 − 1` in 2.4 and in W14.

### Questions A, C and D

**A. The level.** The union bound is right and needs no independence. The fold tails needed a better argument, and it exists (B1). The level is asymptotic, at a fixed law with a fixed number of covariates, over all calls. The plan's finite-sample caveats stand.

**C. The support checks.** The final check cannot raise the unconditional rate. Choosing the dictionary on the training rows does not break the level (M4). Conditioning on a read fit matters only where few fits are read (M2). The review understates the larger cost: the checks take away the columns that would see the error (M5).

**D. The study.** The mutation cells are sound. The sizing is not (M6), the laws are the search's own (M7), and no cell uses a learner that people would use.

### Not checked

The study law was simulated from its formula and not through the public fit. The default library was run at 2,000 rows (24 fits) and 3,000 rows (6 fits) only. M5 covers two outcome laws of our own making and one with a binary outcome. The missing-outcome route was not simulated.

---

## Part 2. The library findings


Checked: findings B2, B4, M1, M3, M8, m2 and m3 of the independent review, and its answer to question B, against [plan.md](plan.md) rev 9 and cleverly-tmle `eccc61e2`. The theory findings are checked elsewhere. No library code of the row exists, so severity asks: would the plan, followed as written, give a wrong result, a false printed claim or a test that cannot run? **SE** is the reported standard error. **CS** is the Cauchy-Schwarz product that the null bounds.

**No blocker. Three majors, B2, B4 and M1. Each closes with text and a changed study cell, and none stops the row.**

| # | finding | verdict | reviewer | here | known before |
| --- | --- | --- | --- | --- | --- |
| B2 | targeting starts from shrunk outcome predictions, and the plan reads the unshrunk ones | confirmed. The review's own example is tiny (.07 SE at 50,000 rows). A cost outcome with wide declared bounds gives 4 SE | blocker | **major** | no |
| B4 | a missing treatment and L4 cannot be fitted | confirmed, here and on current main. The proposed five-fold L4 also fails at 5,000 rows | blocker | **major** | no |
| M1 | the study places its null at another SE than the fit reports | confirmed: the ratio is .32 to 1.04. The level claim survives on every law tried | major | **major** | partly: the first review checked the SE on the boundary law only |
| M3 | the final check divides zero by zero | confirmed with the pilot's function. Needs a constant fitted propensity and an exact tie | major | minor | no |
| M8 | result routes need a contract | partly confirmed: seven of the eight table rows need a text change, none gives a wrong test result by itself | major | minor | partly: the fold policy is in the plan |
| m2 | near-singular user bases | confirmed: one narrow window gives a wrong number. The guard in the pilot would refuse ordinary bases | minor | minor | partly: only for the default dictionary |
| m3 | unbounded laws with declared bounds | the arithmetic is right; no effect on the study | minor | nit | yes, for L8 |

### What must be closed before code starts

1. Section 2.1 and "Inputs read": `b̂` is the outcome fit that targeting starts from. Add a test that fails on the unshrunk fit (B2).
2. Section 2.2: state the conditions of the bound on the targeted fit (B2).
3. Sections 1, 2a.2 and 4: remove the missing treatment from what is covered, and refuse it (B4).
4. Section 5: a new L4 and C4 that the library can fit, at a size where the user basis passes (B4).
5. Section 5: place every null at the limit of the SE that the fit reports, or switch calibration off and say so (M1).
6. Section 2a.3: say which SE its rates use (M1).

The text for M3, M8 and m2 can go in the same change.

### B2: the shrunk outcome fit

**What the code does.** `fluctuation/iterative.py:722` sets `current = initial.shrunk(alpha)` before the first score. The one-step solver does the same (`one_step.py:132`). With the default `alpha` predictions are pulled into [.0005, .9995] of the outcome scale. The linear fluctuation does not shrink (`iterative.py:1519`). The plan reads `result.nuisance.outcome`, which holds the unshrunk predictions.

**How large is the bias?** Paired fits on the same data, default `alpha` against `alpha = 1 - 1e-9`. The outcome fit is perfect, and the propensity is wrong in one level (.4 for .5; .25 for .5 in the review's example). Mean shift in SE:

| law | 5,000 rows | 50,000 rows |
| --- | ---: | ---: |
| the review's example | .02 | .07 |
| binary, rate .0001 in 70% of rows and .02 in the rest | -.05 | -.17 |
| binary, rates .0001 and .002, half each | not run: some draws lack events | -.28 |
| cost, means 200 and 5,000, bounds 0 to 100,000 | 0 | 0 |
| the same, bounds 0 to 1,000,000 | **-.84** | **-2.82** |
| the same, bounds 0 to 10,000,000 | **39** | **126** |

With a propensity that converges the shift is nearly gone: at most .02 SE on average at 5,000 rows with the true, a logistic and a nearest-neighbour propensity (bounds 0 to 1,000,000), and .01 at 50,000 with the true one. So the bias needs three things: declared bounds much wider than the bulk of the outcome, predictions within .05% of a bound, and a wrong propensity.

**Does it matter for the test?** Yes, in the direction of a missed bias. The same cost law with less noise (gamma shape 4), two folds, bounds 0 to 1,000,000, `delta = .75`:

| rows | fits | TMLE bias | read as planned: CS, share over the threshold | read after the shrink: CS, share over the threshold |
| ---: | ---: | ---: | --- | --- |
| 5,000 | 30 | -1.35 SE | 0, .00 | 1.29 SE, .90 |
| 50,000 | 8 | -4.10 SE | 0, .00 | 4.03 SE, 1.00 |

The statistic as planned is blind to an error of the fit that the user receives. Read after the shrink, it sees it. The shrink is a fixed function of each prediction, so the conditioning on the training rows still holds. I found no case where the shrink makes the plan reject wrongly. The support checks were not applied in this table.

**The curvature remark is right, but small.** The plan's upper slope bounds the move given `ε`. A bound on `ε` also needs the mean of `e p̂²` times the slope to stay above zero. It does at a fixed law with an outcome that varies, bounded `p̂` and predictions away from the limits. The text should say so.

**What targeting does in ordinary cases: almost nothing to the bias.** Default five-fold fits on the power law of `pilot.py`, ATE, 5,000 rows, 24 draws each, in SE:

| learners | CS | initial remainder | remainder after targeting | bias of the estimate |
| --- | ---: | ---: | ---: | ---: |
| main terms (both miss a sine term) | 2.94 | 2.26 | 2.26 | 2.28 |
| ridge .02 | 5.02 | 3.76 | 3.70 | 3.65 |
| ridge .05 | 7.30 | 5.94 | 5.88 | 5.83 |
| nearest neighbours | 3.76 | 2.69 | 2.51 | 2.51 |
| outcome mean only, ridge propensity | 11.66 | 9.53 | 9.43 | 9.38 |
| ridge outcome, constant propensity | 9.57 | 7.82 | 7.82 | 7.74 |

These learners use the raw covariates, so their errors are larger than in the plan's table. Targeting removes the whole bias when the outcome error lies along the clever covariate. With `e = .5`, `p̂ = 4`, `b = .5` and `b̂ = .65`, 30 real fits give a one-step bias of -15 SE and a TMLE bias of .01 SE.

**Severity: major, not blocker.** A defined input of the statistic is the wrong array, and section 2.2's conclusion for the TMLE fails with it. The cause is narrow, and the repair is one line and a test.

**Smallest change.**
- 2.1: "`b̂_v` is the outcome fit that targeting starts from: `nuisance.outcome.shrunk(config.alpha)` under a logistic fluctuation, and `nuisance.outcome` under a linear one."
- 2.2: add "bounded `p̂`, solved targeting equations, and a mean of `e p̂²` times the logistic slope that is bounded below".
- Section 4, new test: the cost law above. `T` is nonzero, and it is zero if the unshrunk fit is read. The linear fluctuation keeps the unshrunk fit.

### B4: fits that the library refuses

Real fits, 3,000 rows. The results are the same at `eccc61e2` and on current main (`102bf605e`), and `composite.py` is identical in the two.

| construction | complete | missing outcomes | missing treatment, or both |
| --- | --- | --- | --- |
| two folds, fold targeting, fold evaluation (L4) | runs | **refused**, `tmle.py:6746` | **refused**, `composite.py:558` |
| five folds, fold targeting, fold evaluation | runs | **refused** | **refused** |
| two folds, pooled | runs | runs | **refused** |
| two or five folds, pooled, fold evaluation | runs | runs, with one support condition noted | **refused** |
| five folds, pooled (default) | runs | runs | **refused** |
| in sample | runs | runs | runs, but this test refuses it |

So no fit that the test accepts can have a missing treatment. The first review read `composite_mechanism` and did not run such a fit.

**The proposed repair needs one more step.** L4 at five folds and 5,000 rows does not pass the plan's own checks. The counts are per evaluation fold, which is 1,000 rows and not 2,500. With 25% missing outcomes and the plan's user basis:

| rows | folds | smallest count, lowest and median draw | needed | draws that raise |
| ---: | ---: | --- | ---: | ---: |
| 5,000 | 2 | 195, 291 | 100 | 0 of 40 |
| 5,000 | 5 | 83, 117 | 100 | **4 of 40** |
| 8,000 | 5 | 145, 181 | 112 | 0 of 40 |
| 10,000 | 5 | 167, 226 | 119 | 0 of 40 |

The largest leverage is .049, inside the limit of .07.

**Severity: major.** A gated cell and its combined twin cannot be fitted, and section 1 advertises a route that no fit reaches. It is not a blocker, because the first pilot run would show it and the statistic is untouched.

**Smallest change.**
- Section 1: "missing outcomes, by the indicator reduction in 2.1". Add a refusal row for a missing treatment: "no cross-fitted TMLE of a missing treatment exists (X53)". Change 2a.2 the same way.
- W4: test the missing-treatment factor on arrays only, or drop it.
- L4 and C4: pooled targeting, five folds, 10,000 rows, tail at .005 with L9's ceiling of .0075 and L9's 16,000 draws. Size them on a pilot.

### M1: the SE of the null

**The cause.** With `calibrate_propensity=True`, the default, the reported curve uses a recalibrated propensity (`tmle.py:9415`). The pilots use the raw one. The two agree when the fitted propensity is close to calibrated. They part when it is far off, as in the laws with an error of 2 to 8 on the `1/g` scale. Six fits a line, median ratio of the reported SE to the pilot's SE on the same draw:

| law | calibration on | calibration off |
| --- | ---: | ---: |
| ordinary, five covariates | 1.00 | 1.00 |
| moderate overlap | 1.04 | .99 |
| level at the limit, error 2 (L5) | .93 | 1.00 |
| rare outcome, 43 events, error 2 (L6 at 5,000) | **.62** | 1.00 |
| rare outcome, 77 events, error 8 (L6 at 50,000) | **.60** | 1.00 |
| one event in the left-out level, error 8 (L7) | **.88** | 1.00 |
| curved cost, log SD 2.5 (L8) | **.94** | 1.00 |
| curved cost, log SD 1.5 | **.74** | 1.00 |
| the law no check can see, `M` = 30 (D3) | **.32** | 1.00 |

For L8 the review's limit of .707 is right by its algebra. The sample ratio is nearer 1, because at 5,000 rows most samples miss the largest costs. Against `SE_n`, the plan's reference, L8's median reported SE is .59.

On the plan's boundary laws the check of 2% passes for the arm mean and is doubtful for the ATE (mean of 12 fits at 5,000 rows and 4 at 50,000):

| cell | 5,000 rows, two folds | five folds | 50,000 rows |
| --- | ---: | ---: | ---: |
| L1, arm mean | .998 | .998 | .996 |
| L3, ATE | **1.026** (error .005) | **1.026** | 1.016 |

With calibration off L3 gives .994, .994 and .998. On the power design the calibrated SE is 1.00 (main terms), 1.09 (ridge .05) and 1.04 (nearest neighbours) times the other, so section 2a.1's numbers in SE are slightly high.

**Does the level claim survive? Yes, on these laws.** Real default fits, two folds, the shipped decision, 1,500 draws each. The left pair places CS at .75 pilot SE, as the plan does. The right pair places it at .75 of the mean reported SE.

| law | CS in reported SE | shipped rate | CS in reported SE | shipped rate | without step 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 43 events, error 2 (L6) | 1.11 | .0087 | .74 | .0013 | .0013 |
| 43 events, error 8 | 2.27 | .0087 | .74 | .0020 | .0020 |
| left-out level, 43 events | 2.27 | .0153 | .75 | .0020 | .0020 |
| curved cost 2.5 (L8, M3) | 1.19 | 0 | .73 | 0 | **.120** |
| curved cost 1.5 | 1.07 | .0073 | .75 | .0007 | .0073 |
| level at the limit (L5) | .79 | 0 | .76 | 0 | .0013 |
| the law no check can see, `M` = 30 | 2.51 | **.268** | .88 | **.082** | .082 |

The mutated cells keep their force at the corrected null. M3 rejects .12 (the plan expects .42), and M2's rule rejects .113 (expected .13), both against a floor of .05.

**Severity: major.** As written, the design test's own 2% check stops L5 to L8, and possibly L3. The rates that the docs would print for the hard laws belong to an SE that a default fit does not report. The plan's check would catch it before a declaration, and no shipped decision is wrong.

**Smallest change.**
- Section 5: "`SE_n` is the limit of the SE that the default fit reports, calibration included, found by fits on a pilot stream." Keep the 2% check for L1 to L4 and L9. For the skewed and rare laws report the ratio instead, because the SE itself varies there.
- New expected values: M3 .12, M2 .11, L6 at most .002 at 5,000 rows. Rerun D3 and take the docs' rates from it.
- 2a.3: "The rates use the uncalibrated SE of the pilot. In reported SE the same cells sit at .8 to 2.5."

### M3: zero over zero

**Reproduced** with `direction_counts` of the pilot. Fold 1 gives `T` = 0 and SD .0030, fold 2 gives .1501 and .0154, as the review says. The threshold is passed. The count of the first sum in fold 1 is `NaN`, and the rejection is blocked.

**The outcome depends on how the line is written.** The pilot asks whether the count is at least the limit, so `NaN` blocks. The plan's text asks whether it is below the limit, and then `NaN` lets the rejection through.

**Only an exact zero does this.** With `p̂` = 2 + 1e-12 the counts are 3,746 and 3,218, because the size of the direction cancels.

**How likely?** The sum of `c` over a fold must be exactly 0, with an intercept-only dictionary.

| case | chance per fold |
| --- | ---: |
| `p̂` exactly 2, coin-flip treatment, 1,000 / 2,500 / 25,000 rows a fold | .025 / .016 / .005 |
| a constant propensity learned on the training rows, 100 folds of real fits | .01 |
| a lasso or logistic propensity, 100 folds each | 0 |

Folds stratified on the treatment would make it certain, but the library refuses them with cross-fitting. A rejection is needed as well, so the event is rare.

**Severity: minor.** It is a rare edge with a one-line rule.

**Smallest change.** 2.5, step 5: "An arm whose combination is zero on every row adds nothing, and no unseen events. A sum that is zero in every arm has the count 0, which blocks, and the text says that the fold has no direction to check. A count that is not finite blocks." Add the balanced example to W13.

### M8: the route table

| row | what a user would get | state |
| --- | --- | --- |
| two to four folds | the right result. The library allows them today, and the plan says "once X310 lands". X310 is not on current main | no change needed |
| repeats | the right result, from the draw's own SE. That SE lacks the arm leverage correction, so **W6 fails as written**: draw .021803, single fit .021829 (ratio .9988; .9895 with 110 treated rows) | confirmed, wrong test |
| withheld inference | a message about the wrong thing. An arm without events gets `constant_arm_cell_plugin`, and `.std_error` raises. The plan refuses that arm at step 1, if the check runs before the SE is read | confirmed, order of checks |
| unconverged targeting | a reading. The sentence "for this interval" then describes an estimate whose equation is not solved. Checked in the code only | confirmed, one sentence |
| retarget, truncation curve | nothing. `retarget` returns a tuple and the curve a frame, so **W7 has no result to read** | confirmed, wrong test |
| categorical vectors | **a wrong refusal**. The fit runs with four arms, 13 estimates and `has_arms` true. The plan says "a continuous treatment has none" | confirmed |
| several aliases | undefined. A default fit reports seven aliases, and the plan does not say what `estimand=None` reads. The existing gate looks for the default `"ate"` only | confirmed |
| `validate_result` | a `TypeError`: `validate()` takes no `arguments`. `run_all` and `assess` do | confirmed, one word |

Two more points of the review:
- A result set has no `diagnostics` and raises an `AttributeError`. The existing `inverse_weight_calibration` does the same, so this is the library's habit and needs no change.
- An arm label may contain " vs ". A fit with the arm "a vs b" reports `ate[b vs a vs b]`. Splitting the name at the separator would read the wrong arms, so the code must use the library's resolver (`_estimand_kinds.py:179`).

**Severity: minor.** No row gives a wrong test result if the code follows the plan. Two planned tests cannot pass or run, one supported fit is refused with a false reason, and one argument has no defined meaning.

**Smallest change.**
- W6: "equal to the first draw's own record of a `repeats=1` fit at that seed (`repeats[0].inference`)". The reading says that this SE has no arm leverage correction.
- W7: two fits with different `g_bounds`. Drop the retarget row from 2a.2, or say "no public retarget returns a result".
- Section 1: refuse on `has_arms`, not on "vector".
- Section 3: `estimand=None` reads the only eligible alias, or `ate` where the fit reports it, and otherwise raises with the list. Resolve arms with the library's function.
- Refuse a withheld estimate by its own status, after the support checks.
- Section 6: remove `validate_result` from the line on `arguments`.

### m2: near-singular bases

**User bases.** The basis (1, 1 + a·W) with W = ±1 spans the same functions at every `a`. The right reading is `T` = .64 SE with SD .23:

| a | Cholesky | leverage (limit .07) | `T`, SE | SD, SE |
| ---: | --- | ---: | ---: | ---: |
| 1e-6 | runs | .0016 | .64 | .23 |
| 3e-7 | runs | .0017 | .64 | .24 |
| 1e-7 | runs | .0039 | **-4.26** | .16 |
| 5e-8 | runs | .0054 | **-13.2** | 8.0 |
| 3e-8 | fails | | | |

So there is a window where every check of the plan passes and the number is wrong.

**The pilot's guard is the wrong repair.** It refuses a condition number above 1e10. An uncentred calendar year has 5.5e11, year and its square 7.5e22, and age up to its cube 2.1e15. All three give the same `T` as their centred versions, to three digits, because scale alone does not harm the factorization.

**Repeated knots are not a defect of the default path.** With 90% of rows at one of five values, 60% at zero, or five equal values, the empty spline functions have count 0. The covariate then stays linear or leaves, and the pilot's dictionary returned a finite basis each time.

**Severity: minor.** The window needs two columns that agree to about seven digits.

**Smallest change.** 2.5, user dictionary: apply step 2's independence rule (relative tolerance 1e-6) to columns scaled to unit length in each arm's training rows, and raise with the column's name. A failed factorization raises the same error. Test (1, 1 + 1e-7·W), which must raise, and an uncentred year, which must run. Add a covariate with 90% of rows at one value to W9.

### m3: bounds of the study laws

The arithmetic is right: 3.13e-10 per row, and .0125 for one value over 5,000 in 40 million rows. The normal laws with bounds of ±12 have a chance below 1e-18 over a run. The plan already says that the design test checks the run's draws, that a fit that raises is a failed draw, and that the seeds are fixed. L8's gate does not move with one lost draw.

**Severity: nit.** Smallest change: "The bounds hold for the declared seeds. The law itself is not bounded." Truncating the noise at the bound would also do.

### Question B: what a rejection says about the TMLE

| statement of the review | state |
| --- | --- |
| the one-step remainder and its bound are correct | agreed |
| targeting can remove the whole bias | true, for an outcome error along the clever covariate. In the six ordinary fits above it removed at most 7% |
| pooling can introduce bias | true, and in the plan (2.2) |
| the shrink breaks the derivation | true for the array that the plan reads. It holds again for the shrunk fit |
| a rejection cannot establish that a rate fails | true. The other check judges the wording |

So the test is about the right object for ordinary fits: a large initial remainder was a large bias of the TMLE in all six. The plan's statement that a rejection does not show a biased TMLE must stay, because the constant example is a real counterexample.

### Existing behaviour of the library that needs its own scope

**A wide declared outcome range can bias a supported interval without a warning.** The settings guide tells users to "give the range the outcome can logically take". On the cost law with noise of gamma shape 4, bounds 0 to 1,000,000, 50,000 rows and a propensity wrong in one level, one fit gives 1,602 with an interval of 1,576 to 1,628. The truth is 1,640, and the outcome fit is perfect. The fit reads `supported` and warns of nothing. The linear fluctuation gives 1,650 (1,625 to 1,676) and reads `experimental`. Current main does the same. The estimate loses its protection against a wrong propensity, because the shrink replaces the outcome fit. `submodel_alpha` is documented as a clip on the unit scale, but no page read here links it to wide bounds. A diagnostic could print the share of predictions that the clip moves and the size of the move in SE.

### Not checked

No registered study or test suite was run. The rates rest on 1,500 draws (error about .003 at .012), and the 50,000-row cells were not rerun with the reported SE. The L4 table uses the plan's law with approximate constants. The bias under unconverged targeting was not simulated.
