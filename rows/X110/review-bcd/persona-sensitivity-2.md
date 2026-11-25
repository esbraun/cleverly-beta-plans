# Reader review: sensitivity.md (persona: data scientist, manager asks "what if you missed a confounder?")

## 1. Flags

### Sensitivity analysis (intro)
- minor: "as risk ratios" (evalue bullet). Risk ratio is never defined, here or in the E-value section. I can guess, but on a continuous outcome I don't know what it means.
- minor: "The first two answer..." It could mean the first two bullets or the first two functions (`omitted_confounding`, `robustness_value`). Only "the robustness value and the E-value" settles it.
- minor: the intro lists four analyses but gives no advice on which one to report to a manager. That only turns up much later ("which is the sentence to give a manager", in the benchmark section).

### Run the quick analyses
- blocking: "The fit estimates the effect at 1.46". The code never prints the estimate or its interval, so I can't see where 1.46 comes from.
- blocking: `cross_fit=False`, `random_state=1`, `max_iter=1000`. Nothing says whether I should keep these for my own fit. "skip this block and use your result" helps, but if I refit I don't know whether `cross_fit=False` is a toy shortcut.
- blocking: output row "Left-out variables with both strengths at 0.509". "Strength" is undefined until the next section, so at this point I can't tell whether 0.509 is good news.
- blocking: "runs every analysis that reads what the fit stored". This is library vocabulary. In plain words: the analyses that need no refit.
- tell (narration): "The two `done` rows answer the main question; the sections below read each one." It still doesn't say what the main answer is.
- minor: "The combined report and the other methods are under Go deeper" sends me away before I have an answer.

### How strong would a missing confounder have to be?
- blocking: the `cf_d` definition: "the share of the average squared weight that only it would add, where each row's weight is one over its predicted chance of its own treatment". I read it twice and still couldn't explain it.
- blocking: `cf_y=0.05, cf_d=0.05`. Nothing says why 0.05 or what values to try on my own data. The benchmark section half-answers this later.
- minor: "95% one-sided limits". "Add sampling uncertainty to each end" helps, but "one-sided" is unexplained.
- tell (stacked qualifiers): the `nu2_estimator` paragraph ("doubly robust in a narrow sense ... holds for any treatment learner. It still needs a treatment model that is right in large samples"). This belongs in Details. I don't know what to do with it.
- blocking: "doubly robust" is undefined, and so is "treatment learner" (I infer it means `treatment_learner`).

### Compare with a covariate you recorded
- Good: "That range excludes 0, which is the sentence to give a manager." This is the clearest conclusion on the page.
- minor: "A confounder as strong as `W1`" doesn't say whether that means as strong on both sides at once.
- minor: the refusal paragraph ("benchmark record from another fit ... refused", "calibrates no finite bound") is a reference detail in the main path.

### E-value
- blocking: "risk ratio" and the output column `risk ratio 1.998`. Nothing says this is my 1.46 converted, until "the summary converts the mean difference" two sentences later.
- blocking: "there is no fixed cutoff". So how do I tell whether 3.41 is a lot? The bound section has the W1 yardstick; this section has none.
- blocking: "Some setups ... print that E-value as descriptive". It doesn't say whether my example is one of them, or how I would see it.
- tell (repeated defensive caveats): "descriptive / description of this sample" here and again in the worst-case section.
- minor: `evalue.plot()` is described but not shown.

### Worst-case bounds on treatment odds
- blocking: "the bound's own doubly robust estimate". The term is undefined, and I can't tell why it differs from 1.463.
- blocking: warning "No validation study licenses the interval". "Licenses" is library vocabulary.
- tell (output restated): "The warning says that no simulation study backs this interval..." repeats the printed warning.
- tell (stacked qualifiers): the support paragraph ("two-arm `TMLE` fit cross-fitted on five folds, ... at least 8,000 rows ... `DRTMLE` and `CTMLE` ... arms"). `TMLE`, `DRTMLE`, `CTMLE` and "arms" are undefined.
- minor: nothing says how `gamma` relates to the 0.509 robustness value or to the E-value of 3.41. Are these three different robustness numbers, and which do I report?

### Plant a confounder and refit
- blocking: the second output table (`cell  treatment  -0.055`) has no label. Only later prose calls it "the association table".
- blocking: "beyond the largest values of this grid". So the example grid is too small to reach `W1`. What do I do: widen it? The page doesn't say.
- blocking: the mislabelling paragraph ends "moved the estimate by mislabelling rather than by confounding". So is the -0.166 movement meaningless for my question? The page never says so in plain words.
- blocking: "reproduces the folds of that fit". "Folds" is unexplained, and the example used `cross_fit=False`.
- minor: "movement" in the summary and "displacement" in the frame name the same thing; "calibration" is a third word.
- tell ("X, not Y" habit): "by mislabelling rather than by confounding", "gives no corrected estimate, bound, interval or pass or fail".
- tell (abstract vocabulary): "the stress surface", "the anchor", and "the law" in Go deeper.

### Go deeper (flagged only where unreadable even if chosen)
- blocking: "When outcomes are missing". Regime parameters, MSM, "solves a score in the treatment model", "per-arm outcome-adaptive `CTMLE`", `nuisance.tilt_missingness`. I couldn't follow it.
- blocking: "More on the planted confounder", the quoted reason `"needs registered explicit-adjustment backdoor provenance"`. It has no plain meaning.
- minor: the "The planted confounder on other fits" table has very long cells; backticks on almost every token (tell: backticks).

## 2. Quiz answers

- Q1. Whether a confounder I didn't record could change my conclusion, and how strong it would have to be. Source: Sensitivity analysis, "how strong would a missing confounder have to be to change the conclusion?"
- Q2. "Even a hidden variable as strong as W1 (our strongest recorded predictor of the outcome) could move the effect only to between 1.21 and 1.72 (1.10 to 1.83 with sampling uncertainty). That range excludes 0. To erase the effect, a hidden variable would need strength 0.51 on both sides (robustness value)." Source: Compare with a covariate you recorded, "That range excludes 0, which is the sentence to give a manager", plus How strong..., "here 0.51". I couldn't put 0.51 itself in plain words beyond "explains about half the remaining variation", and the treatment side resisted even that.
- Q3. "the fit sees only the columns you have, so a confounder you did not record cannot show up in any check" (intro).
- Q4. Bound: "the declared strengths, the worst alignment, and a treatment model that is right in large samples" (Compare...). E-value: the conversion to a risk ratio is approximate (E-value). Worst-case bounds: odds change at most by `gamma`, and the interval is descriptive for this fit. What the data can't check: whether such a confounder exists or is plausible, "whether one that strong is plausible is your judgement about the subject" (intro).
- Q5. Partly answerable. "use your result in place of `linear_fit`" (Run the quick analyses). For a refit, the `PointTreatment(outcome=, treatment=, adjustment=)` line, though no line says so. Also `covariates=` ("Name your own covariates in `covariates=`") and the grid values ("choose grid values around those strengths"). There is no guidance for `cf_y`/`cf_d` or `gamma`.
- Q6. Not that no confounder exists ("It does not show that no such confounder exists", intro). Not a corrected estimate or pass/fail from the planted confounder ("gives no corrected estimate, bound, interval or pass or fail"). Not a validated interval where the output says descriptive. Not confounding from a treatment-axis movement when the association is near zero.
- Q7. The robustness value (`omitted_confounding`/`robustness_value`) and the E-value ("The first two answer ... directly"). Reading: the robustness value near 0 means fragile and near 1 means robust (0.51 here). For the E-value, 1 means no confounding is needed, larger is more robust, and there is no cutoff (3.41 here).

## 3. Structure from headings alone
An intro, then "run everything at once", then one section per method (strength bound with a comparison to a recorded covariate, E-value, odds bounds, simulated confounder), then optional reference: plug-in estimator, combined report, missing outcomes, simulation details, continuous dose, other fits.

Headings that did not predict their content:
- "How strong would a missing confounder have to be?" suggests it is the only section on that question, but the E-value answers it too. It also holds the `nu2_estimator` aside.
- "E-value" is a term of art that a newcomer won't recognise as "risk-ratio strength needed to explain the effect away".
- "Sensitivity rows in the combined report" also lists other methods (`elements`, `contour`) and TimeToEvent E-value naming.
- "More on the planted confounder" also holds the capability/refusal check.
- No heading promises the plain-words conclusion for a manager; it is buried in "Compare with a covariate you recorded".
