# Reader review: point-treatment-tmle (persona 3)

Persona: a data scientist with five years of Python, pandas, scikit-learn and regression, who has never studied causal inference or used cleverly, and who has to explain the result to a manager tomorrow.

Overall: the main path works. "At a glance" gives the answer, the interval and the main caveat. "Why a simple comparison misleads" explains the bias well, and the conclusion is in plain words. The trouble is concentrated in three places: the setup step (`StudyProtocol`, plus "nuisances" in the `identify` output), the sensitivity section's comparison of the robustness value with the benchmarks, and the optional "Simulate a hidden confounder" section.

Counts: **8 blocking** (2 of them in Go deeper), **12 tells**, **18 minor**.

## 1. Flags

### Blocking

| # | cell | quoted text | why |
| --- | --- | --- | --- |
| B1 | title (At a glance) | "would need a link to the offer more than eight times as strong as `discharge_risk` has to erase the effect" | "Strength of a link" has no unit or meaning at this point, and `discharge_risk` has not been introduced yet. I cannot repeat this sentence to my manager. It only becomes readable after the sensitivity section, and even there the "weight-side strength" is vague (see B6). |
| B2 | protocol-heading / protocol | "fill in the same ten fields ... `treatment_versions=(...)`, `intercurrent_event_handling=(...)`, `interference_unit=...`, `assumption_rationale=(...)`" and "The description does not change the estimate" | I would have to write these for my own data, but "intercurrent event", "interference unit" and "treatment versions" get no plain meaning, and I am given no guide to the format. The page also says the description does not change the estimate, which leaves me unsure why the step is there and whether it is required. |
| B3 | identify-reading | "`required nuisances` lists the two models it needs" | "Nuisance" is jargon with no plain meaning. Only by matching names (outcome_regression, treatment_mechanism) can I guess that it means the outcome model and the treatment model introduced in the next section. The same word comes back in "nuisance fits look reasonable" and `report("nuisance_models")`. |
| B6 | sensitivity-heading | "On the offer side (`cf_d`), it is how much the confounder would change the patients' weights" | The page calls this "a share from 0 to 1", but a share of what? The plain meaning is only in Details, under "Riesz representer". Every later number (0.0282, 0.24, "eight times") depends on it. |
| B7 | sensitivity-reading | "The robustness value is 0.445 ..., far above both recorded characteristics on the weight side." | The robustness value is defined as an *equal* strength on both sides, yet the page compares it only with the weight-side numbers. On the score side, `discharge_risk` is at 1.0, which is above 0.445. The reading never says how to compare the robustness value with a benchmark or whether the result counts as robust. |
| B8 | sensitivity output | "estimate with it left out    0.2198" (and 0.1699) | This line has no reading. I can't tell whether 0.2198 is an estimate the page wants me to report, or why removing `discharge_risk` gives an estimate *above* the main one. |
| B10 | simulated-confounding-heading / -reading (Go deeper) | "the moves along that axis come from flipping recorded offers, which mislabels who was treated ... a data error rather than confounding ... the number to report stays the bound" | The section's purpose is unclear. Its own reading says the treatment axis does not measure confounding, that the calibration rows are on scales that don't match the grid, and that I should report a different number. So why run it? |
| B13 | generated-outcomes (Go deeper) | `BoundedAdjustmentOutcome(intercept=-0.5, effect=0.4, adjustment_scale=0.5)` and "level L1" (`test.rung`) | I would need this code for my own data, but nothing says what `intercept` or `adjustment_scale` mean or how to choose them. "Level L1/L2" is the library's own vocabulary, explained only as "numbers without a pass or fail". |

### Tells

| # | cell | quoted text | tells-table row |
| --- | --- | --- | --- |
| T1 | association-heading | "This cell compares the groups and lists the characteristics to adjust for (`covariates`)." | narration of the page |
| T2 | failure-heading | "Below, the same quantity is fitted with deliberately wrong linear and logistic models." | narration of the page |
| T3 | sensitivity-reading | "The other printed values (`nu^2`, `gain`) are inputs to the bound, which Details explains." | narration of the page |
| T4 | refutation-heading, sensitivity-heading (also title, plan, identify-reading, interpret) | "None can detect a missing confounder." / "No check can see a confounder that was never recorded" | repeated defensive caveats: the unmeasured-confounding caveat appears about six times |
| T5 | refutation Details | "The placebo t statistic is 0.3074 on 99 degrees of freedom, the noise column moves the estimate by 0.0740 standard errors, and the scatter ratio is 1.1121, from a spread of 0.0039922." | output restated digit by digit |
| T6 | generated-outcomes Details | "a bias of 0.0879 in (-0.0101, 0.1859) ... 1.0349 in (0.9660, 1.1088) ... 0.9450 in (0.9179, 0.9652)" | output restated digit by digit |
| T7 | simulated-confounding-reading | "The takeaway: a hidden variable that only pushes the scores ..." | generic signposts and summary closers |
| T8 | protocol-reading | "Three fields fix what the answer means." | generic signpost |
| T9 | simulated-confounding-reading | "lowers it to 0.1088 ... as far as 0.0215 at 0.4 ... between 0.0146 and 0.0412 ... 0.3753 ... 0.0113" | output restated digit by digit |
| T10 | generated-outcomes-reading and Details, refutation-reading | `` `L1` ``, `` `L2` ``, `` `passed` ``, `` `descriptive` ``, `` `miss` `` | backticks on output tokens |
| T11 | assessment-reading and truncation-reading | "The check describes the fitted model, which can smooth over thin edges" / "it does not prove overlap in the population" | repeated defensive caveats (overlap, twice) |
| T12 | sensitivity-heading, protocol-reading | "The bound then treats a missing confounder as ..." ("the bound" with no referent yet); "why the design supports the assumptions" | abstract vocabulary |

### Minor

- **B4, identify-heading:** "`ATE(reference=0)`". "Reference" isn't explained. I assume it is the comparison arm, but what if my treatment is coded differently?
- **B5, estimate output:** "stacked CV-TMLE (Levy)", "fluctuation: logistic (iterative)", "ATT/ATC to [0.025, 0.975]". These lines are unexplained, though the reading does point me to the bottom table. "CV-TMLE" is never defined, and the page says TMLE.
- **B9, sensitivity-heading:** "assuming the worst case (`rho = 1`)". `rho` is defined only in Details. The refutation output also uses "scatter ratio rho" for something else.
- **B11, evalue-reading:** "it cannot say whether 3.23 is large for this program". This leaves me with no conclusion to draw from the E-value.
- **B12, estimate-heading:** "Below about 10,000 rows, scikit-learn does not stop ... early". Should I keep `shallow_booster` for my own data, and which settings?
- **B14, assessment code:** `report("support")`, `"nuisance_models"`, `"score_equations"` are library keys in code I would copy.
- **B16, estimate-heading:** "`Targeting(q_bounds=(0.0, 1.0))`: the score's known range". What if my outcome has no known range?
- **B17, identify-reading:** "need judgment, which the [shared study design] supports". The justification is on another page, so I can't explain it from this one.
- **B18, protocol-heading:** "including the score's range, which you pass to the fit later". Does the protocol record the range or not? It is confusing that it has to be passed twice.
- **B19, association-reading:** "A fair comparison matches patients with the same characteristics". The method then doesn't match patients, so I briefly expected matching.
- **B20, assessment-reading:** "the outcome model explains 0.67 of the score's variation". Is that good enough? The page gives no judgment.
- **B21, estimate-reading:** "valid in large samples". Is 3,000 large?
- **B23, setup-heading:** "Every fit sets its seeds" sits under the heading "The data", which is a slight mismatch.
- **B24, simulated-confounding output:** the negative `induced_outcome_association` (-0.82) is unexplained.
- **B26, identify:** `protocol="fingerprint"` and the hash "schema 1; 623fc2c240615d26" are unexplained.
- **B27, failure-mode:** `thread_limit()`. Why would I care about this for my own fit?
- **B28, failure-reading:** "When only one model is right, the interval may not keep its 95% coverage". Both intervals contained the truth here, and Details shows 195 and 190 of 200. How much should I worry?
- **B29, sensitivity-reading:** "If a missing confounder adds as much as `discharge_risk` adds to the others" reads clumsily.

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
The sponsor wants to know whether to offer navigation to every eligible patient. The question is how much the average 30-day transition score (0 to 1) would change if every eligible patient got the offer, compared with no one. This is the average treatment effect. (title, plan)

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to all eligible patients going home from a participating hospital would raise the average score by about 0.17 on the 0-to-1 scale. The 95% interval is 0.156 to 0.177, which reflects sampling variation only. The naive comparison (0.198) overstates the effect. (title, estimate-reading, interpret)

**Q3. Why is the simple comparison wrong here?**
The teams offered navigation more often to patients with higher `discharge_risk` (0.226 against -0.219), who would have scored higher anyway. So the groups differed before the offer, and the raw gap of 0.198 exceeds the true 0.163. (association-heading, association-reading)

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
- No unrecorded factor drives both the offer and the score. The data cannot check this; the sensitivity analysis only says how strong such a factor would have to be.
- An offer means the same plan and calls for everyone (consistency).
- One patient's offer doesn't affect another's score (no interference).

The last two need judgment and are not checked by the data. Overlap (every kind of patient had a real chance of either option) is partly checkable, and the checks support it. For the interval to be valid, the sample must be large, both models must be reasonably accurate, and the rows must be independent.

(plan, identify-reading, estimate-reading and its Details, assessment-reading, sensitivity-heading, interpret)

**Q5. Which lines would you change to run this on your own data?**
- **data:** load your own frame, and drop the `truth` lines here and in the association, estimate and failure-mode cells.
- **association:** the `covariates` list.
- **identify:** the `outcome` and `treatment` names.
- **protocol:** the `StudyProtocol` fields.
- **estimate:** the learners and `q_bounds`.
- **sensitivity:** the benchmark covariates.

(data, association, identify, protocol, estimate, sensitivity)

**Q6. What should you not conclude from this page?**
- Not the effect of completing the calls.
- Not the effect among offered patients only.
- Not the effect at other hospitals.
- Not general method performance: this is one simulated sample.
- The refutation checks don't rule out a missing confounder.
- The E-value is not a bound on the bias.
- The simulated-confounding treatment axis reflects relabeling of offers, not confounding.

(interpret, refutation-heading, evalue-reading, simulated-confounding-reading, method-evidence)

**Q7. What happens if you replace one or both gradient-boosting models with a linear or logistic model, and what does that mean for your own data?**
- **One model linear:** the estimate stays near the truth. A linear outcome model with the boosted treatment model gives 0.164 (0.150, 0.179). The boosted outcome model with a logistic treatment model gives 0.167 (0.157, 0.177). Both intervals contain 0.163, but the page warns that coverage may fall below 95% when only one model is right.
- **Both linear:** the estimate is biased, 0.144 with an interval of (0.130, 0.158) that excludes the truth. In Details it covers the truth on only 30 of 200 draws, worse than plain regression (0.148).
- **For your own data:** you can't know which model is right, so use flexible models for both. In samples this small, keep the boosted classifier shallow and regularized.

(failure-heading, failure-mode, failure-reading and its Details, estimate-heading)

## 3. Structure from the headings

Reading only the headings, I get a sensible story:

1. Question
2. At a glance
3. The question
4. The data
5. Why a simple comparison misleads
6. Set up the analysis
7. Estimate the effect
8. What happens when a model is wrong
9. Check the fit
10. Try to break the result
11. What if a confounder is missing?
12. What we can and can't conclude
13. Go deeper, with five optional checks: method evidence, a known-effect test, capping, E-value, simulated confounder
14. Where to go next

Headings that did not predict their content:

- **"The data"** opens with a sentence about seeds and an import cell.
- **"Set up the analysis"** also holds the unheaded `identify` step, which is where the list of assumptions appears. That list matters, but no landmark points to it.
- **"What happens when a model is wrong"** is mostly the "why not just run a regression" argument, which the heading only partly predicts.
- **"Simulate a hidden confounder"** turns out to be mainly about flipping recorded offers, which the reading itself calls a data error rather than confounding.

"At a glance" did give me the answer before any code: 0.167 with a 95% interval of 0.156 to 0.177, the naive 0.198, the main caveat, and the known truth of 0.163. Only its last sentence, "eight times as strong as `discharge_risk`", is unreadable at that point (B1).
