# X88 (0b) baseline: msm-projections.ipynb

- Page: cleverly-tmle main b20827c6, `docs/examples/msm-projections.ipynb`, before any X88 rewrite.
- Mechanical report: `python scripts/render_for_reader_review.py docs/examples/msm-projections.ipynb`
  (guide `docs/development/writing-for-readers.md`, "The mechanical report").
- Persona review: one fresh Opus 5.5 medium reviewer, isolated (it read only the rendered reader's
  view and a packet with the data-scientist card, the tells table, and the persona prompt from the
  guide, plus two baseline additions: say whether each flag sits in prose, code, or output, and
  group repeated instances). Its text follows verbatim, unedited.
- Baseline Q7 (set by (0b) for this round; not an approved key). The owning thread writes its own
  key, claim ledger, and Q7 before its first persona round, as the guide says.
  > What does the trend line across the visit schedules summarize, and why should you not read it as the true curve of score against schedule?
- Quiz answers below are the persona's own and are not graded; grading needs the owner's key.
- Library-output flags are collected, with a recommendation each, in
  [`../library-output.md`](../library-output.md).

## Mechanical report

Gated measures: FAIL: repeated bold opener, step numbers, main-path words.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 1 | no |
| step numbers | 59 | no |
| main-path words | 6630 of 2000 | no |
| dropdowns | 0 | reviewed |
| tables with fewer than three rows | 5 | needs a reason |
| "on this draw" | 7 | judged as a tell |
| "X, not Y" | 9 | judged as a tell |

## Bold openers

| label | uses | cells |
| --- | --- | --- |
| What this output tells you. | 16 | setup-reading, data-reading, association-reading, protocol-reading, identify-reading, estimate-arms-reading, trend-reading, msm-step-coding-reading, failure-reading, share-weight-reading, saturated-reading, assessment-reading, refute-reading, generated-reading, sensitivity-reading, surface-reading |
| Placebo. | 1 | refute-reading |
| Subset. | 1 | refute-reading |
| Random common cause. | 1 | refute-reading |

## Step numbers

- title: judgment. The data cannot check it, and Step 14 asks how strong a violation must be \| \|
- title: The adjustment set excludes all three. Step 4 states how the protocol handles each \|
- title: unadjusted cadence means mislead here \| Step 3 \| \| estimate one counterfactual mean pe
- title: e one counterfactual mean per cadence \| Step 6 \| \| write the board's question as a pro
- title: s question as a projection and fit it \| Step 7 \| \| code the cadences for the question
- title: ences for the question the board asks \| Step 8 \| \| test whether the line fits the thre
- title: its the three means \| the failure mode, Step 9 \| \| say why the projection weight is pa
- title: ection weight is part of the estimand \| Step 10 \| \| check the projection against the pe
- title: ection against the per-cadence report \| Step 11 \| \| read the support and truncation evi
- title: d the support and truncation evidence \| Step 12 \| \| see what refits on changed and gene
- title: d generated data show about the slope \| Step 13 \| \| read the omitted-variable bound and
- title: variable bound and the stress surface \| Step 14 \|
- plan: home order at a participating hospital. Step 4 records the eligibility \| \| interventio
- plan: ed mean scores \| confounding biases it. Step 3 shows the observed order of two cadence
- plan: mber. They stay the primary result, and Step 11 reports them \| \| the contact coefficien
- plan: hares differ and the line does not fit (Step 10) \| Identification needs four assumptio
- plan: in part, through the support report of Step 12 \| ### Comparisons on this page Each
- plan: -fit contrast and a saturated control \| Steps 9 and 11 show what the line hides \| \| a s
- plan: tted in sample, without cross-fitting \| Step 6 gives the reason \| The projection has
- setup-heading: ## Step 1: set up The setup imports the learners
- data-heading: ## Step 2: the data `make_multi_arm` draws a thr
- data-reading: he three means, so the working model of Step 7 is misspecified on purpose. A real pro
- association-heading: ## Step 3: association first A confounder is a v
- association-reading: The shares are 0.272, 0.368, and 0.360. Step 10 uses them to show that the projection w
- protocol-heading: ## Step 4: write the protocol A `StudyProtocol`
- protocol-reading: has no range to declare as `q_bounds`. Step 6 uses that fact. The protocol has no fi
- protocol-reading: rojection weight. The typed estimand in Step 7 owns all three.
- identify-heading: ## Step 5: design and identification The design
- identify-heading: one mean per cadence. The projection in Step 7 summarizes those means.
- estimate-arms-heading: ## Step 6: estimate each cadence's mean Start wi
- trend-heading: ## Step 7: declare the working model and fit the
- trend-reading: lists the four causal assumptions from Step 5 and adds two. \| added assumption \| wha
- trend-reading: )] - E[Y(medium)] + 3 E[Y(high)]) / 14. Step 9 checks that identity on the population
- msm-step-coding-heading: ## Step 8: code the cadences for the question the
- msm-step-coding-reading: population value is 1.44 / 2 = 0.7200. Step 11 prints the fitted `high vs low` contras
- failure-heading: ## Step 9: the failure mode, a projection is not
- failure-heading: a fitted curve The working model from Step 7 is wrong for this law. This step compar
- failure-heading: em is the falling gain per contact that Step 2 prints. The code compares the line with
- failure-reading: by 0.0371. In the fits, the `absolute Step 7 miss at medium` line reports 0.2092. Th
- failure-reading: interval. Its estimate differs from the Step 7 miss by 0.0008 on this draw, because th
- share-weight-heading: ## Step 10: the weight is part of the estimand Th
- share-weight-heading: each cadence weighted by its share from Step 3. It then declares a fixed weight of 1,
- share-weight-reading: s 0.0065, and the standard error of the Step 7 slope is 0.0086. That standard error de
- saturated-heading: ## Step 11: the control, a saturated working model
- saturated-reading: 38, the same value as the `low` mean in Step 6. The other coefficients are 0.6437 and
- assessment-heading: ## Step 12: diagnostics, what the fit can check `
- refute-heading: ## Step 13: refutation, what a refit can show `re
- refute-heading: a stated reference. The `refute` row of Step 12 was `deferred`, because the fit reports
- refute-reading: support need block every common cause. Step 14 asks that question.
- generated-heading: the three effects as the true means of Step 2: 0, 0.60, and 1.44. This is a declared
- generated-heading: odel. It equals the population slope of Step 9, 0.2657. \| check \| what it draws \| the
- sensitivity-heading: ## Step 14: sensitivity on the slope and the caden
- sensitivity-heading: of the `ATE(reference="low")` fit from Step 11. Those contrasts have the same influenc
- sensitivity-heading: he slope from the `trend_result` fit of Step 7. It prints the limit sentence of the sl
- method-evidence: aw of the study \| \| --- \| --- \| --- \| \| Step 6, each cadence's mean \| [Ordinary multi-
- method-evidence: ry-multi-arm-tmle.md) \| another law \| \| Step 7, the trend \| [Point-treatment MSM proje
- method-evidence: projection. The refutation readings of Step 13 are descriptive. The [point refutation
- interpret: ble truncation curve, and the refits of Step 13: the placebo slope averages -0.00029724
- where-next: regimen as a number in the same way as Step 8. A longitudinal MSM projection cross-fi

## Dropdowns

None.

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| protocol | title | ized the assignment. \| tier \| assigned protocol \| assigned contacts in 30 days \| \| --- |
| MSM | title | # MSM projections: summarize three navigation |
| estimand | title | hy the projection weight is part of the estimand \| Step 10 \| \| check the projection agai |
| truncation | title | port \| Step 11 \| \| read the support and truncation evidence \| Step 12 \| \| see what refits |
| design | plan | coding \| two projections with different designs \| each coding spaces the cadences diffe |
| identify | plan | and the line does not fit (Step 10) \| Identification needs four assumptions. \| assumption \| |
| nuisance | plan | earners and no documented score range \| nuisances fitted in sample, without cross-fitting |
| influence curve | plan | he two must agree \| equal estimates and influence curves \| ## Why this method Each method choi |
| positivity | plan | nce and score \| scientific judgment \| \| positivity \| each covariate profile has some chanc |
| support report | plan | adence \| checkable in part, through the support report of Step 12 \| ### Comparisons on this |
| cross-fitting | plan | e \| nuisances fitted in sample, without cross-fitting \| Step 6 gives the reason \| The projec |
| folds | setup-heading | ery fit below passes linear learners, a fold count, and a random seed. A rerun there |
| fingerprint | protocol-heading | efore any model runs. The record gets a fingerprint, and every result fitted from it carrie |
| q_bounds | protocol-reading | ented range has no range to declare as `q_bounds`. Step 6 uses that fact. The protocol |
| targeting | estimate-arms-heading | ayer on a score with a recorded range. Targeting makes a small update to Q, weighted by |
| CV-TMLE | estimate-arms-heading | lausible the data-reuse condition that [CV-TMLE](../technical-reference/cv-tmle.md#what |
| fluctuation | trend-reading | ](point-treatment-tmle.ipynb). Here the fluctuation solves one score equation per coefficie |
| review probe | trend-reading | ort-label) makes no coverage claim. The review probe `reviews/notebook-review/probes/msm-pro |
| experimental | trend-reading | marks both coefficients and the bands `experimental`, because no registered study covers th |
| ATE | saturated-heading | t beside the average treatment effect (`ATE`) contrasts against `low`, with the sam |
| clever covariate | assessment-reading | has an ESS / n of 0.477 \| \| the largest clever covariate, 268.5 \| the `high` contact count, 6, d |
| overlap | assessment-reading | rts two coefficients \| \| positivity and overlap \| 36 units (1.20%) sit at the truncatio |
| refute | assessment-reading | ch `deferred` row runs on request. The `refute` row needs a test, and each sensitivity |
| placebo | refute-heading | prints against \| \| --- \| --- \| --- \| \| placebo \| replaces the recorded cadence with a |
| random_common_cause | refute-heading | rror predicts for that sample size \| \| `random_common_cause` \| adds one column of independent noise |
| subset | refute-heading | s and the score \| the exact value 0 \| \| subset \| refits on a random 70% of the patient |
| verdict | refute-reading | s output tells you.** No check prints a verdict. The registry calibrates the placebo an |
| registry | refute-reading | s you.** No check prints a verdict. The registry calibrates the placebo and subset rules |
| method evidence | refute-reading | efutation study](../technical-reference/method-evidence/refuter-calibration-point.md) covers `T |
| LTMLE | refute-reading | candidate row, which is a longitudinal `LTMLE` row, and it names the difference as `T |
| plasmode | generated-heading | covariates and cadences \| 0.26571 \| \| `plasmode` \| the declared law on covariates resam |
| generated outcome | generated-heading | ### Generated outcomes: a refit against a known slope The che |
| L0, L1, L2 | generated-reading | eck prints three readings at the level `L1`. The report says that 20 draws are bel |
| sensitivity analysis | sensitivity-heading | on the slope and the cadence contrasts Sensitivity analysis asks how strong an unmeasured confounde |
| robustness value | sensitivity-heading | nalysis) defines it. The code reads the robustness value of each contrast of the `ATE(reference= |
| Riesz representer | sensitivity-reading | ding strength. The slope bound uses the Riesz representer of the projection, which we |
| benchmark | sensitivity-reading | mitted-variable-bounds-robustness-value-benchmark-and-contours) section defines each quan |
| E-value | sensitivity-reading | osed form from the cadence logits. The E-value reads an arm contrast. So `evalue` appl |
| registered study | method-evidence | ge use one draw of a synthetic law. The registered studies in the table measure each method over r |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| title | 3 | 3 |
| title | 4 | 4 |
| title | 4 | 3 |
| title | 3 | 3 |
| title | 10 | 2 |
| plan | 4 | 2 |
| plan | 4 | 2 |
| plan | 4 | 3 |
| plan | 5 | 5 |
| plan | 6 | 3 |
| plan | 6 | 2 |
| association-reading | 2 | 4 |
| protocol-reading | 5 | 2 |
| estimate-arms-heading | 4 | 3 |
| trend-reading | 2 | 2 |
| msm-step-coding-reading | 2 | 5 |
| failure-reading | 3 | 3 |
| failure-reading | 4 | 2 |
| share-weight-reading | 2 | 4 |
| assessment-reading | 5 | 2 |
| refute-heading | 3 | 3 |
| generated-heading | 3 | 3 |
| generated-reading | 3 | 6 |
| sensitivity-reading | 3 | 3 |
| surface-reading | 3 | 4 |
| method-evidence | 2 | 3 |
| interpret | 8 | 2 |
| interpret | 6 | 2 |

## Persona review (verbatim)


Reviewer: data scientist, five years of Python, pandas, scikit-learn and regression. No causal
inference training, never used cleverly. I have to explain to my manager tomorrow whether a program
worked. I read the page as I would at work: skim, read the code, read the first lines after each
output.

The page never gives me a plain answer up front. I had to reach the last section ("What the
analysis tells the board") to find the number, and even there it comes with a coverage figure of
0.9405, an "experimental" label and a robustness value that I can't turn into a sentence for a
manager.

## Flags

Counts: 16 blocking, 14 tell, 12 minor.

### Blocking

**B1. The title and first paragraph assume I already know the method.** Cell `title`, prose.
"A marginal structural model (MSM) projection fits a declared working model to counterfactual
means." and "gives the projection, its clever covariate, and the algorithm." None of
"marginal structural model", "projection", "declared working model", "counterfactual means" or
"clever covariate" is explained here. Some of them appear in a glossary table far down in
`plan`, after the text has already used them. After the first paragraph I could not tell you
what the notebook will produce.

**B2. TMLE is never defined.** Cells `plan` ("point-treatment TMLE", "longitudinal TMLE",
"multinomial treatment model g"), `estimate-arms` code (`TMLEMethod`), `trend` output
("Targeted maximum likelihood estimation"), `method-evidence` ("Ordinary multi-arm TMLE"). Where:
prose, code, output. The page's core estimator is only ever named, never described in one plain
sentence. "Targeting makes a small update to Q, weighted by g, that removes first-order bias"
(`estimate-arms-heading`) does not help: Q, g and "first-order bias" are all undefined at that
point.

**B3. The estimand is given as notation, not in words.** Cells `title` (table with W, A, Y, Y^a)
and `plan`, prose. "the coefficients (β0, β1) of the line β0 + β1 c(a) that minimizes the sum over
cadences of h(a) (E[Y^a] − β0 − β1 c(a))². Here c(a) is the assigned contacts and h(a) = 1". I
can read a weighted least-squares formula. But the plain version ("fit a straight line through the
three 'everyone gets cadence X' average scores, each cadence counting equally") never appears, and
neither does what I'd report. The notation E[Y^a] carries the whole page and is defined only in
a table row.

**B4. Causal-inference terms used with no meaning given.** Cell `title` (graph tables), prose.
"confounders", "blocks the two back-door paths", "explain outcome variance", "no interference",
"mediator", "competing event", "effect modifier", "censoring node", "adjustment set". Cell `plan`:
"identification", "consistency", "positivity", "exchangeability" (in `protocol-reading`). Only
"confounder" gets a definition, and it comes late (`association-heading`). "Back-door path" and
"positivity" are the ones I most needed. Positivity is a condition I'm told to check, and the only
gloss is "each covariate profile has some chance of each cadence".

**B5. Library vocabulary with no plain meaning.** Where: prose, code and output.
- `protocol-heading`, `protocol-reading`: "StudyProtocol", "fingerprint", "schema", "the typed estimand … owns all three".
- `identify-heading`, `identify` code and output: "design and identification", `study.identify(...)`, "identified by explicit-adjustment", "required nuisances".
- `plan` glossary and `identify-reading`: "nuisance". It is defined in the glossary only after use, and "treatment mechanism" is never glossed.
- `trend`, `trend-reading`: "design_kind=\"known\"", "known design", "support" column, "experimental", "registered study", "configuration", "Nearest row: T18 (point-msm)".
- `share-weight`: `weights_kind="known"`.
- `refute-reading`, `generated-reading`: "rung", "L0", "L1", "L2", "the registry calibrates", "scope sentence", "candidate row".
- `trend-reading`, `assessment-reading`, `sensitivity-reading`, `method-evidence`: "review probe", "probe script `truth.py`", "`reviews/notebook-review/probes/...sweep.py`".

I don't know what any of these are, or whether I need them for my own analysis.

**B6. The Step 7 fit output gets no reading of its own.** Cell `trend`, output.
"fluctuation: logistic (iterative)", "TMLE (in-sample nuisances)", "propensity truncated to
[0.0114, 0.9886]; ATT/ATC to [0.025, 0.975]", "outcome scaled from [-6.044, 7.723] to [0, 1]",
"data 248bf6e493a8a2be | folds 9ba86d4d13cb065e", "experimental: No registered study covers this
configuration. Nearest row: T18 (point-msm), differing on treatment.", "simultaneous 95% bands
(multiplier bootstrap, critical value 2.107 vs 1.960 pointwise) [experimental]", and the long
"identification assumptions" line with "phi", "h", "observed-data law" and "weighted Gram matrix".
The reading (`trend-reading`) only says "The configuration lines have the same meaning as where
the fit is read in point-treatment TMLE". So I have to open a different notebook to understand the
main result of this one. ATT/ATC, which isn't used here at all, appears unexplained. Nothing tells
me which line of this wall is the answer. (It's the `msm[assigned contacts]` row.)

**B7. I can't tell whether the interval can be trusted, or what to say about it.** Cells
`trend-reading` ("The interval covered on 3,762 of 4,000 draws, a rate of 0.9405. The probe does
not isolate the cause of the shortfall.") and `interpret` ("It is experimental."), prose. Output in
`trend`: "support … experimental". Is 94% close enough to 95%? Should I widen the interval? Should
I quote the simultaneous band instead? The page reports the shortfall and leaves the decision to
me.

**B8. The outcome has no meaning or direction, so the slope can't be explained to a manager.**
Cells `data-reading` ("The score has no unit and no documented range"), `interpret` ("0.2688
score units per assigned contact"), prose. I'm never told whether a higher transition score is
better, or how big 0.27 is next to anything. The only scale I can find is the true means (0, 0.6,
1.44), and nothing says that scale is meaningful.

**B9. Step 6 explains its settings in terms I can't parse.** Cell `estimate-arms-heading`, prose.
"A cross-fitted fit of a continuous outcome declares the outcome's range as `q_bounds`…", "The
learners are finite-dimensional regressions. That makes plausible the data-reuse condition that
CV-TMLE removes.", "the multinomial logistic treatment model are correctly specified for this
law". Cross-fitting, `q_bounds`, "data-reuse condition" and CV-TMLE are all undefined. I can't tell
if I should use `CrossFitting(enabled=False)` on my own data, which is the practical question.
The settings table's "fits each nuisance on every row" depends on "nuisance" (B5).

**B10. Step 9 code and reading are much heavier than the point they make.** Cells
`failure-heading`, `failure-mode` code, `failure-reading`, prose and code. The point (the line
misses `medium` and the miss is statistically real) is buried under `np.linalg.pinv`,
`misfit_weights`, `arm_result.contrast(..., gradient=lambda ...)`, "reads the joint influence curve
of the three cadence means", "The population misses stand in the ratio 4 : -5 : 1", and "because
the cadence fit and the MSM fit target separately". I can't tell which part I need for my own
lack-of-fit check and which part is a teaching comparison against `population`.

**B11. The Step 12 diagnostics output is unreadable, and the reading doesn't say what to do.**
Cell `assessment`, output, and `assessment-reading`, prose.
- The status table has 11 rows, 7 of them `deferred`.
- The support summary uses "g(W) quantile", "effective n", "ESS / n", "Kish-equivalent rows", "residual-multiplier load", "score-mask rows and include structural zeros", "max |w h|" and "max |clever covariate| (msm): 268.5".
- The VERDICT paragraph reads: "This is a descriptive residual-multiplier concentration index. It excludes the residual and is not estimator effective sample size, information, actual influence, precision, or a positivity test."
- The score-equation check gives "|score| 0.000e+00 … threshold 6.760e-07" and "solved the estimated efficient score equation".

The only flagged item is `support: warning`. The reading never says whether that warning should
stop me, change my report, or be ignored. "That does not verify positivity" leaves me without a
next step.

**B12. The refutation output describes calibration for a different method.** Cell `refute`,
output, and `refute-reading`, prose. In the output: "Covered: methods ['LTMLE']; estimands
['ate_regimen']; outcome families ['survival'] … This fit differs on method 'TMLE'.", the columns
"rung" and "ok" (all `-`), and "No calibration covers this configuration, so the numbers are
descriptive and the report states no verdict." The reading explains that "the scope sentence quotes
the first candidate row". I still don't know what to conclude: did the checks pass? Why run them if
no check prints a verdict?

**B13. The generated-outcome output says "outside" nine times, and the page tells me to ignore
it.** Cell `generated`, output, and `generated-reading`, prose. Every line reads "band …:
outside", followed by "20 draws are below the calibrated minimum of 400". The reading adds that
the `simulated_outcome` SE ratio interval (1.073, 1.738) excludes 1, and points to "the 400-draw
run below", which I can't find on the page. "plasmode", "frozen treatment model" and "held design"
are undefined. My takeaway was "it failed, but the page says it's fine". I would not show this to
my manager.

**B14. The sensitivity numbers have no plain reading and no threshold.** Cell
`sensitivity-reading`, prose, and `sensitivity` output.
- "worst-case alignment (`rho=1`)", "equal outcome-side and treatment-side strength", "partial R² values"
- "Riesz representer of the projection … centred contact count over the fitted probability"
- "E[1/g] must be finite", "E-value", "`limit_licensed` is `False`"
- output: "This fit differs on estimand kind 'msm[assigned contacts]'"

Is a robustness value of 0.394 strong or weak? The page never says what size of hidden confounder
that is, compared with the measured ones. The comparison is the thing I'd tell my manager.

**B15. The stress surface ends in a reading that undercuts itself.** Cell `surface-heading`,
`surface` output, `surface-reading`, prose and output.
- "latent value", "the upper `s` tail of a standard normal", "induced association"
- calibration lines: "unpenalized multinomial class-prediction change fraction", "signed standardized marginal coefficient"
- "0.3 and 0.300 are not one scale"
- "that movement is relabeling between `high` and `low`, not confounding"

So the cells move the slope by up to 20 standard errors, yet that movement isn't confounding? And
the outcome axis doesn't line up with the benchmark? I came away not knowing what the surface
tells me.

**B16. There's no hint which lines to change for my own data.** Cells `data`, `association`,
`failure-mode`, `share-weight`, `generated`, code. The data come from `make_multi_arm` plus a
rename of `Y/A/W1/W2/W3`. The `truth`/`population` arrays feed Steps 3, 8, 9, 10 and the generated
law in Step 13. The page says once that "A real program has no `truth`" (`data-reading`) but never
marks which code depends on it, or what replaces `population` for real data. The `PointTreatment(...)`
column names, `CONTACTS_30D`, the protocol strings and the learners are the lines I'd change, and
I had to work that out myself.

### Tell

**T1. Fixed boilerplate opener, used 16 times.** Prose. "**What this output tells you.**" in
`setup-reading`, `data-reading`, `association-reading`, `protocol-reading`, `identify-reading`,
`estimate-arms-reading`, `trend-reading`, `msm-step-coding-reading`, `failure-reading`,
`share-weight-reading`, `saturated-reading`, `assessment-reading`, `refute-reading`,
`generated-reading`, `sensitivity-reading`, `surface-reading`.

**T2. Bold lead-in labels.** Cell `refute-reading`, prose. "**Placebo.**", "**Subset.**",
"**Random common cause.**"

**T3. Tables where a sentence fits.** Prose.
- `plan`: the "Why this method" table (feature / method choice / reason), the "simpler estimand" table, the "Comparisons on this page" table, and the term glossary as a table.
- `title`: the "What you will learn" table mapping skills to step numbers, and the two arrow tables.
- `trend-reading`: the two-row "added assumption" table.
- `failure-reading`: the "part of the row" and "check" tables.
- `share-weight-reading`: the yes/no "contains" table.
- `interpret`: the question/answer table.

**T4. Narration of the page.** Prose.
- `title`: "Each step shows its code, its output, and what the output tells you." and "The table separates what the data record from what the question asks about."
- `plan`: "Each comparison isolates one reason why two numbers differ. The page names that reason before the output." and "Each method choice answers one feature of the problem."
- `association-reading`: "The table compares the two confounders in the `medium` and `high` groups."
- `msm-step-coding-reading`: "The two rows read the same three means through two codings."
- `assessment-reading`: "Read the parts in order."
- `surface-reading`: "Each row is one cell of the grid. The first row is the original fit."
- `identify-reading`: "The summary then prints the fingerprint of the stored protocol."

**T5. Output restated digit by digit.** Prose.
- `refute-reading` bullets: "mean -0.00029724 and spread 0.008957 … t statistic is -0.1484 on 19 degrees of freedom (p = 0.884) … 0.9241", and "0.0063258 … 0.0056268 … 1.1242 (p = 0.391)"
- `msm-step-coding-reading`: a table repeating the printed table.
- `generated-reading`: a table repeating the printed readings.
- `sensitivity-reading`: a table repeating the three printed lines.
- `surface-reading`: a table repeating the printed rows.
- `failure-reading`: "misses `medium` by about 0.19, since `line minus mean` is -0.1857. It overshoots `low` by 0.1486 and `high` by 0.0371"
- `estimate-arms-reading`, `share-weight-reading`: values copied back from the output.

**T6. Repeated defensive caveats.** Prose.
- "on this draw" or "one draw": `estimate-arms-reading` ("That is one draw, not a coverage result"), `msm-step-coding-reading`, `failure-reading` (twice plus a table column), `share-weight-reading`, `assessment-reading`, `surface-reading` ("in this draw"), `method-evidence`.
- "A real program has no `truth`": `data-reading`, `generated-heading`.
- "does not test confounding": `refute-reading` (twice), `generated-reading`, `interpret`.
- "no registered study covers": `trend-reading`, `method-evidence`, `interpret` (twice).

**T7. Stacked qualifiers in the main text.** Prose.
- `estimate-arms-heading`: the in-sample justification.
- `refute-heading`: "Three conditions are sufficient… The working model has an intercept, the link is the identity, and the weight is a product weight".
- `share-weight-reading`: "That fit omits the weight's influence-curve term, so its standard error can be too small or too large".
- `sensitivity-reading`: the Riesz representer / E[1/g] paragraph.
- `identify-reading`: "at every covariate value where the target places mass".

**T8. The "X, not Y" contrast as a habit, about 14 instances.** Prose.
- `title`: "a choice of summary, not a property of the graph".
- `plan`: "It is not the effect of one more contact".
- `estimate-arms-reading`: "one draw, not a coverage result".
- `msm-step-coding-heading`: "the program's decision, not the estimator's".
- `share-weight-reading`: "describes one slope, not the difference between two slopes" and "changes the estimand, not only the estimate".
- `saturated-reading`: "a reparameterization …, not a different analysis".
- `assessment-reading`: "A `completed` row ran, and is not a pass".
- `generated-heading`: "a declared law and not the law of the data".
- `surface-reading`: "a scale, not a match", "relabeling …, not confounding", "It is not a bound".
- `interpret`: "a summary, not a per-contact effect".

**T9. Runs of one-idea sentences.** Prose.
- `title`: "At that order, staff assign one of three navigation cadences. Nobody randomized the assignment."
- `estimate-arms-reading`: "Each row is one counterfactual mean. The `medium` estimate is … The `high` estimate is …, and the `low` estimate is …"
- `share-weight-reading`: "The uniform weight gives a population slope of 0.2657. The share weight gives 0.2593."
- `trend-reading`: "The slope is 0.26875 …. The intercept is -0.1068 …"

**T10. Generic signposts and summary closers.** Prose. `plan`: "Identification needs four
assumptions." and "The projection has three costs." `assessment-reading`: "Read the parts in
order."

**T11. A checklist of what is not concluded.** Cell `interpret`, prose. "The analysis does not
support these conclusions:" introduces a six-row table.

**T12. Abstract vocabulary.** Prose. "law", "synthetic law", "this law", "placebo law", "declared
law" appear throughout (`title`, `data-reading`, `estimate-arms-heading`, `trend-reading`,
`refute-heading`, `generated-heading`, `sensitivity-reading`). "the configuration" appears in
`trend-reading` and `method-evidence`. "The mechanism that separates them" is in
`failure-heading`, and "mechanism that makes them differ" is a column header in `plan`.

**T13. Backticks on output tokens.** Prose. `assessment-reading` (`completed`, `deferred`,
`refute`, `estimand`, `support`, `needs attention`), `surface-reading` (`high`, `low`,
`discharge_risk`), `sensitivity-reading` (`rho=1`, `limit_licensed`, `False`, `evalue`),
`generated-reading` (`L1`, `outside`), and every mention of `low`/`medium`/`high` everywhere.

**T14. The same template on every page.** Prose, headings. Numbered "Step N:" headings, a "What
you will learn" table indexed by step numbers, and "Method evidence" and "Where to go next"
closers. These read like a fixed mold, not a page fitted to this question.

### Minor

**M1.** `title`, prose: "navigation cadence" and "discharge-home order" are never explained (is a
cadence a phone-call schedule?).

**M2.** `title`, prose: in the ASCII causal graph it's hard to see that `age` points to the score,
and the arrows from the bottom line are ambiguous.

**M3.** `data` output: "ey[low] (1 contacts): -0.0000". The plural and the negative zero both
look like bugs.

**M4.** `identify`, `trend`, `assessment` output: labels print in alphabetical order (`high`,
`low`, `medium`), unlike the page's own order. `msm-step-coding-reading` explains this only at the
end of Step 8.

**M5.** `trend-reading`, `msm-step-coding`, `failure-reading`, prose and output: near-identical
numbers (0.26875, 0.2688, 0.2657, 0.26571, 0.2593, 0.2400, 0.2398) are hard to keep apart. It is
unclear which one is "the answer".

**M6.** `trend-reading`, prose: "the line's value at zero contacts, which no cadence assigns". If
the intercept has no use, why print and discuss it?

**M7.** `share-weight`, code and prose: no reason is given for why anyone would choose a 1:10:1
weight.

**M8.** `title`, `plan`, prose: forward references ("Step 14 asks…", "Step 4 states…", "Step 10",
"Step 12") before I've read those steps.

**M9.** `failure-heading`, prose: "a projection is not a fitted curve". The projection *is* a
fitted line, so the heading confuses me.

**M10.** `saturated-reading`, prose: "A saturated check cannot see a component that vanishes when
the model fits. The projection weight and a link's curvature term are two examples." Link
curvature is undefined, and the sentence leads nowhere I can act on.

**M11.** `msm-step-coding-reading`, prose: "Step 11 prints the fitted `high vs low` contrast as
1.4681, and half of that is 0.734". This forward cross-check slows me down.

**M12.** `where-next`, prose: "cross-fits by default, with one pooled update per node". "Node" and
"pooled update" are undefined.

## Quiz answers

**Q1. What decision or question does this analysis answer?**
The program board wants one number: how the average 30-day transition score changes per assigned
navigation contact, across the three cadences (1, 2 and 6 contacts), as if every patient had been
assigned each cadence (`plan`: "how the mean 30-day score changes with assigned contacts across
the three cadences"; `title` situation table). The page says it doesn't decide which cadence to
choose (`interpret`).

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Across the three schedules, the average score rises about 0.27 points per extra assigned contact
(95% interval 0.25 to 0.29). But the rise isn't steady: most of the gain comes from going 1 to 2
contacts. Going from low to medium raises the average by about 0.64 (0.56 to 0.73), and from low
to high by about 1.47 (1.38 to 1.56) (`trend` output, `saturated` output, `interpret`,
`failure-reading`). I can't say what a point of score means, because the page says the score has
no unit (`data-reading`). The page also labels the interval "experimental", with measured coverage
of 94% on this simulated data (`trend-reading`, `interpret`). My answer is partial: I couldn't put
it in manager-meaningful units.

**Q3. Why is the simple comparison wrong here?**
Staff chose cadences using discharge risk and age, which also affect the score. The raw averages
put `medium` (1.324) above `high` (0.808), but the true "everyone gets X" averages run the other
way (0.60 vs 1.44). Medium patients had higher risk (which raises the score) and were younger (age
lowers the score) (`association` output, `association-reading`, `association-heading`).

**Q4. What must be true for the answer to be trusted, and which conditions can the data not
check?**
- Consistency: each cadence always means the same script and contacts.
- No interference: one patient's cadence doesn't affect another's score.
- No unmeasured confounding: risk, age and support need capture every common cause of cadence and score.
- Positivity: every kind of patient had some chance of each cadence.

The first three are "scientific judgment", which the data can't check. Positivity is checkable only
in part, through the support report (`plan` assumption table, `title` absent-arrow table,
`interpret` "what remains unverified", `assessment-reading`). The interval also needs the outcome
and treatment models to be reasonable, and the handling of deaths is an extra unverified choice
(`interpret`, `protocol-reading`).

**Q5. Which lines would you change to run this on your own data?**
I had to infer this, because the page doesn't say. I'd replace the `make_multi_arm` call and the
rename with my own DataFrame (`data`), and set `CONTACTS_30D` / `ARMS` to my arms and their
contact counts (`data`). I'd change the `PointTreatment(outcome=..., treatment=..., adjustment=...)`
column names (`identify`), the protocol strings (`protocol`), and maybe the learners (`estimate-arms`).
Everything that uses `truth`/`population` (`association`, `msm-step-coding`, `failure-mode`,
`share-weight`, `generated`) would break or have to go. I'm not sure what replaces it, since
`data-reading` only says "A real program has no `truth`". This answer is only partly supported.

**Q6. What should you not conclude from this page?**
That each extra contact raises the score by 0.27, since the line doesn't fit. That 10 contacts
would do better, since nobody got more than 6. That the board should pick `high`. That the slope
is robust to hidden confounding. That the refit checks prove it unbiased. That the interval covers
at 95% in general (`interpret` table, `failure-reading` last paragraph).

**Q7. What does the trend line across the visit schedules summarize, and why should you not read
it as the true curve of score against schedule?**
The line is the least-squares straight line through the three "everyone gets this cadence" average
scores, plotted against assigned contacts (1, 2, 6), with each cadence counting equally. Its slope,
0.27 per contact, is a one-number summary of those three averages (`plan` estimand and glossary,
`trend-reading`, `interpret` "what the slope means").

It isn't the true curve, for three reasons. First, the real gain per contact falls from 0.60 (low
to medium) to 0.21 (medium to high), so no straight line passes through the three means
(`data-reading`). In the fit, the line misses `medium` by about -0.21, with an interval of -0.26
to -0.16 that excludes zero (`failure-reading`, `interpret`). Second, the slope depends on choices
that aren't facts about patients: how the cadences are coded (per contact 0.27 vs per step 0.73,
`msm-step-coding-reading`) and how much each cadence counts (1:10:1 weighting gives 0.24,
`share-weight-reading`). Third, it says nothing beyond 6 contacts (`failure-reading`). The page
says to report the three cadence means or contrasts beside the slope (`interpret`).

## Structure

From the headings alone, I'd describe the page like this. It starts with the setup and question
(title, The situation, The causal graph, What you will learn, The causal question and the
estimand, Comparisons on this page, Why this method). Fourteen numbered steps follow: setup, data,
association, protocol, identification, per-cadence means, trend, coding, failure mode, weight,
saturated control, diagnostics, refutation, generated outcomes, sensitivity, stress surface. It
ends with Method evidence, What the analysis tells the board, and Where to go next.

These headings did not predict their content, or meant nothing to me:
- "MSM projections: summarize three navigation cadences with one trend": "MSM projection" is jargon. I'd have guessed "Fit one trend line across three treatment schedules".
- "The situation" also holds the variable/notation table and the full causal graph with two assumption tables.
- "The causal question and the estimand" also holds the assumption table and a "Comparisons on this page" sub-section that is a step index.
- "Why this method" mostly holds a glossary of terms, which I needed before the first paragraph, not here.
- "Step 4: write the protocol": I couldn't tell what a protocol is or whether it changes the answer (the page says it doesn't).
- "Step 5: design and identification": "identification" means nothing to me.
- "Step 9: the failure mode, a projection is not a fitted curve" is confusing, since it is a fitted line. The content is "the straight line doesn't fit the three means".
- "Step 11: the control, a saturated working model" is jargon. The content is "fitting one number per cadence gives the same answer as the per-cadence report".
- "Step 13: refutation, what a refit can show" and "Generated outcomes: a refit against a known slope": I couldn't predict what is refitted or why.
- "The stress surface": jargon.
- "Method evidence": internal validation bookkeeping, with no use to me.

There is **no "At a glance" section**. The page never gives the answer before any code. The first
place the answer appears in plain-ish form is the final "What the analysis tells the board"
section, after 14 steps.

## Top five changes

1. **Lead with the answer in plain words.** Open with three sentences, before any table or code:
   what was estimated, the slope with its interval, and the cadence contrasts. Say what a score
   point means and which direction is better. Then add a one-line "the straight line doesn't fit,
   so report the three cadence averages too".
2. **Define the method and its terms once, in plain language, where they first appear.** Cover
   TMLE, counterfactual mean, working model/projection, confounder, positivity, influence curve.
   Drop or translate library words (protocol, fingerprint, identify, nuisance, targeting,
   registered study, rung, review probe, experimental, known design).
3. **Cut the side material and keep only what this analysis needs.** Move the protocol step, the
   in-sample/cross-fitting rationale, the Step 9 linear algebra, the 1:10:1 weight demo, the
   generated-outcome check, the stress surface and Method evidence into Details blocks or a
   technical page.
4. **For each output, say which line to look at and what to do about it.** The main fit output,
   the diagnostics output and the refutation outputs especially need this. Several outputs
   (support VERDICT text, refutation "Covered: … LTMLE … survival", generated-outcome "outside",
   `limit_sentence`, the surface calibration lines) need a library change. They show me text about
   other methods or failures that the page then tells me to ignore.
5. **Mark what to change for real data.** Point to the lines (data loading, column names, arm →
   contact mapping, learners), and separate every comparison against the simulated `truth` so it's
   clear what disappears in a real analysis. Also: replace the 16 "What this output tells you"
   openers and the restated-number tables with one or two sentences that give the conclusion.

