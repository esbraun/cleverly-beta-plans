# Baseline reader review: survey-nonresponse.ipynb

Reviewer persona: the data-scientist card (five years of Python, pandas, scikit-learn and
regression; no formal causal inference; has never used cleverly; must explain the result to a
manager tomorrow). Inputs read: the persona packet and `baseline.reader.md` only.

Cell ids follow the `[cell <id>: ...]` markers. Text before the first marker after `title`
belongs to `title` (it holds "The situation" and "The causal graph"). The `plan` cell holds "The
causal question" and "Why this method".

## 1. Flags

Counts: **blocking 34**, **tell 24**, **minor 12**.

### Blocking

| # | cell | quoted text | why it blocks me |
| --- | --- | --- | --- |
| B1 | title | (whole opening, no "At a glance") | The page never states the answer up front. I first see 0.148 in the Step 6 output, after five code cells and about 400 lines of tables and formulas. |
| B2 | title | "the synthetic law, `missing_outcome_bounded_dgp()`" | "Law" is never defined. I guess "data-generating process", but "this law", "another law", "reference law" recur through the page. |
| B3 | title | "W1 and W2 confound the effect of A on Y" / "W1 also modifies the effect" | "Confound" and "modifies the effect" (effect modification) are used without a plain meaning. Effect modification is the whole reason for Q7, so it needs one sentence. |
| B4 | title | "W3 does not confound A and Y, but the adjustment set must contain it. Without W3, the response model omits a common cause of $\Delta$ and Y" | "Adjustment set" is undefined, and I cannot tell why a variable that does not confound must be adjusted for. The reason (it predicts both response and score) is buried in formula notation. |
| B5 | title | "identification does not use them, because every model adjusts for all of W" | "Identification" is library and field vocabulary with no plain meaning anywhere on the page, yet Step 5 is named after it. |
| B6 | plan | "the conditional effect standardized to the respondents' covariates (Step 7). It is also not an effect in one fixed subgroup. Response occurs after the offer" | Three hard ideas in three sentences. I do not know what "standardized to covariates" means or why "response occurs after the offer" rules out a subgroup effect. |
| B7 | plan | "$\psi = E_W\big[E(Y \mid A = 1, \Delta = 1, W) - \dots\big]$" | Formula with only "inner regression on respondents, outer mean on everyone" as the reading. No plain sentence says: fit a model of the score on respondents, predict everyone's score under both arms, average the difference. |
| B8 | plan | "treatment positivity", "response positivity" | "Positivity" never gets a plain meaning (every kind of patient must have some chance of each arm and of answering). |
| B9 | plan | "point-treatment TMLE. No time-varying treatment or confounding needs a longitudinal fit" | TMLE is never expanded or explained in plain words. "Point-treatment" and "longitudinal fit" are undefined. |
| B10 | plan | "double robustness: the estimate is consistent when Q is correct, **or** when the product $g \cdot \pi$ is correct for each arm" | "Consistent" in the statistical sense, Q, g, and the product $g\cdot\pi$ are not explained in words. I cannot say this to my manager. |
| B11 | plan | "Targeting updates the initial outcome regression along the clever covariate ... the estimate solves the estimated efficient influence-curve equation. The interval needs the product of the errors ... to shrink faster than $n^{-1/2}$." | Clever covariate, efficient influence curve, rate condition: none is meaningful to me, and it sits in the main reading, not a Details block. |
| B12 | plan | "[targeting] the update of Q along H that removes the first-order bias of the initial fit" | The glossary definition uses more undefined terms (H, first-order bias). |
| B13 | protocol-heading / protocol | "A `StudyProtocol` records the scientific design before any model runs" | Why I need this step is unclear. The code changes text strings; nothing in the estimate depends on them except a fingerprint. I would not know whether to skip it for my data. |
| B14 | protocol-reading | "The first line gives the fingerprint `1f8351d839cc8afe`. The fit of Step 6 carries the same fingerprint." | The output reading says what to look at but not why it matters. |
| B15 | protocol-reading | "Non-response is not an intercurrent event ... composite strategy ... That analysis needs a regression on survival before the response model" | "Intercurrent event", "composite strategy" and "regression on survival before the response model" are undefined. A long death digression on a page whose data has no deaths. |
| B16 | identify | `effect = study.identify(ATE(reference=0))` | "identify" is library vocabulary. The page never says in plain words what this call does (checks the design and writes down the formula and assumptions). |
| B17 | identify output | "identified by explicit-adjustment" / "required nuisances" | "explicit-adjustment" has no meaning given. "nuisance" is in the glossary, which helps, but I still see unfamiliar labels in every output. |
| B18 | estimate-heading | "`Targeting(q_bounds=(0.0, 1.0))` ... the logistic fluctuation works on this range" | "Logistic fluctuation" undefined. I cannot tell what to set if my score is 0 to 100 or unbounded. |
| B19 | estimate-heading / estimate | the settings table and `ModelSpec(...)` | No hint which lines I must change for my own data (learners? `q_bounds`? seed?) versus which I keep. |
| B20 | estimate-reading | "`stacked CV-TMLE (Levy)` ... `targeting: pooled` confirms the fold layer" | "Stacked CV-TMLE", "Levy", "pooled targeting" and "fold layer" are undefined. The reading tells me this line is confirmation without saying of what I should worry about. |
| B21 | estimate-reading | "The review probe `reviews/notebook-review/probes/sn-bounded/probe.py` repeats this fit on 500 draws. The interval covered the ATE on 478 of 500 draws." | I do not know what a "review probe" is (defined only in Method evidence, much later) and I cannot open a repo path from a rendered tutorial. "Coverage" is not explained (478/500 = 95.6%, which is the point). |
| B22 | failure-reading | "The complete-case target is 0.1711 for the respondents of this draw, and 0.173 in the population." | 0.173 appears from nowhere; no cell computes it. |
| B23 | failure-reading | "with a Monte Carlo SE of 0.00023" | "Monte Carlo SE" undefined. |
| B24 | assessment-heading / assessment | "`include_retargets=True` adds the operations that reuse the cached nuisance predictions without a refit. The `arguments` mapping configures the two missingness operations that Step 10 reads." | "Retargets" undefined. The `gamma`/`arm_gamma` arguments appear here, two steps before they are explained. I would not know what values to pass. |
| B25 | assessment output / assessment-reading | the Kish table: "Kish-equivalent rows", "residual-multiplier", "h0", "score-mask rows", "max \|w h\|", "structural zeros", and the long VERDICT paragraph | The reading never covers this table or the first VERDICT. I cannot tell whether "930.0 Kish-equivalent rows out of 3051" is good or bad. |
| B26 | assessment-reading | "A `completed` row ran, and is not a pass." | Then what do I do with eleven `completed` rows? The page never says how to read them or where. "needs attention: ()" is never read either. |
| B27 | refutation-heading | "A check prints a verdict only where the evidence registry covers the fit ... So each reading below is descriptive." | "Evidence registry", "registered rows" and "descriptive" are library vocabulary. Why run a 60-refit step that cannot give a verdict? The purpose is unclear. |
| B28 | refutation output | "rung", "L0", "ok -" | Column headers never explained. |
| B29 | refutation-reading | "The call then needs that declaration, `observation_reads=` ... The roadmap item [F12]" | Contributor content (a roadmap item, a keyword I would never use) inside a tutorial. |
| B30 | refutation-reading / generated-outcomes | "held design", "plasmode", "a Beta variable", "frozen at the fitted one", "BoundedAdjustmentOutcome", "phi 20" | None defined in plain words. "Plasmode" is a term of art I have never met. |
| B31 | generated-outcomes-reading | "`simulated_outcome` is the one test whose reading the registry licenses and that fails its verdict ... The boosted outcome learner is the likely cause ... The page does not run the control that would show it." | A failed check is reported and then left unresolved. I cannot tell whether this should change my trust in 0.148. No plain conclusion. |
| B32 | sensitivity-heading | "The missingness curve is a pattern-mixture analysis ... `gamma` ... the shift added to the logit of the fitted respondents' mean ... it is a plug-in" | "Pattern-mixture", "logit of the mean" and "plug-in" are unexplained. `gamma` has no unit I can explain to a manager; the page converts it to score units only in a later code block. |
| B33 | sensitivity-heading / sensitivity output | "`arm_gamma={0: 0.0, 1: -1.0}` ... A positive `gamma` lowers the unobserved navigation-arm mean" with output column `gamma[1]` = -1.0, -2.0 ... | The sign is confusing: a weight of -1 times a positive gamma lowers the mean, and the column shows negative values. I would not know which sign to use for my own worry. |
| B34 | evalue-heading / evalue-reading | "the share of the residual score variation, and of the representer's second moment", "cf_y", "cf_d", "gain_y", "Chinn's odds-ratio relation", "Row T26.continuous licenses no derived estimate", "`limit_licensed` as False" | Representer, the cf_ parameters and "licensed" are unexplained. The key finding (a confounder as strong as discharge risk would make the bound include 0) is not said as a plain conclusion about trusting the result. |

### Tell

| # | cell | quoted text | tells-table row |
| --- | --- | --- | --- |
| T1 | setup-reading, data-reading, association-reading, protocol-reading, identify-reading, estimate-reading, failure-reading, assessment-reading, refutation-reading, generated-outcomes-reading, sensitivity-reading, evalue-reading | "**What this output tells you.**" (12 times) | fixed boilerplate opener |
| T2 | refutation-reading | "**Placebo.**", "**Subset.**", "**Random common cause.**" | bold lead-in labels |
| T3 | interpret | "**The response model reads only baseline variables.**" | bold lead-in labels |
| T4 | plan | "Why this method" two-column feature/method table | a table where a sentence fits (the example named in the tells table) |
| T5 | method-evidence | one-row table "fit on this page / registered study / law of the study ... another law" | a table where a sentence fits |
| T6 | sensitivity-reading | three-row "quantity / value" table | a table where a sentence fits |
| T7 | title | "This notebook builds that analysis from the question to the interpretation." | narration of the page |
| T8 | assessment-reading | "Read the parts in order." | narration of the page |
| T9 | assessment-heading | "The code prints each row that ran or that runs on request. It then prints the support report and the nuisance report." | narration of the page |
| T10 | method-evidence | "The study page gives its law, its nuisance models, and the result of each cell." | narration of the page |
| T11 | refutation-reading | "The mean of the 20 placebo estimates is +0.0009203, with a spread of 0.006121 ... t statistic is +0.6724 on 19 degrees of freedom (p = 0.509) ... 0.9123" | output restated digit by digit (the exact pattern in the tells table) |
| T12 | refutation-reading | "scatter by 0.0034151 ... gives 0.0034171, and the ratio is 0.99941 (p = 0.917)" | output restated digit by digit |
| T13 | generated-outcomes-reading | the 3-row table repeating every number of the three outputs | output restated digit by digit |
| T14 | evalue-reading | "risk ratio of 1.706, with an interval of (1.644, 1.77). Its E-value for the point estimate is 2.8039 ... 2.6735", and the cf_y/cf_d table that copies the output lines | output restated digit by digit |
| T15 | estimate-reading, failure-reading, assessment-reading, sensitivity-reading | "One covered interval is not evidence of coverage", "of this draw" (failure-reading, twice), "on this draw" (assessment-reading table header, sensitivity-reading), "a property of this draw" | repeated defensive caveats |
| T16 | refutation-heading, refutation-reading, evalue-reading, method-evidence, interpret | "descriptive" about ten times; "no verdict" repeatedly | repeated defensive caveats |
| T17 | assessment-reading, evalue-reading | "They do not show that a model is correctly specified ... These outputs are implementation checks. They are not evidence for the identification assumptions." / "A bound of zero width stresses nothing. It is not evidence of robustness." / "These bounds are stress tests. They are not estimates of an actual bias." | repeated defensive caveats, plus "X, not Y" |
| T18 | plan | "The interval needs the product of the errors of Q and of $g \cdot \pi$ to shrink faster than $n^{-1/2}$" | stacked qualifiers in the main reading (belongs in Details) |
| T19 | title, protocol-reading, assessment-reading, method-evidence, evalue-reading | "a teaching device, not a check"; "Non-response is not an intercurrent event"; "A `completed` row ran, and is not a pass"; "a property of the product, not of either factor"; "A review probe is not a registered study"; "stress tests. They are not estimates" | "X, not Y" as a habit (6+ instances) |
| T20 | association-reading | "Patients who did not respond have a mean `discharge_risk` of 0.781. Respondents have a mean of -0.229. Respondents also have more prior utilization, 0.056 against -0.215." | runs of one-idea sentences |
| T21 | protocol-reading | "Non-response is not an intercurrent event. It hides a score that exists. `StudyProtocol` has no field for a missing-data rule." | runs of one-idea sentences |
| T22 | interpret | "not supported" row: four negatives in one cell | checklist of what is not concluded |
| T23 | title, failure-heading, refutation-reading, method-evidence | "the synthetic law", "this law", "a reference law", "another law", "the held design", "this configuration", "the reading" | abstract vocabulary |
| T24 | whole page | "## Step 1 ... ## Step 10", plus The situation / The causal graph / The causal question / Why this method / Method evidence / What the result means / Where to go next | the same template on every page (numbered method steps as headings); also heavy backticks in sensitivity-heading and refutation-reading |

No em dashes or "Notably" openers found.

### Minor

| # | cell | quoted text | what slows me down |
| --- | --- | --- | --- |
| M1 | title | "time zero" | Defined only by a table row; I would have said "the moment the decision is made". |
| M2 | title | "Step 4 states what deaths would change." | Forward reference to a protocol step; I would not look for death there. |
| M3 | data | `frame.rename(columns=program_names)` | Renaming from Y/A/W1 is a dataset artifact; a sentence saying "your data already has its own names" would help Q5. |
| M4 | data output | "1.0", "0.0" for treatment and response | Floats for 0/1 indicators; does the library require that? |
| M5 | estimate output | "propensity truncated to [0.009532, 0.9905]; ATT/ATC to [0.025, 0.975]" | ATT/ATC not used on this page. |
| M6 | estimate-heading | "A flexible learner for g and $\pi$ is the safer default when the sample allows it." | Then why does the page not use one? |
| M7 | failure-mode | the `respondent_effect` lines using `law.outcome_mean(w, 1.0, None)` | Truth-only code mixed into the fit cell; I must work out which lines would exist for real data. |
| M8 | assessment-reading | "The table minimum of 0.0081 also counts each patient's other arm, so it can lie below 1/81.76." | Arithmetic aside that I cannot use. |
| M9 | generated-outcomes-reading | "With three tests running at once on four cores, each took 6 to 9.4 minutes." | Run-time detail of a probe I cannot run. |
| M10 | generated-outcomes-reading | "bias, in standard deviations of the draws" vs "Its mean estimate lies 0.00056 below the truth" | Two bias scales in adjacent sentences. |
| M11 | sensitivity | the `bounded_missingness(0.01)[:, full.nuisance.arms.index(1)]` lines | Internal-looking API to compute a reading; unclear whether I need it. |
| M12 | interpret | "the 95% Wald interval ... from the estimated influence curve of the cross-fitted fit" | "Wald" unexplained; the manager sentence should just be "95% confidence interval". |

## 2. Quiz answers

**Q1. What decision or question does this analysis answer?**
Whether the sponsor should offer transition navigation to every eligible discharged patient:
how much the mean 30-day transition score (0 to 1) would change if every eligible patient,
including those who never return the survey, got the offer compared with none.
Cells: `title` ("effect of navigation on the score of every eligible patient, including the
patients who did not answer"), `plan` ("The sponsor decides whether to offer navigation to every
eligible patient").

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to everyone would raise the average transition score by about 0.15 on the 0
to 1 scale (about 15 points out of 100), with a 95% confidence interval of about 0.138 to 0.158.
That holds if, among patients with the same arm and baseline profile, those who skipped the survey
would have scored like those who answered, and if no unrecorded factor drove both the offer and
the score. Cells: `estimate` output, `estimate-reading`, `interpret` (table and paragraph). I had
to assemble the manager sentence myself; the page gives it only in the closing table.

**Q3. Why is the simple comparison wrong here?**
Partly answerable. The page never shows the naive navigated-vs-not difference in means, so I
cannot say how wrong that is. It gives two reasons a shortcut misleads: discharge risk and age
drive both the offer and the score (`title` graph table, "W1 and W2 confound"), and dropping
non-respondents keeps a group with lower discharge risk, among whom the effect is larger, so the
respondents-only estimate is 0.172 against the all-patient value of about 0.147
(`association-reading`, `failure-heading`, `failure-reading`).

**Q4. What must be true for the answer to be trusted, and which of those conditions can the data not check?**
Consistency (one well-defined version of each arm), no interference between patients, no
unmeasured confounding, missingness at random for survey response, and positivity for both the
offer and response (`plan` assumption table, `identify` output). The data cannot check
missingness at random, no unmeasured confounding, consistency, or no interference (`title`
absent-arrow table, `identify-reading`, `interpret`). Positivity is partly checkable through the
fitted probabilities (`assessment-reading`). Step 10 measures how far MAR must fail to erase the
result: the interval reaches 0 only when non-responding navigated patients score on average 0.688
below their prediction (`sensitivity-reading`, `interpret`). The double-robustness model condition
(`plan`) is also needed but is not listed with the others.

**Q5. Which lines would you change to run this on your own data?**
Inferred, not stated. The page has no "change these lines" hint. My guess: replace the
`make_missing_outcome_bounded(...)` and `rename` lines in `data` with my own DataFrame; edit
`covariates` in `association`; edit the column names in `PointTreatment(...)` in `identify`
(`outcome`, `treatment`, `adjustment`, `missingness`); rewrite the protocol strings in `protocol`;
set `q_bounds` to my score's known range and choose learners in `estimate` (`estimate-heading`
table explains why each was chosen); drop every line that uses `truth` or
`missing_outcome_bounded_dgp` (`data`, `estimate`, `failure-mode`). Also adjust `arm_gamma` in
`assessment` and `sensitivity` to the departure I worry about (`sensitivity-heading`).

**Q6. What should you not conclude from this page?**
Not an effect among respondents only; not that MAR holds; not an estimate for a program where
patients die before day 30; not a general claim about the estimator from one draw (`interpret`,
"not supported" row). Not that complete-case fits are always biased (`failure-reading`). Not
that Steps 8 and 9 support the causal assumptions; they are implementation checks
(`assessment-reading`, `interpret`). Not that the omitted-variable bounds estimate a real bias
(`evalue-reading`). Not that the estimator is biased in general from the failed
`simulated_outcome` band (`generated-outcomes-reading`).

**Q7. Why does the estimate on respondents only differ from the answer the sponsor wants, and when would the two agree?**
The respondents-only fit estimates the effect averaged over the respondents' mix of patients,
$E[\tau(W) \mid \Delta = 1]$, while the sponsor wants it averaged over every eligible patient. In
this program the effect of navigation shrinks as discharge risk rises, and high-risk patients are
less likely to answer, so respondents are a lower-risk group with a larger average effect:
0.172 against about 0.147 (`association-reading`, `failure-heading`, `failure-reading`, `title`
graph table "W1 also modifies the effect"). The respondents-only fit estimates its own target
well (0.2 standard errors from 0.1711) but answers a different question. The two agree when no
variable that predicts response also changes the size of the effect (`failure-heading`: "The two
targets differ only when a predictor of response also modifies the effect"; `failure-reading`
last paragraph). The page also notes the respondents-only fit still relies on MAR
(`failure-heading`). Answerable from the page; the clearest statement is in `failure-heading`.

## 3. Structure

**As I would describe it from the headings alone.** An opening scenario (Survey non-response,
The situation, The causal graph), then the question and the method choice (The causal question,
Why this method), then a ten-step pipeline (set up, data, who answers, protocol, design and
identification, estimate, complete-case comparison, diagnostics, refutation, sensitivity with an
E-value subsection), then evidence, interpretation and next steps (Method evidence, What the
result means, Where to go next). I would expect the answer in "What the result means" at the
bottom.

**Headings that did not predict their content.**

- "The causal graph" also carries the full list of untestable assumptions (the absent-arrow
  table), which I expected under "The causal question".
- "Why this method" holds the targeting formula, the rate condition, and a glossary, not just a
  justification.
- "Step 4: write the protocol" is mostly a discussion of deaths, intercurrent events, and why
  non-response is not one; the heading suggests a form-filling step.
- "Step 5: design and identification": "identification" means nothing to me, so the heading
  predicts nothing.
- "Step 8: diagnostics, what the data can check" mostly checks the software and fitted models,
  and the reading itself says these outputs are not evidence for the assumptions; the heading
  promises assumption checks.
- "Step 9: refutation, what a refit can show" also contains a simulated-outcome study with 400-draw
  probe results and a failed band, which the heading does not suggest.
- "The E-value and the omitted-variable bound" is opaque for this reader; it is about unmeasured
  confounding, which the heading does not say.
- "Method evidence" reads as contributor material (registered studies, review probes) in a
  tutorial.

**Did "At a glance" give the answer before any code?** No. The page has no "At a glance" section.
The answer (0.148, interval 0.138 to 0.158, conditional on MAR) first appears in the Step 6
output after five code cells, and in words only in "What the result means" at the end.
