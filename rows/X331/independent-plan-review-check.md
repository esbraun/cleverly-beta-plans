# X331: check of the independent plan review

Reviewed: [plan.md](plan.md) rev 4. Review: [independent-plan-review.md](independent-plan-review.md). Two sessions that did not write the plan checked its eleven findings, one the statistics and one the library.

**No blocker. Two majors, 1 and 10, to close before any library code. Both are about the label. The interval extension stands.**

| # | finding | reviewer | severity here |
| --- | --- | --- | --- |
| 1 | the label's conditions select intervals that miss, and the planned limits of .82 and .78 are not lower limits | blocker | **major** |
| 10 | no gate can show that the label choice is wrong, and some gates have no stated outcome | major | **major** |
| 2 | the p-value and the interval can disagree under MOVER | blocker | minor |
| 3 | a contrast of a repeated fit reads the mean of the draws, not the median | blocker | minor |
| 4 | the regret estimate assumes a stability that the plan does not state | major | minor |
| 5 | two sentences on U and on exceptional laws are wrong | major | minor |
| 6 | units, zero standard errors and clipping | major | minor |
| 7 | a direct retarget escapes the label | major | minor |
| 8 | the natural-course contrast and exact ratio tests are missing | major | minor |
| 9 | the pilots overstate the evidence | major | nit |
| 11 | the pilot screen is not the full label | minor | nit |

**The label (question C).** The check recommends `experimental` at every fit that gets the extension, with U and the allowance printed. The plan's label is the alternative if `supported` means "a study passed in this setup, and the limits name where it fails". That is a question of what the label promises, so the project owner decides it. `T57.in_sample` needs a decision with it, because it would stay `supported` with an interval that covers less.

---

## Part 1. Findings 1, 4, 5, 9, 10 and 11, and questions A to C

Checked: plan rev 4 and the review of it, against cleverly-tmle `8edc2e2b`. No library code of the row exists. Findings 2, 3, 6, 7 and 8 are checked elsewhere. **SE** is the reported standard error. **Labelled** means that a fit meets the plan's three conditions (U at most .35, allowance at most .8 SE, at least 5 folds). **None** and **all** are the contrasts with treating no one and everyone.

| # | finding | verdict | reviewer | here | known before |
| --- | --- | --- | --- | --- | --- |
| 1 | the label can select intervals that miss | confirmed, with real folds and at worse values than the plan states. The extreme cases label under 3% of fits, and today's label is far worse there | blocker | major | partly: plan finding 9 and section 2a.4 have the effect for one learner. The learner that selects is new, and it breaks the numbers planned for the limits |
| 4 | the regret estimate assumes a stability that the plan does not state | partly confirmed: every number is right, but the noise in the spread adds no bias on average | major | minor | partly: the row-by-row bias is in section 2, the low estimates in 2a.3. Learners that select are not |
| 5 | C3f, C7 and C8 do not give the claimed behaviour of U and the allowance | confirmed: two sentences are wrong. The validity argument survives | major | minor | no |
| 9 | the pilots overstate the evidence | not a defect for the endpoints; partly confirmed for the family probability | major | nit | partly: small C pilots, and the design test that enlarges them, are in the plan |
| 10 | the stopping rule accepts the known failure, and outcomes conflict | confirmed: no gate can show that the label choice is wrong. Most of the conflicts are gaps in the text | major | major | partly: the plan calls it "a choice, not a test" |
| 11 | the pilot screen is not the full label | partly confirmed: no number is affected | minor | nit | no |

**Recommendation on C: ship the extension, and let every fit that gets it read `experimental`.** Print U and the allowance as diagnostics. This closes findings 1 and 10. It is a judgement and not a proof: the case for the plan's label is stronger than the review says (see C).

**May it go to implementation?** The extension may, on these findings. The label may not go as written. If the owner keeps it, the limits need other numbers and the study needs a gate on them.

### What must be closed before code starts

1. Section 2a.4: decide C. The present text rests on limits of .82 and .78 that are not lower limits.
2. Section 5: the gates and outcomes that follow from that decision, one for each cell, the primary included.
3. Section 2: the two wrong sentences on U and on exceptional laws (finding 5), and the assumptions of the estimate (finding 4).
4. Section 1: what happens to `T57.in_sample`, which would otherwise stay `supported` beside better intervals that do not.

### How it was checked

A numpy copy of the fold-evaluated fit with the package's own range-logit interval for the value. It equals the package on three fits of each selecting learner to 1e-9, and on three fits with 20 covariates to within .01 SE for the value and .06 SE for a contrast (cause not traced). 53 cells were run, with 3,900 to 64,000 draws each, and five cells through the package itself (14,514 fits). n is 2,000 with 2 covariates unless stated. Effects are on the logit scale: a constant .1 is a risk difference of about .025. The Monte Carlo error of a labelled coverage is .003 to .01 where the label is common and up to .05 where it is under 1%.

### Finding 1: the label selects misses

**Does the library admit such a learner? Yes.** The optimal value and both contrasts of a pretest fit and of a BIC fit read `supported` today in every package fit. The limits of `T46` say that its key "sees neither the learner, the law nor n". Only `T57.in_sample` reads the learner's family. The nuisance standard also forbids a label that reads it.

**The review's learner**, five folds, known mechanism g, constant effect:

| g | effect | today, all: value / none | labelled share | labelled: value / none | labelled and missing |
| ---: | ---: | --- | ---: | --- | ---: |
| .5 | .01 | .940 / .875 | .004 | .51 / .00 | .002 / .004 |
| .2 | .01 | .941 / .886 | .004 | .13 / .00 | .003 / .004 |
| .1 | .01 | .941 / .871 | .003 | .02 / .00 | .003 / .004 |
| .5 | .1 | .694 / .464 | .043 | .755 / .475 | .011 / .022 |
| .2 | .1 | .556 / .488 | .028 | .487 / .255 | .014 / .021 |
| .1 | .1 | .502 / .580 | .017 | .273 / .104 | .012 / .015 |
| .5 | .2 | .469 / .542 | .265 | .914 / .903 | .023 / .026 |
| .2 | .2 | .298 / .497 | .144 | .848 / .830 | .022 / .025 |
| .1 | .2 | .205 / .459 | .070 | .676 / .622 | .023 / .027 |
| .5 | .4 | .900 / .910 | .932 | .962 / .973 | .035 / .025 |
| .1 | .4 | .539 / .629 | .426 | .940 / .932 | .026 / .029 |

The contrast columns leave out draws whose contrast has SE 0 (see below). The review's bounds of .71, .47 and .32 hold and are generous: the true values are .51, .13 and .02. At this effect one fit in 250 is labelled. The same learner is why some label is needed: today all these fits read `supported`, down to a coverage of .2. The package confirms the g = .2, effect .2 row: value .290 today, .349 extended, .856 labelled (share .138).

**Learners that people use.** Selection by BIC or AIC among no treatment, a main effect and an interaction; and the correct model with main terms and products.

| learner | law | today, all: value / none | extended, all | labelled share | labelled: value / none | labelled and missing |
| --- | --- | --- | --- | ---: | --- | ---: |
| correct model | no effect | .888 / .844 | .909 / .896 | .17 | **.802 / .794** | .034 / .031 |
| | constant .05 | .873 / .811 | .903 / .842 | .21 | .888 / .866 | .023 / .027 |
| | .05 W1 | .887 / .814 | .911 / .879 | .19 | .861 / .843 | .026 / .027 |
| | constant .1 | .867 / .829 | .899 / .860 | .31 | .930 / .913 | .022 / .027 |
| | .1 W1 | .880 / .802 | .910 / .857 | .21 | .892 / .883 | .022 / .022 |
| | constant .2 | .881 / .863 | .911 / .889 | .65 | .962 / .960 | .025 / .026 |
| | .3 W1 | .895 / .846 | .925 / .880 | .48 | .958 / .943 | .020 / .027 |
| | study's law | .944 / .944 | .954 / .952 | 1.00 | .954 / .953 | .047 / .048 |
| | study's law, 20 covariates | .852 / .852 | .948 / .943 | .78 | .978 / .976 | .017 / .019 |
| AIC | constant .05 | .842 / .517 | .879 / .623 | .08 | .821 / .693 | .015 / .023 |
| | constant .2 | .695 / .721 | .739 / .750 | .51 | .957 / .951 | .022 / .025 |
| BIC | constant .1 | .655 / .318 | .666 / .428 | .01 | **.52 / .05** | .005 / .010 |
| | constant .2 | .280 / .418 | .316 / .487 | .12 | .857 / **.772** | .017 / .027 |
| | constant .3 | .504 / .634 | .557 / .683 | .45 | .945 / .940 | .025 / .027 |

- **Worst labelled coverage by how common the label is.** Among cells where at least 30% of fits are labelled, .913. At 20%, .866. At 10%, .772. At 5%, .622. Below that it has no floor.
- **Worst labelled miss share.** .055 of all fits (the contrast with everyone on the study's law, where every fit is labelled). Where fewer than 95% of fits are labelled it is at most .040.
- **More rows do not help.** At 8,000 rows with the effect halved, .025 W1, the labelled value covers .869 and the contrast .846, the same as at 2,000 rows.
- **The misses are on the low side.** All but 2 of 1,395 labelled misses of the value in three cells have the target below the lower end. The extension moves the other end.

**Severity: major, not blocker.** The extension is untouched and in every cell fewer fits read `supported` and miss than today. But the limits would tell users that coverage can fall "to about .82" and "about .78", and a common selection rule gives .77 at a labelled share of .12 and .05 at .01.

**A related defect that exists today.** When every fold's rule treats no one, the contrast with none is 0 with SE 0, and the package reports the interval [0, 0] as `supported`. It misses whenever there is an effect. This was 43% of the package's pretest fits at g = .2, effect .2, and .8% of its correct-model fits at .05 W1. In that case U is 1, so the plan's label would catch it. An `experimental` label on every fit catches it too. The interval [0, 0] stays, and needs a decision with finding 6.

**Smallest change.** Decide C. If the label stays, replace .82 and .78 by the list above, and say that the number has no floor.

### Finding 4: the regret estimate

**The numbers are right.** I reproduced seven of the ten lines of the review's table to within .0002, and its five-prediction example.

**The inference from them is not.** The review says that noise in the spread cannot be presumed to wash out. For the mean it does. Integrated over a flat blip density, the expected allowance is E[s^2]/2, and the jackknife makes E[s^2] equal to the variance of one fold's blip. A numerical check gives allowance over regret of 1.001 at 2, 5 and 10 folds. For a constant effect of one spread the noise matters only with few folds: .103 with a fixed spread, .101 at 10 folds, .098 at 5 and .086 at 2, where the regret is .159. The plan already calls 2 to 4 folds `experimental`.

**What does matter, and is not in the plan: learners that select.** Their folds agree with each other, so the spread is small when the regret is large.

| learner, constant effect | regret, SE | allowance, SE | extended, all fits |
| --- | ---: | ---: | ---: |
| BIC .1 | 1.51 | .05 | .666 |
| BIC .2 | 2.33 | .20 | .316 |
| AIC .1 | .99 | .22 | .778 |
| main effect only, .1 | .23 | .15 | .870 |

At a fixed effect these learners meet C3f, C7 and C8.

**Severity: minor.** Validity does not use the calibration, and the plan states most of the shortfalls. The sentence for users must not say that the interval "allows for the gap" without this limit.

**Smallest change.** In section 2, name the assumptions: balanced folds, and a learner whose estimate is close to an average over rows. Add the selecting learner to the table of 2a.3 and to the limits. Replace "the spread then grows" for unconverged fits by "the spread need not grow". Add two deterministic tests: fold blips .01, .01, .01, .01, .21 (allowance .0195, U .780) and equal wrong blips (allowance 0, U 0).

### Finding 5: what the theory conditions give

| sentence of section 2 | state |
| --- | --- |
| "Conditions C3 and C7 send it [U] to 0" | wrong. They bound the rules and not the blip estimates. With the five positive blips above every rule is optimal and U stays at .78. It also needs s to vanish against the size of the blip on nearly every row |
| "At an exceptional law sqrt(n) R_hat does not vanish" | wrong as a general statement. A learner that drops the treatment gives exactly 0. The same section says so two paragraphs earlier |
| "No asymptotic cost under the conditions" | incomplete. "Parametric or fast enough learner" carries the claim, not C7 and C8. It also needs convergence on the rows used for training |
| "Validity needs nothing about R_hat" | **survives.** It uses only that the allowance is not negative. No draw of the 53 cells was covered by today's interval and missed by the extended one |

Two limits belong beside the containment argument. It gives asymptotic coverage only where the old interval has it, so it says nothing at an effect of the order of one SE. And it holds within the target's range once the ends are clipped.

**Severity: minor.** No formula, limit or gate rests on the two sentences.

**Smallest change.** "U tends to 0 when, in addition, the fold blips converge fast enough that s_i / |b(W_i)| tends to 0 for almost every row." "At an exceptional law sqrt(n) R_hat need not vanish."

### Finding 9: the endpoints and the pass probability

**The endpoints do not matter.** Package fits, with the plan's allowance added to the package's own ends:

| cell | fits | today, value: package / symmetric | extended, value: package / symmetric | labelled: package / symmetric | share |
| --- | ---: | --- | --- | --- | ---: |
| study's law, 2 covariates | 4,961 | .9440 / .9444 | .9548 / .9550 | .9548 / .9550 | 1.00 |
| study's law, 20 covariates | 933 | .8596 / .8596 | .9593 / .9593 | .9832 / .9832 | .77 |
| .05 W1, 2 covariates | 2,276 | .8853 / .8849 | .9178 / .9174 | .8582 / .8557 | .18 |
| study's law, n = 500, 10 covariates | 2,370 | .8599 / .8603 | .9338 / .9342 | .9653 / .9623 | .28 |
| pretest, g = .2, effect .2 | 3,974 | .2904 / .2914 | .3488 / .3493 | .8558 / .8485 | .14 |

The two values of today's interval disagree on at most .4% of draws. The contrasts use the identity scale in every package fit, because the fold average carries no arm components. So MOVER is not reached there, and the pilots' contrast interval is the package's. The package also confirms the contrasts at .05 W1: .857 (none) and .840 (all) among labelled fits.

**The family probability.** The review is right that a product assumes independence. A bound that does not, one minus the sum of the failure chances, gives the same .94 with the pilots' own error included. P5 is the weakest cell: at the package's .934 it passes with probability .986. The review's power figures are right (.170 and .9998 at 8,000 draws). The plan already avoids the .925 case and already requires 4,000 fresh package fits for each C cell before the declaration.

**Severity: nit.** Smallest change: state the bound in place of the product, and run the design test for P5 too.

### Finding 10: the stopping rule

**Can any gate show that the label choice is wrong? No.**

| gate | what it reads | can it catch a bad label? |
| --- | --- | --- |
| (b) | laws where most fits are labelled | no: the bad laws label under a third of fits |
| (c), D5, D6 | labelled coverage below .82 or .78 | not at the values seen. At the pilots' .858 on 1,472 draws the chance that it fires is 3 in 100,000. For the value it fires reliably only at a true .80 or less, for a contrast at .75 or less |
| L1, L2 | the share labelled | no: they never read coverage |
| L3, P1 to P6, C, E1 | laws where the label works | no |

The plan is open about this. So the study would confirm stated numbers and would not test the choice. No cell has a learner that selects.

**The outcomes.** The list of gaps is mostly right, and each is a line of text.

| point | state |
| --- | --- |
| no outcome for a red primary | true |
| P3's labelled draws | true. About 1,900 of 8,000, with no smallest number stated. The rule needs an observed .936: chance .77 at a true .94, .996 at .95. The pilot reads .98 on 195 draws. It is no conflict with (b), which reads P1 and P2 only |
| ceiling failure of a positive cell | partly. The last line of the table settles it, but P1 and P2 also match the first line |
| C3 assigned to `T46` | wrong row in the plan, confirmed: the package gives the contrasts, and the value beside them, `T57.known_regimes` |
| (c) with few labelled draws | true but unlikely: about 1,280 or more are expected |

**Severity: major**, for the missing test of the label. With C decided as recommended it closes: rule (c), L1 to L3 and the labelled-draw gates go.

**Smallest change.** Separate the two decisions. The extension is judged on all draws at P1 to P6, with N1 and N2 and a stated outcome for the primary. If a label stays, gate it at .92 on labelled draws at D5, D6 and one selecting learner, with a smallest number of draws. It will fail, which is the point.

### Finding 11: the pilot screen

`labelled.csv` reads U and the allowance and not the number of folds, and it drops draws that lack U. Every line with under 5 folds is shown as "none" in the plan's table. The draws that lack U come from an earlier run of the script, so they are missing by date and not by outcome. New fits agree: 1.00 against 1.00 labelled at 2 covariates, .78 (copy) and .77 (package) against .79 at 20. **Severity: nit.** Call it a screen and print its number of draws.

### Questions A and B

**A.** I agree with the answer, less its emphasis. The estimate is unbiased on average for a smooth learner and a spread-out blip, low for effects near one spread, wasted at no effect, and nearly blind for learners that select. "Heuristic with a containment argument" is fair. The argument is what makes it safe to ship.

**B.** Yes, the conditions select misses when the effect is about one SE or less. At moderate effects they do the opposite, and strongly: at BIC .3 the labelled fits cover .945 and the others .242. The review leaves this out.

### Question C: the label

**The interval.** Keep the extension in every option. It covers at least as much as today's on every draw, and it brings the study's law with 20 covariates from .852 to .948.

**The label.** Four options, all with the extension.

| | today's rule: every fit `supported` | (i) the plan | (ii) every fit `experimental` | (iii) the plan's conditions, and the lower end at 2.58 SE |
| --- | --- | --- | --- | --- |
| lowest coverage of what reads `supported`, where at least 10% of fits do | .25 | .77 | none reads it | .935 |
| the same, at least 5% | .25 | .62 | | .906 |
| the same, at least 2% | .25 | .26 | | .82 |
| largest share of all fits that read `supported` and miss | .75 | .055 | 0 | not above (i) |
| study's law, 2 covariates: share, coverage | 1.00, .954 | 1.00, .954 | 0 | 1.00, .971 |
| study's law, 20 covariates | 1.00, .948 | .78, .978 | 0 | .78, higher |
| cost | | | the word, on fits where it was right | the interval is 16% longer before the allowance |

Other limits on U make (i) worse. With no effect the labelled value covers .802 at a limit of .35, .67 at .25 and .51 at .15. No limit on n or on covariates helps, because the failing effect shrinks with the SE. This is general. If a share p of fits is labelled, the labelled miss rate can reach the lower tail's .025 divided by p. A label read from the same sample cannot have a floor.

**The best case for (i).** The bad cells label few fits, so they weigh little in a mixture. If effects vary between analyses (half normal, on the logit scale, correct model, constant effects):

| typical effect | labelled share | labelled value / none | extended, all fits |
| ---: | ---: | --- | ---: |
| .05 | .21 | .875 / .856 | .906 |
| .1 | .30 | .918 / .905 | .905 |
| .2 | .49 | .944 / .940 | .911 |
| .4 | .70 | .951 / .950 | .925 |

BIC gives .923 / .901 at .2 and .813 / .703 at .1. So the label is informative when effects are moderate. It is harmful for the value when most effects are small.

**Recommendation: (ii).**

- The plan's own standard for a label is .92 among labelled draws. The label misses it at constant effects up to .05 for the value and .1 for the contrast with none, at .1 W1 for both, and at .15 W1 for the contrasts. Risk differences up to about .025 at 2,000 rows are ordinary, and a user cannot see that they are in this case.
- No condition on U, folds, n or covariates repairs it, and no gate would show it.
- The loss is the word on fits where it was right: every fit on the study's law with 2 covariates and .78 of them with 20. The interval, the allowance and U stay in the output. The reason text can say whether the rules look settled, so most of the information survives.
- It also removes three constants, their propagation through contrasts and draws, and the labelled-draw gates.

**It must not stand alone.** Neighbouring targets stay `supported` with intervals that cover less:

| `supported` today and under the plan | no effect | constant .05 | .15 W1 |
| --- | ---: | ---: | ---: |
| `ey_learned_rule`, value | .887 | .890 | .897 |
| `ate_learned_rule` against none | .844 | .870 | .862 |
| `T57.in_sample`, value (bias +.97, +.62, +.52 SE) | .869 | .934 | .939 |
| the extended optimal value, for comparison | .909 | .903 | .914 |

With (ii) alone, a user who looks for the word `supported` is sent to the worse interval. Decide `T57.in_sample` in this row, and X332 on the same standard. The plan's statement that the in-sample bias is .10 SE holds on the study's law only.

**What would change my mind**

- The owner defines `supported` as "a study passed in this setup, and the limits name the laws where it fails", and not as a claim about the fits that carry it. The user guide's text is close to that, and `T46` already lists such a law. Then (i) should ship: in every cell fewer fits read `supported` and miss than today. It should ship with corrected numbers and no floor.
- Evidence that real analyses have effects of .2 or more on the logit scale at 2,000 rows.
- Option (iii) on fresh draws. It is the best route back to a label, and it has a reason: a lower tail of .005 divided by a labelled share of .1 is .05. I chose 2.58 after I had seen these draws, so it needs a plan and a study of its own.

### Not checked

No registered study or test suite was run. The EP rule, weights, strata, intermediate levels and clusters were not simulated. The learners that select were run with 2 covariates only. Shares under 1% rest on 20 to 250 labelled draws. No flexible learner (forest, boosting, lasso) was run.

---

## Part 2. Findings 2, 3, 6, 7 and 8

Checked: plan rev 4 (`4793afe8d`) and the challenge of it, against cleverly-tmle `8edc2e2b`. No library code of the row exists, so severity here asks: would the plan, followed as written, give a wrong result or a wrong test? Findings 1, 4, 5, 9, 10 and 11 are not covered here. `influence` is `src/cleverly/inference/influence.py`, `tmle` is `src/cleverly/estimators/tmle.py`. SE is the reported standard error.

| # | finding | verdict | reviewer | here | known before |
| --- | --- | --- | --- | --- | --- |
| 2 | the p-value equivalence fails for MOVER | confirmed as arithmetic; not reached by any real fit tried, and no `supported` X331 interval uses MOVER | blocker | minor | no |
| 3 | `contrast()` on repeats does not use the median | confirmed; the second part (a support-record error) is not a defect of the plan | blocker | minor | no: the rev 2 review found the mean for the estimate itself, but kept the median for `contrast()` |
| 6 | units, zero and withheld SE, clipping | partly confirmed: all three gaps are real, none gives a wrong label | major | minor | partly: the rev 2 and rev 3 reviews settled nulls on or outside the bounds |
| 7 | direct retargets and stored copies escape the label | partly confirmed: true, but every existing label of this kind already escapes there, by a documented rule | major | minor | no: the plan says only that a retarget reads the moments again |
| 8 | the route list omits the natural course and others | partly confirmed: the plan's sign rule is right for the natural course, but no test covers it; one of the other four rows matters for the interval | major | minor | no: the natural course is in no file of the row |

**May the code start on these five? Yes, after text changes: no blocker or major stands.** Close first, because each changes what is written:

1. Finding 3: remove "the largest" for `contrast()`, in sections 2a.2, 3.5 and 4.
2. Finding 6: define the comparison and the p-value at a zero SE, and restate containment.
3. Finding 8: name the natural course, and test the size of a ratio's allowance.
4. Finding 2: state where the p-value and interval agree exactly.

Two behaviours of the library without any allowance need their own scope. They are in the last section.

### Finding 2: MOVER and the p-value

**The numbers are right.** The shipped `mover_ci` with means .7 and .7, SEs .10 and .07 and correlation .995 gives upper ends .01749, .01796, .01675 and .01591 at 68, 80, 90 and 95%. The 80% interval is not inside the 95% one. On an estimate built with these moments the 95% interval ends at .0159, and `wald_test(.017)` has p = .364. With an upper allowance of .005, the null .022 is outside the 95% interval and p is again .364.

**It exists today, without an allowance.** `_inverted_test` (`influence:2698`) takes the last grid level that contains the null. Its docstring limits the equivalence to "where the limits widen as `alpha` falls, which they do over the levels a report reads".

**Can a real fit reach it?** Not in what was tried. I took the two MOVER contrasts of the optimal value with treating everyone and no one, and scanned the levels from 80% to 99.9%.

| fits | contrasts | largest correlation | not nested |
| --- | ---: | ---: | ---: |
| optimal value, 2,000 rows, 8 laws, rare outcomes included | 1,196 | 1.0000 | 0 |
| optimal value, 200 to 500 rows, 5 designs | 445 | .9999 | 0 |
| close treatment tilts, 150 to 1,000 rows | 1,260 | .9999 | 0 |

The usual correlation is about .5 on the study's law. It passes .95 in 2% to 28% of contrasts on the other laws, where the rule nearly equals the comparator. The hand-built pair needs more than correlation. Its two variances differ by 5.5 times the variance of the contrast, together with SEs of .07 to .10. When two rules agree on most rows, their curves differ mainly on the other rows, so that ratio stays small: at most 2.7 for the optimal value here. Tilts have larger ratios but also stay nested.

**Which intervals of the plan use MOVER?** Only experimental ones. The fold average (`tmle:12246`) does not carry `components`, so the reported, supported `ate_optimal_rule` is on the identity scale. MOVER enters through `result.contrast()`, always experimental, and through the pooled report (`cv_evaluation=False`), experimental here.

The shifted-null rule itself is right. On two real MOVER contrasts with an added allowance, 322 nulls gave no mismatch with the interval.

**Severity: minor.** The promise is too wide, but it fails only at a hand-built input that the library already treats this way.

**Smallest change.** In 3.4: "The p-value inherits the inversion of today's interval. The two agree exactly where today's limits are nested in the level." In the p-value test: use a MOVER pair from a real fit and assert first that its limits are nested. Do not add an envelope here, because it would change MOVER for every estimand.

### Finding 3: `contrast()` and `ratio()` on repeats

**Evidence.** `_median_draws` (`src/cleverly/estimators/base.py:862`) is 1 for every learned-rule fit. A fit with `repeats=3` (1,000 rows, 5 folds) has `n_repeats` 3 and `_median_draws` 1. With the median route replaced by an error, `contrast()` and `ratio()` both still ran.

| quantity | reported | from the means | from the medians |
| --- | ---: | ---: | ---: |
| value less that of treating everyone | -.02635 | -.02635 | -.02846 |
| ratio to that value | .94767 | .94767 | .94348 |

So the right allowance is the side rule applied to the mean record. The plan states the median in three places: the repeats row of 2a.2, the `median_estimates` row of 3.5, and the propagation test ("its `contrast()` (the largest)"). Correct code would fail that test. Code changed to pass it would give a wider interval than needed: .030 for .012 in the reviewer's example.

**The support-record part is not a defect.** `mean_over_splits` does raise when the draws' records differ. But the plan sets the label in `_composition_labelled`, which runs from `_with_leverage`, after `_combine_repeats` (`tmle`, `_fit_single`). The draws still have equal records when they are averaged. Only a label set in the target builders would trigger the error, and the plan does not do that.

**Severity: minor.** The rule is wrong as written. The error is found at the first test run, can only widen an interval, and every repeated fit is experimental.

**Smallest change.**
- 2a.2: "`contrast()` and `ratio()` read the mean estimates, so they apply the side rule to the mean record."
- 3.5: delete the `median_estimates` row, or say "not reached by a learned-rule fit: refuse a record there".
- 4: three unequal allowances, then the estimate, `contrast()` and `ratio()` against hand values from the mean. Mutation: the largest in place of the mean.
- 3.6: "The label is set after the draws are combined."

### Finding 6: units, zero SE, clipping

**Units: real, but no label depends on it.** For a ratio, `std_error` is on the log scale. On a rare-outcome fit (4,000 rows) the ratio is 4.46, its log SE .138 and its reported-scale SE .617, so a raw quotient is 4.5 times too large. But `ratio()`, the odds ratio and `contrast()` are experimental on every fit of these rows. The unit can only change the printed reason, and the "standard errors" in the text of section 1.

**Zero SE: real and reachable on a supported row.** When the fold rules treat every row, the contrast with treating everyone is 0 with SE 0, interval [0, 0] and p `nan`, labelled `supported` (`T57.known_regimes`). With 2 covariates at 2,000 rows:

| blip | true contrast | fits with SE 0 | estimated regret in them |
| --- | ---: | ---: | --- |
| .5 + .6 W1 | .00098 | 19 of 150 | .0005 to .0016 |
| .5 + .7 W1 | .00336 | 4 of 150 | .0004 to .0009 |

U is at most .06 there. Read as a product, the plan's condition works: an allowance above 0 exceeds .8 times 0, so the label is `experimental`, which is right, since [0, allowance] covers the truth in 8 of the 19 fits and in none of the 4. A quotient with a guard for a zero SE would leave the label `supported`. The p-value would stay `nan` beside an interval with length, which the plan does not settle.

**Withheld SE: real, small.** `.std_error` raises for a status that supplies no inference. `plugin_std_error` does not. Estimates at a constant arm cell keep `(nan, nan)`, because `_interval_limits` returns first (`influence:2811`). `_plugin_wald_test` must keep the same order.

**Clipping: real, clustered fits only.** A clustered value uses the identity scale and is not clipped today. One real fit (400 rows, 50 clusters, rare non-events) gave .9953 with interval [.9856, 1.0049]. Clipped to 1, the new interval does not contain it, so "contains today's" is false there. Coverage loses nothing, because the target is at most 1. All these fits are experimental.

**Severity: minor.** No supported label or coverage claim goes wrong if the plan is read literally. The zero SE case needs a written rule.

**Smallest change.**
- 1 and 3.6: "allowance > .8 x SE, as a product, with `plugin_std_error` on the reported scale (for a ratio, the ratio times its log SE; for a transform, the SE over its slope). At SE 0 any allowance above 0 is `experimental`."
- 3.4: "At SE 0 with an allowance above 0, p is 1 for a null inside the interval and 0 outside. A withheld status is read first and keeps `nan`."
- 2 and 4: "contains today's interval, within `bounds`".
- 4: one fit whose rule treats everyone, one clustered value near 1, one constant arm cell.

### Finding 7: the label and `TMLE.retarget()`

**Evidence.** The public `retarget` calls `_retarget_detailed` and returns (`tmle:9146`). It calls neither `_with_leverage` nor `_composition_labelled`. The new conditions would therefore be missing on a direct retarget, while its interval would hold the allowance.

**Existing labels already escape there.** The estimates agree to the last digit in both fits.

| fit | from the fit | from a direct retarget with the same bounds and conditions |
| --- | --- | --- |
| ATE, 500 rows, 5% treated, one fold | `experimental`, sparse arm, SE .0913 | `supported`, SE .0875 |
| optimal value, a rule that treats everyone | carries the one-treatment condition | does not carry it |

This is a stated contract. The docstring of `retarget` says that its estimates "come before the arm leverage correction and the sparse-arm label", and that a sweep applies them to its combined estimates. `truncation_curve` and the derived risk ratio do so through `_retarget_leverage`, which reaches `_composition_labelled`. The omitted-variable bound retargets only median-combined fits, so not learned rules. The plan's place for the label therefore covers the library's own readers.

**Stored copies.** `_carry_support` lowers a copy when the reported estimate is experimental. The other case, a pooled copy past .8 while the reported one is under it, needs the two SEs to differ. Over 20 fits and three estimates each, their ratio was .9990 to 1.0009. No action is needed.

**Severity: minor.** The plan's test asks a retarget to keep the allowance, which it will. Nothing in the plan claims the label there.

**Smallest change.** In 2a.2: "A direct `TMLE.retarget()` returns the allowance without the label conditions, as it does for the sparse-arm label. The library's sweeps apply them." Add the new conditions to that docstring. Test `_retarget_leverage` on a 4-fold fit: it must read `experimental`. Relabelling every direct retarget would be a change of its own.

### Finding 8: the routes

| route | finding | effect if missed |
| --- | --- | --- |
| natural course | The code is as the review says: with it as the only comparator the regime reference code is 0, yet the contrast is rule less natural course (`builtin.py:858-901`, checked on fits with and without `reference=`). The plan's rule is right: it ties `below` to "`reference=` names the learned rule", which is what `natural_course_flip` holds. But the plan never names this comparator | a check of `ctx.reference == 0` would put the allowance on the wrong side. The fit is `experimental`, and the interval would still contain today's |
| `ratio()`, odds ratio | real. The builder's `slopes` are for the log. The plan says "delta-method gradient" and "reported scale", which together are right, but its ratio test checks only containment | the allowance too small by the factor of the ratio, 4.5 in the fit above, with every planned test green. Experimental |
| intermediate levels | real as a coding step: `at_level` (`_nuisance.py:1124`) swaps only the fields it names, so the moments must join it. The plan asks for "the level's blips" and has cell C4 and a unit test | one level would read the other's moments. The planned test finds it if the two levels have different hand values |
| margins of a rule learner | already covered. The plan names `FoldRule.margin`, a method that takes any rows; the stored `margin` array holds held-out rows only. The value must be taken in the loop of `rule_learner_treat`, where the fold's learner is in memory | none |
| clustered band at zero SE | the early `continue` (`multiplier.py:1678`) is only for a bounded mean with SE 0. The nearest case met here, a mean with an SE near 0, came from a constant outcome in an arm, and its status withholds the interval. A contrast at SE 0 takes the last branch | none found |

**Other routes searched.** Every construction of `ParameterEstimate` and `make_estimate`, and every caller of the interval, the test and the two combiners. One more site drops named fields: `transform_estimate` (`results.py:1247`), which the plan's contrast line does list. The bootstrap, replicate and jackknife variances, plots and coverage studies read the estimate or refit. `truncation_curve` is refused for repeated learned rules, so its median is not reached. No further missing route was found.

**Severity: minor.** The plan's rules are right for each route. What is missing is a name, two witnesses and one exact value.

**Smallest change.**
- 2a.2, contrasts row: add "the natural course, alone and beside a static regime". Section 2, "Which side": "the sign the builder used for the contrast, not the regime reference code".
- 4, the side: natural course alone, with and without `reference=`. Known-regime and natural-course values carry no record.
- 4, propagation: `ratio()` with the rule in the numerator and then the denominator, and the odds ratio, against hand values at a ratio far from 1. Mutation: leave out the factor of the ratio.
- 3.1: "`at_level` swaps the moments". Give the two levels different values in the test.

### Existing behaviour of the library found on the way

Neither depends on this row.

**1. MOVER is far too wide for two nearly equal means.** The limit combines two asymmetric arm limits, and at a correlation near 1 their asymmetry does not cancel. On a `supported` fit (`T31.incremental`: known mechanism, in sample, 1,000 rows, 1,500 fits, 97% labelled `supported`):

| tilt against the natural course | coverage, MOVER | coverage, Wald | length, MOVER over Wald |
| --- | ---: | ---: | ---: |
| odds x1.05 | .9993 | .9600 | 1.83 |
| odds x1.1 | .9893 | .9607 | 1.27 |
| odds x1.25 | .9647 | .9600 | 1.05 |
| odds x2 | .9613 | .9593 | 1.00 |

At 300 rows (experimental) the lengths are 2.98 and 1.75 times Wald for the first two, and the test of no effect at x1.05 rejects in .15 of fits against .97. A `contrast()` of the optimal value reached 32 times on one side. The error is on the safe side for coverage. It costs power. The opposite error, a side shorter than Wald, is small: .90 at worst at 1,000 rows and .72 at 150, all in experimental fits. The non-nested levels of finding 2 are the extreme of that error and were not seen in a fit. Size: minor, because it is conservative, but it is on a `supported` row, so it deserves its own scope.

**2. A `supported` contrast can read exactly 0, with interval [0, 0] and no p-value.** This is the zero SE case of finding 6: 13% of fits on one law and 3% on another, with true contrasts of .001 and .003, all labelled `supported`. The one-treatment note is on the value and not on the contrast. This row repairs it for `ate_optimal_rule` if the zero SE rule above is written. Any other contrast of a rule with a regime it copies was not checked. Size: minor.

**3. A direct `TMLE.retarget()` returns estimates without the sparse-arm label and correction** (finding 7). It is documented, so it is a contract and not a defect.

### What was run

Small package fits on a two-covariate law like the study's, with a correct logistic outcome model and a known mechanism, plus the tilt fits above. The regret estimate was formed from fold predictions captured in scratch. No registered study or test suite ran, and no repository file changed. The nesting scan covers the laws listed, not every possible fit.
