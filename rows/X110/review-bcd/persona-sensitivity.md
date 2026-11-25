# Reader review: sensitivity.md (data-scientist persona)

## 1. Flags

**Sensitivity analysis (intro)**
- blocking: "adjustment set". This is the first use, and the page never defines it. I guess it means "the covariates I controlled for".
- blocking: "each a share between 0 and 1" (`cf_y`, `cf_d`). A share of what? Variance explained? Which value counts as large?
- blocking: "on the risk-ratio scale". My outcome may not be binary, and the page does not say what this scale means for me.
- blocking: `print(all_sensitivity.summary())` shows no output and gives no reading. This is my main entry point, and I do not know what to look at.
- blocking: "the cheap analyses", "simulated surface", "other point-treatment methods", "Support and truncation stability". None of these is explained. Which of them would I need?
- minor: `elements()`, `contour()`, `missingness()` and `tipping_gamma()` are named with no purpose given.

**How strong would a missing confounder have to be?**
- blocking: "a term that grows as the weights get more extreme (set by `nu2_estimator`)". Which weights? Why do I need this term?
- blocking: "doubly robust", "one-sided limits", "plug-in estimator", "declared known mechanism", "fixed L2 penalty, fitted in sample or cross-fitted". This is library and statistics vocabulary with no plain meaning.
- blocking: the page says the default estimator is the good one, then the example uses `nu2_estimator="plugin"`. It never says why, or which one I should use.
- blocking: `print(plugin_bounds.summary())` and `print(plugin_bounds.ci_lower, plugin_bounds.robustness_value_ci)` come with no output and no reading. The page does not say what `ci_lower` or `robustness_value_ci` mean, or what value would worry me.
- blocking: "admitted set", "`CapabilityError` with the roadmap item F26", "`robustness_value` omits `rva`". Is my fit inside the admitted set? What is `rva`?
- blocking: the benchmark ("as strong as a recorded covariate") answers my manager's question best, but it sits inside a collapsed Details block.
- blocking: the Details block uses $\nu^2$, $g^{-2}$, "influence variance" and "smooth mechanism". It also shows a stray `:::`.
- blocking: "a cap on extreme weights binds", "`g_bounds`". The page says what clears the refusal but never what `g_bounds` is.
- minor: "The example fits one, with the default `C=1`, and reads the limits." The example never reads them.
- tell (narration): "The example fits one ... and reads the limits."

**E-value**
- blocking: there is no code block and no example output. The page gives no threshold for what counts as large.
- blocking: "how strongly to move the interval limit nearer to no effect there". I cannot parse "there".
- blocking: "coverage study", "descriptive", `EValue.limit_descriptive`. What does "descriptive" mean for how far I can trust the number?
- minor: the `TimeToEvent` instruction interrupts the main path.

**Marginal sensitivity bounds**
- blocking: why does the range shrink to "one value close to" the estimate and not equal it?
- blocking: "`TMLE`, `DRTMLE` and `CTMLE` fits", "longitudinal fits", "five-fold cross-fitted", "GLM models". I do not know which of these my fit is.
- blocking: "prints the interval as descriptive" is undefined. It also seems to apply to this example.
- blocking: "a combined report runs them only with `include_refits=True`". Does `run_all()` include them? The intro says it runs "the cheap analyses".
- minor: "Read the `lower` and `upper` columns" is good, but no output is shown.

**Plant a confounder and refit**
- blocking: "anchor", "non-anchor cell", "fold artifact", "common-randomness contract". None is defined.
- blocking: "non-differential misclassification", "Gaussian outcome law", "`ate_policy[...]`" and "`ey_policy[...]`". None is explained.
- blocking: `movements = surface.to_frame()` gives no output and no reading. Which column is the movement?
- blocking: "Calibration reports model-dependent source conventions for numeric covariates." I cannot parse this.
- blocking: "backdoor provenance is not a registered explicit adjustment set". This is library vocabulary.
- blocking: the grid values `(0.0, 0.05, 0.10)` and `(0.0, 0.25, 0.50)` come with no hint on how to choose them for my data.
- tell (X, not Y / checklist of non-conclusions): "It is not a corrected estimate, bound, p-value, confidence interval, robustness value, or pass/fail result."
- tell (runs of one-idea sentences): "The zero cell equals the original estimate exactly. Additive surfaces record ..." The paragraph at L186-189 has the same problem.
- tell (abstract vocabulary): "the outcome law", "the law", "the operation".
- tell (backticks on every token): `induced_treatment_association`, `movement_scale`, `available`, `status`, `reason` and others.

**Go deeper**
- tell (narration): "The table gives what to pass on other kinds of fit and how to read a cell."
- blocking: "source alias", "derived ratio", "output alias", "replay". The combined-report rows assume a report the page never shows.
- blocking: "tilt", "tipping point", "PAR and PAF", "regime parameters", "MSM coefficients", "observation factor", "nuisance". None is defined.
- minor: the "Other fits" table is dense jargon. Its "how to read a cell" column assumes the reading rules above, which I could not follow.

## 2. Quiz

- **Q1. What question does this page help you answer?** How strong a confounder that the data do not record would need to be to change the conclusion. Intro: "A sensitivity analysis asks how strong a confounder that the data do not record would have to be to change the conclusion." Correct.
- **Q2. How would you tell my manager how robust the effect is, in plain words?** The page offers a template only for the benchmark: "how far a confounder as strong as `W1` could move the estimate" (Details). The E-value has "how strongly a missing confounder would need to be linked to both ... to explain the effect away". The page gives no wording for my result and no rule for which numbers to quote, so I could only write half an answer. Partial.
- **Q3. Why can't the fit itself tell you whether a confounder is missing?** Intro: "An estimate is causal only if the adjustment set holds every common cause ... and no data can check that." The page asserts this but never explains why: an unrecorded variable leaves no trace in the columns I have. Partial.
- **Q4. What must be true for each answer to hold, and what can the data not check?** The page gives this only in scattered pieces:
  - Marginal bounds: the confounder multiplies treatment odds "by at most a factor `gamma`".
  - Omitted confounding: the limits hold "for any treatment learner" (default) or for listed `LogisticRegression` cases (plug-in), and the confounder has the declared strengths.
  - Benchmark: "under the bound's assumptions". The page does not say what those assumptions are.
  - E-value: no condition is stated.
  - The data cannot check: whether the adjustment set is complete (intro).
  Partial.
- **Q5. Which lines would you change for my own data?** The page never says. I would infer: `linear_frame` → my DataFrame; `outcome=`, `treatment=`, `adjustment=` in `PointTreatment`; `covariates=("W1",)` in `benchmark`; and `cf_y`/`cf_d`, for which no guidance is given. The intro's `result.sensitivity.run_all()` already uses my fitted `result`. Answer inferred, not supported.
- **Q6. What should you not conclude?** For the simulated surface: "It is not a corrected estimate, bound, p-value, confidence interval, robustness value, or pass/fail result." The page never says that a robust result does not prove no confounder exists. Partial.
- **Q7. Which analysis answers "how strong would a missing confounder need to be to explain the effect away", and how do you read its output?** `evalue()`: "how strongly a missing confounder would need to be linked to both the treatment and the outcome, on the risk-ratio scale, to explain the effect away". `robustness_value()` also "finds the strength that would move the estimate to 0". Reading: "The E-value is the point where the two links are equal" (plot). The page shows no output and no scale for big or small, and it gives no reading of `robustness_value`. Partial.

## 3. Structure from headings

As I would describe it from the headings: an intro; how strong a confounder must be; the E-value; marginal bounds; planting a confounder; then advanced material (combined report rows, missing outcomes, continuous dose, other fits).

Headings that did not predict their content:
- "How strong would a missing confounder have to be?" The section is mostly about a variance-term estimator and learner rules. The E-value and marginal bounds answer the same question, so the heading does not tell them apart.
- "Marginal sensitivity bounds" is jargon. Nothing in it tells me it means "limits on how much a confounder can shift treatment odds".
- "Go deeper" is generic.
- "The combined report's sensitivity rows" refers to a report the page never introduces.
- "Missing outcomes: tilt and tipping point" is about missing outcome data, not about missing confounders. "Tilt" is undefined.
- "Other fits" does not say that it covers only the planted-confounder surface.
