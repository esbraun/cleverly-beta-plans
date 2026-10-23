# Accuracy review 1: docs/examples/point-treatment-tmle.ipynb (X88 pilot)

Branch claude/project-thread-dzkeym at 65e15571, against base b20827c6. Reviewed: the reader's view
(/tmp/claude-0/persona1/page.md), the old notebook, key.md, the callback
`tests/unit/tutorial_semantics/point_treatment_tmle.py`, the method-evidence and technical pages,
and `src/cleverly`. No repository file was edited.

## Verdict: REVISE

Two statements are wrong or misleading in substance: the plasmode description, and the
"drives the offer more strongly than `discharge_risk`" reading of the sensitivity bound. The
method-evidence paragraph also misdescribes the registered study. The rest is mostly accurate.
The fixes are small, but the main path is at 1,992 of 2,000 words, so every added word on the
main path needs a matching cut. Cuts are suggested at the end.

## No fit or estimate changed (task 4): confirmed

I compared every code cell by id between b20827c6 and 65e15571, ignoring the timestamp. The source
and the stored output are byte-identical for `setup`, `data`, `association`, `protocol`,
`identify`, `estimate`, `failure-mode`, `sensitivity`, `generated-outcomes`, `truncation-curve`,
`evalue` and `simulated-confounding`. Only `assessment` and `refutation` changed, in both source and
output, and those changes are print-only. The new assessment prints match the old full report: 0.0704
→ 0.070, ESS 1212.5/1396 = 0.869 → 0.87, 1447.7/1604 = 0.903 → 0.90, slope 0.9564/0.0662 →
0.96/0.07, tail 0.0027, truncated 0.0000. The refutation numbers are unchanged, and the dropped
`rung` column was L0 on every row. The cells were reordered and the notebook re-executed (the new
timestamp shows it), and the identical outputs show that the order has no effect. The callback
diff only removes the now-unused `0.05`/`0.95` UNPRINTED entries. The mechanical report passes
(1,992 main-path words, no gated failure).

## Key and Q7 verdict: APPROVE WITH CHANGES

- **Q1, Q2, Q3: correct as written.**
- **Q4: correct.** Optionally add "rows independent (patients do not share navigator teams)",
  which `where-next` and the estimate Details give.
- **Q5: incomplete.** The `identify` cell takes `adjustment=tuple(covariates)`, and the
  `association` cell defines `covariates`. A reader running this on their own data must edit that
  list, and the benchmark names in `sensitivity` (`"discharge_risk"`, `"medication_burden"`). Add
  `association` (the `covariates` list) and `sensitivity` (the benchmark names) to the answer.
  See finding 9 for the page side of this.
- **Q6: mostly correct.** Add "the checks cannot detect a missing confounder" (refutation-heading).
  Reword the confounder item after finding 2 is fixed. As keyed now, it repeats the misleading
  phrase.
- **Q7: fair, page-specific, but too easy and leading as worded.** The key states Q7 only inside a
  parenthesis. The wording "The page fits deliberately simple linear models" hands the reader the
  frame, and the answer is three numbers read straight off `failure-reading`'s first paragraph.
  Proposed Q7: "The main fit uses gradient boosting for both models. What happens to the estimate
  and its interval if you replace one of them, or both, with a plain linear or logistic model, and
  what does that mean for choosing models on your own data?" Key answer: with one model flexible,
  TMLE stays close (misses 0.002 and 0.005, and both intervals contain 0.163). With both linear, it
  misses by 0.019 and the interval excludes the truth. A plain regression misses by 0.015. A real
  analysis cannot tell which model is right, so use flexible models for both. Cells:
  `failure-heading`, `failure-reading`. This version needs the second paragraph of the reading, so
  it tests understanding and not only lookup. The key's numbers are correct against the stored
  output.

## Findings, by severity

### 1. HIGH: `generated-outcomes` intro (cell `go-deeper`): the plasmode does not use "the treatment model"

> "`plasmode` also redraws the offers from a frozen copy of the treatment model and resamples the patients."

**What is wrong.** The page defines "the treatment model" as the fitted shallow booster
(estimate-heading). The plasmode does not use the booster. It draws the offer from an unpenalized
logistic regression of the offer on the characteristics, fitted once and clipped to the fit's
bounds. The only exception is a fit that declares a known mechanism. The old page said "a frozen
propensity model", and the rewrite made that wrong.

**Evidence.** `src/cleverly/validation/_point_generated.py`: the `PlasmodeLaw` docstring says the
treatment model is "the declared known mechanism when the fit has one. Otherwise it is an
unpenalized logistic regression of `A` on `W` ... fitted once", and `_frozen_logistic` uses
`LogisticRegression(C=np.inf)`. `validation-methods.md` line 2497: "It draws `A` from the known
mechanism of the fit, or from a logistic model fitted once."

**Fix.** "`plasmode` also resamples the patients and redraws their offers from a logistic model of
the offer, fitted once to these data." Also, the sentence before it says the test "keeps the real
patients' characteristics and offers", which the plasmode does not do. Change it to "keeps the
real patients' characteristics". "whose true effect we choose" → "whose true effect we know". The
declared law sets a logit-scale effect of 0.4, and the code computes the true ATE of 0.0923 from it.

### 2. HIGH: `sensitivity-heading`, `sensitivity-reading`, `interpret`: "drives the offer more strongly than `discharge_risk`"

> sensitivity-heading: "It then leaves out `discharge_risk`, the strongest confounder, or the weak `medication_burden` ..."
> sensitivity-reading: "So by this bound, only a confounder that drives the offer more strongly than `discharge_risk` could overturn the result"
> interpret: "by the bound only a confounder that drives the offer more strongly than `discharge_risk` could overturn the result."

**What is wrong.** As a necessary condition this is true: with `cf_y` ≤ 1 and `rho` ≤ 1, any
`cf_d` ≤ 0.0282 keeps the bias at or below 0.0474. But the plain words mislead in two ways.

(a) On the offer side, the bound's strength `cf_d` measures how much the confounder adds to the
variation of the inverse-probability weights. It is not "how strongly it drives the offer" in the
reader's sense. The page's own output contradicts the reading. The "weak" `medication_burden` has
twice the offer-side strength of `discharge_risk` (`cf_d` 0.0587 against 0.0282). The page calls
`discharge_risk` "the strongest confounder", which holds on the score side (gain 1.336), in raw
imbalance, and in the stress-surface calibration (0.3753). It is false on the offer-side scale
this sentence rests on. A reader who compares the two `cf_d` lines is left with a contradiction.

(b) The condition understates the margin by a large factor. I ran the page's fit
(`sensitivity.omitted_confounding(cf_y=1.0, cf_d=x)`, rho = 1). The one-sided lower limit is
0.1099 at x = 0.0282, 0.0877 at x = 0.0587 (`medication_burden`'s offer strength combined with
the largest score strength), and 0.0173 at x = 0.2. It first reaches zero at x ≈ 0.24 (−0.0002).
So the result survives a confounder that explains all of the remaining score variation, unless
its offer-side strength is about eight times `discharge_risk`'s.

The main text also states the benchmark readings ("A confounder as strong as `discharge_risk`
could shift the estimate by at most 0.0474") without the condition they need. The guide's
replacement wording keeps "under the bound's assumptions". The condition itself ("A benchmark
assumes that a missing confounder adds what the dropped covariate adds to the others") appears
only in the Details dropdown. R7 requires the condition in plain words in the main sentence.

**Evidence.** The stored `sensitivity` output (cf_d 0.0282 and 0.0587). `validation-methods.md`
line 1008: `cf_d` = `gain_d` = ν²/ν²_short − 1, read as 1 − R²(α ~ α_s).
`omitted_variable.py:_confounding_strength`. My re-run of the page's fit, which reproduced
bias 0.0475 and lower limit 0.1099 at the `discharge_risk` strengths.

**Fix.** In `sensitivity-heading`, define the two strengths separately: "On the score side, the
strength is the share of the score's remaining variation that the confounder explains. On the
offer side, it is the share it adds to the variation of the patients' weights." Drop "the
strongest confounder", or say "the strongest link to the score". In `sensitivity-reading`, write:
"If a missing confounder adds as much as `discharge_risk` adds to the other characteristics, it
moves the estimate by at most 0.0474 ... Even a confounder that explains all of the remaining
score variation would need about eight times `discharge_risk`'s offer-side strength (about 0.24)
to pull the lower limit to zero." That needs a new print of `omitted_confounding(cf_y=1.0,
cf_d=...)`, or an UNPRINTED entry with a source. Change `interpret` to match, for example: "by the
bound, a missing confounder would have to be far more strongly tied to the offer than any recorded
characteristic to overturn the result." Then update key Q6.

### 3. MEDIUM: `method-evidence`: the description of the registered study

> "checks the main fit's method against the known effect over many data sets simulated like this one, with simpler models and ten folds. No study uses this page's boosted models or five folds."

**What is wrong.**
- The study's bias, coverage and SE-ratio gates (34 tests against truth, 17 paired tests against R
  `tmle3`) use GLM nuisances on other laws: a binary law and "a bounded continuous-outcome law with
  effect modification".
- This page's law (`nonlinear_bounded_dgp`, concentration 12, which `navigation_data` draws)
  appears only in the `crossfit_overfitting` cells. Those cells use a fully grown
  `DecisionTreeRegressor` outcome model, a logistic treatment model, n = 500, 400 replications and
  ten folds (`tests/studies/cvtmle_properties.py` lines 49–77; `bounded_cv_laws.py` line 576 maps
  the nonlinear law to its bounded twin). The study page calls those cells "relative evidence ...
  not a separate absolute coverage claim". A fully grown tree is not a "simpler model". It is a
  deliberately overfitting one.
- "No study uses ... five folds" is false as written. `refuter-calibration-point` scopes every row
  to `folds=5` and includes depth-2 `HistGradientBoosting` nuisances (`_interpretation.py`
  `_POINT_CELLS` T3). `repeated-cross-fitting` uses five folds (`repeated_crossfit.py` line 36).

**Fix.** For example: "A simulation study, stacked point-treatment CV-TMLE, checks this method's
bias and interval coverage against an independent R implementation, on other simulated data, with
linear and logistic models and ten folds. On data simulated like this page's, it checks that
out-of-fold predictions repair the intervals of a deliberately overfit tree. No study checks the
estimate with this page's boosted models and five folds."

### 4. MEDIUM: `assessment-reading` (and the move of the weight-cap section): undefined terms and a dropped caveat on the main path

> "no patient reached the weight cap, and the effective sample sizes are 0.87 and 0.90 of the group sizes, so no small group dominates."

**What is wrong.**
- "Weight cap" first appears here, in the print label "share of patients at the weight cap", and
  is defined only in the truncation section, which now sits under Go deeper. The estimate summary
  also prints "propensity truncated to [0.0114, 0.9886]" with no reading on the main path.
- "Effective sample size" is not defined. The reading "no small group dominates" is right: the
  Kish ESS of the inverse-probability weights in each arm is high (`positivity.py`
  `PositivityReport.effective_sample_size`). But the reader cannot tell what the number is.
- The printed line "PASS: the targeting step solved the estimated efficient score equation" now
  has no reading. The ledger drops the caveat that it "cannot show unbiasedness", saying it is
  printed. But a bare "PASS" is exactly the line a skimmer will over-read as validation of the
  estimate.

**Judgment on moving the truncation section.** Acceptable. No patient is capped at the default,
so the curve carries little information on this page. The guide's main path needs "the checks",
and the cap is reported on the main path through the share at the cap. The move is acceptable
only with a one-sentence definition and a pointer on the main path. Otherwise a reader whose own
data do cap patients will not know that the check exists.

**Fix (about 45 words).** In `assessment-heading`: "The fit caps the probabilities at 0.0114
and 0.9886, so no weight is extreme." In `assessment-reading`: "the weights are even enough that
each group counts as 87% and 90% of its real size (the effective sample size)". Add: "If your fit
caps any patients, run the check in 'Does capping extreme weights change the answer?'". Add: "The
last line only confirms that the correction step ran; it says nothing about bias." The other
option is to stop printing the score-equation line.

### 5. MEDIUM-LOW: `generated-outcomes-reading`: why the lines print `L1`

> "With only 20 refits each interval is far wider than the band, so both lines print level `L1`"

**What is wrong.** Level L1 comes from the refit count, not from the interval width.
`refute.py` lines 4064–4071 set L1 when the draws are fewer than the band's calibrated minimum
(400): "N draws are below the calibrated minimum of 400, so the readings state no verdict." The
wide intervals are a separate fact.

**Fix.** "The band is set for at least 400 refits, so with 20 both lines print level `L1`, which
shows the numbers without a pass or fail. Each interval is also far wider than the band, and both
include 0. 400 refits take about 20 minutes per check, too long for this page."

### 6. LOW: `failure-reading`: "when only one is right the interval can be too narrow or too wide"

The claim is not false, but it is narrower than the truth it replaces ("the influence-curve
interval need not be valid"). With one inconsistent model, the variance estimate can be off in
either direction. When the right model is fitted flexibly, the remaining bias can also shrink more
slowly than the standard error, so the interval can be off-center. **Fix:** "when only one is
right, the interval may not keep its 95% coverage." Optionally keep "Flexible models make a right
model more likely, without guaranteeing it" on the main path. That sentence now sits in the
Details dropdown. It is a caveat the reader would reach for, not a formula, condition or probe
number (task 3).

### 7. LOW: `failure-heading`: "The coefficient on the offer equals the average effect only when the linear model is right"

"Only when" makes a sufficient condition sound necessary. The old text said: "It equals the ATE
when the regression model is correct and has no effect modification. In general it does not."
**Fix:** "equals the average effect when the linear model is right, and here the true
relationships are curved."

### 8. LOW: `refutation-heading`: the `subset` expectation

> "`subset` refits on random 70% samples, so the estimates should spread as much as the standard error predicts."

The predicted spread (0.0036) is the standard error rescaled to 70% subsamples of the same data
(SE·√(n/m − 1) = 0.0055 × 0.655). A reader who compares 0.0037 with the SE of 0.0055 will be
confused. **Fix:** add "for samples of that size", as the guide's replacement wording has it.

### 9. LOW: `identify-heading`: "change the data frame and the three column names"

The adjustment set comes from the `covariates` list in the `association` cell, not from a column
name in this cell. **Fix:** "change the data frame, the outcome and treatment names, and the
`covariates` list above." (Key Q5 is changed to match.)

### 10. LOW: `simulated-confounding-heading` against its reading

The heading says "It also places the two recorded characteristics on the same two axes for
reference". The reading says "Those scales have no common unit with the grid". **Fix:** "It also
reports, on their own scales, how strong the two recorded characteristics are."

### 11. LOW: ledger against rewrite

- **`where-next`.** The ledger says the estimands link was kept ("simplified: ... estimands ..."),
  but the rewrite drops the old "To report the ATT or the ATC instead, read estimands". Restore it
  in about 10 words, or record the drop with a reason.
- **`assessment-reading`.** The "about 1.9% ... truly that low" claim lost its source
  (`reviews/notebook-review/probes/point-treatment-tmle-final/truth.py`). The callback asserts it,
  but the prose should name the simulation once, as it does elsewhere.
- **`interpret`.** The list of what the answer assumes omits overlap, which the old page kept
  ("Positivity is only partly checked"). Add "and that every kind of patient had a real chance of
  either option, which the checks support in part".
- **`estimate-reading` Details.** The ledger says "Wald interval from targeted influence curve" was
  moved to Details, but the Details now says only "The Wald interval". Optional: add "from the
  influence curve".
- **Other rows.** Every other ledger row matches the rewrite, and no claim was dropped without a
  reason.

### 12. NOTE (not accuracy): At a glance

R1 asks At a glance to end with the list of sections, and this one has none. The persona review
will judge it.

## Dropdowns (task 3)

- **estimate-reading:** the exact condition and probe numbers. OK.
- **failure-reading:** the derivation, the DR-TMLE pointer, the true functional forms and the probe
  table. OK, except "Flexible learners make consistent models more likely ..." (finding 6).
- **refutation-reading, generated-outcomes-reading, truncation-reading:** probe numbers and the
  formula. OK.
- **sensitivity-reading:** exact definitions, the clipping derivation, the ν² limitation and probe
  numbers. OK as content, but the benchmark assumption must also appear in plain words in the main
  sentence (finding 2).
- **simulated-confounding-reading:** under Go deeper, so outside the budget. OK.

No dropdown holds a main-path reading moved there to meet the budget, apart from the two items
named above.

## Claims checked and accurate

- **At a glance, plan, data and association:** 0.167 [0.156, 0.177]; 0.198 against 0.163; ATT
  0.177 > ATE because the effect rises with `discharge_risk`, which raises the offer
  probability; every covariate enters both g and Q (`nonlinear_logit`, `nonlinear_bounded_dgp`).
- **protocol-reading:** the ten fields, the offer analyzed regardless of completed calls, and the
  0–1 range that cross-fitting needs declared.
- **identify-reading:** the four conditions, and the definition of overlap.
- **estimate-heading:** the cross-fitting gloss, and the claim about early stopping below 10,000
  rows (`_interpretation.py` `_BOOSTER_EARLY_STOPPING_ROWS`).
- **failure-reading:** the numbers.
- **The plain definition of the sensitivity strengths:** acceptable as one sentence once finding 2
  splits it. Both shares lie in [0, 1): `cf_y` is η²(Y ~ U | D, X), so it is conditional on the
  offer as well, and `cf_d` is 1 − R²(α ~ α_s).
- **Robustness values:** RV 0.445, and RVa 0.425 is where the confidence bound reaches zero
  (`robustness_value` docstring).
- **Truncation reading:** the share capped is 0 up to 0.05, 0.0027 at 0.1 and 0.0417 at 0.2, and
  the estimate moves 0.0008, well under one SE. "Does not prove overlap" is kept, and the default
  rule gives 0.0114 at n = 3000.
- **Refutation verdict wording:** matches the code (L0 → descriptive; the callback asserts the scope
  sentence names no covering row). "All three behave as expected" is a fair descriptive reading.
- **BoundedAdjustmentOutcome:** a Beta draw on the declared q_bounds (correct).
- **E-value reading and simulated-confounding reading:** correct.

## Budget note

Findings 2, 4, 6, 8, 9 and 11 add about 120 main-path words to a page at 1,992 of 2,000. Possible
cuts:
- `estimate-reading`: "The lines above it record how the fit was made." (9 words)
- `data-heading`: compress, and fold the `setup-reading` sentence into it.
- `association-heading`: the second sentence.
- `identify-reading`: shorten the consistency and no-interference glosses.
- `refutation-reading`: "a pipeline that leaked the real offer would show the effect here" could
  go to Details.
- `method-evidence`: the technical-entry sentence.
- `sensitivity-reading`: the robustness-value sentence repeats the heading's definition.

Alternatively, move the whole "How we know the method works" section under Go deeper. It is
evidence, not part of the analysis path, and that frees about 70 words.
