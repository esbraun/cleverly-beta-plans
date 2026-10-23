# X88 (0b) baseline: point-treatment-tmle.ipynb

- Page: cleverly-tmle main b20827c6, `docs/examples/point-treatment-tmle.ipynb`, before any X88 rewrite.
- Mechanical report: `python scripts/render_for_reader_review.py docs/examples/point-treatment-tmle.ipynb`
  (guide `docs/development/writing-for-readers.md`, "The mechanical report").
- Persona review: one fresh Opus 5.5 medium reviewer, isolated (it read only the rendered reader's
  view and a packet with the data-scientist card, the tells table, and the persona prompt from the
  guide, plus two baseline additions: say whether each flag sits in prose, code, or output, and
  group repeated instances). Its text follows verbatim, unedited.
- Baseline Q7 (set by (0b) for this round; not an approved key). The owning thread writes its own
  key, claim ledger, and Q7 before its first persona round, as the guide says.
  > Why not just fit a regression of the experience score on the offer and the covariates? What happens to each estimate on the page when one of the models is wrong?
- Quiz answers below are the persona's own and are not graded; grading needs the owner's key.
- Library-output flags are collected, with a recommendation each, in
  [`../library-output.md`](../library-output.md).

## Mechanical report

Gated measures: FAIL: repeated bold opener, step numbers, main-path words.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 1 | no |
| step numbers | 35 | no |
| main-path words | 5274 of 2000 | no |
| dropdowns | 0 | reviewed |
| tables with fewer than three rows | 6 | needs a reason |
| "on this draw" | 5 | judged as a tell |
| "X, not Y" | 6 | judged as a tell |

## Bold openers

| label | uses | cells |
| --- | --- | --- |
| What this output tells you. | 14 | setup-reading, data-reading, association-reading, protocol-reading, identify-reading, estimate-reading, failure-reading, assessment-reading, truncation-reading, refutation-reading, generated-outcomes-reading, sensitivity-reading, evalue-reading, simulated-confounding-reading |

## Step numbers

- title: ph cannot show whether a real U exists. Step 11 asks how strong it would need to be.
- plan: er and the score \| scientific judgment. Step 11 measures how strong a violation would n
- plan: nd of usual support \| partly checkable. Step 8 describes the fitted overlap \| ## Why
- plan: linear \| flexible learners for Q and g. Step 7 shows what misspecified linear models d
- setup-heading: ## Step 1: set up Every fit below passes its lea
- data-heading: ## Step 2: the data The data come from a synthet
- association-heading: ## Step 3: association first The graph predicts
- protocol-heading: ## Step 4: write the protocol A `StudyProtocol`
- protocol-reading: the evidence for the score support that Step 6 declares. A fit cannot recover that sup
- identify-heading: ## Step 5: design and identification The design
- estimate-heading: ## Step 6: estimate the ATE The method follows t
- estimate-heading: code-cells) state this requirement, and Step 8 checks the calibration of the fitted pr
- failure-heading: ## Step 7: what targeting can repair, and what it
- failure-heading: th the same identification formula from Step 5. Name the mechanism before reading the
- failure-heading: e prints none. Each TMLE fit copies the Step 6 method and changes only the learners.
- failure-reading: `summary.log` labels the TMLE fits as "Step 8". \| estimator \| mean error over 200 dr
- failure-reading: s can change the pattern \| This is why Step 6 uses flexible learners for both nuisanc
- assessment-heading: ## Step 8: diagnostics, what the fit can check T
- assessment-heading: he fit can check The assessment of the Step 6 fit holds its diagnostic reports. The c
- assessment-reading: d offer rates. The default booster that Step 6 avoids produces that pattern below 10,0
- truncation-heading: ## Step 9: truncation, does the bound drive the e
- refutation-heading: ## Step 10: refutation, what a refit can show Ste
- refutation-heading: 10: refutation, what a refit can show Step 8 checked the fit as it stands. A refutat
- refutation-heading: its by default, so this cell refits the Step 6 fit 60 times.
- refutation-reading: tells you.** The three tests refit the Step 6 estimator on altered data. The Step 6 e
- refutation-reading: e Step 6 estimator on altered data. The Step 6 estimate is 0.1666. Each test prints at
- refutation-reading: estimator recovers a null, not that the Step 6 estimate is unconfounded. At 20 draws,
- generated-outcomes-reading: on a law that the analyst states. The Step 6 fit declares `q_bounds=(0.0, 1.0)`, so
- sensitivity-heading: ## Step 11: sensitivity, what the fit cannot check
- method-evidence: aw of the study \| \| --- \| --- \| --- \| \| Step 6, CV-TMLE \| [Stacked point-treatment CV-
- interpret: ## Step 12: answer the question The sponsor asked
- interpret: upporting evidence \| the diagnostics of Step 8, the flat truncation curve of Step 9, t
- interpret: of Step 8, the flat truncation curve of Step 9, the descriptive refutation tests of St
- interpret: 9, the descriptive refutation tests of Step 10, and the bounds and the E-value of Step
- interpret: p 10, and the bounds and the E-value of Step 11. The registered study supports the cros

## Dropdowns

None.

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| estimand | title | onal data. It writes the question as an estimand and fits a targeted maximum likelihood |
| protocol | title | fers a **standard transition-navigation protocol** to adults when a discharge home is or |
| influence curve | title | tment-tmle.md) gives the parameter, the influence curve, and the algorithm. ## The situation |
| design | plan | the capacity and access controls of the design \| \| no unmeasured confounding \| the rec |
| identify | plan | odification. In general it does not. \| identification assumption \| what it means for this pro |
| nuisance | plan | e model and no censoring model \| \| both nuisance functions are nonlinear \| flexible lear |
| targeting | plan | -reference/point-treatment-tmle.md) \| \| targeting \| a small update to Q, weighted by g, t |
| fluctuation | plan | \| `q_bounds=(0.0, 1.0)` and a logistic fluctuation, so the targeted predictions stay on th |
| positivity | plan | strong a violation would need to be \| \| positivity \| each baseline profile has some chance |
| overlap | plan | checkable. Step 8 describes the fitted overlap \| ## Why this method Each choice belo |
| cross-fitting | plan | rner can overfit the rows it predicts \| cross-fitting. [Method evidence](#method-evidence) li |
| CV-TMLE | plan | mes from models fit without that row \| [CV-TMLE](../technical-reference/cv-tmle.md) \| \| |
| q_bounds | plan | es between 0 and 1 by its definition \| `q_bounds=(0.0, 1.0)` and a logistic fluctuation, |
| registered study | plan | hod evidence](#method-evidence) links a registered study of this choice \| \| the score lies betwe |
| method evidence | plan | the rows it predicts \| cross-fitting. [Method evidence](#method-evidence) links a registered s |
| ATE | plan | stimand \| the average treatment effect (ATE), $\psi = E[Y^1] - E[Y^0]$ \| The spons |
| ATT | plan | he patients who received the offer (the ATT) answers a question about the past roll |
| ATC | plan | llout. The effect among the others (the ATC) answers a question about an extension |
| folds | setup-heading | p Every fit below passes its learners, fold count, and random seed explicitly. A re |
| fingerprint | protocol-heading | Every result fitted from it carries its fingerprint. `navigation_protocol()` in `cleverly.d |
| truncation | estimate-reading | out-of-fold predictions. The propensity truncation bound is [0.0114, 0.9886]. The estimat |
| review probe | estimate-reading | w. One draw is not a coverage result. A review probe, `reviews/notebook-review/probes/point- |
| double robustness | failure-heading | rgeting can repair, and what it cannot Double robustness means that the TMLE point estimate stay |
| support report | assessment-heading | t need attention and three reports. The support report describes overlap, the sample view of p |
| verdict | assessment-reading | 4, with a standard error of 0.0662. The verdict reads `nuisance fits look reasonable` \| |
| refute | refutation-heading | ## Step 10: refutation, what a refit can show Step 8 checked |
| placebo | refutation-heading | what it reads \| \| --- \| --- \| --- \| \| `placebo` \| permutes the offer across patients \| |
| random_common_cause | refutation-heading | stimates against the exact null, 0 \| \| `random_common_cause` \| adds a column of noise to the adjust |
| subset | refutation-heading | estimate moves, in standard errors \| \| `subset` \| refits on 70% of the rows \| the scat |
| L0, L1, L2 | refutation-reading | e is 0.1666. Each test prints at level `L0` with the verdict `descriptive`, so the |
| registry | refutation-reading | the output states no pass or fail. The registry of evidence behind a verdict holds no r |
| plasmode | generated-outcomes-reading | ed_outcome` keeps the recorded offers. `plasmode` also draws the offer from a frozen pro |
| generated outcome | generated-outcomes-reading | **What this output tells you.** A generated outcome replaces the score with a draw from a l |
| sensitivity analysis | sensitivity-heading | s cannot see an unmeasured confounder. [Sensitivity analysis](../user-guide/results-assessment.md#se |
| robustness value | sensitivity-heading | ts align. `rho=1` is the worst case \| \| robustness value \| the equal `cf_y` and `cf_d` that move |
| cf_y, cf_d | sensitivity-heading | term \| plain meaning \| \| --- \| --- \| \| `cf_y` \| the share of the remaining outcome v |
| nu squared | sensitivity-heading | adds to the outcome regression and to $\nu^2$ \| A benchmark makes the strengths con |
| Riesz representer | sensitivity-heading | explains \| \| `cf_d` \| the share of the Riesz representer's second moment that only t |
| benchmark | sensitivity-heading | e point estimate to zero at `rho=1` \| \| benchmark \| a refit without one recorded covariat |
| E-value | evalue-reading | **What this output tells you.** The E-value asks the same question as the robustnes |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| title | 4 | 4 |
| title | 5 | 3 |
| plan | 4 | 2 |
| plan | 4 | 3 |
| plan | 7 | 2 |
| plan | 6 | 3 |
| protocol-reading | 3 | 2 |
| estimate-heading | 6 | 3 |
| failure-heading | 4 | 4 |
| failure-reading | 4 | 4 |
| failure-reading | 3 | 2 |
| assessment-reading | 3 | 3 |
| refutation-heading | 3 | 3 |
| refutation-reading | 3 | 3 |
| generated-outcomes-reading | 2 | 4 |
| sensitivity-heading | 5 | 2 |
| sensitivity-reading | 2 | 7 |
| sensitivity-reading | 3 | 2 |
| evalue-reading | 2 | 2 |
| simulated-confounding-reading | 2 | 2 |
| simulated-confounding-reading | 2 | 3 |
| method-evidence | 1 | 3 |
| interpret | 5 | 2 |

## Persona review (verbatim)


Persona: data scientist, five years of Python, pandas and scikit-learn, knows regression, CV, CIs and
p-values, no formal causal inference, never used cleverly, needs to explain a program's effect to a
manager tomorrow.

Overall: I could find the answer (0.167, interval 0.156 to 0.177) only by reading the Step 6 output
and then the Step 12 table at the very bottom. Everything between the title and Step 12 assumes I
already know TMLE vocabulary (Q, g, nuisance, targeting, influence curve, logistic fluctuation,
Riesz representer, ν², rung, registry). The page reads as a validation report for a statistician,
not as a how-to for me.

## Flags

### Blocking (most important first)

**B1. No plain answer up front; the page opens on jargon.** cell `title`, prose.
"It writes the question as an estimand and fits a targeted maximum likelihood estimator (TMLE).
It then checks the fit ... gives the parameter, the influence curve, and the algorithm."
I do not learn what the program did, or what TMLE is in plain words, until Step 12. There is no
"At a glance" or summary block. "Estimand", "targeted maximum likelihood", "influence curve" are
all undefined at first use.

**B2. Q and g used everywhere, defined late and only in notation.** cells `title` (DAG table:
"all four covariates enter g", "enter Q"), `plan` ("Why this method": "flexible learners for Q
and g"; Terms: "the outcome regression Q and the treatment mechanism g"), `identify-reading`
("$Q(a, W) = E(Y \mid A = a, W)$ ... $g(W) = P(A = 1 \mid W)$"), `estimate`, `failure-heading`,
`failure-reading`; prose. First uses in cell `title` come before any definition. A plain "Q =
model predicting the score from offer + covariates; g = model predicting who gets the offer
(propensity)" is never given where they first appear. "Treatment mechanism" is library
vocabulary for what I would call a propensity model.

**B3. Library vocabulary with no plain meaning: nuisance, targeting, protocol, identify,
review probe, registry, rung.** cells `plan` (Terms table: "nuisance", "targeting ... removes the
first-order bias of the plug-in estimate"), `identify-heading` ("design and identification"),
`identify-reading` ("The formula needs two nuisances"), `protocol-heading` ("A `StudyProtocol`
... target-trial terms ... fingerprint"), `estimate-reading` ("A review probe ... The probe is not
a registered study"), `refutation-reading` ("prints at level `L0` with the verdict
`descriptive` ... The registry of evidence behind a verdict holds no row for this configuration.
Its scope sentence names the field that differs"), `method-evidence`; prose. The Terms
definitions themselves use undefined words ("first-order bias", "plug-in estimate").
"Rung"/"level L0/L1/L2", "registry", "scope sentence", "review probe" are never explained at
all.

**B4. Step 4 (protocol) has no clear purpose for me.** cells `protocol-heading`, `protocol`,
`protocol-reading`; prose and output. "Every result fitted from it carries its fingerprint." I
don't know why I need a protocol object, whether it changes any number, or whether I can skip it.
"A real analysis calls `StudyProtocol(...)` with the same ten fields" names no fields and shows no
code. The only operational consequence (it supplies the 0–1 score bounds) is buried in
"The outcome field is the evidence for the score support that Step 6 declares."

**B5. Step 6 configuration is opaque; no hint which knobs matter.** cells `estimate-heading`,
`estimate`; prose and code. "`Targeting(q_bounds=(0.0, 1.0))` | the declared score support |
fixes the outcome scale from the protocol"; "logistic fluctuation" (cell `plan`); "Do not use the
default `HistGradientBoostingClassifier` as a treatment learner below 10,000 rows" with a link
into `../development/` (a contributor page). I can't tell which of the six settings I must think
about for my data and which are boilerplate. Why is a custom `shallow_booster` needed and how
would I choose its settings?

**B6. The main fit's summary output is a wall of internals.** cell `estimate` output.
"outcome family: gaussian; fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy):
nuisances cross-fitted over 5 folds; targeting: pooled", "propensity truncated to [0.0114,
0.9886]; ATT/ATC to [0.025, 0.975]", "data 67649085bf54f0fd | folds 01ad882979feb330". The
reading (cell `estimate-reading`) repeats "stacked CV-TMLE" and the truncation bound but never
says in plain words "the offer raises the score by about 17 points out of 100". The one line I
need (ate 0.167, CI) is at the bottom with 5-decimal precision.

**B7. Reading of the main estimate gives conditions, not a conclusion.** cell
`estimate-reading`, prose. "The interval is asymptotically valid under positivity, the declared
independence of the rows, and a rate condition on the nuisances. The rate condition asks that the
errors of Q and g, multiplied together, shrink faster than $1/\sqrt{n}$." I cannot turn this into
anything for my manager. Also "contains the true ATE ... on this draw. One draw is not a
coverage result." (coverage undefined here).

**B8. Step 8 diagnostics output is unreadable and the reading doesn't say what to look at.**
cell `assessment` output: the Kish table ("Kish-equivalent rows", "residual-multiplier load",
"max |w h|", "score-mask rows", "structural zeros", "max |clever covariate|"), the support
VERDICT paragraph ("This is concentration, not estimator information, and no threshold is applied
because none is derived ... It excludes the residual and is not estimator effective sample size,
information, actual influence, precision, or a positivity test."), "PASS: the targeting step
solved the estimated efficient score equation." The reading (cell `assessment-reading`) skips the
Kish table entirely and never says which number would have worried me. "effective-sample-size
ratio", "calibration slope", "efficient score equation", "clever covariate" undefined. Output.

**B9. Step 9 truncation: why it exists and what a bad curve would look like.** cells
`truncation-heading`, `truncation-reading`; prose. "Truncation clips each fitted propensity
into a bound ... retargets the estimate ... without refitting the nuisances." "default rule
$5 / (\sqrt{n} \log n)$". "A flat curve does not verify positivity." I don't know what
"propensity" means here (first plain use), what "retargets" means, or what I'd do if the curve
were not flat.

**B10. Step 10 refutation verdicts mean nothing to me.** cells `refutation` output
("rung ... L0 descriptive", "scatter ~ 0.00359", "paired shift in standard errors", "scatter ratio
rho"), `refutation-reading` ("prints at level `L0` with the verdict `descriptive`, so the output
states no pass or fail. The registry of evidence behind a verdict holds no row for this
configuration. Its scope sentence names the field that differs, the method `TMLE`."); output and
prose. So did it pass? The page says "no number shows a defect" only after a paragraph of
caveats. "Leakage in the pipeline" undefined.

**B11. Generated-outcome tests (simulated_outcome, plasmode) unexplained.** cells
`generated-outcomes` (code comment "A declared law, not a claim about the data ... Beta draw on
those bounds"), output ("level L1, verdict descriptive ... band (-0.2, 0.2)"),
`generated-outcomes-reading` ("plasmode also draws the offer from a frozen propensity model",
"bias in SD units", "The bands are calibrated at 400 draws"); code, output, prose. Purpose of the
step for my analysis is unclear; "law", "plasmode", "band", "level L1/L2" undefined. The reading
then reports results from a script I can't see ("The review probe `generated.log`").

**B12. Sensitivity (Step 11) terms defined in terms I don't have.** cells `sensitivity-heading`
("`cf_d` | the share of the Riesz representer's second moment that only the hidden confounder
adds", "$\nu^2$", "gain statistics ... Chernozhukov et al. ... Remark 8"),
`sensitivity` output ("nu^2, doubly robust estimate: 4.418", "gain in outcome variation 1.3360;
cf_y 1.0000"), `sensitivity-reading` (limitations table on "the fitted representer"); prose and
output. I can follow "robustness value 0.445" only roughly: 0.445 of *what*? What would a
small/worrying value be? The bottom line ("a hidden confounder as strong as discharge_risk ...
does not move either one-sided limit to zero") is the one thing I need and it's at the end.

**B13. Simulated-confounding surface: long step that concludes it shouldn't be read.** cells
`simulated-confounding`, output, `simulated-confounding-reading`: "Do not read the treatment-axis
moves as the effect of a hidden confounder." "The surface is qualitative. The omitted-variable
bound above is the analysis of this page that bounds the bias." "latent variable", "flips",
"misclassification", "induced association" undefined. If the result is not to be interpreted, why
is it in the tutorial? Prose and output.

**B14. No hint which lines to change for my own data.** cells `data`, `protocol`, `identify`,
`estimate`; code. `navigation_data` and `navigation_protocol` are canned; nothing says "replace
`frame` with your DataFrame, set `outcome=`, `treatment=`, `adjustment=` to your columns, and set
`q_bounds` to your outcome's range (or drop it)". Not clear whether `protocol=` is required, or
what happens with a binary or unbounded outcome.

**B15. Effect size scale never translated.** cells `interpret`, `estimate-reading`; prose.
"raise the mean score by 0.167 of the maximum score". Is that big? No baseline (control mean
0.387 is in Step 3 output only) or relative change offered for a manager.

### Tells

**T1. Fixed boilerplate opener "**What this output tells you.**"** cells `setup-reading`,
`data-reading`, `association-reading`, `protocol-reading`, `identify-reading`, `estimate-reading`,
`failure-reading`, `assessment-reading`, `truncation-reading`, `refutation-reading`,
`generated-outcomes-reading`, `sensitivity-reading`, `evalue-reading`,
`simulated-confounding-reading` (14×). Prose.

**T2. Tables where sentences fit.** cells `plan` ("Why this method" feature/choice table; the
identification assumption table), `protocol-reading` (protocol field table),
`estimate-heading` (settings table), `failure-reading` (one-row-per-caution "caution | why"
table), `assessment-reading`, `refutation-reading`, `generated-outcomes-reading` (two-row table
repeating the output), `sensitivity-reading` (benchmark table repeating output; "limitation |
effect" table), `evalue-reading` (two-row quantity/value table), `simulated-confounding-reading`
(axis table; covariate table repeating output), `interpret` (answer table). Prose.

**T3. Narration of the page.** cell `title` ("The table gives the variables in time order";
"The graph states the causal assumptions"), `plan` ("Each choice below follows from a feature of
the problem."), `failure-heading` ("Name the mechanism before reading the numbers."),
`estimate-heading` ("The configuration is written out in full."), `interpret` ("The table gives
the answer and its limits."), `association-heading` ("The code compares the arms before any
adjustment."). Prose.

**T4. Output restated digit by digit.** cells `refutation-reading` ("`t` = 0.0208 on 19 degrees
of freedom ... The placebo `t` is 0.3074 on 99 degrees of freedom. The paired shift is 0.0740 ...
scatter ratio is 1.1121, from a subsample scatter of 0.0039922"), `assessment-reading` ("smallest
fitted propensity is 0.070385 ... 0.869 ... 0.903 ... 0.9564, with a standard error of 0.0662"),
`truncation-reading`, `generated-outcomes-reading` (every bias interval twice plus the 400-draw
numbers), `sensitivity-reading`, `evalue-reading`, `simulated-confounding-reading` ("falls from
0.1666 to 0.1591, 0.1433 and 0.1088 as the outcome association rises from -0.0019 to -0.3899,
-0.6338 and -0.8208"). Prose.

**T5. Repeated defensive caveats about "one draw".** cells `estimate-reading` ("on this draw.
One draw is not a coverage result."), `failure-reading` ("One draw shows a pattern, not a
property."; "one law is not a general result"), `assessment-reading` ("on this draw"),
`refutation-reading` ("on this draw" ×3), `sensitivity-reading` ("on this draw" ×2; "a benchmark
is one draw"), `method-evidence` ("one draw of a synthetic law"), `interpret` ("from one synthetic
draw"). Prose.

**T6. Stacked qualifiers in the main reading.** cell `estimate-reading` ("asymptotically valid
under positivity, the declared independence of the rows, and a rate condition on the
nuisances"); cell `assessment` output VERDICT ("not estimator effective sample size,
information, actual influence, precision, or a positivity test"); cell `evalue` output (Chinn
conversion sentence). Prose and output.

**T7. "X, not Y" habit.** cells `plan` ("not the causal estimand"), `protocol-reading` ("the
effect of offering navigation, not of receiving it"), `assessment-reading`, `failure-reading`
("a bias, not sampling variation"), `refutation-reading` ("recovers a null, not that the Step 6
estimate is unconfounded"), `generated-outcomes-reading` ("not the page's law"),
`simulated-confounding-reading` ("by misclassification of the offer and not by confounding";
"a reference and not an equivalence"; "not from a hidden confounder"), `evalue-reading` ("not a
bound on the bias"), `method-evidence` ("not a registered study"), `assessment` output ("This is
concentration, not estimator information"). Prose and output.

**T8. Runs of one-idea sentences.** cells `association-reading` ("The arms differ before the
offer. The mean `discharge_risk` is 0.226 among offered patients and -0.219 among the others."),
`title` ("The outcome mean is the expit of a sum. On the score scale, every covariate therefore
modifies the effect."), `estimate-reading`, `refutation-reading`, `generated-outcomes-reading`.
Prose.

**T9. Generic signposts / summary closers.** cells `sensitivity-reading` ("The analysis supports
one statement."), `association-reading` ("The next two steps state that comparison and the
assumptions that make it possible."), `plan` ("Each choice below follows..."). Prose.

**T10. Checklist of what is not concluded.** cell `interpret`: six-bullet "The analysis does not
support these conclusions" list. Prose.

**T11. Abstract vocabulary: "law", "the mechanism", "the reading", "the configuration".**
cells `title` ("in the synthetic law of this page", "in this law"), `data-heading`,
`failure-heading` ("Name the mechanism"), `association-reading` ("Two mechanisms of this law"),
`refutation-reading` ("this configuration"), `generated-outcomes-reading` ("a law that the
analyst declares"), `sensitivity-reading` ("effect on the reading"), `method-evidence`. Prose.

**T12. Backticks on output tokens.** cells `refutation-reading`, `generated-outcomes-reading`,
`sensitivity-reading` (`` `cf_y` ``, `` `rho=1` ``, `` `L0` ``, `` `descriptive` ``, `` `P(g < t)` ``). Prose.

**T13. Numbered method-step template headings.** cells `setup-heading` … `interpret` ("Step 1"
through "Step 12"), plus the method-evidence section wedged between Step 11 and Step 12. Prose.

### Minor

**M1.** cell `title`: "The outcome mean is the expit of a sum." "expit", "logit scale" undefined. Prose.
**M2.** cell `title`: "Step 11 asks how strong it would need to be" refers forward before I know what the steps are. Prose.
**M3.** cell `plan`: ATT/ATC introduced with brief definitions in a dense paragraph; fine, but "rollout"/"extension" framing slows me. Prose.
**M4.** cell `plan`: "a static contrast ... a stochastic or modified policy is not needed", "longitudinal TMLE" name things I don't need to know aren't used. Prose.
**M5.** cell `data-heading`: "draws the rows of the generator `make_nonlinear_bounded`" is an internal name I'll never use. Prose.
**M6.** cell `setup-reading`: a whole reading cell for the version print. Prose.
**M7.** cell `failure-mode`: `thread_limit()` appears without explanation; I'd wonder if I need it. Code.
**M8.** cell `failure-mode` output: plug-in line has no CI column; alignment fine but the output is split across three output blocks. Output.
**M9.** cell `failure-reading`: "`summary.log` labels the TMLE fits as 'Step 8'" is internal bookkeeping. Prose.
**M10.** cell `refutation-heading`: link and test names are code identifiers (`random_common_cause`) with no plain names. Prose.
**M11.** cell `evalue` output: "Chinn's log(OR) / 1.81 step maps the standardised mean difference ..." Output.
**M12.** cell `identify` output: "required nuisances: ['outcome_regression', 'treatment_mechanism']", "explicit-adjustment", "almost surely". Output.
**M13.** cell `where-next`: "for the same question at network scale" — I don't know what network scale means here. Prose.
**M14.** Inconsistent precision: 0.167 vs 0.16658 vs 0.1666 for the same number across cells `estimate`, `truncation-reading`, `refutation-reading`. Prose/output.

## Quiz answers

**Q1. What decision or question does this analysis answer?** Whether the health plan should
offer transition navigation to every eligible discharge: how much the average 30-day transition
score would change if everyone got the offer versus usual support. (cells `plan`, `interpret`)

**Q2. The answer, with uncertainty, for a manager.** Offering navigation to everyone would raise
the average 30-day score by about 0.17 on a 0–1 scale (about 17 points out of 100), with a 95%
interval of 0.156 to 0.177. The interval reflects sampling noise only, not hidden confounding.
(cells `estimate` output, `interpret`) I had to compute "points out of 100" myself; the page
doesn't say whether that is large.

**Q3. Why is the simple comparison wrong?** Discharge teams offered navigation more often to
patients with higher `discharge_risk`, which also affects the score, so the groups differed
before the offer (mean risk 0.226 vs -0.219). The raw difference is 0.198 against a true 0.163,
partly because offered patients would score higher anyway and partly because they gain more from
the offer. (cells `association-heading`, `association` output, `association-reading`)

**Q4. What must be true, and what can't the data check?** Consistency (an offer always means the
same bedside plan and two contacts), no interference (one patient's offer doesn't affect
another's score), no unmeasured confounding (recorded covariates capture all common causes of
offer and score), and positivity (every kind of patient had some chance of each arm). The data
cannot check the first three; positivity is partly checkable (Step 8 overlap). Sensitivity
analysis (Step 11) only says how strong a hidden confounder would have to be. Also the interval
needs the models to be accurate enough, stated only in jargon. (cells `plan` assumption table,
`identify-reading`, `estimate-reading`, `interpret`)

**Q5. Which lines would I change for my own data?** My guess, not stated by the page: replace
`navigation_data(...)` with my DataFrame (cell `data`), the `covariates` list (cell
`association`), `outcome=`, `treatment=`, `adjustment=` in `PointTreatment` (cell `identify`),
the protocol (cell `protocol`, but the page shows no `StudyProtocol(...)` call), and
`q_bounds=(0.0, 1.0)` in `Targeting` (cell `estimate`). Learners maybe, given the warning about
the default booster below 10,000 rows (cell `estimate-heading`). The page gives no explicit
guidance, so this answer is partly inferred.

**Q6. What not to conclude?** Not the effect of actually completing navigator contacts (only the
offer); not the effect among those who were offered (ATT); not that it holds at other
hospitals/eligibility rules; not robustness to a hidden confounder stronger than
`discharge_risk` on the offer; not that the refutation tests "passed"; not a general claim about
the estimator from one synthetic draw. (cell `interpret`; also `refutation-reading`,
`sensitivity-reading`)

**Q7. Why not just fit a regression of the score on the offer and covariates? What happens to
each estimate when one model is wrong?** The offer coefficient from a regression equals the
average effect only if the regression model is correct and the effect doesn't vary across
patients; here the effect varies with the covariates and the true relationships are nonlinear
(cells `plan`, `failure-heading`). On this draw the linear regression ("plug-in, linear Q",
which equals the regression coefficient) gives 0.148, missing the truth 0.163 by 0.015, and has
no interval; over 200 draws its mean error is -0.018 (cells `failure-mode` output,
`failure-reading`). TMLE with a wrong (linear) outcome model but a flexible offer model gives
0.164, interval contains the truth (195/200 over repeats). TMLE with a flexible outcome model but
a wrong (logistic) offer model gives 0.167, interval contains the truth (190/200). TMLE with both
models wrong gives 0.144, interval (0.130, 0.158) misses the truth, and over 200 draws covers it
only 30 times, worse than the plain regression (cells `failure-mode` output, `failure-reading`).
The page also warns that with one model wrong the point estimate can stay right while the
interval need not be valid (cell `failure-reading` caution table). I could answer this, but only
after translating "Q", "g", "consistent", "nuisance" and "product remainder" myself; the
"double robustness" explanation in cell `failure-heading` is too technical for me to repeat to a
manager.

## Structure

From the headings alone: Title → The situation → The question → Why this method → Terms →
Step 1 set up → Step 2 the data → Step 3 association first → Step 4 write the protocol → Step 5
design and identification → Step 6 estimate the ATE → Step 7 what targeting can repair, and what
it cannot → Step 8 diagnostics, what the fit can check → Step 9 truncation, does the bound drive
the estimate? → Step 10 refutation, what a refit can show → Step 11 sensitivity, what the fit
cannot check → Method evidence → Step 12 answer the question → Where to go next.

Headings that did not predict their content (or that I couldn't parse):
- "Step 4: write the protocol": I expected a study plan in prose; got a library object with a
  fingerprint and no stated effect on the numbers.
- "Step 5: design and identification": "identification" is a term of art; I didn't know this
  meant "tell the library which column is which and list the assumptions".
- "Step 7: what targeting can repair, and what it cannot": "targeting" is library vocabulary; it
  is really "what if one of the models is wrong / why not plain regression".
- "Step 9: truncation, does the bound drive the estimate?": no idea what is truncated or what
  bound.
- "Step 10: refutation, what a refit can show": also contains the generated-outcome
  (simulated_outcome / plasmode) tests, which the heading doesn't predict.
- "Step 11: sensitivity, what the fit cannot check": also contains E-value and simulated
  confounding surface; three methods under one heading.
- "Method evidence": sits between Step 11 and Step 12, interrupts the flow, and is about the
  library's validation bookkeeping, not my analysis.
- "Why this method" and "Terms" come before any code and are full of terms I can't use yet.

"At a glance": there is no "At a glance" section. Nothing gives me the answer before code; the
answer appears first in the Step 6 output and in plain words only in Step 12.

## Top five changes

1. Open with a short plain-language summary: the question, the answer (offer raises the average
   30-day score by about 0.17 on a 0–1 scale, 95% CI 0.156–0.177, from a control average of about
   0.39), and the one-sentence caveat (trustworthy only if no unrecorded factor drove both the
   offer and the score).
2. Replace library/TMLE vocabulary with plain words at first use: "outcome model" for Q,
   "propensity (offer) model" for g, "the two helper models" for nuisances, a one-sentence
   explanation of the targeting step; drop or explain protocol, identify, rung/level, registry,
   review probe, ν², Riesz representer, Kish, clever covariate.
3. Rename headings to landmarks I recognize (e.g. "The data", "Compare the groups naively",
   "Tell the library which column is which", "Estimate the effect", "Why not plain regression?",
   "Check overlap and model fit", "How strong would a hidden confounder have to be?", "What to
   tell your manager") and say which steps are optional for a first analysis (protocol,
   truncation curve, refutation, generated outcomes, simulated confounding).
4. Cut every reading down to the conclusion plus the one number that carries it; drop the 14
   "What this output tells you." openers, the tables that repeat output, the repeated "one draw"
   caveats, and the probe/400-draw side results. Trim library summaries (or print only the
   needed lines) so outputs like the Kish table and the support VERDICT paragraph don't appear in
   the tutorial, or fix them in the library.
5. Add an explicit "use this on your own data" block: which lines to change (DataFrame, outcome,
   treatment, covariates, outcome bounds, learners), whether the protocol is required, and what
   to do for a binary or unbounded outcome.

