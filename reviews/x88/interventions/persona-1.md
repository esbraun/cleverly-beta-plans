# Reader review, persona 1: data scientist, no causal-inference training, needs a manager answer by tomorrow

## 1. Flags

### Blocking

| cell | quoted text | why it blocks me |
| --- | --- | --- |
| title | "Policies instead of treat-all" | "treat-all" is jargon. The page never says that it means "offer navigation to every patient". |
| title (At a glance) | "choose next year's navigation standard" / "who got navigation" | I am not told what "navigation" is until the next section ("a bedside plan and two navigator calls"). In the summary I would forward to a manager, it is an undefined word. |
| title (At a glance) | "Giving each patient half a level more navigation, within a staffing capacity of 5, raises a composite score" | "Level", "capacity of 5" (5 of what?), and "composite score" are all undefined here. The plan cell explains only "level", and only partly. I cannot repeat this bullet to anyone. |
| title (At a glance), interpret | "The answers start from different reference points, so they do not rank the proposals." | The office has to choose one proposal, and the page says its numbers cannot rank them. It never says what to do instead: what extra analysis or cost data would make the three comparable. I have no conclusion to give my manager. |
| title, interpret | "raise the score by 0.115" | Nowhere does the page say whether 0.115, or 0.025, is a large change on this 0-to-1 score. I don't know if the nudge's 0.025 is worth doing. |
| plan | "W is the recorded characteristics, A the navigation decision" | A is defined as a "decision", but in the data it is an offer coded 0/1, and in Proposal 3 it is a continuous level. The graph never gets the second meaning. |
| data | `law = nonlinear_bounded_dgp()`, `effect_of_offer(latent)`, `law.expectation(...)`, `latent[:, 0] > 0` | I don't know what "law", "dgp", or "latent" are. The comment says to drop lines that use `truth` or `law`, but those lines are spread over six later cells (`against_truth`, `regime_truth`, `incremental_truth`, `dose_truth` in failure-mode, the `exp(-δ²)` lines), and the page names none of them. |
| protocol-heading | "First, describe the study (`StudyProtocol`). The description does not change any estimate" | If it changes nothing, is it required? Could I skip it? The `replace(program, ...)` editing of a ready-made protocol is hard to map onto my own study. |
| protocol output | "causal study protocol: schema 1; 3f91dfe6affe6445"; "intercurrent-event handling", "composite strategy", "interference unit", "consistency" | The hash is called an "ID" only in passing. "Intercurrent event" and "composite strategy" are never explained in plain words, and consistency and interference are defined only two cells later. |
| identify-heading | "then the plans to compare (`RegimeContrast`)" / "positivity for the regime" | "Regime" is never defined in plain words. I guessed "plan/rule". |
| regime-fit output | "identification: explicit-adjustment; identified regime-indexed plug-in functional ...", "required nuisances", "outcome family: gaussian; fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "propensity truncated to ...; ATT/ATC", "multiplier bootstrap" | The reading says where the answer is (`psi`), which helps. It says nothing about the rest of the block. "Outcome family: gaussian" on a 0-to-1 score worries me, and nothing tells me whether to worry. |
| regime-fit-reading | "The `support` column reads `experimental`, because no validation study covers a rule like this on a 0-to-1 score." | Can I report the number or not? The page explains why the label appears but not what it means for trusting or reporting the result. |
| regime-fit output | `ate_regime[...]`, later `ate_ipsi[...]`, `ate_policy`, `ey_policy` | Estimand labels. `ey_policy`/`ate_policy` are explained in dose-data-reading, but "ipsi" and "regime" never are. |
| regime-fit (code) | `PolynomialFeatures(2), LogisticRegression(C=1000.0, ...)` | The text says "squared and pairwise terms" but not why, or why C=1000. Do I copy this for my data? |
| regime-support (Details) | "The fitted model's smallest probability of an offer is 2.664e-06 ... That patient got usual support, so the value adds no weight to offer to all." | I don't follow why a near-zero probability is fine here, or what I should check on my own data. |
| incremental-fit-heading | "The calibration slope asks whether ..." | This "heading" cell is only a definition. It never says the next cell fits the nudge and runs its checks. |
| incremental-identify-reading | "Running the nudge would also mean estimating each patient's current odds, which this analysis does not cover." | This is a major practical limit for actually running the nudge, and it gets one sentence with no next step. |
| dose-data | `make_shift_dose(... policies=...)` and the column rename | The raise runs on a different simulated dataset with renamed `Y/A/W1..`. I can't tell what my own data would need to contain: an intensity column? on what index? |
| dose-data-reading | "5.1% fall below zero, which on this index means a low level" | Negative navigation intensity makes no sense to me, and "this index" is never defined. |
| dose-data-reading | "The capped and uncapped half-level raises add the same navigation but differ in value" | This contradicts the cap section: the capped raise holds back 2.5% of patients, so it does not add the same navigation. |
| dose-fit-heading | "The outcome model matches how these scores were simulated; on real data, use a flexible one." / "`CrossFitting(enabled=False)`, because out-of-fold estimates here make the standard error too large" | Proposal 1 told me cross-fitting protects the estimate. Here it is switched off and the outcome model is tailored to the simulation. For my own data I don't know whether to cross-fit, or which outcome model to use. |
| dose-identify output | "d is piecewise smooth invertible (Diaz, Williams, Hoffman & Schenck 2023, Assumption 4)" | The reading paraphrases it, but "d" is never defined. |
| dose-identify-reading | "a cap computed from the data answers another question" | Which question? Not said. |
| shift-support-heading | "a raise of δ has a true effective sample size of exp(-δ²)" | This holds only for the simulation. It is printed as if it were a benchmark, and I have no equivalent for real data. |
| shift-support-reading | "The average weight should be 1." | Why? And how far from 1 is "far"? 1.08 is called a little high, but no threshold is given. |
| sensitivity-heading | "`cf_d`, the share of the variation in the patients' weights that only it adds" | I can't picture this strength or estimate it for a real hidden factor. |
| bound-reading | "a confounder would need both strengths that large to erase the effect ... But a confounder that explained all the remaining score variation would need a weight-side strength of only about 0.17, less than `prior_utilization`'s." | The two sentences pull in opposite directions, and there is no plain conclusion. Is the screen's result robust to a missing confounder or not? |
| bound-reading | "The nudge and the raise have no such bound." | So two of the three answers have no check against hidden confounding. The page doesn't say what to report about that. |
| refute-heading | "The same checks, and a column of pure noise (`random_common_cause`), also run on offering everyone and on the nudge, at 20 refits each." | No code or output on the page shows these runs. A claim with no evidence I can see. |
| refute-regimes output | "subset: scatter ratio rho = 0.8405" | The name `rho` is reused from the sensitivity section with a different meaning, and the reading converts it to "0.0026 against 0.0031" without naming rho. |
| generated | `BoundedAdjustmentOutcome(effect=0.5)` "log-odds scale" → "true value 0.0498" | I can't connect effect=0.5 to 0.0498, so I don't know what value to choose for "an effect size you care about". |
| generated (Details) | "The screen and the nudge read outside the bias band, with standardized biases of 0.495 and 0.2136." | The longer test flags bias in the screen, the headline result, and this sits in a collapsed dropdown that points to a repository I can't see (`reviews/x86d/`). The main text should say what this means for the screen's 0.115 and whether I should change the outcome model. |
| surface-intro / sensitivity-reading | heading "Simulate a hidden confounder"; reading "the move comes from mislabeled offers, which is a data error rather than confounding" | The section calls itself a hidden-confounder test, then says its result is not about confounding. I don't know why I ran it or what to tell anyone about the 6.1 standard-error shift. |
| sensitivity-other-reading | "Neither has a bound to read these moves against." | The output (a 6.4 SE shift for the nudge) has no reading I can act on. Is the nudge result fragile? |

### Tell

| cell | quoted text | tell row |
| --- | --- | --- |
| title, plan, identify-reading, interpret, bound-reading | "which the data cannot check" (and variants) | repeated defensive caveats |
| title, dose-data-heading, interpret | "do not rank the proposals" / "Do not compare its numbers with the other two" / "Do not rank the proposals by these numbers" | repeated defensive caveats |
| regime-fit Details, nudge-model, shift-support Details | "A simulation we ran for this page ..." | repeated defensive caveats (the same hedge three times) |
| generated-reading | "0.0511 against 0.0498 for the screen, 0.0164 against 0.0163 for the nudge, and 0.2472 against 0.2437 for the raise" | output restated digit by digit |
| failure-reading | "the gap's standard error, 0.0047, is far below each estimate's 0.0133" | output restated (mild) |
| shift-support Details | "The fitted average weights, 1.04, 1.03, and 1.08" | output restated |
| regime-support-reading, dose-fit-reading, incremental-identify-reading, Details | "The check reads the fitted model", "which the check below reads", "the bound covers neither" | abstract vocabulary (the "reads" habit) |
| data (code) | `law`, `nonlinear_bounded_dgp`, "observed-data law" in incremental output | abstract vocabulary ("the law") |
| sensitivity-heading, generated, surface-intro | `cf_y`, `cf_d`, `benchmark`, `rho = 1`, `simulated_outcome`, `plasmode`, `BoundedAdjustmentOutcome`, `GaussianAdjustmentOutcome`, ... | backticks on many tokens in one paragraph |
| sensitivity-reading | "a data error rather than confounding" | "X, not Y" contrast (one instance, but it undermines its own section) |
| shift-support-heading | "which the code prints as a reference" | narration of the page (mild) |
| title | "At a glance" | possibly the same template on every page (I can't judge from one page) |

### Minor

| cell | quoted text | issue |
| --- | --- | --- |
| setup-heading | "## The data" over a cell that only imports and sets seeds | The heading lands on setup code. The data arrive two cells later. |
| data-reading | "patients like them would score higher even without navigation" | True in the simulation, but no output on the page shows it. |
| identify | the `conditions()` helper that splits strings on ":" and drops names starting with "with " | Plumbing I'd have to understand to adapt. Why doesn't the library return short names? |
| regime-fit-heading | "A correction step uses the treatment model to remove the bias the outcome model leaves" | Fine, but the step is never shown or named again. |
| regime-support-reading | "The check reads the fitted model, which can smooth over thin spots." | It never says what I should do about that. |
| incremental-fit-reading | "as 'Why the nudge needs a good treatment model' under Go deeper shows" | A forward reference to a section that is easy to miss. |
| dose-fit-reading | "A missing warning does not prove overlap, which the check below reads." | The check is two sections below, after the cap section. |
| nudge-model | "Monte Carlo standard error" | Not defined. |
| bound Details | "An E-value needs a contrast of two treatment arms" | "E-value" is not defined, and I didn't know to look for one. |
| refute-regimes-reading | "20 refits measure a spread only to within about a sixth" | Unclear: a sixth of what? |

## 2. Quiz answers

**Q1. What decision or question does this analysis answer?**
A regional health plan must choose next year's navigation standard from three proposals: a screen (offer only to patients with above-average discharge risk), a nudge (double each patient's odds of an offer), and a raise (half a level more intensity, capped at 5). The page estimates how much each would change the average 30-day transition score against its own reference: no one offered for the screen, current practice for the nudge and the raise. It does not answer "which one to choose", because the references differ. (title, plan, why-not-ate, interpret)

**Q2. What is the answer, with its uncertainty, in manager words?**
On a score from 0 to 1 (call it 0 to 100 points):
- Offering navigation only to higher-risk patients would raise the average score by about 11.5 points (95% CI 10.5 to 12.4) compared with offering it to nobody. That is about two thirds of the roughly 17 points from offering everyone, with offers to about half the patients.
- Doubling everyone's odds of an offer would add about 2.5 points (2.3 to 2.7) over today.
- Half a level more navigation, capped at 5, adds 0.777 (0.751 to 0.803) on a different composite score from separate simulated data, so it can't be put on the same scale.

These hold only if the recorded characteristics capture everything that drove both who got navigation and the score. The page doesn't say whether these sizes matter in practice. (title, regime-fit-reading, incremental-fit-reading, dose-fit-reading, interpret)

**Q3. Why is the simple comparison wrong here?**
Teams already offer navigation more often to higher-risk (flagged) patients (58.1% against 38.3%), and those patients would score higher even without it. The raw offered-minus-not-offered gap, 0.199, therefore overstates the true effect of offering everyone, 0.163. The "offer everyone vs no one" effect also doesn't answer the proposals: higher-risk patients gain more, so the screen's value depends on whom it picks, and the nudge and the raise start from current practice. (plan, data, data-reading, why-not-ate)

**Q4. What must be true, and which conditions can the data not check?**
The data cannot check these:
- no unmeasured confounding, meaning nothing unrecorded drove both navigation and the score
- consistency, meaning navigation is the same plan for everyone who gets it
- no interference, meaning one patient's offer doesn't change another's score

(plan, identify-reading, interpret)

These the data can partly check, or they are fixed by design:
- Overlap. For the screen, flagged patients had a real chance of an offer and the others a real chance of usual support. For the raise, raised levels fall where similar patients actually received levels. (identify-reading, regime-support, dose-identify-reading, shift-support)
- The rule and the capacity are fixed in advance and do not come from the data. (identify-reading, dose-identify-reading)
- The nudge needs an accurate treatment model. Calibration cannot fully check this. (incremental-identify-reading, incremental-fit-reading, nudge-model)
- The raise must not collapse a range of levels into one. (dose-identify-reading)

The intervals are valid in large samples when both models are reasonably accurate. (regime-fit-reading)

**Q5. Which lines would you change for your own data?**
- data: replace `navigation_data(...)` with `pd.read_csv(...)` and delete `law`, `effect_of_offer`, `screen_truth`, and the true-value prints. The `flagged` threshold may change. (data)
- protocol: fill the ten `StudyProtocol` fields. (protocol comment)
- identify: `outcome`, `treatment`, `adjustment` column names, and the `Rule` lambda (the risk column and the cut-off 0). (identify)
- regime-fit: the learners and `q_bounds`. (regime-fit comment)
- incremental: the multiplier `Incremental(2.0)` and its protocol text. (incremental-identify)
- dose: the data loading and rename, the `adjustment` columns, the `Shift` sizes and `cap`, the learners, `density_bins`. (dose-data, dose-identify, dose-fit comments)
- sensitivity: the benchmark covariates. (bound comment)
- generated: `effect=0.5`. (generated comment)

I'd also have to remove every `against_truth`, `*_truth`, and `exp(-δ²)` line in later cells, which the page tells me only once, in data.

**Q6. What should you not conclude from this page?**
- Don't rank the three proposals by these numbers, since they have different references, and the raise uses a different score on different data. (title, dose-data-heading, interpret)
- Don't assume the results hold for another cut-off, multiplier, raise size, or capacity, or say anything about cost in navigator hours. (interpret)
- Don't treat one simulated sample as proof the methods work in general. (interpret)
- Don't read the placebo and subset checks as ruling out a missing confounder. (refute-heading)
- Don't treat the flip test as a measure of confounder strength. (sensitivity-reading)
- Don't assume the nudge analysis covers the work of estimating each patient's current odds in deployment. (incremental-identify-reading)

**Q7. Why can't 0.171 judge the three proposals, and what does each need from the data?**
The 0.171 compares offering everyone with offering no one. The office can't staff that. Effects differ by patient (higher-risk patients gain more), so the screen's value depends on whom it picks, and no rescaling of 0.171 gives it. The nudge and the raise are measured against current practice, not against no one, so each needs its own estimate. (why-not-ate) Also, 0.171 is itself an estimate; the true value in the simulation is 0.163. (regime-fit)

What each proposal needs from the data:
- **Screen:** an estimate of the rule-based plan against no offer. It needs overlap for the rule: flagged patients had a real chance of an offer and the others a real chance of usual support, checked by weights and effective sample size (largest weight 26.1, effective sample size 1459). The rule must be fixed in advance from risk recorded before the offer. (identify, identify-reading, regime-support, regime-support-reading)
- **Nudge:** an accurate model of each patient's current chance of an offer, because the policy is built from those chances. It does not need overlap, since its weights stay between 0.5 and 2. (incremental-identify-reading, incremental-fit, nudge-model)
- **Raise:** data that record a continuous navigation intensity, which the offer data don't have. It needs overlap for the raised levels among similar patients, and a capacity taken from the staffing plan, not the data. (dose-data-heading, dose-identify-reading, shift-support)

All three also need no unmeasured confounding, consistency, and no interference. (identify-reading, interpret)

## 3. Structure from the headings

From the headings alone I'd describe the page as: the problem (three proposals, and why the everyone-vs-no-one effect doesn't fit), then the data and setup, then one section per proposal with a "is there enough data" check, then a hidden-confounder section, a plain summary for the office, and finally a "Go deeper" block of robustness and validation checks. That is a sensible order for my task.

Headings that did not predict their content:
- **"The data"** sits over imports and seed-setting; the data arrive two cells later.
- **"Set up the analysis"** also holds the list of conditions the answers rest on (identify), which is more than setup.
- **"Proposal 2"** has no sub-heading for its fit and checks. The cell in heading position is a definition of the calibration slope.
- **"The capacity cap changes the question"** suggests the cap changes what is estimated. The content measures how much the cap costs (0.038).
- **"What if a confounder is missing?"** covers only the screen (and offer-to-all). The nudge and the raise get one sentence saying they have no bound.
- **"Try to break the screen's result"** claims the checks also ran on offer-to-all and the nudge, with `random_common_cause`. The code and output show only the screen.
- **"Simulate a hidden confounder"**: by the page's own reading, the test measures mislabeled offers, "a data error rather than confounding".
- The title, **"Policies instead of treat-all"**, uses "treat-all" without defining it.

Did "At a glance" give me the answer before any code? Mostly yes. It gives all three numbers with 95% intervals, the reference for each, the key untestable assumption, and the true simulated values. It falls short in four ways:
1. It uses "navigation", "level", "capacity of 5", and "composite score" without defining them.
2. It says the numbers can't rank the proposals but gives no next step.
3. It doesn't say whether the sizes matter.
4. It doesn't mention that the longer validation test (in a collapsed dropdown) found the screen's and the nudge's estimates biased beyond tolerance.
