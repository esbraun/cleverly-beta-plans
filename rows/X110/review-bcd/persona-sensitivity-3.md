# Persona review: sensitivity.md (data scientist, first causal analysis)

## 1. Flags

**Sensitivity analysis (intro)**
- "shares of explained variation and risk ratios, and `gamma` is a third scale": the reader meets "shares of explained variation" before any section defines the two strengths. Minor (the definition comes two sections later).
- Strong opening. Confounder, adjustment set and risk ratio are defined, and the intro says plainly why no check can find a missing confounder.

**Run the quick analyses**
- "It fits its outcome model and treatment model on every row (`cross_fit=False`), as a continuous outcome with no fixed range requires." Blocking. "Outcome model" and "treatment model" are never defined (I can guess the first; I cannot tell whether the second predicts who got treated). I also cannot tell why a continuous outcome forces `cross_fit=False`, or whether my binary-outcome fit should differ. A step with an unclear purpose.
- "`linear_frame, _ = make_linear_ate(...)`": nothing says what `_` holds (presumably the true effect). Minor.
- Report row "to move the interval to the null": "the null" is undefined here. Later sections say "no effect" and the E-value table says "nearest the null". Pick one wording or define it. Minor.
- "Left-out variables with both strengths at 0.509": strength is used before it is defined. The reading defers to "the next two sections", which is acceptable. Minor (narration tell: "the next two sections say what those strengths mean").

**How far could a missing confounder move the estimate?**
- "which would make the weights larger. Each row's weight is one over its predicted chance of its own treatment": Blocking. The page never says the estimate uses weights, or why. "Average squared weight ... 5% larger (1 / (1 - 0.05) times)" means nothing to me as a feel for what 0.05 is. I come away understanding `cf_y` but not `cf_d`.
- "the worst alignment": acceptable as glossed.
- "The bound assumes a treatment model that is right in large samples; a wrong one makes the bounds too narrow." Blocking. "Right in large samples" is not explained, and nothing tells me how I would know whether mine is, or what to do if it is not. The same caveat appears again in Compare and in Go deeper: a repeated-caveat **tell**.
- The robustness value lives under a heading about "how far ... move", but it answers a different question ("how strong to erase"). See Part 3.

**Compare with a covariate you recorded**
- "That range excludes 0, which is the sentence to give a manager." Blocking (conclusion not stated in plain words). The page points at the sentence but never writes it out. I want a ready line such as "a hidden factor as strong as W1, our strongest predictor, would still leave an effect between 1.2 and 1.7."
- "between 1.21 and 1.72, or 1.10 to 1.83 with sampling uncertainty": restates the output table. A mild output-restated **tell**.
- Good hint on which line to change: "Name your own covariates in `covariates=`".

**The E-value**
- "on a continuous outcome ... converts the mean difference of 1.46 to a risk ratio of about 2.0, and each step of that conversion is an approximation": Blocking. I cannot say what a risk ratio of a continuous outcome means, how the conversion works, or whether my manager can trust 3.41. The page gives the caveat without a reading.
- "judge it against how strongly your recorded covariates relate to the treatment and the outcome": Blocking (no next step). Nothing shows how to get my covariates' risk ratios, so I cannot make the comparison the page asks for.
- "a note under the table calls that E-value descriptive ... `EValue.limit_descriptive`": "descriptive" is library vocabulary. It probably means "no study checked that this interval covers the truth", but the page never says that. Minor.
- "3.4 ... 3.2" repeats the numbers from Run the quick analyses: a mild output-restated **tell**.

**Worst-case bounds on treatment odds**
- Warning "No validation study licenses the interval": "licenses" is jargon. Reading: "Report the interval column as a description of this sample." Blocking (no reading of what to look at). Can I quote the 95% interval to my manager or not? What does "a description of this sample" permit me to say? This is the third "descriptive" caveat on the page (repeated-caveat **tell**).
- Otherwise clear: "Read the `lower` and `upper` columns", and the gamma=2 conclusion is stated.

**Plant a confounder and refit**
- The grid strengths (0.05 treatment = share of rows switched; outcome 0.25 = subtracted multiple) are a fourth scale. Blocking. The page never says the units of "outcome strength", and "W1 outcome 1.097" in "Observed covariates on the same scale" cannot be read without them (only the Go deeper table hints at "outcome standard deviations").
- The output is shown with "..." rows, and the `Associations` table shows only cell 9. Minor.
- "it is zero when half the rows are treated": no reason given. Minor.
- "Cells 4 and 7 show the effect": "the effect" clashes with the treatment effect. Minor.
- The section concludes that on this fit the treatment-axis movement is mislabelling. Blocking-ish: after reading, I don't know what I am supposed to conclude about *my* program, or whether to run this at all. It needs one plain line on when this analysis earns its refits.
- "X, not Y" habit **tell**: "not the bias a real confounder would cause", "gives no corrected estimate, bound, interval or pass or fail", "instead of tying the treatment to the hidden value", plus "It does not show..." in the intro. Each is defensible alone, but there are four in a short stretch.

**Go deeper (only flags for a reader who chose to go there)**
- The weight term of the bound: "doubly robust in a narrow sense ... its one-sided limits hold for any treatment learner. It still needs a treatment model that is right in large samples". "Holds for any learner" and "still needs a right model" read as contradictory. Blocking for a chooser.
- Other methods and the combined report: "A derived ratio can carry another name, such as `rr`. For a default odds-ratio source, the row keeps `estimand=None`, because an explicit name chooses the approximation." Unreadable.
- When outcomes are missing: "A per-arm outcome-adaptive `CTMLE` fit, a collaborative fit (...) that fits its models on the outcome model's predictions, predicts who has an outcome recorded from the outcome model's predictions only. Both methods instead read..." Unreadable: the subject and the claim get lost. "Both capability rows read `unavailable`": "capability rows" is undefined.
- More on the planted confounder: the quoted refusal "registered explicit-adjustment backdoor provenance" is glossed beforehand. OK.

## 2. Quiz

- **Q1.** Whether my estimate would survive a confounder I did not record: "how strong would a missing confounder have to be to change the conclusion?" (Sensitivity analysis).
- **Q2.** "A hidden factor as strong as W1, our strongest recorded predictor, could move the estimate to between 1.21 and 1.72 at worst (1.10 to 1.83 with sampling uncertainty), still above zero. To erase it, a hidden factor would need to explain about half (0.51) of the remaining variation on both sides, or a risk ratio of 3.4 with both treatment and outcome." Sources: Compare with a covariate you recorded ("the sentence to give a manager"), plus Run the quick analyses. I had to assemble the sentence myself.
- **Q3.** "the fit sees only the columns you have, so a confounder you did not record cannot show up in any check" (Sensitivity analysis).
- **Q4.** omitted_confounding: the declared strengths, worst alignment, and "a treatment model that is right in large samples" (Compare). E-value: an approximate conversion to risk ratios on a continuous outcome, and the limit's E-value is sometimes descriptive (The E-value). marginal_bounds: confounding bounded by `gamma` on the odds, and an interval no study backs for this fit (Worst-case bounds). The planted surface needs nothing because it is "a stress test". The data cannot check whether a confounder is missing or "whether one that strong is plausible is your judgement" (intro). The page does not say whether "right in large samples" can be checked: partially unsupported.
- **Q5.** Replace the fit block with my result in place of `linear_fit` ("skip the fit and use your result", Run the quick analyses). Change `covariates=("W1",)` to my own covariates (Compare). Change `cf_y`/`cf_d`, the `gamma` tuple ("try larger values"), the grid and `benchmark_covariates` ("widen the grid to reach it", Plant). Pass the original fit's seed as `random_state`.
- **Q6.** Not that no confounder exists ("It does not show that no such confounder exists", intro). Not a corrected estimate or pass/fail from the planted surface ("gives no corrected estimate, bound, interval or pass or fail"). Not confounding from treatment-axis movement when the association is near zero (Plant). Not a firm interval where the page says descriptive. Not a fixed E-value cutoff ("There is no fixed cutoff"). These are scattered across four sections, with no single place.
- **Q7.** Both the robustness value and the E-value (intro: "each answer ... with one number"). Robustness value: 0.509 means the confounder must explain about half of the remaining variation on both sides; near 0 is fragile and near 1 robust (How far could...). E-value 3.41: risk ratio needed with both treatment and outcome; 1 means no confounding needed and larger means more robust (The E-value).

## 3. Structure from headings

The intro, then run everything at once, then four analyses (how far / compare with a covariate / E-value / odds bounds / planted confounder), then Go deeper reference (bound internals, plug-in, coverage of the bounds, combined report, missing outcomes, planted-confounder details, continuous dose, other fits). This order is predictable and sensible.

Headings that did not predict their content:
- "How far could a missing confounder move the estimate?" also holds the robustness value ("how strong to erase"), the page's main one-number answer. I would not find it from the heading.
- "Plant a confounder and refit": most of the text explains why this fit's movements are mislabelling rather than confounding. The heading doesn't warn me.
- "The weight term of the bound": the second paragraph covers benchmark refusals and `cf_d >= 1`, which are not about the weight term.
- "Other methods and the combined report": it also documents the argument semantics of report rows and time-to-event E-values.
- "When outcomes are missing": the heading is accurate, but this is a separate sensitivity analysis (missing outcomes, not missing confounders). It sits under Go deeper and is missing from the intro's "four analyses", so a reader with missing outcomes would not find it.
