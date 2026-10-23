# Reader review: point-treatment-tmle (persona 1, data scientist new to causal inference)

## 1. Flags

### Blocking

| # | cell | quoted text | why |
| --- | --- | --- | --- |
| B1 | data (output) | `known values of the synthetic law: ey1: 0.567 ey0: 0.404` | The reading explains `ate`, `att`, `atc` but never `ey1`/`ey0`, and "synthetic law" is never defined. I can guess "average score if all / none offered", but the page doesn't say so. |
| B2 | protocol-heading | "For your own study, call `StudyProtocol(...)` with the ten fields the output lists." | This is a line I would have to write for my own data, and the page gives no example call. The output shows 11+ lines (including a hash and "schema 1"), so I can't tell which ten are the fields or what types they take. |
| B3 | protocol-heading / protocol | "First, describe the study (`StudyProtocol`)" | I can't tell why this step is there: does the protocol change the estimate, or is it only a record? The reading says the 0–1 range is "a range the fit below needs", but the fit gets that from `q_bounds`, not from the protocol. |
| B4 | identify (output), estimate (output), assessment (output) | "required nuisances: ['outcome_regression', 'treatment_mechanism']", "VERDICT: nuisance fits look reasonable." | "Nuisance" is library/statistics vocabulary that is never explained. I can only guess it means the two models from "Estimate the effect". |
| B5 | failure-mode (output) | "plug-in, linear Q", "linear Q, flexible g", "flexible Q, linear g" | Q and g are never defined, and neither is "plug-in". The bullet list above them uses different words ("outcome model", "treatment model"), so I had to work out the mapping myself. |
| B6 | failure-mode (code) | `with thread_limit():` and `dr_points = {}` | I can't tell why either is there. `thread_limit` is never explained, and `dr_points` is filled but never used. |
| B7 | assessment-heading | "A patient with a probability near 0 or 1 gets an extreme weight" / "share of patients at the weight cap" | "Weight" is never introduced. The TMLE description in "Estimate the effect" talks about a correction step, not weights, so I don't know what is being weighted or capped. |
| B8 | assessment (output) | "PASS: the targeting step solved the estimated efficient score equation." | No reading at all, and "targeting step" and "efficient score equation" are library and theory terms with no plain meaning. I don't know whether I should care about this line. |
| B9 | assessment-reading | "`cleverly` gives no pass or fail for overlap, because no single cutoff fits every study." | I don't know what to do next. The page also says the fitted model understates how many patients have low probabilities (0.27% fitted against 1.9% true), but it doesn't say whether that should worry me or what I would do with my own data, where I can't see the truth. I need at least a rough guide to what bad looks like. |
| B10 | sensitivity (output) | "nu^2, doubly robust estimate: 4.418", "gain in nu^2 0.0282; cf_d 0.0282", "rho = 1" | `nu^2`, `cf_d`, `rho` and "doubly robust" come up in the main output with no explanation in the main text. They are defined only in the Details block, and partly through "second moment of the Riesz representer", which I can't follow. |
| B11 | sensitivity-reading | "The robustness value is 0.445, and 0.425 would pull the interval's lower limit to zero." | The page doesn't say in words what 0.445 means (a hidden factor would have to explain about 45% of the leftover variation in both the offer and the score), or whether that is a lot. The conclusion arrives only through the benchmarks. |
| B12 | sensitivity-reading | "already has the largest possible strength on the score side (`cf_y` is 1.0000)" | The main reading leans on `cf_y`, which is defined only in Details. I also can't tell why "estimate without it 0.2198" (dropping `discharge_risk` raises the estimate) matters. |
| B13 | generated-outcomes (code) | `BoundedAdjustmentOutcome(intercept=-0.5, effect=0.4, adjustment_scale=0.5)` | The code sets `effect=0.4`, but the output's "true value" is 0.0923. The three parameters are never explained, so I wouldn't know how to pick them for my own data. |
| B14 | generated-outcomes (output/reading) | "level L1", "bias 0.229 in (-0.21, 0.67), band (-0.2, 0.2)", "in standard-deviation units" | Standard deviations of what? The point bias 0.229 falls outside the band, and the page explains that only indirectly (too few refits). "Level L1/L2" is the library's vocabulary (`test.rung`). |
| B15 | simulated-confounding / reading | "The moves along that axis come from flipping recorded offers, which mislabels who was treated, and they do not measure confounding." … "the surface is a qualitative picture" | The page itself says the main axis doesn't measure what the section is about, and that the calibration has no common unit with the grid. So I can't see why I would run this, or what I would conclude from it. The `induced_outcome_association` values (down to -0.82) also get no reading. |

### Tell

| # | cell | quoted text | tells row |
| --- | --- | --- | --- |
| T1 | estimate-reading, simulated-confounding-heading, simulated-confounding-reading, evalue-reading | "the E-value is not a bound on the bias"; "Unlike the bound above, the result is not a bound on the bias"; "is the analysis on this page that bounds the bias" | repeated defensive caveats |
| T2 | estimate Details, assessment-reading, truncation-reading, interpret | "This checks the page, and it is not a validation study"; "These numbers describe the fitted model, which can miss part of the truth"; "it does not prove overlap in the population"; "which does not show how the method performs in general" | repeated defensive caveats |
| T3 | refutation Details, generated-outcomes Details | "The placebo t statistic is 0.3074 on 99 degrees of freedom … 1.1121, from a spread of 0.0039922"; "a bias of 0.0879 in (-0.0101, 0.1859) … coverage of 0.9450 in (0.9179, 0.9652)" | output restated digit by digit, with no conclusion stated |
| T4 | sensitivity-reading, refutation-reading, simulated-confounding-reading | "by at most 0.0474, to between 0.1191 and 0.2140 … 0.0233 … (0.1099 and 0.1342)"; "averages 0.0000, against the original 0.1666 … 0.0037, against 0.0036 predicted, a ratio of 1.02" | output restated digit by digit |
| T5 | data (output), generated-outcomes (code comment), failure Details | "known values of the synthetic law"; "A declared law, not a claim about the data"; "Another simulated law" | abstract vocabulary ("the law") |
| T6 | estimate-reading | "The lines above it record how the fit was made." | narration of the page (useful as a "skip this", but it is narration) |
| T7 | association-heading, failure-heading, sensitivity-heading, truncation-heading, simulated-confounding-heading | "The code compares…", "The code computes…", "The code recomputes…", "The code refits…" | a page-narration habit, repeated as an opener |
| T8 | throughout | "rather than of receiving it", "it is not a validation study", "do not measure confounding", "is not a bound on the bias" (×2), "does not prove overlap" | "X, not Y" as a habit (about 6; the first one is warranted) |
| T9 | sensitivity-reading, sensitivity Details | `cf_y`, `cf_d`, `rho=1`, `benchmark()`, `omitted_confounding(benchmark=record)` | backticks on output tokens, dense in this section |

### Minor

- **setup-heading**: "Every fit sets its models and seeds, so a rerun prints the same numbers." This sits under "The data" but is about reproducibility.
- **identify-heading**: `ATE(reference=0)`. "reference" is inferable as the comparison arm, but it is never stated.
- **identify (output)**: "E_W[E(...)]", "Y^a", "almost surely". The reading translates them in prose, which is fine, but the raw output is intimidating.
- **identify-reading**: Judging consistency and no interference is sent to another page (the "shared study design" link). I'd like one line here.
- **estimate (output)**: "outcome family: gaussian; fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "propensity truncated to …". "Propensity" is never defined in the main text (the code docstring says "propensity learner"), and "gaussian" for a 0–1 score confuses me.
- **estimate-reading**: "valid in large samples". Is 3,000 rows large? The Details answers this indirectly (189/200 coverage) but doesn't say whether 189/200 is good (the nominal rate is 95%).
- **estimate-reading**: The p-value "<1e-4" in the table is never mentioned.
- **assessment (output)**: "effective sample size" is not defined. The reading's "no small group dominates" half-explains it.
- **failure-reading**: "when only one is right the interval can be too narrow or too wide". Which one, and how would I know?
- **failure Details**: The finding that the both-linear TMLE does worse than plain regression is surprising and important, and it is buried in a dropdown.
- **sensitivity-heading**: "Strength is a share, from 0 to 1, of what the recorded characteristics leave unexplained, on the confounder's link to the offer and its link to the score." This is one dense sentence that I had to read three times.
- **method-evidence**: "stacked point-treatment CV-TMLE" and "ten folds". The point that "No study uses this page's boosted models or five folds" leaves me unsure how far to trust the main fit.
- **evalue-reading**: "it cannot say whether 3.23 is large for this program". So what is my takeaway?
- **where-next**: "[Cross-fitting](cross-fitting.ipynb) asks the same question when patients share navigator teams". The page used "cross-fitting" to mean out-of-fold predictions, so this link title is misleading. "Collaborative TMLE" is never defined.
- **association-reading**: "and they also gain more from it" gives a second reason for the gap that the reader then has to carry; it's fine, just a small speed bump.

**Counts:** blocking 15, tell 9, minor 15.

## 2. Quiz answers

**Q1.** Whether the sponsor should offer navigation to every eligible patient: how much would the average 30-day transition score change if every eligible patient got the offer, compared with no one (the average treatment effect)? *(title, plan)*

**Q2.** Offering navigation to everyone would raise the average 30-day score by about 0.17 on a 0-to-1 scale. The 95% interval is 0.156 to 0.177, and that interval covers only random sampling noise. The answer holds only if the four recorded characteristics capture everything that drove both who got offered and the score. For scale, 0.17 is about 0.7 of the score's standard deviation of 0.23, which I worked out from evalue-reading; the page never sizes the effect itself. *(At a glance in title, estimate-reading, interpret, evalue-reading)*

**Q3.** Discharge teams chose who got the offer based on a risk assessment. Offered patients had higher `discharge_risk` (0.226 against -0.219), which also affects the score, so they would have scored higher even without navigation. The raw gap of 0.198 overstates the true 0.163. *(plan, association, association-reading)*

**Q4.** Four conditions must hold. Consistency means an offer always means the same plan and calls. No interference means one patient's offer doesn't change another's score. No unmeasured confounding means nothing unrecorded drove both the offer and the score. Positivity (overlap) means every kind of patient had a real chance of either option. The interval also needs a large sample and two reasonably accurate models. The data cannot check no unmeasured confounding, and the conclusions section says the same of consistency and no interference. Overlap is checked only in part. *(identify, identify-reading, estimate-reading, assessment-reading, interpret)*

**Q5.** These are the lines I would change:
- the `navigation_data(...)` line, replaced with loading my own data frame, plus every line that uses `truth` (data-heading)
- the `covariates` list (association)
- `navigation_protocol()`, replaced with my own `StudyProtocol(...)`, for which the page gives no example (protocol-heading)
- `frame` and the outcome, treatment and adjustment column names in `PointTreatment` (identify-heading)
- the learners in `ModelSpec` and `q_bounds` set to my outcome's range (estimate-heading)

The `truth` lines also appear in the association, estimate and failure-mode cells, so I'd have to hunt for them. *(data-heading, association, protocol-heading, identify-heading, estimate-heading)*

**Q6.** The page does not show these things:
- the effect of completing the calls, as opposed to being offered
- the effect among offered patients only
- the effect at other hospitals
- how the method performs in general, since this is one simulated sample

The refutation checks can't rule out a missing confounder, and neither the E-value nor the simulated-confounder surface bounds the bias. *(interpret, refutation-heading, evalue-reading, simulated-confounding-heading)*

**Q7.** When only one model is too simple, the estimate stays near the truth: 0.164 and 0.167 against a true 0.163, and both intervals contain the truth. That's because the correction step needs only one good model, though the interval can then be too narrow or too wide. When both are too simple, the estimate is biased (0.144, a miss of 0.019) and the interval (0.130, 0.158) excludes the truth. Over 200 draws, that interval covered the truth only 30 times, and the estimate was worse than plain regression. *(failure-heading, failure-mode, failure-reading, failure Details)*

## 3. Structure from the headings

From the headings alone, I'd describe the page like this:
1. The page states the question and answer up front (At a glance, The question).
2. It looks at the data and shows why a raw comparison fails.
3. It sets up and runs the estimate, then shows what goes wrong with bad models.
4. It runs checks: the fit, attempts to break it, and a missing confounder.
5. It says what we can conclude and why to trust the method.
6. "Go deeper" holds four optional robustness checks, followed by next steps.

That is a sensible arc, and I'd mostly predict it correctly.

These headings did not predict their content:
- **"The data"** opens with imports and a note about seeds, before any data appears.
- **"Set up the analysis"** hides the most important content on the page: the list of conditions the answer depends on (identify). I'd skim past it expecting boilerplate.
- **"How we know the method works"** promises evidence, but the section says that no study covers this page's models or fold count. It reads closer to "how far the method has been tested".
- **"Does capping extreme weights change the answer?"** uses "weights", which the page never introduced.
- **"Simulate a hidden confounder"** suggests a check of confounding, but the reading says the main axis does not measure confounding.
- **"Where to go next"** has a "Cross-fitting" link that is about shared navigator teams, not out-of-fold predictions.

**At a glance:** yes. It gave me the answer (0.167, 95% CI 0.156–0.177), the naive comparison (0.198), and the main caveat before any code. I could have taken that paragraph to my manager.
