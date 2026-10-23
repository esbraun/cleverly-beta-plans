# X88 (0b) baseline: collaborative-tmle.ipynb

- Page: cleverly-tmle main b20827c6, `docs/examples/collaborative-tmle.ipynb`, before any X88 rewrite.
- Mechanical report: `python scripts/render_for_reader_review.py docs/examples/collaborative-tmle.ipynb`
  (guide `docs/development/writing-for-readers.md`, "The mechanical report").
- Persona review: one fresh Opus 5.5 medium reviewer, isolated (it read only the rendered reader's
  view and a packet with the data-scientist card, the tells table, and the persona prompt from the
  guide, plus two baseline additions: say whether each flag sits in prose, code, or output, and
  group repeated instances). Its text follows verbatim, unedited.
- Baseline Q7 (set by (0b) for this round; not an approved key). The owning thread writes its own
  key, claim ledger, and Q7 before its first persona round, as the guide says.
  > What does the staffing variable do to the treatment model, and when would you choose the collaborative method over the standard one on your own data?
- Quiz answers below are the persona's own and are not graded; grading needs the owner's key.
- Library-output flags are collected, with a recommendation each, in
  [`../library-output.md`](../library-output.md).

## Mechanical report

Gated measures: FAIL: repeated bold opener, step numbers, main-path words.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 1 | no |
| step numbers | 43 | no |
| main-path words | 5767 of 2000 | no |
| dropdowns | 0 | reviewed |
| tables with fewer than three rows | 1 | needs a reason |
| "on this draw" | 4 | judged as a tell |
| "X, not Y" | 3 | judged as a tell |

## Bold openers

| label | uses | cells |
| --- | --- | --- |
| What this output tells you. | 14 | setup-reading, data-reading, association-reading, protocol-reading, identify-reading, tmle-reading, collaborative-reading, failure-reading, assessment-reading, refutation-reading, generated-reading, sensitivity-reading, evalue-reading, stress-reading |
| Placebo. | 1 | refutation-reading |
| Subset. | 1 | refutation-reading |
| Random common cause. | 1 | refutation-reading |

## Step numbers

- title: for a successful transition at 30 days. Step 4 defines success. The time order is the
- title: confounding \| the data cannot test it. Step 11 measures how strong a violation would n
- title: ath before day 30 is a competing event. Step 4 gives the rule for it. ## What you wil
- title: nt predictor does to an ordinary TMLE \| Steps 6 and 8 \| \| configure OAT C-TMLE so that
- title: C-TMLE so that it reports an interval \| Step 7 \| \| name the assumption that OAT C-TMLE
- title: e the assumption that OAT C-TMLE adds \| Step 7 and [Method evidence](#method-evidence)
- title: ts, and see why they print no verdict \| Step 10 \| \| read the robustness value, the E-va
- title: ue and the stress surface of the fits \| Step 11 \|
- plan: The ATE is identified by the formula in Step 5 under the first four assumptions of the
- plan: judgment. The data cannot test it, and Step 11 gives its sensitivity \| \| positivity \|
- plan: chance of each arm \| partly checkable. Step 8 reads the fitted propensities, and that
- plan: vals) states. Both rest on a correct Q. Step 8 compares their spread and gives the rea
- setup-heading: ## Step 1: set up The setup imports the librarie
- data-heading: ## Step 2: the data The data come from a synthet
- association-heading: ## Step 3: association first The code compares t
- protocol-heading: ## Step 4: write the protocol A `StudyProtocol`
- protocol-reading: stment set or the method. The design in Step 5 holds the adjustment set, and each meth
- protocol-reading: the adjustment set, and each method in Steps 6 and 7 holds its configuration.
- identify-heading: ## Step 5: design and identification The design
- tmle-heading: ## Step 6: ordinary TMLE The ordinary TMLE uses
- tmle-heading: the same outcome model as OAT C-TMLE in Step 7. Only g differs. \| setting \| value \| w
- tmle-reading: efault bounds on g at this sample size. Step 8 shows how many fitted propensities reac
- collaborative-heading: ## Step 7: OAT C-TMLE The collaborative fit keep
- collaborative-heading: borative fit keeps the outcome model of Step 6. It replaces the logistic g on the thre
- collaborative-reading: large gap therefore signals a wrong Q. Step 8 describes a review probe on this law, w
- failure-heading: ## Step 8: what staffing does to each assignment
- failure-heading: fitted propensity reached the bounds of Step 6 \| \| treated ESS / n, control ESS / n \|
- failure-reading: e moves the OAT g. The stacked curve of Step 7 carries that term. The registered C-TML
- assessment-heading: ## Step 9: diagnostics of the collaborative fit
- assessment-reading: ss. The `deferred` rows run on request. Step 10 runs `refute`, and Step 11 runs `simula
- assessment-reading: on request. Step 10 runs `refute`, and Step 11 runs `simulated_confounding`. The trea
- refutation-heading: ## Step 10: refutation, what a refit can show `re
- refutation-heading: nce. Three checks apply to both fits of Steps 6 and 7. Each runs 20 refits, so the call
- refutation-reading: hold. The data hold the five columns of Step 2 and no other measure. Record a pre-offe
- sensitivity-heading: ## Step 11: sensitivity, what the fits cannot chec
- sensitivity-reading: nd 9.14 with g clipped at the bounds of Step 6. Without staffing, it is 4.12. The fitt
- evalue-reading: imit is the stacked parametric curve of Step 7. So read the limit of 1.7098 as descrip
- stress-reading: he offer went to 0.510 of the patients (Step 3). A binary tail flip of a nearly balanc
- method-evidence: aw of the study \| \| --- \| --- \| --- \| \| Step 6, ordinary TMLE \| [Canonical point-treat
- method-evidence: nt-treatment-tmle.md) \| another law \| \| Step 7, OAT C-TMLE \| [Outcome-adaptive per-arm
- method-evidence: mple size \| The refutation readings of Step 10 are descriptive. The [point-treatment r
- interpret: ified. The robustness value of 0.122 in Step 11 refers to the TMLE estimate, and it is
- interpret: ubset and random-common-cause checks of Step 10 print no verdict, because no registered

## Dropdowns

None.

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| C-TMLE | title | utcome-adaptive collaborative TMLE (OAT C-TMLE). Each step shows its code, its output, |
| OAT | title | nd outcome-adaptive collaborative TMLE (OAT C-TMLE). Each step shows its code, its |
| estimand | title | success \| the effect under study \| the estimand below \| \| no unmeasured common cause of |
| protocol | title | he diagram has no mediator, because the protocol analyzes the offer and not the complete |
| refute | title | vidence](#method-evidence) \| \| read the refutation checks of both fits, and see why they p |
| verdict | title | of both fits, and see why they print no verdict \| Step 10 \| \| read the robustness value |
| robustness value | title | print no verdict \| Step 10 \| \| read the robustness value, the E-value and the stress surface of |
| E-value | title | p 10 \| \| read the robustness value, the E-value and the stress surface of the fits \| St |
| method evidence | title | tion that OAT C-TMLE adds \| Step 7 and [Method evidence](#method-evidence) \| \| read the refutat |
| design | plan | prediction for that arm \| [the per-arm design](../technical-reference/collaborative-t |
| identify | plan | ge that the decision needs. The ATE is identified by the formula in Step 5 under the firs |
| nuisance | plan | ing \| reference \| \| --- \| --- \| --- \| \| nuisance \| a model the estimate needs but the qu |
| targeting | plan | -reference/point-treatment-tmle.md) \| \| targeting \| a small update to Q, weighted by g, t |
| clever covariate | plan | p weighted by $1/g$. That weight is the clever covariate. Staffing makes the true g extreme. A c |
| influence curve | plan | s-learners.md#targeting-and-bounds) \| \| influence curve \| how much each row moves the estimate. |
| positivity | plan | , and Step 11 gives its sensitivity \| \| positivity \| every kind of patient has some chance |
| double robustness | plan | onsistent estimate. An ordinary TMLE is doubly robust: a correct g alone also gives a consist |
| cross-fitting | plan | evidence](#method-evidence) links it. A cross-fitted fit also reports an interval \| The met |
| registered study | plan | mple, `CrossFitting(enabled=False)` \| a registered study measures the interval of this in-sample |
| ATE | plan | timand is the average treatment effect (ATE), $E[Y^1] - E[Y^0]$, on the risk-differ |
| folds | setup-heading | n. Every fit below passes its learners, fold layer, and random seed explicitly, so a |
| fingerprint | protocol-heading | Every result fitted from it carries its fingerprint. The page starts from `navigation_proto |
| CV-TMLE | tmle-heading | its meet the data-reuse condition that [CV-TMLE](../technical-reference/cv-tmle.md#what |
| truncation | tmle-reading | 186 on this draw. The line `propensity truncated to [0.01765, 0.9823]` gives the default |
| support report | failure-heading | ly moves the OAT g. The code reads the support report of each fit. The report describes the f |
| review probe | failure-reading | how that this ratio holds in general. A review probe repeats the fits on 2,000 draws of this |
| placebo | refutation-heading | call runs 60 refits for each fit. The placebo permutes the offer. The permuted offer |
| random_common_cause | refutation-heading | te should return the null of zero. The `random_common_cause` check adds one column of independent n |
| subset | refutation-heading | of the estimate in standard errors. The subset check refits on 70% of the patients. It |
| rung | refutation-reading | esign. So every reading is descriptive (rung `L0`), and the sentence that starts `Co |
| L0, L1, L2 | refutation-reading | So every reading is descriptive (rung `L0`), and the sentence that starts `Covere |
| registry | refutation-reading | hese three checks prints a verdict. The registry of evidence holds one point-treatment r |
| Covered: | refutation-reading | ng `L0`), and the sentence that starts `Covered:` names a longitudinal row. Read it as " |
| generated outcome | generated-intro | TE of the page. Each fit refits on 400 generated outcomes. That count is the one that the verdict |
| sensitivity analysis | sensitivity-heading | nsitivity, what the fits cannot check [Sensitivity analysis](../user-guide/results-assessment.md#se |
| Riesz representer | sensitivity-heading | y. The omitted-variable bound needs the Riesz representer of the declared adjustment |
| nu squared | sensitivity-reading | he OAT estimate. The bound grows with $\nu^2$, the second moment of the Riesz repres |
| benchmark | sensitivity-reading | that strong. Readiness is the measured benchmark. [Point-treatment TMLE](point-treatment |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| title | 3 | 3 |
| title | 6 | 3 |
| title | 6 | 2 |
| plan | 5 | 3 |
| plan | 5 | 2 |
| plan | 6 | 3 |
| protocol-reading | 3 | 2 |
| tmle-heading | 4 | 3 |
| failure-heading | 4 | 2 |
| failure-reading | 5 | 4 |
| method-evidence | 2 | 3 |
| interpret | 7 | 2 |

## Persona review (verbatim)


Reader: a data scientist with five years of Python, pandas and scikit-learn work and no causal
inference background. I need to say tomorrow whether a program worked. I skimmed the page, read
the code, and read the first lines after each output.

## Flags

### Blocking

1. **The title and opener are written in jargon I can't decode.** (title, prose)
   "Collaborative TMLE: an assignment predictor with an uncertain role"; "an ordinary TMLE and
   outcome-adaptive collaborative TMLE (OAT C-TMLE)". The page never spells out TMLE. "Assignment
   predictor" and "adjustment set" are used before they are defined. From the title I can't tell
   what problem the page solves, and I learn that only by the end of "Why this method".

2. **The answer is not near the top.** (title, plan, interpret; prose)
   No cell says "the offer raised the success rate by about 15 points (9 to 20)" before Step 11.
   That sentence appears only in "Interpret the result" (cell interpret). There is no "At a
   glance".

3. **Q and g are defined in one dense sentence, and the definition never comes back.** (plan,
   tmle-heading, failure-heading, assessment-reading; prose)
   "TMLE fits an outcome regression Q and a treatment mechanism g. It then updates Q with a step
   weighted by $1/g$. That weight is the clever covariate." Every later step uses Q, g,
   $\bar Q_n(a, W)$, "the OAT g" and "the full g" with no reminder. I had to reread the plan cell
   to learn that "g" is just a propensity-score model. "Treatment mechanism" is library-speak for
   that.

4. **Library vocabulary appears with no plain meaning, or with the meaning only in a glossary
   table at the end of a section.** (plan, identify-reading, failure-heading, sensitivity-reading,
   refutation-reading, assessment-reading; prose)
   "nuisance", "targeting", "influence curve", "Riesz representer", "clever covariate",
   "fluctuation", "stacked parametric curve", "registered study", "review probe", "registry of
   evidence", "rung `L0`", "law" (used for "data-generating process" throughout: "the synthetic
   law", "on this law", "the law's value"). The glossary in "Why this method" (cell plan) comes
   after these terms have already been used, and it leaves out "law", "Riesz representer",
   "stacked curve", "rung", "registered study" and "review probe".

5. **Why the method needs a correct outcome model, and what I can do about that, is buried.**
   (plan, failure-heading, assessment-reading, interpret; prose)
   "So in general only a correct Q gives a consistent estimate"; "No diagnostic here tests that Q
   is correct, and OAT C-TMLE needs that." This is the main condition the answer rests on.
   Nothing tells me how to judge, on my own data, whether my outcome model is "correct". The page
   gets away with it because the synthetic data match the model's form. For my data I'm left
   with no next step.

6. **The OAT C-TMLE output line is unreadable.** (collaborative, assessment; output)
   "C-TMLE outcome-adaptive fit used one Qbar feature per arm in 2 binary mechanisms. Its
   intervals read the stacked parametric curve of ParametricOutcome(...) ... covers the arm mean
   when the outcome model is correct, and its limit psi* otherwise. The g_bounds are constants of
   the fit, so with a wrong outcome model psi* can move with n while a bound binds. A
   simultaneous band is joint over ..." The line appears twice. I don't know what "Qbar",
   "stacked parametric curve", "psi*", "g_bounds", "a bound binds" or "simultaneous band" mean.
   The reading (cell collaborative-reading) explains only part of it.

7. **The TMLE summary header has many lines and none of them is explained.** (tmle, collaborative;
   output)
   "required nuisances: outcome_regression, treatment_mechanism"; "outcome family: binomial;
   fluctuation: logistic (iterative)"; "TMLE (in-sample nuisances): nuisances fitted in-sample
   (cross_fit=False)"; "propensity truncated to [0.01765, 0.9823]; ATT/ATC to [0.025, 0.975]";
   "data f2d08ca0daecfd33 | folds e36af2092414a1d7". ATT/ATC is never defined, and neither are the
   data and fold hashes. The reading explains only the truncation line.

8. **The identification output and the "identify" step have no plain purpose.** (identify-heading,
   identify, identify-reading; prose + output)
   "Step 5: design and identification"; `study.identify(ATE(reference=0))`; output "identified by
   explicit-adjustment: E_W[E(...)] ..."; "adjustment/history"; "almost surely". I can't tell why
   I call `identify` or what "identification" means. The reading says "It needs two nuisances, Q
   and g," which is more jargon.

9. **The purpose of the protocol step is unclear, and the output is a wall of text.**
   (protocol-heading, protocol, protocol-reading; prose + output)
   "A `StudyProtocol` records the scientific design before any model runs. Every result fitted
   from it carries its fingerprint." Output: "causal study protocol: schema 1; d6ac004f4e42dc00",
   "intercurrent-event handling", "interference unit", "composite strategy". I don't know whether
   I need a protocol to get an estimate, or what to put in it for my data. It starts from
   `navigation_protocol()`, which belongs to someone else's study.

10. **The diagnostics output has no clear reading.** (assessment, assessment-reading; output +
    prose)
    The columns "surface / check / status", the values "deferred" and "completed", "treatment
    role: collaborative_working_model", and the table columns "cal_slope cal_se reg_slope" are not
    explained. Neither is "VERDICT: C-TMLE working-model metrics are descriptive; inspect the
    selection and support reports". The reading says "`completed` is not a pass" but never says
    what I should look at, or what a bad value would be. "Inspect the selection report" points
    to a report the page never shows.

11. **The refutation output is self-contradictory and full of internal labels.** (refutation,
    refutation-reading; output)
    "Covered: methods ['LTMLE']; estimands ['ate_regimen']; outcome families ['survival']; ...
    This fit differs on method 'TMLE'." The reading has to tell me: "Read it as 'no row covers
    this fit'". I also hit "rung L0", "ok -", "under its reference", "scatter ratio rho", and
    "VERDICT: none. At least one test is descriptive, and no test with a verdict failed." After
    60 refits per fit I still don't know whether anything is wrong.

12. **A number in the generated-outcome output contradicts the next line.** (generated,
    generated-reading; output + prose)
    "refuted (mean) 0.12194" against truth 0.12, yet "bias 0.05473 [-0.04327, 0.1527] inside
    [-0.2, 0.2]". A mean of 0.122 against a truth of 0.12 is a bias of about 0.002, not 0.055.
    The reading repeats "The bias readings are 0.05473 and 0.05917" and doesn't say what unit or
    scale they are on. "process=bernoulli_adjustment_dependent", "held design", "equivalence band"
    and "rung L2" are not explained either.

13. **The sensitivity step is the most opaque part of the page.** (sensitivity-heading,
    sensitivity, sensitivity-reading; prose + output)
    "The omitted-variable bound needs the Riesz representer of the declared adjustment set";
    output "sigma2", "nu2", "confidence-limit value"; reading "explains a share of 0.122 of the
    residual variation of success and of the Riesz representer". I can't turn this into a
    sentence for my manager. The page then says the bound is not available for the method it
    recommends ("the library refuses the bound ([X82]...)"), and it points to a roadmap ID.

14. **The stress-surface section ends by saying its own output is not a confounding test.**
    (stress-intro, stress, stress-reading; prose + output)
    "So no cell of this grid is a confounding scenario." "They do not show how strong an
    unmeasured confounder must be." If so, I don't see why it is on the page. "class-prediction
    change fraction", "displacement", "latent variable flips the offer ... in its upper tail" and
    "induced association" are not explained.

15. **The page never says which lines to change for my own data.** (data, association,
    protocol, identify, tmle, collaborative; code)
    `draw_discharges`, `arm_mean`, `truth` and the quadrature are simulation scaffolding mixed in
    with the analysis. Nothing marks which column names, which model settings
    (`ParametricOutcome(features="arm_interactions")`, `ParametricMechanism(degree=3)`,
    `CrossFitting(enabled=False)`) and which protocol fields I would replace. The page also warns
    that "With another learner, the fit reports a point estimate and no interval" (collaborative-
    heading). That means my choice of model decides whether I get an interval at all, and the
    page doesn't say what to do when my data don't fit a logistic model.

16. **Several imports and terms appear without a reason.** (setup, data; code + prose)
    `hermegauss`, "Gauss-Hermite rule", "quadrature", "linear index is normal" and "structural
    equations" serve only the synthetic truth. Nothing labels them as simulation-only.

17. **The pointer back to the first conditions is broken.** (plan, interpret; prose)
    "The ATE is identified by the formula in Step 5 under the first four assumptions of the
    table. The interval also needs the fifth." But the table order is consistency, no
    interference, independent rows, no unmeasured confounding, positivity, so "first four"
    includes "independent rows" and leaves out positivity. The interpret table then says "the
    four assumptions" and "the data test none of the first three, and positivity only in part".
    I can't reconstruct which list is meant.

### Tell

1. **Fixed boilerplate opener.** (setup-reading, data-reading, association-reading,
   protocol-reading, identify-reading, tmle-reading, collaborative-reading, failure-reading,
   assessment-reading, refutation-reading, generated-reading, sensitivity-reading, evalue-reading,
   stress-reading; prose)
   "**What this output tells you.**" appears 14 times.

2. **Output restated digit by digit.** (tmle-reading, collaborative-reading, failure-reading,
   refutation-reading, generated-reading, evalue-reading, stress-reading; prose)
   Examples: "Of its fitted propensities, 0.0680 lie below 0.1 and 0.0687 lie above 0.9. A share
   of 0.0100 reached the bounds. Its largest weight is 29.7790, and its effective-sample ratios
   are 0.4496 ..."; "The t statistics are -0.35605 (p = 0.726) and -0.36553 (p = 0.719) on 19
   degrees of freedom"; "they read 0.0250, 0.0247 and 0.0211 at strengths 0.1, 0.2 and 0.4".

3. **Tables where a sentence fits.** (plan "What you will learn", plan "Why this method" feature
   table, protocol-reading field table, tmle-heading settings table, situation arrows table,
   interpret "conclusion / why not" table; prose)
   The arrow table and the feature table carry dense prose in their cells. The protocol table has
   three rows that a short paragraph could cover.

4. **Checklist of what is not concluded.** (interpret; prose)
   A seven-row table: "conclusion | why the analysis does not support it".

5. **Repeated defensive caveats.** (tmle-reading, collaborative-reading, failure-reading,
   generated-reading, interpret, data-reading; prose; generated output)
   "on this draw" appears at least six times; "One draw does not show that this ratio holds in
   general"; "A real program has no `truth`. Every comparison against it below is a teaching
   device"; "The probe gives no threshold for other laws". The output adds "Your own outcome law
   is not this one" three times in one paragraph (generated; output).

6. **Bold lead-in labels.** (refutation-reading; prose)
   "**Placebo.**", "**Subset.**", "**Random common cause.**"

7. **Abstract vocabulary.** (data, plan, failure-heading, collaborative-reading,
   sensitivity-reading, method-evidence; prose)
   "the law", "this law", "on this law", "the law's value", "the mechanism", "names the
   construction", "the configuration".

8. **Narration of the page.** (title, failure-heading, protocol-reading; prose)
   "Each step shows its code, its output, and what the output tells you." "The table names the
   three fields this page changes." "It then prints the two estimates side by side."

9. **Runs of one-idea sentences.** (association-reading, plan "Why this method", failure-heading;
   prose)
   "The arms differ before the offer. The mean readiness is 0.217 among offered patients and
   -0.171 among the others." "Staffing makes the true g extreme. A correctly specified g that
   holds staffing gives large weights to a few patients."

10. **"X, not Y" as a habit.** (plan, title, failure-reading, sensitivity-reading, interpret;
    prose)
    "the offer and not the completed contacts"; "given the outcome prediction ... and not given
    W itself"; "fits the probability of each arm given $\bar Q_n$, not the propensity score given
    W"; "That is the reason this page reports it, and not a precision gain"; "refer to the TMLE
    estimate of 0.1629, not to the OAT estimate"; "not these ones".

11. **Generic signposts and summary closers.** (refutation-reading, generated-reading; prose)
    "Every check here describes how the estimator behaves under a changed data set. None tests
    whether the offer's effect is causal."

12. **Backticks on output tokens.** (assessment-reading, refutation-reading, tmle-reading,
    evalue-reading; prose)
    `completed`, `deferred`, `collaborative_working_model`, `L0`, `Covered:`,
    `propensity truncated to [0.01765, 0.9823]`, `confidence limit: No calibration covers this
    configuration`.

13. **Same template as other pages.** (all step headings; prose)
    "Step N:" numbered headings, "What you will learn", "Method evidence", "Where to go next".

14. **Repeated boilerplate inside library output.** (refutation, generated; output)
    The full "No calibration covers this configuration ... Covered: methods ['LTMLE'] ..." block
    is printed four times. "On the generated law named here, ... Your own outcome law is not this
    one." is printed three times per fit.

### Minor

1. (data; prose) "This is the law `binary_active` of the registered C-TMLE study". The internal
   study name means nothing to me.
2. (plan; prose) "A logistic regression coefficient is a conditional odds ratio. In this law the
   effect ... varies with need and with readiness." The second half is useful, but "conditional
   odds ratio" goes unexplained and is the reason given.
3. (plan; prose) "The ATE is identified by the formula in Step 5". This uses "identified" with no
   plain meaning.
4. (situation table; prose) "need is an outcome predictor and an effect modifier". "Effect
   modifier" is not defined.
5. (plan; prose) "[F18](../roadmap.md#f18-...)", "[X82]", "[F19]". Roadmap IDs are not reader
   material.
6. (failure-heading; prose) The heading "what staffing does to each assignment model" uses
   "assignment model", a third name for g alongside "treatment mechanism" and "propensity".
7. (failure-reading; prose) "The registered C-TMLE study has a control that leaves it out."
   I can't tell what control this is or why it matters.
8. (failure-reading; prose) "mean standard error, over that SD 0.93". This is a ratio presented
   in one terse cell, so I had to work out what it meant.
9. (refutation-heading; prose) "Each runs 20 refits, so the call runs 60 refits for each fit."
   This is compute trivia.
10. (stress-reading; prose) "The [technical reference] gives the closed form." This sends me
    away mid-reading.
11. (evalue-reading; prose) "The code treats the risk-ratio interval of an ordinary TMLE as a
    shipped configuration and asks the registry no further question." This is internal library
    behavior.
12. (sensitivity-heading; prose) The link into another notebook's step heading makes me read a
    second page to get the definitions.
13. (method-evidence; prose) "A review probe is a script under `reviews/notebook-review/probes/`."
    This is a repository path in reader text.
14. (where-next; prose) "If you expect one nuisance to be inconsistent whatever you choose, read
    the DR-TMLE case table". This uses jargon, and DR-TMLE is not defined.
15. (stress, sensitivity; code) The variable names `ledger`, `elements` and `rva`, and
    `report("elements")`, are opaque.

## Quiz answers

**Q1. What decision or question does this analysis answer?**
Whether to offer transition navigation to every eligible discharge. The question is how much the
share of successful 30-day transitions would change if every discharge got the offer instead of
usual support. (cells plan "The causal question", interpret)

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to everyone would raise the 30-day success rate by about 15 percentage
points, plausibly between about 9 and 20 points (95% interval 0.093 to 0.204). (interpret,
collaborative-reading) The page itself rounds 0.1483 to "about 15 percentage points" (interpret).
The ordinary method gives about 16 points (9.5 to 23) (tmle-reading). The answer holds only if
the outcome model is right and nothing unmeasured drives both the offer and success (interpret).

**Q3. Why is the simple comparison wrong here?**
Offered patients were more ready to go home, and readiness raises success on its own. The raw
difference of 18 points therefore mixes the offer's effect with readiness. Staffing also differs
a lot between the arms (association-reading, plan situation table).

**Q4. What must be true for the answer to be trusted, and which conditions can the data not
check?**
The page lists five conditions: consistency, no interference, independent rows, no unmeasured
confounding, and positivity (plan). It adds a correct outcome model for OAT C-TMLE (plan "Why
this method", assessment-reading). The data cannot test no unmeasured confounding, consistency or
no interference. Positivity can be checked only in part (plan, interpret). No diagnostic tests
that the outcome model is correct (assessment-reading). The page's count of "four assumptions"
is ambiguous (blocking flag 17).

**Q5. Which lines would you change to run this on your own data?**
Partial answer only. I would replace `frame = draw_discharges(...)` and drop `truth` (data). I
would change `covariates` (association), the `outcome=`/`treatment=` names in `PointTreatment`
(identify), and the protocol fields (protocol). The page doesn't say which of these are required.
It doesn't say whether I need a protocol at all, or what to do with the model settings when my
outcome is not a logistic model of the declared form (collaborative-heading: "With another
learner, the fit reports a point estimate and no interval"). This answer is my inference, not
something the page states.

**Q6. What should you not conclude from this page?**
- Staffing has no effect on success.
- OAT C-TMLE is generally more precise than ordinary TMLE, or more precise than g-computation.
- The interval still holds with a flexible outcome model.
- The refutation checks support the estimate.
- The E-value shows confounding is too weak to matter.
- The estimate is causal for a real program.

All of these come from the interpret table.

**Q7. What does the staffing variable do to the treatment model, and when would you choose the
collaborative method over the standard one on your own data?**
Staffing strongly predicts who gets the offer. In the ordinary treatment model it pushes
predicted offer probabilities toward 0 and 1. About 7% fall below 0.1 and 7% above 0.9, 1% hit
the bounds, the largest weight is about 30, and the treated arm's effective sample is about 45%
(failure-heading, failure-reading). That adds variance, and in the 2,000-draw probe it gave
under-coverage (1,857 of 2,000). The collaborative method models the offer only through the
outcome prediction, so staffing barely moves it: the largest weight is 3.5, and the standard error
is about 0.82 times as large (failure-reading). I would choose the collaborative method when a
variable strongly predicts treatment, I can't rule out that it affects the outcome, and I trust my
outcome model more than my treatment model. If I trust the outcome model least, the page says to
use the standard (doubly robust) TMLE (plan "Why this method", where-next). The page gives me no
way to check, on my own data, which model I should trust. It also says the collaborative interval
exists only with the specific parametric pair (collaborative-heading).

## Structure

From the headings alone, the page reads as follows:
- the title
- "The situation"
- "What you will learn"
- "The causal question"
- "Why this method"
- Steps 1 to 11: set up; the data; association first; write the protocol; design and
  identification; ordinary TMLE; OAT C-TMLE; what staffing does to each assignment model;
  diagnostics of the collaborative fit; refutation, what a refit can show; sensitivity, what the
  fits cannot check
- "Method evidence"
- "Interpret the result"
- "Where to go next"

Headings that did not predict their content:
- **Title.** "an assignment predictor with an uncertain role" didn't tell me this is about a
  variable that may or may not affect the outcome.
- **"What you will learn".** It is a table of library operations ("configure OAT C-TMLE so that
  it reports an interval"), not learning goals.
- **"Why this method".** It is mostly theory, plus a glossary.
- **"Step 4: write the protocol".** Nothing tells me what a protocol is or whether I need one.
- **"Step 5: design and identification".** "Identification" is jargon. The step just declares
  the outcome, treatment and adjustment columns.
- **"Step 7: OAT C-TMLE".** The heading is an acronym.
- **"Step 8: what staffing does to each assignment model".** This step also holds the 2,000-draw
  probe and the g-computation comparison, which the heading doesn't predict.
- **"Step 10: refutation, what a refit can show".** It mostly shows that no verdict is available.
- **"Step 11: sensitivity, what the fits cannot check".** It holds three different tools
  (robustness value, E-value, stress surface), and the third is declared not to be a confounding
  scenario.
- **"Method evidence".** It means "studies that back the method", not evidence about the program.

The page has no "At a glance". I did not get the answer before the code. The number first appears
as Step 7's output (0.1483), and the plain-words answer appears only in "Interpret the result",
near the end.

## Top five changes

1. **Open with the answer and the decision.** Put "the offer raised 30-day success by about 15
   points (9 to 20)" first, then the one condition it rests on (a correct outcome model plus no
   unmeasured confounders), then when to pick this method over the standard one.
2. **Explain the method in plain words first.** Describe the two models ("a model of who gets the
   offer" and "a model of success") and drop Q, g, nuisance, targeting, clever covariate, Riesz
   representer, law, rung, registry and probe from the main text. Define any term that is kept,
   at first use.
3. **Cut the outputs to the lines that matter.** Mark which output lines to read. For the
   library, shorten or remove the C-TMLE footer, the "Covered: methods ['LTMLE']" block, the
   repeated "Your own outcome law is not this one", and the hash and ATT/ATC header lines. Fix or
   explain the "bias 0.05473" reading against a mean of 0.12194.
4. **Separate the simulation from the analysis.** Clearly mark which lines are simulation only
   (`draw_discharges`, `arm_mean`, `truth`). Show a short "on your own data, change these lines"
   snippet, including what to do when the outcome model is not a simple logistic model.
5. **Shorten the robustness steps.** Merge Steps 9 to 11 into one section titled something like
   "how much could be wrong", with one sentence each on the takeaway from the checks, the E-value
   and the robustness value. Drop the stress surface or move it to a Details block, since the
   page says it tests no confounding. Replace the 14 "What this output tells you" openers and the
   digit-by-digit restatements with one conclusion per output.

