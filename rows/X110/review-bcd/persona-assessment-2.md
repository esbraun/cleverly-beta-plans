# Reader review: Check a fitted result (data-scientist persona)

## 1. Flags

### Intro (before "Run every check at once")
- minor: "A fitted result can check itself." Cute opener that hides the real point, which is that a fit stores what is needed to audit it.
- minor: "remove the bias the outcome model leaves". Which bias? I accept it, but I could not explain it to a manager.

### Run every check at once
- blocking: header "Checks run: 8 / Not run: 8", but I count 5 rows that ran and 4 that did not. "shortened here" does not say which rows were dropped, so I cannot match my own report to this one.
- blocking: "0.0% of units were capped at [0.015, 0.985]". "Units", "capped" and the two numbers are not explained until much later ("caps on extreme weights"). Is a cap good or bad? Is 0.0% the number I want?
- blocking: "unmeasured confounding ... both strengths at 0.514". Strengths of what, on what scale? Is 0.514 big? The page sends me elsewhere ("Read those numbers yourself: Sensitivity analysis explains...") instead of saying how to read the line. This is the row my manager will ask about.
- blocking: "E-value ... risk ratio of 3.52 ... 3.34 to move the interval to the null". No reading at all: is 3.52 reassuring? I cannot turn it into a sentence for my manager.
- blocking: "solved every estimating equation to within its allowed error". "Estimating equation" is never defined in plain words (line 92 says only "one equation per estimate").
- blocking: "not run by default because it retargets the fit". "Retarget" is defined only in the next subsection.
- tell (narration): "The report covers three kinds of check: ..." The three groups do not match the printed sections (Results / Checks / Not run), so this adds confusion.
- tell ("X, not Y"): "A skipped row is not a failure".
- minor: "the notes under the report" are mentioned twice, but no notes appear in the sample output.

### What runs by default and what needs a flag
- blocking: "Before you report a result, run at least the refutation tests and the covariate benchmark." What a refutation test does and what passing looks like is never said. No output of the full call is shown, so after running it I would not know what to look at.
- blocking: `ConfounderStrengthGrid(treatment=(0.0, 0.1), outcome=(0.0, 0.5))`. Why these numbers? I would have to change them for my data and get no hint how. "the planted confounder" is also unexplained here.
- blocking: "worst-case bounds" (`marginal_bounds()`). Bounds on what? The page never says what this check tells me.
- blocking: "cross-fitting" and "folds" appear with only a parenthetical; "out-of-fold" appears later with nothing.
- minor: `missingness()`, `tipping_gamma()`: function names given with no meaning.
- minor: "A seeded fit reuses its fit seed when you omit it, and an unseeded fit draws a seed and records it on the returned row." Too much detail for the main path.
- tell ("X, not Y"): "The cost belongs to the fit, not to the name of the check"; `capability(name).execution` is library vocabulary on the main path.

### Rows that did not run
- blocking: `ate` is used throughout ("a bare `ate`") and never spelled out as average treatment effect.
- blocking: "The row keeps its next step and the request you made, with the seed a combined run supplies. Pass that request back to the direct call." I cannot tell what object "the request" is or how to pass it back.
- tell (stacked qualifiers): "defers on a fit that reports no bare `ate` and two or more estimates it could read".
- tell (abstract vocabulary): "a cost flag", "eligible estimate", "the request".
- minor: the next subsection is sent to a technical page ("The status contract's subsection ...") by name, not by a link.

### Run one check at a time
- minor: "Each row of the report is also a call of its own", but the code block includes `influence()`, which the text then says is *not* in the report.
- blocking: `corrections()`: "DRTMLE ... whose guard subtracts a correction term"; "guard" and "collaborative TMLE" are undefined. I do not know whether this concerns me.
- blocking: influence output. "Kish count", "skewness", "Edgeworth term" are given little or no plain meaning, and the page never says whether this fit (0.034, .000) is fine. I have to work out 0.034 < 0.125 myself and get no reading for `coverage loss` .000.
- minor: a code block with eight calls and no outputs for most of them.

### Check covariate balance
- Clear section; best on the page.
- minor: "one above 0.1" should say "in absolute value"; the sample shows negative gaps.

### Read a calibration-slope finding
- blocking: "log-odds scale", "one intercept per fold", "logistic recalibration", "AUC", "largest untruncated inverse weight". These are not explained for me.
- blocking: "Review the learner before you change the model". What does reviewing mean in practice? The next sentence points to `support()` without saying what to look for.
- tell (repeated caveat): "Estimation noise can cause this even in a correctly specified model" is in the output, then restated as "A correct model can warn too: with a weak signal ...".
- tell (repeated caveat): "says nothing about" appears three times across the page (balance, slope bias, new rows).
- blocking: "`nuisance.evaluation` equals `in_sample`"; "nuisance" is library vocabulary with no plain meaning.

### Go deeper (optional; flagged only where unreadable)
- blocking: "Weight load per score equation": "$w_i H_{ij}$" uses an undefined $H$; "Kish load ratio" and "targeted rows" leave even an interested reader lost.
- blocking: "More on rows that did not run": `NaturalCourseMean`, "incremental fit", "doubly robust $\nu^2$" with no gloss.
- tell (runs of one-idea sentences): "Four rows can also defer on another argument. The row defers when ... It reads `unavailable` when no value runs. The row quotes the sentence that the call raises."
- tell (abstract vocabulary): "surface" in "More on the combined report".
- tell (backticks on every output token): sections like "The outcome and treatment model report" and "Repeated cross-fitting" are mostly backticked field names.
- minor: "Cost classes by fit": "guard", "reduced regressions".

## 2. Quiz answers

Q1. Whether a fitted result was computed soundly: "whether the two models predict well, whether the weights are extreme, whether the correction step finished its job, and how strong a missing confounder would have to be to change the answer" (intro). Supported.

Q2. "For a manager, the header is the summary: how many checks ran and how many need attention" (Run every check at once). So: "The automatic checks found no problem with how the estimate was computed (0 need attention); this does not prove the effect is causal" (intro: "It does not show that the effect is causal"). Partly supported. The page also says "Before you report a result, run at least the refutation tests and the covariate benchmark", which means a default pass is not enough to report. It never says what a passed refutation looks like, and the confounding rows (0.514, 3.52) are left unread, so I could not say whether they passed.

Q3. Only inferable. The estimate "rests on two models", and the correction "weights each row by one over its predicted chance ..., so a row with a near-zero chance gets an extreme weight" (intro). A bad model or extreme weights could distort the number. The page never states the point directly. Weakly supported.

Q4. Must hold: "every confounder to be among the covariates you adjusted for", plus models that predict well, weights that are not extreme, and solved equations (intro). The checks cannot confirm the first: "no check can see a variable the data do not hold" (intro). The calibration slope also "cannot detect a wrong model" (Read a calibration-slope finding), and balance "says nothing about covariates you did not adjust for". Supported.

Q5. `("W1", "W2")`: "Replace `W1` and `W2` with covariates of your own" (What runs by default). `result` is my fit. The grid `treatment=(0.0, 0.1), outcome=(0.0, 0.5)` and `random_state=21` would also need choices, but the page gives no hint for them. Partly supported.

Q6. That the effect is causal ("It does not show that the effect is causal"). That a skipped row failed ("A skipped row is not a failure"). That solved equations mean the standard error is right ("does not show that the standard error is right"). That a calibration finding means bias ("a finding says nothing about bias in the estimate"). Supported.

Q7. It is a refit: "it fits extra regressions on the fit's folds ... `include_refits=True` runs the refits" (What runs by default). The default "refits no model, so it is fast". Supported. What the bounds *are* is not given.

## 3. Structure from headings alone

"Check a fitted result" > run all checks > what runs by default > rows that did not run > run one check at a time > covariate balance > calibration slope > Go deeper (combined report, cost classes, skipped rows, balance over time, model report, repeated cross-fitting, weight load, weight-cap curve, score tolerance). That reads as: run, read, drill down, reference.

Headings that did not predict their content:
- "Run every check at once": most of its body is about how to read the report. "Read the combined report" is missing as a landmark.
- "What runs by default and what needs a flag": it also holds the key recommendation ("Before you report ... run at least ...") and the full call. A reader skimming headings misses that.
- "Rows that did not run": it covers every status, including `failed`/`warning`, and estimand ambiguity.
- "Run one check at a time": it includes `influence()`, which is not a row of the report.
- "Cost classes by fit": opaque; it is about checks that cost more on certain kinds of fit.
- "Weight load per score equation": not readable as a landmark.
- "The outcome and treatment model report": mostly field names and fits over time, not how to read the report.
- Missing: no heading for the confounding rows (0.514, E-value), the part I most needed to explain.
