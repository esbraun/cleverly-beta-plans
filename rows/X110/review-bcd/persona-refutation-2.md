# Reader review: "Try to break the result" (data-scientist persona)

## 1. Flags

1. Try to break the result, "shows up as bias or poor coverage": **blocking**. "Coverage" is used here but not defined until "Check against a known answer" ("the share of 95% intervals that held the truth").
2. Run the default checks, "With `cross_fit=False` both are fitted on every row": **minor**. I can't tell whether this is a choice made for the demo or one I should copy. The cross-fitting explanation only turns up later, inside the `random_common_cause` bullet.
3. Run the default checks, "`estimand=` names another estimate, by its row name in the summary": **minor**. Which summary? The fit's or the report's?
4. `placebo` bullet, "It checks the code path, not the confounding in your data": **tell** ("X, not Y"). "Code path" is also programmer jargon that a manager-facing explanation can't reuse.
5. `random_common_cause` bullet, "no fit gets a pass or fail for it today": **minor**. The "today" is odd. The `seed_spread`/folds aside covers cross-fitting, but the example fit is not cross-fitted.
6. Read the report, output rows "mean std. error / refit SD 0.660" and "SD of the shifts, in std. errors 0.073": **blocking**. Two of the five statistic rows get no reading, so I don't know whether 0.660 is good or bad.
7. Read the report, "expected about 1.286": **blocking**. The page never says that 1.286 is my original estimate, and nowhere does it say "your effect is about 1.29".
8. Read the report, "The shuffled-treatment refits average -0.03 ... p-value of 0.55 ... 0.004 standard errors ... 0.87 ... p-value of 0.48": **tell** (output restated number by number). It gives no one-line overall conclusion such as "all three look healthy".
9. Read the report, "you judge the numbers": **blocking** (partly). The only rule given is "far from 0 / far from 1 with a small p-value". It doesn't say how far is far for the noise-column shift.
10. Read the report, "`passed` is `None` ... `bool(report)` raises `TypeError`": **minor**. This is library plumbing in the middle of the reading, and the `random_state` paragraph also belongs elsewhere.
11. Check against a known answer, "a process you declare", "`GaussianAdjustmentOutcome(effect=0.5)`": **tell** (abstract vocabulary: "process"). It is also **blocking**: I'm given no hint what effect size, or what "adjustment", I should set for my own data, and no reason for 0.5.
12. Check against a known answer, "its interval is honest": **minor**. This is a loose word for "the reported SE matches the real spread and coverage is near 95%".
13. Check against a known answer, "`EquivalenceBands`", "`family`": **minor**. These are named but not explained.
14. Which outcome to declare, "with TMLE, the default method": **blocking**. TMLE is never defined.
15. Which outcome to declare, "`q_bounds`": **blocking**. I can't tell whether my own fit declared a range, or how to check, so I can't pick a row of the table.
16. Which outcome to declare, "quantity you estimate takes the same value at every row", "default logit link", "A difference of two arms", "for every target": **blocking**. "Arm" is defined only under Go deeper. "Target" is library vocabulary (**tell**: abstract vocabulary) and "link" is assumed knowledge. This paragraph is the only place the bias-only rule is explained.
17. Check for hidden bias with a control outcome, output with "...": **minor**. The truncated output hides rows the reading may rely on.
18. Check for hidden bias with a control outcome, "a survival or competing-risk fit refuses it": **minor**. The terms are undefined, but harmless if my outcome is not over time.
19. Check stability on bootstrap samples: **blocking**. The section has no code, no output and no reading. "Keeps that person's fold and the fit's seeds" and "`split_plan=`" are unexplained, and "large next to the standard error" has no threshold.
20. Check stability under measurement error, "moves the mean ... from 1.29 to 1.27, with an SD of 0.11, for you to judge": **blocking**. It gives no criterion for judging and no SE to compare against. The code doesn't print a summary, so I can't see the output the sentence describes.
21. "for you to judge" (twice) and "for you to judge the numbers": **tell** (a repeated stock phrase in place of a reading).
22. Count the refits first, `plan.summary()`: **minor**. The output is not shown. "A drawn fold where a yes/no target has one class needs no model" is opaque.
23. Go deeper > Estimates with no no-effect value, "In a combined report the row defers on `tests` instead": **blocking** (unreadable even for a reader who chose to go there).
24. Go deeper > Which fits take a generated outcome, row 1 "regimes, policies and working-model coefficients; an incremental target through `plasmode` only": **blocking** (unreadable). The main text sends me here, but most of the terms are undefined. Only "incremental target" gets a gloss, and only below the table.
25. Go deeper > A later treatment as a control, "node `future_treatment_node + 1`": **minor**. It is dense, but optional.
26. The whole page, "refutation operations" linked about 10 times: **minor**. The repetition reads as a reflex.
27. "X, not Y" contrasts ("not that your estimate is causal", "not the confounding", "never those of the full fit", "which is not your real outcome"): **tell** (borderline). The first one is the point of the page, so keep it. The others could simply state X.
28. "reading/readings" used as a noun throughout ("all three readings", "descriptive readings", "The reading holds"): **tell** (abstract vocabulary).

## 2. Quiz answers

**Q1.** The page helps me answer whether my analysis returns known answers on data like mine. In other words, whether a bug, a standard error that is too small, or an unsuitable setting is distorting the result. Support: the intro says "changes the problem so that the right answer is known in advance ... A test can expose a bug, a standard error that is too small ... or a setting that does not suit the data". It also says "Passing these tests says that the analysis returns known answers on data like yours".

**Q2.** "We reran the whole analysis many times with the treatment shuffled, and the effect came out near zero, as it should (p = 0.55). Adding a pure-noise variable barely moved the estimate. On random subsamples, the estimate varied about as much as our standard error predicts. On simulated outcomes with a known effect of 0.5, the analysis recovered the effect, and its 95% intervals held the truth 94% of the time. So the machinery works on data like ours. That does not prove the effect is causal." Support: Read the report ("agree with no effect", "moved the estimate by 0.004 standard errors", "spread 0.87 times") and Check against a known answer ("the analysis recovers the effect and its interval is honest"). I couldn't say what the 0.660 and 0.073 rows mean (flag 6).

**Q3.** No test can show that a confounder isn't missing. A generated-outcome result holds only for the process I declared, and a zero negative-control estimate doesn't prove nothing is missing. Support: the intro ("A refutation cannot show that no confounder is missing ... not that your estimate is causal"), Check against a known answer ("The result holds only for the process you declared, which is not your real outcome") and the control section ("a zero estimate does not prove that nothing is missing").

**Q4.** Answered in part, from scattered places.
- A printed pass or fail means something only where "a simulation study or an exact reference backs that test for this kind of fit" (Read the report).
- A generated-outcome test needs a process that matches the outcome type (Which outcome to declare).
- A negative control must be unaffected by the treatment while sharing the outcome's confounding (control section).
- A later-treatment control must be measured before that treatment and must neither affect it nor respond to it (Go deeper).
- What the checks cannot detect is a missing (unrecorded) confounder (intro). The placebo "checks the code path, not the confounding".

No single sentence says "for a pass to mean something, X must hold". I had to assemble this answer.

**Q5.** Skip the setup block and put my result in place of `ate_result` ("If you have your own fitted result, skip this block and use your result in place of `ate_result`"). Set `estimand=` if my estimate isn't `ate`. Pick the outcome process from the table in Which outcome to declare. Pass my own control array to `negative_control_outcome=`, and put my own covariates in `variables=` with a noise size I find plausible ("Name your own covariates in `variables=`"). The page gives no guidance on the value of `effect=` (flag 11).

**Q6.** I shouldn't conclude that the estimate is causal or that no confounder is missing. Support: "not that your estimate is causal" and "cannot show that no confounder is missing" (intro), "It checks the code path, not the confounding in your data" (placebo), and "a zero estimate does not prove that nothing is missing" (control section).

**Q7.** The SE ratio and coverage print only when the estimated quantity takes the same value on every row of the generated data. Under the default logit link of `BernoulliAdjustmentOutcome`, a nonzero effect varies from row to row, so only the bias prints. To get all three, declare `link="identity"`, with values that keep every row's chance between 0 and 1, or run `plasmode` on a fit that reports an interval. Support: the second paragraph after the table in Which outcome to declare, and Go deeper > All three readings on a yes-or-no outcome.

## 3. Structure from the headings alone

The headings suggest this order: what refutation is, then running the defaults and reading their report. Next come the extra checks: a known-answer simulation (and which outcome to declare), a control outcome, bootstrap stability and measurement error. Then a cost check, and finally an optional reference section: special estimates, yes/no outcomes, which fits are supported, options, time-varying controls, checkpointing, sampling, and a table of every argument.

These headings did not predict their content:
- **Run the default checks**: more than half of it sets up an example fit and defines the models, before any check runs.
- **Read the report**: it ends with library plumbing (`passed` is `None`, `bool` raises `TypeError`, seed replay) that is not about reading the report.
- **Which outcome to declare**: half of it is the separate rule on when only the bias prints, which the heading doesn't suggest.
- **Check stability on bootstrap samples**: a "Check" heading suggests runnable code, but the section has none.
- **Count the refits first**: it comes after every check, so "first" contradicts where it sits. It belongs before the expensive tests.
- **Check for hidden bias with a control outcome**: it promises more than the section delivers. The section itself says a nonzero result can't distinguish bias from a bad control.
