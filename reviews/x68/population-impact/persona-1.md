# X68 N1 persona review, round 1

Reviewer: fresh Opus 5.5 medium agent with only the reader's view (page base `7aa5b394` plus the accuracy-key fixes), the data-scientist card, the tells table and the persona prompt. No repository access.

# Blind reader review: population-impact.ipynb

Persona: a data scientist with five years of experience who knows regression, CV, CIs and p-values, has no causal-inference training, has never used cleverly, and must brief a manager tomorrow.

## 1. Flags

### Blocking

| cell | quoted text | why |
| --- | --- | --- |
| title / At a glance | "asks whether the transition was top box" | "Top box" is never defined (the highest rating on the survey scale?). It is the outcome, so I need it before I can say anything to my manager. |
| At a glance | "raise the top-box rate by 0.0956 … over the 0.5756" | The page never says whether this is about 9.6 percentage points or a relative change. The protocol cell later uses the word "share", which makes it worse. My manager will ask "percent of what?" |
| At a glance | "The usual average effect, 0.1828, compares everyone with no one" | "Average effect" is used before it is defined. "ATE" gets its definition only in `failure-heading`. |
| At a glance | "With every patient's primary-care visit within 7 days held at yes" | "Held at yes" is library phrasing. The plain version ("if every patient were guaranteed the visit") comes only in `direct-heading`. |
| plan | "Both are population attributable risks (PAR): today's rate minus the rate if every patient got one option, which the code calls the reference." | The sign convention is hard to follow. The gain is *minus* PAR(reference=1), while "achieved" is *plus* PAR(reference=0), and I had to re-read `identify-heading` and the `line(..., -1.0)` trick to see it. |
| association (code, line `covariates = [...]`) | `covariates = ["discharge_risk", "age", "prior_utilization"]` | The adjustment list that the whole analysis uses is defined inside the "simple comparison" cell. The `identify` comment says "change … the `covariates` list" but doesn't say where it lives. If I skip or rewrite that cell, everything later breaks. |
| protocol-heading / protocol | "intercurrent_event_handling", "(composite strategy)", "Intercurrent events", "Time zero", "Versions", "support consistency" | This is library and trial vocabulary with no plain meaning. I can't tell which of the ten fields I must think hard about for my own study, or what to write in them. `navigation_protocol()` hides the full construction. |
| protocol-heading | "The description does not change the estimate: it records what the estimate means." | If it doesn't change the estimate, why must I write it, and what happens if I skip it? The page gives no reason. |
| protocol-reading | "whether an outcome is recorded would depend on survival, which this fit's response model does not see" | This flags a real problem for real data but gives no next step. Do I drop deaths, code them as responded, or add a model? |
| identify-heading / identify | `PointTreatment(...)`, `study.identify(...)` | "PointTreatment" gets no plain meaning (one treatment decided at one time?). |
| identify output | "[1] The full summary states 1 further condition the answer rests on." | I'm told to defend "the list", but one condition is hidden and the page never shows it or names it. |
| identify output | "overlap for recorded outcomes" appears twice with different text | I can't tell whether this is a duplicate or two different conditions, and the reading doesn't say. |
| identify-reading | "rest on the [shared study design](index.md#the-shared-study-design)" | Two of the conditions are justified only by a link. For my own program I need to know what argument to make. |
| estimate-heading | "with real data a flexible learner is the safer default" | What is a "learner" here (any sklearn classifier?), and which flexible one do I use? This is exactly the line I would change, and I get no example. |
| estimate-reading | "The outcome line, `3,033 of 4,000 observed`, shows that the fit kept every patient." | The number shows that 967 are missing. The "Rows: 4,000" line is what shows every patient was kept, so as written the reading contradicts the output it points at. |
| estimates-reading vs method-evidence | "`supported`, means a simulation study checks this kind of fit" vs "No study checks these fits with this page's logistic models on continuous characteristics" | These contradict each other on the question of how much to trust the numbers. I can't tell my manager what "supported" buys. |
| identify comment / direct-effect | "The visit comes after the offer, so the population questions leave it out of the data." | The page never says *why* "comes after" matters, or why the column must be dropped from the frame rather than simply left out of `adjustment`. Does cleverly use every column in the frame? |
| direct-heading | "`ControlledDirectEffect(intermediate=1.0)` … `intermediate=` names the visit column" | The same keyword means a level (1.0) in one call and a column name in another, and `contrast=ATE(reference=0)` is unexplained. |
| assessment code / output | `"P(Delta=1|A,W)"`, "VERDICT: nuisance fits look reasonable", "solved its equations" | "Delta" is never introduced (the graph calls it R), and "nuisance" is never given a plain meaning. The reading "did its job" doesn't say what a FAIL would mean or what I would do about it. |
| assessment-reading | "the smallest chances are 0.025 for the offer and 0.268 for answering" | No threshold for "too small" is given, and 0.0045 sits below the stated 0.0095 cap while "no patient reached a cap". I can't read these numbers on my own data. |
| sensitivity-heading | "`cf_d`, the share of the variation in the correction weights that only it adds" | I can't turn this into anything a manager understands, and the reading's key conclusion (0.016 < 0.047, so the result is fragile) rests on it. |
| sensitivity Details | "it reads the point estimate only, so the gain's range here ignores sampling error" | The main reading reports ranges like "between 0.0623 and 0.1289". The condition that these ignore sampling error belongs next to that claim, not in a collapsed box. |
| generated-outcomes-reading | "bias 0.624 in (0.00, 1.24)" … "says little" | Is a 0.6-SD bias on a null outcome a warning or not? The reading doesn't say what to conclude or do. "level `L1`" / `check.rung` is library vocabulary. |
| method-evidence | "tree or exact models", "CV-TMLE", "read descriptive numbers" | These are undefined, and the paragraph is the one that tells me how far the "supported" labels reach. |

### Tell

| cell | quoted text | tells-table row |
| --- | --- | --- |
| failure-heading | "The cell fits it beside the gain." | narration of the page |
| assessment-heading | "This is the overlap check." | narration of the page |
| estimates-reading | "Offering everyone would lift the top-box rate by 0.0956, a 0.1661 share of today's 0.5756. Current practice already adds 0.0872 … 0.1515 lower…" | output restated digit by digit |
| failure-reading | "The ATE, 0.1828, splits into … (0.0872) … (0.0956), which add up to 0.1828. Its interval, 0.1452 to 0.2203, … 0.0799 … 0.563 … 0.1412 against 0.1957" | output restated digit by digit |
| tilt-reading | "reaches zero at 1.950, where the odds … would be 7.03 times lower … and 7.03 times higher" | output restated |
| At a glance, failure-reading, ratios-reading, evalue-reading, interpret | "counts the part current practice has already collected" / "promise the manager the part current practice already delivers" / "neither measures the gain over current practice" / "it is not a bound on the gain over current practice" / "is the wrong number for this decision" | repeated defensive caveats (the ATE ≠ gain point, five times) |
| assessment-reading, refutation-reading, generated-outcomes-reading, interpret | "None of these checks shows that the models or the estimates are right" / "as far as twenty refits can tell" / "says little" / "which does not show how the methods perform in general" | repeated defensive caveats |
| association-reading, ratios-reading, direct-reading, evalue-reading, protocol-heading | "compares offered with not offered, not everyone with today"; "read it as a ratio of odds, not of rates"; "this is not a share of the effect"; "it is not a bound…"; "does not change the estimate: it records…" | "X, not Y" contrast as a habit |
| method-evidence | "on other simulated data with outcomes missing at random, a single characteristic with three levels, and tree or exact models" | stacked qualifiers |
| sensitivity Details | "the second moment of the Riesz representer" | abstract vocabulary (acceptable inside Details, but nothing in the main text names the thing in plain words) |
| throughout | "the transition" as shorthand for the outcome ("explains little of the transition", "drives both the offer and the transition"); "the correction step" | abstract vocabulary |

### Minor

- **title:** "transition navigation" is never described in prose. The only description is in the protocol output's "Versions" line.
- **At a glance:** "a hidden factor that predicted the transition strongly could erase the gain even if its link to who got the offer were weaker than that of discharge risk" is one long conditional that I had to read three times.
- **estimates (code):** `PopulationAttributableFraction` appears in code with no lead-in; I learn what it is only from the "as a share" labels.
- **estimates-reading:** "today's top-box rate would be 0.1515 lower, as a share, without the offer" is awkward phrasing.
- **direct-heading:** "the setup its simulation study checks" is the only reason given for turning cross-fitting off. Should I turn it off on my own data too?
- **identify output:** the "Methods" table lists `adaptive_iptw` without saying why I'd pick it.
- **sensitivity-heading:** the heading says "missing", which collides with "missing outcomes" used everywhere else.
- **tilt-reading:** nothing says whether an odds factor of 7 is implausibly large or plausible for surveys.
- **skipped-checks:** "Roadmap item F12" is internal project vocabulary.
- **Backticks:** fairly heavy in the readings (`gamma`, `supported`, `PASS`, `descriptive`).

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Whether to extend the navigation offer to every eligible patient. The main number is how much the top-box rate would rise over current practice if everyone were offered (counting non-responders). The page also asks what current practice already achieves over offering no one. A second question is whether the offer still helps if every patient had the 7-day primary-care visit. Cells: title, At a glance, plan.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering everyone would raise the top-box rate from about 0.576 today by about 0.096 (95% CI 0.074 to 0.117), or about 10 more top-box patients per 100. The "per 100" is my own arithmetic; the page only gives decimals. Current practice already adds about 0.087 over offering no one. The offer still helps by about 0.115 (CI 0.059 to 0.172) even with every patient's visit at yes. Cells: At a glance, estimates (output), estimates-reading, direct-reading, interpret.

**Q3. Why is the simple comparison wrong here?**
It answers a different question: offered against not offered, rather than everyone against today. The offered patients had higher discharge risk (0.302 against -0.233), which lowers the chance of a top box. Respondents-only rates also overstate today's rate (0.5869 against a true 0.5641) because high-risk patients answer less. Separately, the ATE (everyone against no one, 0.1828) overstates the gain because it includes what current practice already delivers. Cells: association (output), association-reading, failure-reading.

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
The conditions are:
- a well-defined treatment (an offer always means the same plan);
- no interference between patients;
- no hidden confounding of offer and outcome;
- overlap: every kind of patient had a real chance of the offer and of answering;
- missing at random: non-responders would have answered like comparable respondents.

The data cannot check well-defined treatment, no interference, no hidden confounding, or missing at random. Overlap is only "partly" checkable, through the support diagnostics.

The direct effect adds three more conditions: every kind of patient had a chance of a visit, no unrecorded factor drives both the visit and the outcome, and response doesn't depend on the visit. In real data, deaths would also break the response model. One further condition is mentioned but never shown. On sensitivity, missing at random would need an odds factor of about 7 in both arms to erase the gain. Hidden confounding is the more fragile assumption: a confounder that explains all the remaining outcome variation erases the gain at cf_d 0.016, below the 0.047 that discharge_risk reaches. Cells: identify (output), identify-reading, direct-heading, protocol-reading, At a glance, tilt-reading, sensitivity-reading, interpret.

**Q5. Which lines would you change to run this on your own data?**
- **data:** replace `make_population_impact(...)` with `pd.read_csv(...)` (NaN for unrecorded outcomes, a 0/1 response column), and drop every `truth` line, including later uses in `line(...)` calls.
- **association:** the `covariates = [...]` list. It is a hidden location; I found it only by reading the code.
- **protocol:** build `cleverly.StudyProtocol(...)` with its ten fields, stating that non-responders belong to the population and giving a missing-at-random rationale.
- **identify:** the `outcome`, `treatment` and `missingness` names, and the `frame.drop(columns=[...])` of any post-treatment column.
- **estimate:** the learners in `ModelSpec`, ideally "flexible" ones (unspecified).
- **direct-effect:** the `intermediate` column, the level, and `intermediate_learner`.
- **tilt:** `arm_gamma` directions.
- **sensitivity:** benchmark every recorded confounder (the loop already does this).
- **generated-outcomes:** `effect` and `adjustment_scale`.

Cells: data, association, protocol, identify, estimate, direct-effect, tilt, sensitivity, generated-outcomes (code comments).

**Q6. What should you not conclude from this page?**
- Don't report the ATE (0.183), the risk ratio, the odds ratio, or the E-value as the gain from extending the offer; all of them compare everyone with no one.
- Don't read the gap between the direct effect and the ATE as the share explained by the visit, because holding the visit at no could differ, and no interval is given for the difference.
- Don't treat the diagnostics, PASS, or the refutations as proof that the models or estimates are right. The refutations are "descriptive" with no pass/fail, and they cannot detect hidden confounding or non-ignorable non-response.
- Don't take this one simulated sample as evidence of how the method performs in general.
- Don't take the confounding bounds as including sampling error.

Cells: failure-reading, ratios-reading, evalue-reading, direct-reading, assessment-reading, refutation-reading, interpret, sensitivity Details.

**Q7. Why does the page leave the 7-day visit out of the data for the gain, and how does the direct-effect analysis use it?**
The only stated reason is in the identify code comment: "The visit comes after the offer, so the population questions leave it out of the data." Combining that with the identify condition that no adjusted-for column may be "affected by transition_navigation", and with plan ("part of its effect may run through it"), I infer that adjusting for the visit would strip out the part of the offer's effect that works through the visit. The page never says this in one sentence, and never says why the column must be dropped from the frame rather than just left out of `adjustment`.

The direct-effect analysis uses the full frame, with `replace(design, intermediate="pcp_visit_7d")`. It asks for `ControlledDirectEffect(intermediate=1.0, contrast=ATE(reference=0))`, which compares offer with no offer while every visit is set to yes, and adds an `intermediate_learner` to model the visit, without cross-fitting. Cells: identify (code comment and output), plan, direct-heading, direct-effect. I count this as a partial answer, because the "why" needs inference.

## 3. Structure from the headings

The page runs: title, At a glance, The question, The data, Why a simple comparison misleads, Set up the analysis, Estimate current practice and the gain, Why the average effect overstates the gain, The same comparison as a ratio, Does the offer help beyond the 7-day visit?, Check the fit, What if non-responders differ in ways we can't see?, What if a confounder is missing?, What we can and can't conclude. Then comes Go deeper (How we know the method works, Try to break the result, Test the method on an outcome with a known effect, How strong would a confounder be on a risk-ratio scale?, Two checks this page cannot run), and finally Where to go next. I'd describe it as: answer, question, data, naive comparison, setup, estimates, a contrast with the wrong number, a side question, diagnostics, two sensitivity analyses, conclusion, then extras.

These headings did not predict their content:
- **"Set up the analysis"** also holds the most important list on the page: the conditions the answer rests on, under an unheaded `identify` text cell. I would not look under "setup" for the assumptions I must defend.
- **"Estimate current practice and the gain"** also holds the "as a share" (attributable fraction) results, and the "supported" label whose meaning matters for trust.
- **"Check the fit"** is mostly an overlap/positivity check, plus model calibration and a "correction step" pass. The heading suggests goodness of fit in general.
- **"What if a confounder is missing?"** reads at first as being about missing data, since "missing" means non-response everywhere else on the page.
- **"The same comparison as a ratio"** is a detour that doesn't answer the manager's question. The heading is accurate, but it doesn't signal "optional".
- **"How strong would a confounder be on a risk-ratio scale?"** is sensitivity analysis placed under Go deeper, after the conclusion, apart from the other two sensitivity sections.

**At a glance:** yes, it gave the answer before any code, with an interval, today's baseline, the ATE contrast, the direct effect, the two key assumptions, and which one is fragile. It has three weaknesses:
- It is in decimals with no "percentage points".
- It uses "top box", "average effect" and "held at yes" before they are explained.
- The fragility sentence is too dense to repeat to a manager as written.
