# Persona review: "Check a fitted result"

## 1. Flags

**Check a fitted result (intro)**
- blocking: "outcome and treatment models", "the weights", "the correction step solved its equations", "missing confounder" are used with no plain meaning. I don't know what weights my result has or what "equations" were solved.
- blocking: the intro never says what a good report looks like or what I should do if a check fails.

**Run the assessment battery**
- blocking: "validation, diagnostics, and sensitivity" are three buckets with no explanation of how they differ.
- blocking: the summary reading tells me the sections ("Results", "Checks", "Not run") but not what to look at. Is one "needs attention" a red flag for my manager or normal?
- blocking: "E-value" is named twice and never defined, and I'm not told how to read one.
- blocking: `support = battery.report("support")` appears in the first code block, but nothing says what "support" is or why I would want it.
- minor: "surface" (column) is library vocabulary with no meaning given.
- blocking: in the `arguments` example, `("W1", "W2")` and `grid` are placeholders. `grid` is undefined, so the block will not run, and nothing says what a benchmark or simulated confounding does.
- blocking: "refute", "benchmark", "simulated_confounding" are used as nouns with no plain meaning.
- minor/tell (abstract vocabulary): the `score_equations` paragraph ("The validation battery owns that name... compute your answer and then hide it") is internal plumbing, and the paragraph on `support`/`nuisance_models` arguments raising `TypeError` is too. "nuisance" is never defined.

**What runs by default and what needs a flag**
- blocking: "retarget", "refit", "summarize" are library vocabulary. "Correction step" is still undefined.
- blocking: "DRTMLE fit with a guard", "reduced regressions", "backward recursion", "longitudinal fit", "published derivation", "point-treatment formulas" are all unexplained.
- blocking: I can't tell whether I *should* turn on the flags for a result I'm going to report, or what I lose if I don't.
- minor: `report.report(name)`: what is `report` here? Earlier it was `battery`.
- tell (narration/abstract): "A refusal names the first thing that is wrong" is a generic statement.

**Rows that did not run**
- tell (a table where a sentence fits / stacked detail): the four-row deferral table is edge-case reference (`NaturalCourseMean`, "incremental fit with missing outcomes") a newcomer will not use.
- blocking: "estimand" is used with no plain meaning. I'm told to "pass the estimate's name" but not where to find it.
- minor: the run of statuses (`passed`, `failed`, `completed`, `warning`, `deferred`, `unavailable`, `not_applicable`) is spread over several paragraphs. I can't tell which ones matter for trust.

**Diagnostics**
- blocking: an eight-line code block of calls with no line explaining `validate()`, `support()`, `nuisance_models()`, `score_equations()`, or `corrections()`, or why each one is there.
- blocking: `influence()` reading: "Kish count", "skewness, the kurtosis", "relative standard deviation of the variance estimate", "Edgeworth term", "Wald interval". There is no threshold or what-to-look-at.
- blocking: "DR-TMLE ... guard ... subtracts a correction term", "collaborative TMLE": unexplained.
- minor: `run_all()` vs `assess()`: when to use which is unclear.

**Check covariate balance**
- (good) defines standardized mean difference, gives the 0.1 threshold, and states the limit. This is the most usable section.
- blocking: the longitudinal paragraph and code block are much heavier than my case. Nothing says to skip them if I have one treatment at one time. "Feedback check", "history", `diagnostic="confounding"` and "Jackson (2016)" are not explained for my use.
- minor: the code would need my column names in place of `"Y"`, `["A1","A2"]`, `["W1","W2"]`, `["L2"]`, `["C1","C2"]`, but no hint says this. The page also never says whether this block is only a demo.

**Read a calibration-slope finding**
- blocking: "calibration slope", "logistic recalibration", "one intercept per fold", "propensity" are used before any plain meaning. "Propensity" is never defined on the page.
- tell (output restated): the example warning is reproduced in full, with numbers.
- tell (a table where a sentence fits / checklist of what is not concluded): the Q&A table is mostly "no" answers about what a finding does not mean.
- minor: "The interval splits a level of 0.05 over the tested models" is unclear (it seems to be a multiple-testing correction).

**Go deeper (all subsections)**
- blocking: "doubly robust $\nu^2$", "pseudo-outcome", "node regressions", "C-TMLE selector", "outcome-adaptive artifact", "collaborative_working_model", "Kish load ratio", "score-mask rows", "$w_i H_{ij}$", "targeted residual", "population positivity", "finite-sample regularisation", "extrapolation in regions where estimated support is limited", "registered target", "relative score", "sequential targeting loop".
- tell (abstract vocabulary): "the configuration the grid omitted", "the parameter-specific fitted bound pair", "the treatment law".
- tell (the "X, not Y" contrast as a habit): "not an effective sample size... not an influence contribution", "does not prove or disprove", "not `(b, 1 - b)`", "not the name of the check", "not treatment given the complete adjustment set", "rather than borrowing", "rather than overturn it".
- tell (backticks on every output token): field names fill every paragraph (`standard_deviation`, `reported_standard_error`, `ratio_to_standard_error`, `n_repeats`, `reported_repeat`, and so on).
- tell (runs of one-idea sentences): "The model report" is a chain of short field definitions.
- minor: "Score equation tolerance" is one long sentence with a semicolon. It uses curly quotes where the rest of the page uses straight ones.

## 2. Quiz

- **Q1.** The page helps me check whether a fitted result's models, weights and correction step behaved, and how much a missing confounder would have to matter ("A fitted result can check itself: how well the outcome and treatment models predict, how extreme the weights are..." in the intro). It does not say "can I trust this?" in those words.
- **Q2.** Partial. "The summary opens with counts: how many checks ran, how many need attention, and how many did not run" (Run the assessment battery). I could say "N checks ran, K need attention: [failures listed first]". The page never says what counts as an overall pass. The only plain reading I could give is for balance ("a gap near zero after weighting says the weights balanced that covariate; one above 0.1... missed something").
- **Q3.** Not supported. The intro implies the estimate depends on models, weights and unmeasured confounding, but no sentence says why the estimate alone is not enough. Counted as wrong.
- **Q4.** Partial. The page implies these conditions: no strong missing confounder (intro), balanced covariates (Check covariate balance), and limited extreme weights / support (weight-cap curve, "does not prove or disprove population positivity"). It says that balance "says nothing about covariates you did not adjust for", and that the load row does not prove positivity. It never lists the conditions in one place, and it never says outright that "no unmeasured confounding" cannot be checked from data.
- **Q5.** Partial. For the battery: `arguments={"benchmark": {"covariates": ("W1", "W2")}, "simulated_confounding": {"grid": grid}}` and `random_state=21` (Run the assessment battery), plus the column names in the longitudinal `CausalStudy(...)` block (Check covariate balance). No line on the page says these are the parts to change, and `grid` is never built.
- **Q6.** Do not conclude the following. A calibration finding does not mean a misspecified model or a biased estimate ("does a finding mean that the model is misspecified? | no"; "...biased? | no"). Balance says nothing about unadjusted covariates. The load row "is not an effective sample size" and "does not prove or disprove population positivity". Supported, but the points are scattered.
- **Q7.** Partial. The default "reads what the fit stored and refits no model" (What runs by default). `include_refits=True` runs `marginal_bounds()`, "which fits extra regressions". The page never uses "worst-case bounds", so linking that phrase to `marginal_bounds()` is my guess. On that guess, the reason is cost (it fits extra regressions), and you ask with `result.assess(include_refits=True)` or `result.diagnostics.run_all(include_refits=True)`.

Score: 1 clear (Q1), 1 mostly (Q6), 4 partial (Q2, Q4, Q5, Q7), 1 wrong (Q3).

## 3. Structure from headings

From the headings I expect: run one combined check, see what runs by default and what needs a flag, handle skipped rows, run individual diagnostics (balance, calibration), then advanced material.

Headings that did not predict their content:
- "Run the assessment battery": "battery" is jargon. The section also covers argument-ownership plumbing (`score_equations`, `TypeError`), not just running it.
- "Diagnostics": a bare label. The section is a code dump plus `influence()` and corrections. I couldn't tell how it differs from the battery above.
- "Check covariate balance": mostly longitudinal and survival balance, beyond the single-treatment case I expected.
- "More on rows that did not run": about structural errors and refusal mechanics, a repeat of the earlier section.
- "The model report": "model" is vague. It turns out to be the nuisance-model field reference, mostly longitudinal and C-TMLE.
- "Weight load per score equation": unreadable to me before or after.
- "Score equation tolerance": a single sentence with no example.
- Missing: no heading answers "Is my result trustworthy?", "What to tell your manager", or "What to do when a check fails".
