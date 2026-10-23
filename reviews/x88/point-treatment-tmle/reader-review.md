# Reader review: point-treatment-tmle.ipynb

Persona: data scientist, 5 years of Python, pandas, scikit-learn and regression, no formal causal inference, has never used cleverly, has to explain a program's effect to a manager tomorrow.

Overall: I could not get the answer quickly. The page has **no "At a glance" section**, and the answer (0.167, 95% CI 0.156 to 0.177) first shows up in Step 6's output, roughly 400 lines down. Step 12 states it in plain words. The parts between are thick with terms I was never given (estimand, nuisance, influence curve, logit, expit, Riesz representer, ν², Kish, clever covariate, rung). Steps 9 to 11 read like a validation report, not a tutorial. I would read Steps 1 to 6 and Step 12 and skip everything else.

---

## 1. Flags

### Blocking

| # | cell | quoted text | why it blocks |
|---|---|---|---|
| B1 | title | "writes the question as an estimand and fits a targeted maximum likelihood estimator (TMLE)" | The opening paragraph defines neither "estimand" nor what TMLE does. "Estimand" is only defined later, in a Terms table at the end of the plan cell. TMLE is never explained in plain words anywhere. |
| B2 | title | "gives the parameter, the influence curve, and the algorithm" | This is the second sentence of the page and "influence curve" has not been defined. |
| B3 | title | (whole page) | No "At a glance" summary or opening answer. I have to read 11 steps to learn the result and whether I can trust it. |
| B4 | title | "the observed variables from the counterfactual ones"; "$Y^1$ and $Y^0$ ... $Y = Y^A$" | "Counterfactual" and the potential-outcome notation are used with no plain introduction. The table row helps a little, but $Y = Y^A$ is never explained. |
| B5 | title | "all four covariates enter g ... enter Q" | Q and g turn up in the DAG table before they are defined. Q is defined in identify-reading (Step 5), g in the same place. |
| B6 | title | "All four covariates are confounders, because each opens a path A ◀── W ──▶ Y. The analysis must block these paths." | "Confounder", "opens a path" and "block" are graph jargon with no plain meaning. |
| B7 | title | "The outcome mean is the expit of a sum. On the score scale, every covariate therefore modifies the effect. ... change the effect on the logit scale." | "Expit" and "logit scale" are undefined. "Modifies the effect" (effect modification) is undefined. I don't know why I need this. |
| B8 | title | "Step 11 asks how strong it would need to be." | Points forward to sensitivity analysis without saying what that is. |
| B9 | plan | "the ATT ... the ATC" | Spelled out only as "the effect among the patients who received the offer". Acceptable, but the abbreviations then appear everywhere with no reminder. |
| B10 | plan | "It equals the ATE when the regression model is correct and has no effect modification." | This is the key reason my usual approach (a regression coefficient) is wrong, and it rests on an undefined term. |
| B11 | plan | "identification assumption" table: consistency, no interference, positivity | "Identification" is never defined. "Consistency" here is not the statistical meaning of consistency I know, and the page uses both meanings (Step 7, "consistent through g"). |
| B12 | plan (Why this method) | "point-treatment TMLE ... longitudinal TMLE"; "a stochastic or modified policy"; "nuisance functions"; "logistic fluctuation"; "Wald interval from the targeted influence curve" | Almost every row uses a term the reader doesn't have. "Nuisance" is defined only in the next table. "Fluctuation" is never defined. I can't use this table to understand the choices. |
| B13 | plan (Terms) | "targeting: a small update to Q, weighted by g, that removes the first-order bias of the plug-in estimate" | "First-order bias" and "plug-in estimate" are undefined. The definition is circular for a newcomer. "Targeting" is library and method vocabulary. |
| B14 | plan (Terms) | "influence curve: each row's contribution to the estimate's error" | Better, but it still doesn't connect to anything I know (e.g. a per-row residual-like term). |
| B15 | data | "`navigation_data` draws the rows of the generator `make_nonlinear_bounded`" | Doesn't tell me what to swap in for my own data: frame plus truth comes from a helper. There is no hint that I would use `pd.read_csv` and drop `truth`. |
| B16 | data-reading | "the choice of estimand changes the answer" | Fine as a statement, but nowhere does the page tell me which estimand to report to my manager in my own case. |
| B17 | association-reading | "Two mechanisms of this law raise the unadjusted difference" | "Law" is abstract vocabulary here (it means the simulated data-generating process) and is used throughout without definition. |
| B18 | protocol-heading | "A `StudyProtocol` records the scientific design ... target-trial terms ... Every result fitted from it carries its fingerprint." | "Protocol", "target trial" and "fingerprint" are library or field vocabulary. Why I need this step, and whether it is optional, is unclear. "the same ten fields" are never listed for me to fill in on real data. |
| B19 | protocol-reading | "The outcome field is the evidence for the score support that Step 6 declares. ... The typed estimand in the next step owns it." | "Score support" and "typed estimand ... owns it" are library-internal language. |
| B20 | identify-heading | "## Step 5: design and identification"; "Identification writes the estimand as a quantity of the observed data" | The heading is jargon. The definition is abstract and I can't tell what the code step does in practice (it states which columns are outcome, treatment and covariates). |
| B21 | identify | `effect = study.identify(ATE(reference=0))` | `identify` is library vocabulary. I can't tell what `reference=0` means beyond guessing "control arm is 0". |
| B22 | identify-reading | "The formula needs two nuisances" | "Nuisance" again, plus `E_W[...]` notation with no plain reading ("average over patients of predicted score if offered minus if not"). |
| B23 | estimate-heading | "`CrossFitting(n_folds=5)` ... `Targeting(q_bounds=(0.0, 1.0))` ... fixes the outcome scale from the protocol" | Which of these settings I would change for my data (e.g. q_bounds for an outcome that isn't 0 to 1, or a binary outcome) is not said. |
| B24 | estimate-heading | "Do not use the default `HistGradientBoostingClassifier` as a treatment learner below 10,000 rows ... The [rules for code cells](../development/example-notebooks.md...)" | Useful warning, but the evidence link points to a contributor page. It doesn't say what I *should* use on my own data, beyond copying `shallow_booster`. |
| B25 | estimate (output) | "stacked CV-TMLE (Levy) ... targeting: pooled ... propensity truncated to [0.0114, 0.9886] ... outcome family: gaussian; fluctuation: logistic (iterative)" | The summary output is mostly unreadable to me. The reading doesn't say which line to look at. It should say "look at the `ate` row: psi, CI, p_value". |
| B26 | estimate-reading | "The summary names the construction as stacked CV-TMLE. The nuisances are cross-fitted over 5 folds, and one targeting step runs on the pooled out-of-fold predictions. The propensity truncation bound is [0.0114, 0.9886]." | The first lines after the key output restate machinery. The plain conclusion ("the offer raises the score by about 0.17 on a 0 to 1 scale, 95% CI 0.156 to 0.177") is not given here in words a manager understands. "Propensity" and "truncation" are not yet defined. |
| B27 | estimate-reading | "asymptotically valid under positivity, the declared independence of the rows, and a rate condition on the nuisances ... shrink faster than $1/\sqrt{n}$" | The condition my CI depends on is stated in jargon. I cannot tell whether it holds for my data or how I would check it. |
| B28 | failure-heading | "Double robustness means that the TMLE point estimate stays consistent when *either* Q *or* g is consistent. The reason is the remainder of the estimator" | "Consistent" (statistical sense) and "remainder" are undefined. This collides with "consistency" the assumption. |
| B29 | failure-mode | `from cleverly.learners import thread_limit` / `with thread_limit():` | Unexplained step: why is a thread limit needed around a LinearRegression fit? |
| B30 | failure-reading | "Neither of its nuisances is consistent, so targeting cannot remove the product of their errors." | Conclusion in jargon. A plain version would be "if both models are too simple, the estimate is biased and its interval can miss the truth". |
| B31 | failure-reading (caution table) | "the influence-curve interval need not be valid. [DR-TMLE] addresses this only in [the listed cases]" | DR-TMLE is undefined and I don't know what to do about it. |
| B32 | assessment-heading / assessment | "The assessment ... holds its diagnostic reports ... support report ... score check confirms that targeting solved its equation." | "Support", "score equation" and "solved its equation" are undefined. Why I care isn't said. |
| B33 | assessment (output) | the Kish table, "residual-multiplier load", "clever covariate", "Bonferroni", VERDICT paragraphs | Huge output with no guide to what to look at. The reading picks some numbers but doesn't say which ones I would check on my own data or what a bad value looks like (beyond calibration slope). |
| B34 | assessment-reading | "The effective-sample-size ratio is 0.869 ..." | ESS is not defined, and no threshold or interpretation is given. Is 0.87 good? |
| B35 | assessment-reading | "The report gives no positivity verdict, because no universal cutoff applies." | So what do I conclude about overlap? The page leaves me with no decision. |
| B36 | truncation-heading | "Truncation clips each fitted propensity into a bound ... The code retargets the estimate" | "Propensity" was used many times before this, and the plain meaning (probability of getting the offer given the covariates) is never stated. "Retargets" is library vocabulary. |
| B37 | truncation-reading | "from the default rule $5 / (\sqrt{n} \log n)$" | A formula with no purpose for my task. Fine for a Details block. |
| B38 | refutation-heading | "## Step 10: refutation, what a refit can show" | "Refutation" in this sense is library or field vocabulary. The purpose of running 60 refits is unclear for my deliverable. |
| B39 | refutation (output) | "rung L0", "verdict descriptive" | "Rung" is library vocabulary. "Descriptive" as a verdict is meaningless to me. |
| B40 | refutation-reading | "The registry of evidence behind a verdict holds no row for this configuration. Its scope sentence names the field that differs, the method `TMLE`." | Pure library internals. I cannot tell why a TMLE fit isn't covered when the page is about TMLE. |
| B41 | generated-outcomes | `BoundedAdjustmentOutcome(intercept=-0.5, effect=0.4, adjustment_scale=0.5)`; "a Beta draw"; "plasmode" | What this is for, and how I would choose these numbers on my data, is not explained. "Plasmode" is undefined. |
| B42 | generated-outcomes-reading | "bias in SD units ... band (-0.2, 0.2) ... level `L1` ... `L2` ... The bands are calibrated at 400 draws." | Library vocabulary (level, band). The outcome is "no verdict", so what did I learn? |
| B43 | sensitivity-heading | "`cf_d` — the share of the Riesz representer's second moment"; "$\nu^2$"; "gain statistics"; "Chernozhukov et al. ... Remark 8" | The Terms table for this step defines one jargon word with another. Riesz representer and ν² are unusable for me. |
| B44 | sensitivity-reading | "A share cannot exceed 1, so the benchmark clips `cf_y` to 1.0000. This strength means that the hidden confounder explains all of the remaining outcome variation." | Confusing: the benchmark says a confounder like discharge_risk would explain *all* outcome variation, yet the bound is fine. I can't turn this into a sentence for a manager. |
| B45 | sensitivity-reading | "The analysis supports one statement. On this draw, a hidden confounder as strong as `discharge_risk`, at the worst alignment, does not move either one-sided limit to zero." | This is the closest the page gets to a plain sensitivity conclusion, but "one-sided limit" and "worst alignment" are jargon. |
| B46 | evalue | E-value output and reading | The E-value isn't defined in plain words before use. "Risk-ratio association of 3.23" has no anchor. The page itself says it cannot tell whether 3.23 is large. |
| B47 | simulated-confounding / reading | "a latent variable whose recorded offer the call flips"; "induced treatment association"; "misclassification" | I can't follow what this surface does. The page concludes I should not read the treatment axis, and that the surface is "qualitative" and doesn't bound bias. So why is it here? The purpose of the step is unclear. |
| B48 | method-evidence | "registered study", "review probe" | Library or project vocabulary. A review probe path (`reviews/notebook-review/probes/...`) is cited as evidence repeatedly. As a user I cannot see or run it. |
| B49 | estimate-reading, failure-reading, assessment-reading, sensitivity-reading | references to `reviews/notebook-review/probes/...` scripts and `summary.log` | Evidence points into a review directory a user doesn't have. "`summary.log` labels the TMLE fits as 'Step 8'" is a contributor note. |
| B50 | interpret | "raise the mean score by 0.167 of the maximum score" | Close, but it would help to say "16.7 percentage points of the maximum score" and to put this in the opening. |
| B51 | whole page | code to change | No cell says "for your own data, change these lines". I had to infer it: `frame` loading, the column names in `PointTreatment`, `covariates`, `q_bounds`, the protocol, and removing every `truth[...]` line. |
| B52 | where-next | "for the same question at network scale, where patients share navigator teams" | "Network scale" is unexplained. Does it mean interference or clustering? |

### Tells

| # | cell | quoted text | tells row |
|---|---|---|---|
| T1 | setup-reading, data-reading, association-reading, protocol-reading, identify-reading, estimate-reading, failure-reading, assessment-reading, truncation-reading, refutation-reading, generated-outcomes-reading, sensitivity-reading, evalue-reading, simulated-confounding-reading | "**What this output tells you.**" (14 times) | fixed boilerplate opener |
| T2 | plan | "## Why this method" table of features and choices | a table where a sentence fits |
| T3 | plan | "Each choice below follows from a feature of the problem." | generic signpost |
| T4 | failure-reading | one-row-ish "caution / why" table | a table where a sentence fits |
| T5 | interpret | "The table gives the answer and its limits." | narration of the page |
| T6 | failure-heading | "Name the mechanism before reading the numbers." | narration of the page |
| T7 | data | "The table gives the variables in time order" (title cell) | narration of the page |
| T8 | estimate-heading | "The configuration is written out in full." | narration and abstract vocabulary |
| T9 | assessment-heading | "The code prints the rows that need attention and three reports." | narration |
| T10 | association-heading | "The code compares the arms before any adjustment." | narration |
| T11 | refutation-reading | "The Step 6 estimate is 0.1666." plus per-test restatement tables | output restated digit by digit |
| T12 | generated-outcomes-reading | table restating true value, mean, bias, interval already printed; the 400-draw paragraph with many decimals | output restated digit by digit |
| T13 | sensitivity-reading | the benchmark table restating every printed number | output restated digit by digit |
| T14 | simulated-confounding-reading | "the estimate falls from 0.1666 to 0.1591, 0.1433 and 0.1088 as the outcome association rises from -0.0019 to -0.3899, -0.6338 and -0.8208" | output restated digit by digit |
| T15 | evalue-reading | quantity/value table repeating 3.2345 and 3.0720 | output restated, and a table where a sentence fits |
| T16 | truncation-reading | "From 0.0010 to 0.0500 the truncated fraction is 0.0000 ... estimate stays at 0.1666 ... 0.0417 ... 0.1674" | output restated |
| T17 | estimate-reading, failure-reading, assessment-reading, sensitivity-reading (x3), refutation-reading, interpret | "One draw is not a coverage result", "One draw shows a pattern, not a property", "on this draw" (6+ times), "one law is not a general result", "a general performance claim ... from one synthetic draw" | repeated defensive caveats |
| T18 | estimate-reading | "asymptotically valid under positivity, the declared independence of the rows, and a rate condition on the nuisances" | stacked qualifiers (the exact example in the tells table) |
| T19 | association-reading | "The arms differ before the offer. The mean `discharge_risk` is 0.226 among offered patients and -0.219 among the others." | runs of one-idea sentences (the exact example) |
| T20 | protocol-reading | "A fit cannot recover that support from the data. The protocol does not store the contrast. The typed estimand in the next step owns it." | runs of one-idea sentences |
| T21 | sensitivity-reading | "The analysis supports one statement." | generic signpost or summary closer |
| T22 | interpret | "The analysis does not support these conclusions:" with 6 bullets | checklist of what is not concluded |
| T23 | throughout | "the law", "the synthetic law", "this law", "the mechanism", "the configuration", "the reading" | abstract vocabulary |
| T24 | refutation-reading, simulated-confounding-reading, failure-reading, plan | "the treatment axis moves the estimate by misclassification of the offer and not by confounding"; "a bias, not sampling variation"; "the effect of offering navigation, not of receiving it"; "a reference and not an equivalence"; "concentration, not estimator information"; "not from a hidden confounder"; "that the estimator recovers a null, not that ..." | "X, not Y" as a habit |
| T25 | throughout | backticks on output tokens: `L0`, `descriptive`, `t`, `623fc2c240615d26`, `P(g < t)`, `nuisance fits look reasonable`, `L1`, `L2`, `passed` | backticks on every output token |
| T26 | headings | "Step N: ..." numbered method steps; the "What this output tells you" mold | same template on every page |
| T27 | title | "## The situation", "## The question", "## Why this method", "## Terms" in a fixed mold | same template (likely) |

### Minor

| # | cell | quoted text | issue |
|---|---|---|---|
| M1 | title | "transition-navigation protocol" | "Protocol" here means the program and later means a library object. Confusing double use. |
| M2 | title | "They used a recorded risk process" | It isn't clear what a "risk process" is. |
| M3 | data | `frame, truth = navigation_data(n=3_000, seed=21)` | It isn't obvious that `truth` exists only for simulated data. |
| M4 | data-reading | "a negative `age` is below the average age" | Odd. It would help to say the covariates are standardized. |
| M5 | estimate | `n_jobs=1` | No word on whether I can raise it. |
| M6 | estimate (output) | "p_value <1e-4" | Never interpreted. |
| M7 | refutation-heading | "Each test runs 20 refits by default, so this cell refits the Step 6 fit 60 times." | No runtime estimate. Is it slow? |
| M8 | generated-outcomes-reading | "Each test takes about 20 minutes at 400 draws" | Useful, but buried. |
| M9 | sensitivity-reading | "the law's value is about 4.83 ... the robustness value would be 0.431" | Detail that slows reading. It belongs in a Details block. |
| M10 | simulated-confounding-reading | the explanatory paragraph sits before the "**What this output tells you.**" label | Inconsistent with the other cells. |
| M11 | method-evidence | placed between Step 11 and Step 12 | It interrupts the path to the answer. |
| M12 | interpret | "the review probe supports this configuration on this law" | Jargon in the final answer. |
| M13 | where-next | `result.save()` and `cleverly.load()` | Fine. Could note saving is optional. |

Counts: **blocking 52, tell 27, minor 13.**

---

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
The program sponsor must decide whether to offer transition navigation to every eligible discharge. The question is how much the mean 30-day transition score would change if every eligible discharge got the offer instead of usual support (the ATE). Cells: plan, interpret.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to everyone would raise the average 30-day transition score by about 0.167 on a 0 to 1 scale (about 17% of the maximum score). The 95% confidence interval is 0.156 to 0.177, and that interval reflects sampling variation only. Cells: estimate, interpret. (The manager wording is mine, but the numbers and "share of maximum" come from interpret and the title cell's variable table.)

**Q3. Why is the simple comparison wrong here?**
Discharge teams gave the offer more often to patients with higher `discharge_risk` (mean 0.226 vs -0.219), and that covariate also changes the score. The raw difference (0.198) therefore mixes the effect with baseline differences. It also overstates the average effect because the offered patients gain more than average. Cells: association-heading, association, association-reading, title (confounder sentence).

**Q4. What must be true for the answer to be trusted, and which of those conditions can the data not check?**
- Consistency: the offer always means the same bedside plan and two contacts.
- No interference: one patient's offer doesn't change another's score.
- No unmeasured confounding: the recorded baseline variables capture every common cause of offer and score.
- Positivity: every kind of patient has some chance of each arm.
- For the interval: independent rows, and models of score and offer that are accurate enough (the rate condition).

The data cannot check consistency, no interference, or no unmeasured confounding. Positivity is only partly checkable through fitted overlap. Cells: plan (assumption table), identify-reading, estimate-reading, assessment-reading, interpret.

**Q5. Which lines would you change to run this on your own data?**
The page never says. Inferred:
- Replace `navigation_data(...)` with my own DataFrame and drop `truth` and every `truth[...]` print (cells data, association, estimate, failure-mode).
- Change `covariates` (cell association).
- Change the `outcome=`, `treatment=` and `adjustment=` column names in `PointTreatment` (cell identify).
- Replace `navigation_protocol()` with my own `StudyProtocol(...)` (cell protocol-heading says "A real analysis calls `StudyProtocol(...)` with the same ten fields", but never lists them).
- Set `q_bounds` to my outcome's range (cell estimate-heading).
- Possibly change the learners (cell estimate-heading's warning about the default classifier below 10,000 rows).

Partially supported. This is mostly my inference.

**Q6. What should you not conclude from this page?**
Not the effect of completing the navigator contacts (only of offering them). Not the effect among those who got the offer (ATT). Not the effect at other hospitals or under other eligibility rules. Not robustness to a hidden confounder that changes the offer more than `discharge_risk` does. Not a pass from the refutation tests. Not a general performance claim from one simulated draw. Also, from the diagnostics: a flat truncation curve doesn't verify positivity, and the placebo doesn't show the estimate is unconfounded. Cells: interpret, truncation-reading, refutation-reading.

**Q7. What happens to the estimate when only one of the two models is too simple, and what happens when both are?**
When only one is too simple (linear outcome model with a flexible treatment model, or flexible outcome with logistic treatment), TMLE still lands close to the truth: misses 0.002 and 0.005, intervals contain 0.163, and over 200 draws the mean error is about 0 with coverage 195/200 and 190/200. The interval is not guaranteed valid in that case. When both are too simple, the estimate is biased: it misses by 0.019 with an interval that excludes the truth, and covers only 30/200 over repeated draws. That is worse than the plain linear plug-in, so targeting with a wrong treatment model can push a wrong outcome model further off. Cells: failure-heading, failure-mode, failure-reading.

---

## 3. Structure from the headings alone

Headings in order:
1. Point-treatment TMLE: did transition navigation improve the experience score?
2. The situation
3. The question
4. Why this method
5. Terms
6. Step 1: set up
7. Step 2: the data
8. Step 3: association first
9. Step 4: write the protocol
10. Step 5: design and identification
11. Step 6: estimate the ATE
12. Step 7: what targeting can repair, and what it cannot
13. Step 8: diagnostics, what the fit can check
14. Step 9: truncation, does the bound drive the estimate?
15. Step 10: refutation, what a refit can show
16. Step 11: sensitivity, what the fit cannot check
17. Method evidence
18. Step 12: answer the question
19. Where to go next

From the headings alone I would describe the page as: a problem setup, then a 12-step method recipe (setup, data, raw comparison, some protocol, some identification, estimate, a technical aside, three kinds of checks, sensitivity), then the answer at the end. It reads as a method procedure, not landmarks for a newcomer.

Headings that did not predict their content, or that I couldn't predict at all:
- **Title, "experience score"**: the page calls it a "transition score" everywhere else.
- **"Point-treatment TMLE"** (title): meaningless to me before reading.
- **"Terms"**: sits inside the plan cell after "Why this method", which already used the terms. It comes too late.
- **"Step 3: association first"**: really "the naive comparison and why it's wrong". "Association" undersells it.
- **"Step 4: write the protocol"**: I expected the program's protocol (the navigation protocol from the situation) and got a library object with a fingerprint.
- **"Step 5: design and identification"**: unpredictable jargon. The content is "tell the library which columns are outcome, treatment and covariates, and list the assumptions".
- **"Step 7: what targeting can repair, and what it cannot"**: "targeting" is library or method vocabulary. The content is "what happens when the models are too simple", which a heading like that would predict.
- **"Step 9: truncation, does the bound drive the estimate?"**: neither "truncation" nor "bound" means anything to me before reading.
- **"Step 10: refutation, what a refit can show"**: also includes the generated-outcome (simulated and plasmode) tests, which the heading does not suggest.
- **"Step 11: sensitivity, what the fit cannot check"**: the gist is OK, but it hides three different tools (bounds, E-value, simulated confounding surface).
- **"Method evidence"**: unclear. It is project-internal provenance and sits awkwardly before the answer.
- **"Step 12: answer the question"**: accurate, but it should be first.

**"At a glance"**: the page has **no "At a glance" section**. Nothing before the code gives the answer. The first time the estimate appears is the Step 6 output, and the first plain-words answer is Step 12.
