# X332: check of the independent challenge of the plan

Challenge: [independent-plan-review.md](independent-plan-review.md), of [plan.md](plan.md) rev 4 (`e36fa74f`). Two checkers who did not write the plan read the findings, with simulations and real fits. Scripts: [evidence/check](evidence/check/).

**One blocker, four majors. The repair itself stands:** it never lowered coverage in any cell tried. The plan must change before code is written.

- **Blocker (1), a claim:** section 2b says that only a learner that selects a model still misses. A plain main-terms outcome model misses too. After the repair, at 10 folds, it covers .88 to .94 for the value and .85 to .91 for the contrast with treating no one, and it reads `supported`. The owner's open choice of label rests on that sentence, so the owner needs the new numbers before answering.
- **Majors before code (10, 14):** any pair of folds that cannot be fitted, at any stage or in any split, needs one fallback for the whole result. Without it, fits that run today would stop.
- **Major before code (4):** the stacked report weights the folds by mass, W_v/W, and not by n_v/n.
- **Major before the study is declared (7):** 12 cells pass with an SE that is far too large.
- The other findings (2, 3, 5, 6, 8, 9, 11, 12, 13, 15, 16) are minor. Each has a sentence to paste.

## Part 1: statistics

Reviewed: [plan.md](plan.md) rev 4 (`e36fa74f`; not changed since). Review: [independent-plan-review.md](independent-plan-review.md), findings 1, 2, 3, 5, 8, 9, 12 and 13. Code: cleverly-tmle `102bf605`. The checker did not write the plan. No library code of the row exists.

**One blocker: finding 1. It is right, and worse than the review says.** With an ordinary main-terms logistic outcome model the corrected 95% interval covers .85 to .91 for the contrast with treating no one, and .88 to .94 for the value, at 10 folds. The fit reads `supported`. No model is selected. The other seven findings are real in part and need sentences, not a new method.

| # | finding | verdict | reviewer | here | known before |
| --- | --- | --- | --- | --- | --- |
| 1 | a plain parametric learner misses the .92 floor after the repair | confirmed, and worse at 5 and 10 folds | blocker | **blocker** (a claim, not the term) | no. The plan names model selection as the only failure left |
| 2 | the added term is too large under local effects | confirmed as arithmetic. It errs to the safe side | blocker | minor | partly: the plan says the uncentred term is the larger one. It does not say by how much |
| 3 | the pilot's SE ratio is not the study's | confirmed. The gated cells pass with the right one | blocker | minor | no |
| 5 | MOVER can be shorter than today's with one learned value | confirmed through the library. At most .6% of the length in a search | blocker | minor | partly: known for two learned values, denied for one |
| 8 | "added" is the raw term, not the clipped one | confirmed | major | minor | partly: the clip's cost was named, its size in the table was not |
| 9 | the mean of the splits' terms is not the mean's own covariance | confirmed as theory. No harm from it was found | major | minor | yes, except the counterexample |
| 12 | critical values and degrees of freedom | partly confirmed: a gap in the text and in the study, not a defect of the rule | major | minor | partly |
| 13 | the assumptions do not cover every mechanism | mostly not a defect: the identity needs no known mechanism. One missing law is real | major | minor | partly |

**What must change before code:** sections 0 (finding 7), 2a.3, 2a.4, 2b and 5, by the text under finding 1. The owner should see the new numbers before answering 2b.

**Not affected:** the pilots' numbers for the interaction model reproduce. The term never lowered coverage in any cell here.

---

## How it was checked

- **Limit:** draws of the fold effects as normal errors, 400,000 a line. One effect coefficient, so each fold's rule is constant.
- **Pilot:** the row's `shipped_pilot.py` form (rule refitted without two folds, outcome model kept, not centred, clipped), with the learner or mechanism changed. n = 2,000, 2 covariates, 3,000 to 18,000 draws a cell. Error of a coverage near .9: .002 to .005.
- **Package:** 8,571 public fits for today's interval.
- "None" and "all" are the contrasts with treating no one and everyone. As in the pilots, an SE of 0 counts as covered when the true contrast of the learned rules is 0.

## Finding 1: the floor fails for a main-terms model

**The review's table reproduces** (3 folds, contrast with none, effect in fold-SE units):

| effect | today | today + true covariance | true total variance | the plan |
| ---: | ---: | ---: | ---: | ---: |
| 0 | .939 | .973 | .943 | .942 |
| .5 | .922 | .956 | .963 | .923 |
| 1 | .919 | .931 | .963 | **.919** |

At an effect of 1.25 both read .917. More folds are worse. The limit, over the effects tried:

| folds | today, lowest: value; none | the plan, lowest: value; none |
| ---: | --- | --- |
| 3 | .914; .917 | .927; .917 |
| 5 | .901; .891 | .912; **.894** |
| 10 | .871; .834 | .884; **.860** |
| 20 | .834; .789 | .857; **.857** |

**Finite samples.** Outcome model `y ~ a + w1 + w2`, correct for the constant laws. The effect is on the logit scale; .1 is about 2.4 points.

| law | folds | today: value / none / all | after | length, value and none |
| --- | ---: | --- | --- | --- |
| no effect | 3 | .913 / .938 / .939 | .927 / .941 / .942 | 1.13, 1.06 |
| constant .1 | 3 | .926 / .922 / .967 | .934 / .923 / .976 | 1.18, 1.11 |
| constant .15 | 3 | .937 / .918 / .981 | .943 / **.918** / .984 | 1.20, 1.13 |
| no effect | 5 | .897 / .916 / .915 | **.909** / .919 / .920 | 1.17, 1.09 |
| constant .1 | 5 | .923 / .892 / .957 | .929 / **.894** / .967 | 1.17, 1.11 |
| constant .15 | 5 | .930 / .898 / .978 | .938 / **.900** / .984 | 1.14, 1.09 |
| no effect | 10 | .869 / .856 / .855 | **.881 / .886 / .885** | 1.24, 1.17 |
| constant .05 | 10 | .873 / .827 / .894 | **.888 / .855** / .920 | 1.22, 1.14 |
| constant .1 | 10 | .898 / .852 / .938 | **.914 / .867** / .961 | 1.18, 1.11 |
| constant .15 | 10 | .930 / .897 / .970 | .943 / **.911** / .984 | 1.12, 1.07 |
| the study's own law, where this model is wrong | 10 | .903 / .845 / .929 | **.916 / .865** / .949 | 1.20, 1.12 |

- **Package.** Today's interval at constant .1 and 10 folds covers .899 / .852 / .935 over 8,571 public fits, as the pilot does.
- **Label.** With an estimated treatment model, 12 of 12 such fits read `supported` (rows `T24` and `T44.fold_evaluated`), for the value and both contrasts. An estimated mechanism changes nothing: .916 / .876 / .963.
- **How natural.** `y ~ a + w` is the commonest outcome model. The user guide asks for treatment-by-covariate terms, because the rule needs them. It does not say that the interval fails without them.
- **A second case.** The effect is 0 for 60% of units and the model is correct (one hinge term). After the repair: .920 / .933 / .913. So the shortfall fades as the rule gets more coefficients. It is not one odd law.
- **Why.** The mean of the added term is right with no effect (.68 added, .69 needed). But all rows of a fold switch together. When most folds do not treat, the products T_uv T_vu are 0, and those are the samples that miss.

**Severity: blocker,** because section 2b would give the owner, the docs and the registry a false fact. The term itself is not worse than today's interval. The review's fix, a *gated* cell, is wrong: under 2a.4 it would stop a term that helps everywhere.

**Change.**

- Section 2b, third bullet: "What is left is a learner that selects a model, and a learner whose rule has few coefficients. With a main-terms logistic model (`y ~ a + w`), 10 folds and 2,000 rows, the corrected interval covers .88 to .94 for the value and .85 to .91 for the contrast with treating no one, at effects from 0 to .15 on the logit scale. Today it covers .87 to .93 and .83 to .90."
- Section 2b, second bullet: delete "After this repair the interval covers about .93 or more there", or add "for a model with treatment-by-covariate terms".
- Section 0, a new row, and section 2a.3, two input rows: the same numbers.
- Section 5: "S4 to S7: main-terms model, constant .05 and .1, 5 and 10 folds; value, none, all; reported, 8,000 draws. S8: `partially_exceptional` with a correct model; reported. Their numbers go into the limits of every learned-rule row that keeps its label. No cell of this kind gates the term."

## Finding 2: the size of the added term under local effects

**Reproduced** (3 folds, per pair):

| effect | true covariance | mean shipped product | ratio |
| ---: | ---: | ---: | ---: |
| 0 | .092 | .092 | 1.00 |
| .2 | .088 | .098 | 1.12 |
| .5 | .065 | .122 | 1.88 |
| 1 | .024 | .163 | 6.8 |

The ratios are about the same at 5 and 10 folds up to an effect of .5. A ratio overstates the cost: at an effect of 1 and 3 folds the variance needs 5% more and gets 35% more, and the interval is 13% longer.

- **Direction.** For the identity's exact form with equal folds, not centring adds E[m_vu m_uv], which is not negative, and cross terms. In every cell here the total was above the need. The interval contains today's in any case.
- **Section 5 is wrong in one line:** "the identity says that neither can happen", of a low SE ratio and of the bias leg. The identity is about a mean. It does not fix the mean of a square root, and it says nothing about bias.

**Severity: minor.** The claim is too strong and no number is unsafe.

**Change.** Section 2: "The mean of C equals the missing covariance, up to o(1/n), when the rule settles at a limit with m_vu = o(n^-1/2), and when no unit has an effect. For effects of the size of a fold's SE it is larger: 1.1, 1.9 and 6.8 times the pair covariance at .2, .5 and 1 fold SE. There the term is a measured allowance, not an estimate." Section 5: replace "the identity says that neither can happen" with "neither is seen in the pilots".

## Finding 3: the SE ratio

**Right.** The pilot reports the root of a ratio of means and drops SEs of 0. The harness divides the mean SE by the SD of the error and keeps them (`performance.py`). Fresh draws, both forms after the repair:

| cell | draws | the plan's form: value / none / all | the study's form | error |
| --- | ---: | --- | --- | ---: |
| B1 no effect | 4,644 | 1.002 / 1.004 / 1.001 | .989 / .969 / .969 | .011 |
| B2 blip .15 W1 | 3,817 | 1.015 / 1.012 / 1.007 | 1.001 / .981 / .976 | .013 |
| B3 constant .05 | 4,642 | 1.022 / 1.020 / 1.013 | 1.009 / .998 / .961 | .011 |
| B4 no effect, 5 folds | 6,862 | 1.020 / 1.011 / 1.015 | 1.005 / .977 / .981 | .009 |
| P1 the study's law | 4,465 | .999 / 1.013 / .997 | .999 / 1.011 / .995 | .011 |
| P2 20 covariates | 1,425 | 1.032 / 1.006 / 1.025 | 1.030 / 1.002 / 1.021 | .020 |

The lowest gated reading is .961, 2.8 errors above the edge at .93, with the smaller sample of the pilot. At 20,000 draws the error is about .005. So the gate decides, and the plan's reading of it stands.

It would *not* pass where SEs of 0 are common: the main-terms model with no effect reads .74 (none) and .71 (all) at 10 folds, at a coverage of .89. For such a contrast the ratio does not measure calibration.

**Severity: minor.** The study computes its own statistic. Only the plan's forecast used another one.

**Change.** Section 5: "The SE ratio is the harness's: the mean SE over the SD of the error, with SEs of 0 kept. The pilots read .96 to 1.01 in B1 to B4 and P1 in that form. The design test computes it, and its chance to pass, for every gated cell. Reported cells where an SE of 0 is common print the ratio with and without them." `summarize.py` gets the second column.

## Finding 5: containment under MOVER

**Reproduced with `mover_ci`, `implied_correlation` and the range-logit limits of the package:** today -.70243 to -.31378, corrected -.70290 to **-.31587**. A null of -.315 is inside the first and outside the second.

**How large.** Random inputs, one learned value beside a known regime, the library's functions:

| inputs | drawn | one side shorter | largest, share of the length |
| --- | ---: | ---: | ---: |
| means .1 to .9, SE .005 to .03 | 40,000 | 0 | |
| means .1 to .9, SE .01 to .06 | 40,000 | 0 | |
| learned mean .01 to .1, SE up to .4 of the mean | 40,000 | 7% | .6% (median .02%) |

It needs a rare outcome in a small sample. The example has a 1% outcome with an SE as large as the mean.

**Severity: minor.** The claim "no exception" is false, and the exception has no effect on coverage. An envelope with today's interval is not worth its code. The review is also right that containment gives "at least .95", not ".95".

**Change.** Section 2: "The interval contains today's on every symmetric scale. Under MOVER with a rare outcome and a large SE one side can be shorter, by at most .6% of the length in 40,000 random inputs with a mean below .1. The variance never falls. So where today's interval covers at least .95 in the limit, the new one does too." The containment test for MOVER compares the variance, and the limits only for means in .1 to .9. The review's example becomes a test.

## Finding 8: raw and clipped

**Right.** `added` is the raw mean, while the coverage and the SE ratio read the clipped one.

| cell (value) | raw | clipped | mean length |
| --- | ---: | ---: | ---: |
| no effect | .528 | .541 | 1.23 |
| constant .2 | .283 | .293 | 1.13 |
| the study's law | .020 | .037 | 1.018 |
| the same, 20 covariates | .138 | .163 | 1.076 |

"1% to 2% in SE at settled laws" holds with 2 covariates, which is what the registered laws use. At 20 covariates it is 7% to 8%. The table has the length column that shows it.

**Also right:** `two_fold_pilot.py` replaces the outcome model too, so the rows `a`, `e1` to `e8` are not the shipped form that section 0 says they are. The two agree. With the shipped form, BIC at 10 folds reads .898 / .911 / .898 over 3,313 draws, against .890 / .894 / .886 in the plan.

**Severity: minor.** No conclusion moves.

**Change.** Section 0: "`added` is the mean before the clip; the clip adds .01 to .04 of the variance. The rows from `two_fold_pilot.py` refit the outcome model too." The summary at the top: "2% longer where rules are settled (7% to 8% with 20 covariates)". `summary.csv` gets a clipped column.

## Finding 9: the mean over splits

**Right as theory, and the plan says so** ("the covariance between splits is not separated"). The complementary-rule example is correct: the averaged score is that of two fixed arms, and each split's term stays. No learner behaves so. Splits of one sample give similar rules.

Limit, value, a rule with 4 free cells:

| folds, effect | splits | needed | added, clipped | after |
| --- | ---: | ---: | ---: | ---: |
| 10, none | 1; 5; 20 | .68; .75; .76 | .69; .78; .80 | .932; .935; .937 |
| 10, .35 | 1; 5; 20 | .37; .37; .38 | .54; .56; .58 | .945; .952; .952 |
| 3, none | 1; 5; 20 | .38; .41; .42 | .41; .47; .49 | .948; .949; .953 |

The excess with an effect is there with one split as well, so it comes from finding 2, not from the mean. The error of the mean over splits is a few hundredths. Repeats do not cure finding 1: with one coefficient and 10 folds the contrast covers .881, .838 and .832 at 1, 5 and 20 splits.

**Severity: minor.** The wording needs care, and R1 can see the size at no cost.

**Change.** Section 1's table: "corrected by a measured rule, not by the identity: the mean of the splits' terms". Section 5, R1: "the SE ratio is reported beside the coverage". Section 4: the complementary-rule case as a test that pins the known excess.

## Finding 12: critical values

**Few clusters.** 30 clusters, 10 folds, `t` on 20 degrees, value:

| rule | effect | today | after | a fixed rule |
| --- | ---: | ---: | ---: | ---: |
| 4 cells | 0 | .873 | .940 | .951 |
| 4 cells | .35 | .908 | .947 | .952 |
| 1 coefficient | 0 | .877 | .891 | .951 |

With 200 clusters the same rows read .932, .942 and .884. So 30 clusters are not worse than 200, and the old degrees of freedom do no harm.

**Several values.** The plan says that Sidak's value is not below that of any *normal* family. That is true, and it does not claim more. Joint coverage of independent copies with no effect, 10 folds: .92 for two and .91 for five with 4 cells; .86 and .83 with one coefficient. The band inherits the shortfall of each interval and adds a little.

**Severity: minor.** No other critical value is better founded. The band is reached over strata and levels only.

**Change.** Section 3.7: "Sidak's value is exact for a normal limit only. Where rules do not settle, the band is an approximation: about .91 to .92 jointly in a simulation of two and five independent values with no effect." Section 2: "The `t` reference and the skew are those of the curve." Section 5: M2 and M3 report joint coverage. M4 has a second, reported size of 30 clusters.

## Finding 13: the mechanism

**The main point is not a defect.** The plan defines F_v = (P_v - P) D_v(d_v). Given the other folds this has mean 0 for *any* mechanism that is not fitted on fold v: known, truncated, wrong or estimated. So the identity needs no known mechanism. What truncation changes is the drift P D_v - E Y(d_v), which every CV-TMLE has and which condition C4 sets aside. A simulation of the review's case (residual scaled by .4) gives E[F_0 F_1] - E[T_01 T_10] = .000007 with error .000008, against a covariance of .000656. The plan's phrase "with g known" is what misled the review.

**Where truncation bites, the added term is not the cause.** Mechanism from .006 to .93, truncated at .025, no effect:

| estimate | today | after |
| --- | ---: | ---: |
| the known regime "treat everyone", no rule learned | .861 | |
| value / none / all | .830 / .804 / .797 | .886 / .877 / .869 |

The regime without a learned rule already misses. That is weak overlap, not this row.

- **Estimated mechanism, correct model:** .939 / .935 / .942 after, with .52 needed and .55 added. The same as with a known one.
- **Level-specific mechanism:** the same argument holds. M3 covers it.
- **Weights:** a ratio inside a fold. The plan says so already.
- **Convergence in probability is not enough** for the kept outcome model: right. It needs mean-square convergence. The review of rev 2 used that, and the plan's text dropped it.
- **A partly exceptional law:** a real gap. See the second case under finding 1.

**Severity: minor.**

**Change.** Section 2: "Given everything outside fold v, F_v has mean 0 for any mechanism and outcome model fitted outside fold v, truncated or not. A known mechanism is needed only for E D_v(d_v) = E Y(d_v). Otherwise the difference is the drift that C4 sets aside, and C does not cover it." And "as soon as Q_v and Q_uv converge *in mean square* to one limit". The text on "an estimated g, whose own dependence between folds is not in T" stays.

---

## Does the term always improve on today's interval?

**Coverage: yes or no change, in every cell.** The gain is .00 to .11. It is smallest (.000 to .004) for the main-terms contrast with none at 3 and 5 folds and an effect near one fold SE.

**Length: it can cost without a gain.** There the interval is 9% to 13% longer for less than .003 of coverage. At constant .2 with interactions the contrast with all is 1.6 times longer (ratio of mean lengths; the plan's 2.3 is the mean of ratios). For boosting on the study's law it is 1.20 times longer (.931 to .955).

**Calibration: it can get worse.** At 3 folds, constant .2 and the main-terms model, the value's SE ratio goes from .99 to 1.18, and the contrast with none from 1.00 to 1.12 while it covers .923. The mean is then too large, and the width still sits in the wrong samples.

So: ship the term. Do not call it an estimate of the missing part outside settled rules and the null.

## Is there a simple alternative that holds in finding 1's case?

**Yes, at a price: V^-2 times the sum of T_vu squared, in place of the products.** It needs the same refits, is never negative and needs no clip. For the identity's exact form its mean is at least the missing covariance at every law and for every learner (2ab is at most a² + b²), and not centring only adds to it. That is a bound on a mean, not a proof of coverage.

| cell | today | the plan: coverage, length | squares: coverage, length |
| --- | --- | --- | --- |
| main terms, all cells above, lowest of value and contrasts | .827 | .855 | **.958** |
| main terms, no effect, 10 folds, value | .869 | .881, 1.24 | .962, 1.61 |
| BIC, constant .2, 10 folds, lowest | .839 | .898 | **.959** |
| interactions, no effect, value | .891 | .940, 1.23 | .981, 1.68 |
| the study's law, value | .947 | .951, 1.02 | .980, **1.20** |
| the same, 20 covariates, value | .933 | .947, 1.08 | .992, **1.49** |
| boosting, the study's law | .931 | .955, 1.20 | .992, **1.65** |

It covers every case tried, also the model-selecting learner. But it makes settled fits 17% to 65% longer, and it is the plan's own negative control N2. **Not recommended as the default.** Half the squares (or the plan's term, whichever is larger) kept about .94 or more in every cell, at 1.10 on the study's law and 1.39 for boosting. It has no derivation, and the factor would be fitted to these laws. More splits, the true covariance (.91 at 10 folds) and more clusters do not solve finding 1.

If the owner wants an interval that holds for every learner, the squares are the candidate to plan. It would be an option, not a change of the default.

## What to ask the owner

The present question rests on a fact that is no longer true: that only a learner that selects a model still misses. Ask again with this text:

> After the repair the interval covers about .94 when the outcome model lets the effect vary with the covariates. With a plain main-terms model (`y ~ a + w`) and a small effect at 5 or 10 folds it still covers only .88 to .94 for the value (today .87 to .93) and .85 to .92 for the contrast with treating no one (today .83 to .92). A model that BIC selects gives about .90. Should cross-fitted fits (a) stay `supported`, with these numbers in the limits and the user guide, (b) read `experimental` at every fit, or (c) stay `supported` with a wider allowance that covered .95 or more in every case tried, but makes the interval 20% longer on the study's law and up to 65% longer with boosting?

(b) follows if `supported` must hold for every learner, as the plan's own table says. A label that reads the learner is not offered, because the nuisance standard forbids it.

## Not checked

Package fits with the term (no code exists); the blip, classification and EP learners; weights, strata and levels in finite samples; joint coverage with one shared rule; the squares through MOVER. The boosting rows have about 800 draws each. No registered study and no test suite was run.

---

## Part 2: library, study gates and readers

Reviewed: [plan.md](plan.md) rev 4, unchanged since `e36fa74f`. Review: [independent-plan-review.md](independent-plan-review.md). This part takes findings 4, 6, 7, 10, 11, 14, 15 and 16 and the review's list of standard-error readers. Checked against cleverly-tmle `102bf605`. No library code of the row exists.

**No blocker. Four majors, each a change of one to three sentences. Four minors.** The method does not change. The two that matter most are 10 and 14: a fit that runs today would stop with an error, because one of its new pair fits fails.

| # | finding | verdict | reviewer | here | known before |
| --- | --- | --- | --- | --- | --- |
| 10 | a failed pair in one split stops the fit | confirmed: `RuntimeError` in the package | major | **major** | partly: the unfittable pair is known, repeats are not |
| 14 | preflight, cost and random streams of pair fits | partly confirmed: the preflight is a real gap; cost and streams are small | major | **major** (preflight only) | partly: arms and outcome classes are checked, and the fits are counted |
| 7 | study gates pass a wrong result | partly confirmed: too wide an interval passes in 12 cells; a missing term does not | blocker | **major**, study only | partly: the first review asked for one outcome per leg |
| 4 | the stacked report weights the folds by mass, not by rows | confirmed; the average effect is small | blocker | **major**, one line | no |
| 6 | SE 0 does not identify a copied rule | partly confirmed: one construction site is missing, the rest is wording | blocker | minor | mostly: finding 8, section 1, and the review of rev 3 |
| 11 | frozen replay and folds need provenance | partly confirmed: the record must hold its folds; the rest is covered | major | minor | mostly: the reviews of rev 2 and rev 3 |
| 15 | readers of the curve's SE are missing | partly confirmed: one of the eight can print a second number, three more need a word | minor | minor | mostly |
| 16 | the pass chances need their assumptions | partly confirmed: the arithmetic is right, one design budget cannot be met | minor | minor, study only | partly |

## How it was checked

Fits ran through the public estimator with a logistic outcome model and a known mechanism. Pair rules were refitted outside the package on the fit's own folds, and T was computed from the fit's stored nuisances as section 2 defines it. The study numbers use fresh draws of the plan's `shipped_pilot.py`: 6,300 to 24,500 a cell, 2,700 at P2. No registered study was run.

---

## 4. The stacked report weights folds by mass

**Confirmed.** `LearnedRuleSplit.fold_weights` gives W_v/W for the stacked report. In a weighted fit (1,000 rows, 10 folds) the weights ran from .075 to .126, and their sum with the fold values gave the estimate, .496428. Sections 1, 2 and 3 say n_v/n.

**It also holds without weights.** A stratum's stacked value is a mean over the stratum's rows, so its fold weight is its own count in the fold. In one fit a stratum had 12, 9, 9, 10 and 13 rows by fold. Its estimate, .474325, is the mean with those weights. n_v/n gives .473068. So each stratum has weights of its own, and the marginal cannot be formed from the strata's T with one set of fold weights.

**Size.** The review's factor of 11 needs one active pair.

| stacked fits | spread of fold mass (CV) | C, plan over correct, clipped | SE, plan over correct |
| --- | ---: | ---: | --- |
| log-normal weights, 10 folds, 40 fits | .12 | .95 | |
| 3% of rows with weight 20, 5 folds, 40 fits | .12 | .99 | median 1.00, .95 to 1.06 |
| a stratum of 6% of 1,000 rows, 10 folds, 60 fits | .36 | 1.09 | median 1.00, .92 to 1.13 |

**Severity: major.** The formula is wrong and the planned hand-computed test would pin it. The error averages out, so no coverage claim changes. M6 has equal folds and no weights and cannot see it.

**Change.** In section 2: "Stacked report: the fold weight is the fold's share of the weight mass of the rows that the estimate reads (W_v/W, and the stratum's own share for a stratum), not n_v/n. The record stores T already multiplied by its fold weight, for every report, so C is the sum of the stored products and the strata marginal stays linear." In section 4, row "the term": "a stacked weighted fit with unequal fold masses, and a stratum with unequal counts by fold; mutation: n_v/n".

## 6. SE 0 and copied rules

**What is right.** Section 3.6 decides SE 0 in `smooth_contrast` and the ratio builder. `ate_learned_rule` passes neither: it is built by `_learned_column_contrasts`. In fits of 500 rows with the comparator "all", `smooth_contrast` was called 0 times. In one where the rule copies the comparator in every row, a pair rule differed and C was 1.6 times the value's variance:

| contrast | variance today | interval today | with C kept |
| --- | ---: | --- | --- |
| `ate_learned_rule`, fold-evaluated | 0 | [0, 0], no p-value | -.080 to .080 |
| `ate_learned_rule`, stacked | 0 | -.005 to .005, p = 1 | -.080 to .080 |
| `contrast()` | 2e-36 | -.005 to .005, p = 1 | dropped by the 1e-12 test |

Section 2 states the right rule and section 4 tests both native reports, so the test would fail before a merge. Only the list of sites is short.

**What is overrated.**

- *Unseen disagreement.* Known: finding 8 and section 1. In fresh draws the true contrast was not exactly 0 in 2% to 5% of the SE 0 samples at three laws. The largest value was .00018 (constant .2 against all, 13,045 draws), not the .0001 that the plan names.
- *Rules that differ on rows with equal curves.* I built the natural case: a tree and a subgroup where the outcome never occurs. The rule differed from "all" on 405 of 800 rows. The contrast's variance was 2e-6 of the value's, far above 1e-12, because predictions are kept off 0 and targeting moves the arms apart. Such a contrast keeps its term.
- *Tiny weights.* At 2,000 rows a row must weigh about 1/20,000 of the others to fall below the bound. The number is then right and only the note is wrong.
- *MOVER is not a point at SE 0.* Section 3.6 says so already.

**Severity: minor.**

**Change.** In 3.6: "The same test runs where `_learned_column_contrasts` output gets its record (the fold average and the stacked report). The note is printed only when the stored arm codes of the rule and the comparator are equal on every row the estimate reads, and it says 'on every row of this fit'." In finding 8 write ".0002" for ".0001".

## 7. The study's gates, cell by cell

Coverage and SE ratio of a fit with a wrong term, by the study's own statistic (mean SE over the SD of the error):

| cell, value | shipped | no term | half the term | three times | V^-1 for V^-2 |
| --- | --- | --- | --- | --- | --- |
| B1 | .938, .99 | .888, .81 | .920, .91 | .964, 1.26 | .978, 1.90 |
| B4 (5 folds) | .943, 1.00 | .902, .85 | .929, .93 | .964, 1.24 | .970, 1.42 |
| B5 (n = 500) | .937, .99 | .886, .81 | .920, .91 | .963, 1.26 | .977, 1.88 |
| P1 | .954, 1.01 | .949, .99 | .951, 1.00 | .960, 1.05 | .969, 1.15 |

The contrasts are lower without the term (.831 to .880 at B1 to B5) and .933 to .946 with it. Their shipped ratios are .964 to 1.000.

| cell | what can pass on a broken implementation | worth adding |
| --- | --- | --- |
| P1 | a missing term, as it must: nothing is missing there. A term three times too large is close to passing | nothing |
| P2 | too large a term: three times gives .968 against all, ratio 1.15 | the SE-ratio band. The shipped ratio is 1.02 to 1.03 |
| B1 to B4 | nothing that matters. Floor and ratio catch every column above | nothing |
| B5 | every too-wide SE | the SE-ratio band |
| L1, L2, E1 | every too-wide SE. A missing term is caught: .878 at L1 and .901 at E1 today | the SE-ratio band |
| M1 to M5, M7 | every too-wide SE; and a contrast without the term, because contrasts are "reported" with no rule | the SE-ratio band, and the contrast rule below |
| M6 | the same, and wrong fold weights (finding 4) | the same. Leave fold weights to the unit test |
| R1 | too wide an SE. The known excess is 2% to 3% of the SE (ratios 1.02 and 1.03 in the pilots) | the SE-ratio band |
| S1 to S3 | reported only, by design | nothing |
| N1, N2 | they speak for B1 only. The floor is itself the control for a missing term elsewhere: at .917, the best value I know without the term (clusters), it passes with chance .0002 | nothing |

**The review is wrong on three points.** A missing term cannot pass in any small-effect cell, so paired controls per cell are not needed. A red `contrast()` keeps `experimental`, which is its label today (seen in the fits), so nothing is claimed. The .927 line only starts a diagnosis; the floor stays.

**The contradiction is real but small.** Section 2a.4 says that the term does not ship and points to the second option of 2b, whose text says "The repair ships all the same". Only the label was meant.

**Severity: major, study only.** A standard error twice too large would keep `supported` in 12 cells (B5, L1, L2, E1, M1 to M7, R1). The ratio comes from the same draws, so the gate costs no fit. For the correct implementation it stays inside .93 to 1.07 in every cell I could run.

**Change.** In section 5: "Every gated cell also reads the SE ratio, band .93 to 1.07, for the value. In M1 to M7 and R1 the contrasts with none and all have one rule: a contrast whose 99% coverage interval lies wholly below .92 takes the composition's row." That rule fires on a contrast at .88 or below with chance 1.000 at 8,000 draws and never at .93. In 2a.4: "The fallback is today's interval, without the term, and `experimental` at every fit, whichever option of 2b the owner picked." The laws, learners and settings of M1 to M7, L2 and E1 are fixed in the declaration, before the design test.

## 10. A pair that fails in one split

**Confirmed.** `mean_over_splits` raises when the splits' support records differ. Given two splits that differ only there, the package answers: "RuntimeError: ... has different inference statuses or support records across the splits ... This is a defect in cleverly, not in the data".

**How often.** 400 rows, 5 splits, known mechanism, 12 samples a line. Every one of these fits runs today.

| folds, treated rows | a pair without the arm in some splits only |
| --- | ---: |
| 3, 4 | 11 of 12 |
| 3, 8 | 5 of 12 |
| 5, 6 | 2 of 12 |
| 5, 12 and 10, 12 | 0 of 12 |

So for an arm it needs about ten rows or fewer. The other failures in finding 14 come earlier. A plan of "one split has the term, another has not" also has no defined C.

A level of an intermediate has a result of its own, so one bad level does not stop the others. The point that feasibility reads the sample is true and is already in 2b ("These read `experimental` in any case"). No separate coverage by fallback status is needed.

**Severity: major.** A legitimate fit that runs today would crash.

**Change.** In 2a.2, row "empty cells", and 3.12: "The fallback is for the whole result: if one pair of one split cannot be fitted, no estimate of that result, in any split, stratum, contrast or stored report, gets a term, and all read `no_fold_covariance`. Test: three splits, one with an unfittable pair."

## 11. Frozen replay and folds

| point | verdict |
| --- | --- |
| the record cannot show that two terms use the same folds | **confirmed.** `FoldTransfer` as listed in 3.3 holds T, weights and a variance. Today `estimate_covariance` and `smooth_contrast` accept two fits of the same data with seeds 1 and 2 without a word. 2a.2 promises a refusal that has nothing to read |
| `fold_rules=True` on other folds refuses, and the plan promises a fallback | confirmed as wording. The package refuses ("this refit's folds are none of them"). The refusal is right and stays. The plan's row is true for a default freeze only |
| repeats | not a defect. A default freeze of a repeated fit refuses today. With `fold_rules=True` the replay of 3 splits returned the fit's estimate and SE |
| a default freeze replayed with `repeats=3` | no split had the fit's folds, so no term at all. A mixed case falls under finding 10 |
| changed nuisances on the same folds | covered. 3.3 builds T from the replay's nuisances, and 2a.2 says the same of a retarget. The fold rules and the pair rules are the stored ones |
| levels | covered: a replay at another level refuses (`frozen_level_refusal`) |
| row order | covered: the source fingerprint refuses |

**Severity: minor.**

**Change.** In 3.3: "`FoldTransfer` also holds each split's fold assignment, the same arrays as `pair_folds`. The joint covariance and every contrast compare them and refuse on a difference. Test: two fits with equal fold sizes and different seeds." In section 1: "a default freeze replayed on other folds"; "a freeze with `fold_rules=True` keeps today's refusal".

## 14. Pair fits: preflight, cost, random streams

**Preflight: confirmed, major.** The plan checks arms and outcome classes first and says that otherwise "a pair model fails as a fold model does", which stops the fit. For the EP rule that is easy to reach. A two-level modifier with a rare level, 800 rows, known mechanism:

| folds, rows in the rare level | runs today | of these, a pair raises |
| --- | ---: | ---: |
| 3, 15 | 7 of 12 | 7 |
| 5, 15 | 11 of 12 | 5 |
| 5, 25 | 12 of 12 | 1 |
| 10, 15 | 7 of 8 | 4 |
| 10, 25 | 8 of 8 | 0 |

The other fits refuse today. The pair fits here used one fixed inner seed. The error is a `DataError`, "the information matrix is numerically singular", raised inside the curve fit. All arms and classes are present, so the planned check passes. Extending the preflight to every stage cannot foresee it. Catching it can.

**Cost: covered, with one number to add.** The count V(V - 1)/2 and the factor 5.5 are right, and 3.10 counts the fits. Counted learner fits with a known mechanism:

| learner, folds | today | pair fits add |
| --- | ---: | ---: |
| plug-in, 10 | 10 | 45 |
| blip, 10 | 70 | 270 |
| EP with the size chosen, 5 | 155 | 300 |
| EP with the size chosen, 10 | 310 | 1,350 |

With an estimated mechanism the inner cross-fits also fit the treatment model.

**Random streams: mostly not a defect.** The outcome learner takes the split's seed in every fold, on a clone, and keeps an explicit seed (`resolve_learner`, `seed_unset`). Pair fits through the same path do the same, so the plug-in rule needs no pair seed. 2a.2 says that every pair has one, and 3.1 says it for rule learners only. One trap: numpy pads a seed sequence with zeros, so `SeedSequence([s, u, 0])` is the stream of fold u's own rule. I checked that they are equal. With u < v it cannot occur.

**`benchmark`: confirmed, small.** For the optimal value it learns the rule again (`_learned_rule_refit`, `_short_optimal_estimator`). Section 1 says that it replays a frozen rule. 2a.2 has the right general rule (point readers pass `fold_covariance=False`). The `drift` check of `learner_assessment` is another reader of points only: it plans up to 80 refits of a learned-rule fit, each with its pair fits. The `swaps` check compares SEs and must keep the term.

**Change.** In 3.1: "A `DataError` or `CapabilityError` raised by a pair fit, at any inner stage, is caught and is an unfittable pair: the fallback of 2a.2 with a warning that gives the pair and the message. Any other exception propagates." In 2a.2: "Rule learners take the seed of (split, u, v) with u < v. The outcome learner keeps the split's seed, as in the fold fits." In section 1: "`benchmark` of an optimal value and the `drift` check learn the rule again and pass `fold_covariance=False`." In section 4: "equal pair rules with one and two workers; an EP rule with a rare level keeps the fit."

## 15. Readers of the curve's SE

**Partly confirmed, minor.** Of the listed readers, four are covered by the plan's text or by a planned test, two cannot matter, and two need a sentence.

| reader | covered by the plan? | what breaks if it stays as it is |
| --- | --- | --- |
| `validation/score.py:631`, the finite filter | by the test "same numbers", not by line | nothing: the curve's SE is finite whenever the reported one is. It is one expression with 629 |
| `validation/score.py:797`, the printed SE of an estimand row | by that test, not by line | the row prints one SE and a threshold from another |
| `validation/score.py:935`, the same under a declared stopping rule | by that test only if it includes such a fit | the row prints the reported SE beside a residual in curve SEs |
| `estimators/_point_summary.py:947,951`, the summary's stopping note | **no** | two numbers for one remainder. With the remainder at .02 curve SEs and the added part at .53 of the variance, the same sentence reads "worth 0.0162 standard errors" in the summary and .02 in `score_check`. Stacked learned-rule fits do accept `stopping="scaled_var"` |
| `validation/drtmle.py:990,992` | not named | nothing: `DRTMLE` refuses a learned rule, and `score_check` passes its own scale |
| `inference/multiplier.py:1414-1434`, the critical value's SE | yes, 3.7: Sidak's value replaces it | with multiplier draws and the full SE the critical value would be too small. The Sidak branch must come first in all three paths: one draw, replicates, repeats |
| `bootstrap_stability` | yes, section 1 (`frozen_rules_in_place`, no term), and the review of rev 3 checked it; not named in 3.9 or 6 | nothing: the refit holds a frozen rule without pair rules, so its SE is the curve's |
| `bootstrap_measurement_error` | the same | the same |

I agree with the review that `repeat_spread` keeps the reported SE.

**Change.** In 3.9: "Also `score.py:631`, `:797` and `:935`. The summary's stopping note (`_point_summary.py:947`) calls `residual_se` in place of its own division, so the summary and `score_check` print one number. The two refutation bootstraps hold the rules and need no change; one test asserts that their refit SEs carry no term." In section 4, row "tolerances", add "and under a declared stopping rule, with the summary's note".

## 16. The pass chances

**The arithmetic is right.** I get the same required counts (3,724, 7,423, 11,117 and 18,499) and the same chances as the review and the plan. With the pilot's error averaged in: .9322 over 64,448 draws gives above .999 at 20,000 draws, and .9319 with error .0026 gives .986.

**One budget cannot be met as written.** The plan sizes all cells so that the misses sum to at most .10. The pilot's own error sets a limit that more study draws do not remove:

| pilot reading, pilot fits | 8,000 draws | 20,000 | 80,000 |
| --- | ---: | ---: | ---: |
| .935, 4,000 | .933 | .990 | .999 |
| .935, 1,500 (E1) | .850 | .936 | .974 |
| .927, 4,000 | .439 | .679 | .859 |

E1 at .935 would miss with chance .15 at its planned 8,000 draws, more than the whole budget. At 20,000 draws, at 18 s a fit, it would still use .064 of the .10.

**Severity: minor, study only.** It delays a study and cannot ship a wrong number.

**Change.** In section 5: "The .10 covers every gated reading, coverage and SE ratio, each with its pilot error averaged in, and the declaration lists them. A cell whose pilot cannot reach its share gets more pilot fits. If that is too dear, it is reported and its row waits." E1 is the likely case.

---

## What must change before code

1. Findings 10 and 14: a pair that cannot be fitted, for any reason found at any stage, gives one fallback for the whole result.
2. Finding 4: fold weights by mass, stored inside T.
3. Findings 6, 11 and 15: the native contrast site, the folds in the record, and the summary's note. One sentence each.

Before the study is declared, not before code: findings 7 and 16.

## Not checked

The EP rule's coverage with the term, composition cells with the term, and the SE ratio of L1, L2, E1, M1 to M7 and R1 by the study's statistic. No code exists for them. The SE ratios quoted for R1 are the plan's own pilot statistic. The band and `contrast()` claims for two learned values belong to the other part.
