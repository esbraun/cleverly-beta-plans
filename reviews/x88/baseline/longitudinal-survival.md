# X88 (0b) baseline: longitudinal-survival.ipynb

- Page: cleverly-tmle main b20827c6, `docs/examples/longitudinal-survival.ipynb`, before any X88 rewrite.
- Mechanical report: `python scripts/render_for_reader_review.py docs/examples/longitudinal-survival.ipynb`
  (guide `docs/development/writing-for-readers.md`, "The mechanical report").
- Persona review: one fresh Opus 5.5 medium reviewer, isolated (it read only the rendered reader's
  view and a packet with the data-scientist card, the tells table, and the persona prompt from the
  guide, plus two baseline additions: say whether each flag sits in prose, code, or output, and
  group repeated instances). Its text follows verbatim, unedited.
- Baseline Q7 (set by (0b) for this round; not an approved key). The owning thread writes its own
  key, claim ledger, and Q7 before its first persona round, as the guide says.
  > Why does treating death as ordinary dropout (censoring) answer a different question from the one this page answers?
- Quiz answers below are the persona's own and are not graded; grading needs the owner's key.
- Library-output flags are collected, with a recommendation each, in
  [`../library-output.md`](../library-output.md).

## Mechanical report

Gated measures: FAIL: repeated bold opener, step numbers, main-path words.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 1 | no |
| step numbers | 28 | no |
| main-path words | 5045 of 2000 | no |
| dropdowns | 0 | reviewed |
| tables with fewer than three rows | 3 | needs a reason |
| "on this draw" | 3 | judged as a tell |
| "X, not Y" | 4 | judged as a tell |

## Bold openers

| label | uses | cells |
| --- | --- | --- |
| What this output tells you. | 13 | setup-reading, data-reading, association-reading, protocol-reading, identify-reading, estimate-reading, contrasts-reading, failure-reading, assessment-reading, refute-fit-reading, refute-checks-reading, refute-generated-reading, sensitivity-reading |
| Target population. | 1 | plan |
| Interventions. | 1 | plan |
| Estimands. | 1 | plan |
| Why a simpler estimand does not answer the question. | 1 | plan |
| Identification assumptions. | 1 | plan |
| What this step does not run. | 1 | refute-limits |

## Step numbers

- plan: sk, and disenrolled patients drop out \| Step 3 \| \| readmission risk with death treated
- plan: ons, and the program cannot create it \| Step 8 \| \| the effect of the discharge offer a
- plan: \| partly, through the support report of Step 9 \| Under these assumptions, the sequent
- setup-heading: ## Step 1: set up The setup imports the learners
- data-heading: ## Step 2: the data The data come from `make_lon
- association-heading: ## Step 3: association first This comparison sho
- protocol-heading: ## Step 4: write the protocol A `StudyProtocol`
- protocol-reading: ocol stores text only, so the design of Step 5 must match these entries.
- identify-heading: ## Step 5: design and identification The design
- estimate-heading: ## Step 6: estimate the incidences The fit uses
- estimate-reading: ollowing the plan and staying enrolled. Step 9 shows that no patient reached it \| \| `a
- estimate-reading: he question asks for differences, which Step 7 computes.
- contrasts-heading: ## Step 7: compare the plans Each difference use
- failure-heading: ## Step 8: the failure mode, coding death as cens
- failure-reading: 0.0223 (0.0181) \| 0.0024 \| none beyond Step 5 \| \| death as censoring \| readmission ri
- assessment-heading: ## Step 9: diagnostics, what the fit can check T
- refutation-heading: ## Step 10: refutation, what a refit can show A r
- refutation-heading: s one estimate of a fit. Two objects of Step 7 do not qualify. A `cif_regimen[...]` le
- refutation-heading: ))` once, in sample, with the method of Step 6. Every refutation of this step reads th
- refute-fit-reading: lines agree. The typed contrast and the Step 7 contrast both give 0.0223 with a standa
- refute-limits: dinal-sensitivity-bound-estimation)) \| Step 11 reads the sensitivity of the estimate w
- sensitivity-heading: ## Step 11: how much a recorded cause moves the es
- method-evidence: aw of the study \| \| --- \| --- \| --- \| \| Step 6, the incidence of each cause \| [Ordinar
- method-evidence: longitudinal-tmle.md) \| another law \| \| Step 7, the event-free difference \| [Ordinary
- method-evidence: h both causes merged into one event \| \| Step 10, the refutation tests \| [Longitudinal r
- method-evidence: it. This page fits competing events, so Step 10 prints numbers and no verdict. A revie
- interpret: es not defend. The refutation tests of Step 10 print numbers and no verdict on this fi
- interpret: without death \| that is the estimand of Step 8, with more assumptions \| \| a claim abou

## Dropdowns

None.

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| estimand | title | ese variables are effect modifiers. The estimands below average over them. |
| protocol | plan | t under that plan \| no. It rests on the protocol's version records \| \| no interference \| |
| design | plan | no. It rests on the navigator capacity design \| \| sequential exchangeability \| at eac |
| identify | plan | for two offers \| the causal graph \| **Identification assumptions.** \| assumption \| what it |
| nuisance | plan | e still enrolled when a node starts \| \| nuisance \| a model the estimate needs but the qu |
| targeting | plan | enrollment depends on the history \| the targeting step weights by the probability of following |
| influence curve | plan | dels, that removes first-order bias \| \| influence curve \| how much each patient moves the estim |
| positivity | plan | he same judgment, for disenrollment \| \| positivity \| every kind of patient has some chance |
| support report | plan | staying enrolled \| partly, through the support report of Step 9 \| Under these assumptions, t |
| cross-fitting | plan | etric learners \| in-sample fits without cross-fitting \| inference rests on the Donsker condit |
| subset | association-reading | he patients who remain are not a random subset. |
| fingerprint | protocol-reading | **What this output tells you.** The fingerprint is `9b9cb1dda3683cf0`. The code changes |
| double robustness | estimate-heading | s a hazard times a cause share. TMLE is doubly robust: the estimate stays consistent when the |
| registered study | estimate-reading | d evidence](#method-evidence) links the registered studies, which also measure the bands. The ques |
| method evidence | estimate-reading | ge reads only the pointwise intervals. [Method evidence](#method-evidence) links the registered |
| refute | refutation-heading | ## Step 10: refutation, what a refit can show A refutation ch |
| placebo | refutation-heading | th the value that the change implies. A placebo offer must give a null difference. A co |
| folds | refute-checks-reading | a survival outcome, GLM nuisances, five folds, and $n \ge 1000$. The sentence names t |
| random_common_cause | refute-checks-reading | \| scatter ratio 1.1639, p = 0.2754 \| \| `random_common_cause` \| refits with the noise column. The es |
| L0, L1, L2 | refute-checks-reading | Each test prints its numbers at level `L0` with the verdict `descriptive`. A verd |
| verdict | refute-checks-reading | ints its numbers at level `L0` with the verdict `descriptive`. A verdict needs a regist |
| registry | refute-checks-reading | acebo and the subset test says what the registry covers: `LTMLE`, a survival outcome, GL |
| review probe | refute-checks-reading | e law. A seed moves these numbers. The review probe of the [method-evidence](#method-eviden |
| LTMLE | refute-checks-reading | et test says what the registry covers: `LTMLE`, a survival outcome, GLM nuisances, fi |
| plasmode | refute-generated-reading | s and the offers \| 0.1391 \| 0.1504 \| \| `plasmode` \| as above, and the hazards also read |
| benchmark | refute-limits | the sensitivity of the estimate with a benchmark, because the bound is unavailable. |
| E-value | refute-limits | inal-simulated-confounding-replay)) \| \| E-value and omitted-variable bound \| no derivat |
| sensitivity analysis | sensitivity-heading | a recorded cause moves the estimate A sensitivity analysis asks how strong an unmeasured confounde |
| MSM | where-next | s a summary across plans and horizons. [MSM projections](msm-projections.ipynb) fit |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| title | 3 | 3 |
| title | 7 | 4 |
| title | 9 | 3 |
| plan | 2 | 2 |
| plan | 3 | 3 |
| plan | 3 | 3 |
| plan | 5 | 3 |
| plan | 5 | 3 |
| plan | 5 | 2 |
| data-reading | 2 | 4 |
| association-reading | 3 | 3 |
| association-reading | 4 | 3 |
| estimate-heading | 5 | 3 |
| estimate-reading | 4 | 2 |
| contrasts-reading | 3 | 4 |
| failure-reading | 2 | 5 |
| assessment-reading | 5 | 2 |
| refute-checks-reading | 4 | 3 |
| refute-generated-reading | 3 | 4 |
| refute-limits | 4 | 2 |
| sensitivity-reading | 3 | 3 |
| method-evidence | 3 | 3 |
| interpret | 3 | 3 |
| interpret | 3 | 2 |

## Persona review (verbatim)


Persona: a data scientist with five years of Python, pandas and scikit-learn, who knows regression, CIs and
p-values but has never studied causal inference or used cleverly, and must explain to a manager
tomorrow whether the navigation program lowered readmission.

Overall: I could not get the answer in a form I could tell my manager until the very last section
(`interpret`), about 1,300 lines in. Most of the page is written for someone who already knows
causal inference and the library. The core story (offers go to sicker patients; death competes
with readmission; navigation cuts deaths a lot and readmission is unclear) is in there, but buried
under notation, library vocabulary and output transcribed into tables.

## Flags

### Blocking

**B1. The answer comes last, and there is no "At a glance".**
Cells: `title`, `interpret`. Where: prose (structure).
The first cell is a situation, a math timeline, a symbol table and a causal-graph table. The
answer ("the data do not show a change" in readmission; deaths fall) appears only in
`interpret`, after eleven steps. I would have given up before reaching it.

**B2. The title and method name are never explained in plain words.**
Cells: `title` ("Time-to-event TMLE"), `plan` ("longitudinal TMLE: one regression at each node,
from the last period back to the first"), `estimate-heading` ("TMLE is doubly robust").
Where: prose. I never learn what TMLE stands for or what it does in one sentence. "Doubly
robust" is half-explained ("stays consistent when the offer and enrollment models are correct")
but "consistent" is used in its statistical sense without saying so.

**B3. Core causal-inference terms used without plain meaning.**
Cells and quotes, all prose:
- `title`: "counterfactual quantities", "confounds", "mediator", "effect modifiers",
  "sequential exchangeability and independent censoring", "no interference", "absorbing",
  "event hazards".
- `plan`: "estimand", "hypothetical strategy for censoring", "total effect", "identifies",
  "sequential g-formula", "consistency", "positivity", "Identification assumptions".
- `estimate-reading`, `interpret`: "cumulative incidence".
"Hazard" is used on almost every section (`title`, `plan`, `data-reading`, `association-reading`,
`estimate-heading`, `failure-reading`) and never defined. "Estimand" is in a heading and never
said in plain words ("the number we are trying to estimate"). The assumptions table in `plan`
has a "what it requires here" column, which helps, but its wording ("the offer is independent of
the counterfactual events, given W, L2, and earlier offers") is still jargon.

**B4. Math notation carries meaning the prose does not repeat.**
Cells: `title` ($W \rightarrow A_1 \rightarrow C_1 \rightarrow (R_1, D_1) \ldots$; "$R_t^{a}$ is 1 if the
patient would be readmitted ... under navigation plan $a$"), `plan` ("$F_R^{a}(t)$", "$P(R_t^{a} = 1)$",
"$S^{a}(t)$"), `failure-heading` ("$K_t = C_t (1 - D_t)$"). Where: prose.
I have to keep a symbol table in my head to read the rest of the page. The column names would
have done the job.

**B5. Library and estimation vocabulary with no usable plain meaning.**
Cells: `plan` glossary ("nuisance", "targeting ... that removes first-order bias", "influence
curve", "risk set", "node", "Donsker condition", "in-sample fits without cross-fitting"),
`estimate-heading` ("`pseudo_learner` ... regresses a predicted probability", "Donsker
condition", "influence-curve inference"), `contrasts-heading` ("delta method to the joint
influence curve"), `identify-heading` ("`RegimeMean`", "estimand objects"). Where: prose and
code. The glossary defines "targeting" with more jargon and sends "targeting" and "influence
curve" to other pages. "Cross-fitting" and "Donsker" are never defined, yet the `CrossFitting
(enabled=False)` choice rests on them. I do not know whether I should switch cross-fitting on
for my data.

**B6. "Law" / "synthetic law" is never said to mean "the simulated data".**
Cells: `title` ("the synthetic law of this page. The law has these arrows"), `data-heading`,
`data-reading` ("In this law"), `association-reading`, `estimate-heading` ("The outcome
regressions do not match the law. Its hazards contain a `tanh` term"), `failure-heading`
("the generator's structural equations"), `refute-generated-reading` ("declared hazard law",
"the page's law"), `method-evidence`. Where: prose. Also a tell (abstract vocabulary). I had to
guess that "law" means the simulation that generated the data.

**B7. Step 4 (protocol) has no visible purpose.**
Cells: `protocol-heading` ("A `StudyProtocol` records the scientific design before any model
runs"), `protocol` (30 lines of `replace(...)` on fields), `protocol` output ("causal study
protocol: schema 1; 9b9cb1dda3683cf0"), `protocol-reading` ("The protocol stores text only, so
the design of Step 5 must match these entries"). Where: prose, code, output.
If it is text only and does not change the estimate, why must I write it, and what goes wrong if
I skip it? It also depends on another notebook (`point-treatment-tmle`) and on
`longitudinal_navigation_protocol()`, which I cannot use for my own program. The "fingerprint"
hash is never explained.

**B8. Step 5 output is library jargon and the reading restates it.**
Cell: `identify` output ("identified by explicit-adjustment: sequential g-formula under the
declared treatment regimen", "required nuisances: ['sequential_outcome_regressions',
'treatment_and_censoring_mechanisms']", "each observed history equals the potential history
under its realized regimen", "sequential positivity for treatment and remaining under
observation"); `identify-reading`. Where: output and prose.
The reading repeats the output instead of saying what I should check (I think: that
`identified_needs` is in the history at the second offer only). "Identify" itself is library
vocabulary used as a step name.

**B9. Step 6 summary: what to look at is buried in a long footer of internals.**
Cell: `estimate` output: parameter names "cif_regimen[always, readmission @ t=1]", "g_bounds:
fixed [0.01, 1] on each cumulative treatment-and-censoring probability (package default; R
ltmle-compatible heuristic -- inspect truncation diagnostics)", "survival model: iterated_mean",
"targeting: iterative", "isotonic projection: none", "regimens: always=(1/1), never=(0/0)",
"data 0243e934597a0cc0 | folds 4dc224c385945072", "effective n 786", "simultaneous 95% bands
(multiplier bootstrap, critical value 2.679 vs 1.960 pointwise) [experimental]".
`estimate-reading`: "These lines of the summary matter for this fit." Where: output and prose.
"CIF" is never expanded. The reading picks four footer lines but does not say that these
per-plan levels are not the answer yet, or which number in the table I should care about. The
p-values "<1e-4" test whether an incidence is zero, which nobody asked; the page does not say so.

**B10. The SparseInfluenceWarning is unreadable and the advice is vague.**
Cells: `estimate` output (second), `sensitivity` outputs (first and third): "read their
influence curve from few rows, so the variance estimate's relative SD is above 0.125 ... (Kish
42, relative SD 0.153, Edgeworth coverage loss 0.005). The Wald interval may under-cover. Refit
with n_bootstrap=199, bootstrap_interval='bca' ... The BCa interval is experimental".
`estimate-reading`: "read that one interval as an approximation". Where: output (and prose).
Kish, Edgeworth, Wald and BCa are never defined. The warning tells me to refit with a bootstrap,
and the page does not, without saying why it is safe to ignore. Does it affect the readmission
answer? (I think not, but I have to infer that.)

**B11. Step 7 contrast code is hard to adapt and its sign is surprising.**
Cell: `contrasts` code: `result.contrast(lambda psi: psi[0] - psi[1], names, ...)` and
`lambda psi: (psi[2] + psi[3]) - (psi[0] + psi[1])`; `contrasts-heading` ("applies the delta
method to the joint influence curve"). Where: code and prose.
The meaning of `psi[i]` depends on the order of the `names` list, which I only work out by
reading carefully. The event-free difference is written as never-incidences minus
always-incidences with no comment that this equals always-minus-never event-free survival. The
"population" column exists only because the data are simulated; the page does not say what I
print instead on real data.

**B12. Step 8 (death as censoring) needs expertise I do not have.**
Cells: `failure-heading` ("`cleverly` refuses to eliminate a competing event, with the code
`different_estimand`. A manual recoding ... bypasses that refusal", "the value of the g-formula
functional that the recoding targets. It computes that value by quadrature from the generator's
structural equations"), `failure-mode` code (hard-coded `functional = {"death first": ...,
"readmission first": ...}`, the `death_as_censoring` recoding, a second protocol), `failure-mode`
output ("functional difference, death first : -0.0403"), `failure-reading` ("The shortcut is not
doubly robust here ... Nothing ensures that the shortcut is consistent for its own functional",
"the functional also depends on the order of death and readmission within a period").
Where: prose, code, output. The main message (censoring death answers "what if nobody died", a
world the program cannot create, and here it flips the sign) is good and I need it. It is lost
under quadrature, functionals, the death/readmission order and a 70-line cell I would never run.
I also cannot tell whether I should run this step on my data or only read it.

**B13. Step 9 diagnostics give numbers with no "good or bad" threshold.**
Cell: `assessment` output ("validation score_equations passed", "support completed",
"share_assigned_1", "epsilon", "effective_n 529.0079", "minimum effective-sample-size ratio:
78.8%"); `assessment-reading` ("targeting solved the estimating equation of each parameter",
"`epsilon` | the targeting coefficient"). Where: output and prose.
Is a maximum weight of 28.7 fine? Is 78.8% fine? At what value should I worry? "Score
equation", "estimating equation", "targeting coefficient" and "effective sample" are undefined.
"surface" as a column name means nothing to me.

**B14. Step 10 refutation output is library jargon and ends with no conclusion.**
Cells: `refute-checks` output ("rung L0", "verdict descriptive", "statistic_name scatter ratio
rho", "paired shift in standard errors", "Covered: methods ['LTMLE']; estimands
['ate_regimen']; ... learners ['GLM()']; cross-fitting ['folds=5'] ... This fit differs on
outcome family 'competing'"), `refute-generated` outputs ("level L1, verdict descriptive ...
bias 0.355 in (-0.08, 0.79), band (-0.2, 0.2)"), `refute-checks-reading` ("A verdict needs a
registered study that covers the fit", "first-order Markov kernel", "At 20 draws, none of these
numbers shows a defect. That is not a verdict."), `refute-generated-reading` ("plasmode",
"the history that frozen models draw", "The bands are calibrated at 400 draws"), `refute-generated`
code (`MultinomialHazardOutcome(intercepts=..., effects=..., adjustment_scale=...)`,
`history_effect=0.3`). Where: output, prose, code.
Rung, verdict, registry, scope sentence, review probe, plasmode, band: all library vocabulary.
After three cells I still do not know whether these checks tell me anything I can repeat to my
manager. The refutation-heading even says they "say nothing about confounding in the real data".
This is the longest stretch of the page, and it does not change the answer.

**B15. No hint which lines to change for my own data, or what shape my data must have.**
Cells: `data` (rename dict, `make_longitudinal_competing`), `data-reading` ("Row 1 disenrolled
in period 1, so every later node is `NaN`. Row 4 was readmitted in period 1, so
`readmission_p2` carries the 1 forward"), `identify` (`navigation_nodes`, `outcome=`,
`censoring=`, `plans`), `estimate` (learners). Where: code and prose.
The data reading describes the coding of the columns but does not say "your data must be coded
this way". I do not know if I must fill later columns with NaN after an event, or carry the 1
forward, or what `censoring=` columns mean (1 = enrolled, not 1 = censored?). The learners are
chosen to "have the form of the true offer and enrollment models", which I cannot know on real
data; the page does not say what to use instead.

**B16. The final answer is not stated in manager words.**
Cell: `interpret` ("0.0223 (-0.0132, 0.0578) | the data do not show a change. At the 95% level,
they rule out a difference below -0.0132 or above 0.0578"; "A readmission total effect near zero
therefore does not show that navigation leaves the readmission hazard unchanged"). Where: prose.
The numbers are proportions; the page never says "2.2 percentage points" or "out of 100
patients". "Total effect" and "hazard" are jargon. The sensitivity result that matters most for
trust ("An unrecorded cause that acts like `age` could therefore change the sign", in
`sensitivity-reading`) is not carried into the summary.

**B17. "Method evidence" section is written for maintainers.**
Cell: `method-evidence` ("registered study", "Both studies supply the mechanisms exactly",
"A review probe is a script under `reviews/notebook-review/probes/`"), also
`refute-checks-reading` ("The review probe of the method-evidence section runs ... under three
seeds"), `refute-generated-reading`. Where: prose. I cannot tell what this means for whether I
can trust the method on my data.

### Tell

**T1. Fixed boilerplate opener "What this output tells you." (13 times).**
Cells: `setup-reading`, `data-reading`, `association-reading`, `protocol-reading`,
`identify-reading`, `estimate-reading`, `contrasts-reading`, `failure-reading`,
`assessment-reading`, `refute-fit-reading`, `refute-checks-reading`, `refute-generated-reading`,
`sensitivity-reading`. Where: prose.

**T2. Bold lead-in labels.**
Cell `plan`: "**Target population.**", "**Interventions.**", "**Estimands.**", "**Why a simpler
estimand does not answer the question.**", "**Identification assumptions.**"; cell
`refute-limits`: "**What this step does not run.**". Where: prose.

**T3. Tables where a sentence fits, including a "Why this method" table.**
Cells: `plan` ("Why this method" feature/method/cost table; two-row plan table; glossary table),
`estimate-heading` (settings / value / why table), `estimate-reading` (summary-line table),
`assessment-reading` (support-column table), `refute-checks-reading`, `refute-limits`,
`interpret` ("the analysis does not support | because" table), `failure-reading`. Where: prose.

**T4. Output restated digit by digit, often as a second table.**
Cells: `data-reading` ("451 patients disenrolled, 457 were readmitted, and 253 died ... 2839 ...
233", plus a re-typed truth table), `association-reading` (two tables re-typing the printed
means and differences), `protocol-reading` (fingerprint), `identify-reading`, `contrasts-reading`
(re-typed table), `failure-reading` ("The never-plan risk rises from 0.2285 to 0.2879. The
always-plan risk rises from 0.2508 to 0.2698"), `assessment-reading`, `refute-fit-reading`
("both give 0.0223 with a standard error of 0.0181"), `refute-checks-reading` ("The `t` statistic
is -0.1327 on 19 degrees of freedom, p = 0.8958"; probe ranges "between -0.0011 and 0.0003, with
p between 0.5401 and 0.8782"), `refute-generated-reading`, `sensitivity-reading`. Where: prose.

**T5. Narration of the page and generic signposts.**
Cells: `title` ("The first line gives the time order. Each later line lists the direct effects
of one node"), `plan` ("Each feature of the method answers one feature of the problem."),
`setup-heading` ("The setup imports the learners and prints the installed `cleverly` version"),
`association-heading` ("This comparison shows why the analysis needs adjustment."),
`estimate-reading` ("These lines of the summary matter for this fit.", "The question asks for
differences, which Step 7 computes."), `failure-reading` ("The protocol states which estimand
the analysis answers."), `refute-limits` ("Step 11 reads the sensitivity of the estimate with a
benchmark"), `refutation-heading` ("The cell below therefore fits"). Where: prose.

**T6. Repeated defensive caveats.**
"On this draw" / "This draw" / "one draw": `association-reading`, `contrasts-reading` ("That is
one draw, not a coverage result"), `failure-reading` (twice), `method-evidence`, `interpret` ("one
draw cannot measure coverage"). "No data check can confirm it": `title`, `plan` (four "no" rows),
`failure-reading`. "A real analysis cannot verify it": `estimate-heading`; "A real program has no
known values ... a teaching device": `data-reading`; "That is not a verdict": `refute-checks-reading`.
Where: prose.

**T7. Stacked qualifiers in the main text.**
Cells: `estimate-heading` ("these learners satisfy the Donsker condition, so in-sample fits keep
influence-curve inference valid under the remaining conditions. With misspecified outcome
regressions, the standard error can be conservative"), `plan` ("inference rests on the Donsker
condition, which these learners satisfy"; the sequential exchangeability row), `failure-reading`
("exchangeability and positivity for death given the history, and a defined intervention that
prevents death"). Where: prose.

**T8. "X, not Y" as a habit.**
Cells: `title` ("Death is not missing data", fine to keep), `estimate-heading` ("regresses a
predicted probability, not an event"), `contrasts-heading` ("One minus a single incidence is not
event-free survival"), `contrasts` code comment ("never one minus one cause"),
`contrasts-reading` ("one draw, not a coverage result"), `assessment-reading` ("They describe those
models, not the population"), `refute-generated` code comment ("a stated law, not a claim about
the data"), `refute-generated-reading` ("The declared laws are not the page's law"),
`sensitivity-reading` ("a benchmark, not as a bound"), `method-evidence` ("A review probe is not
a registered study"), `refute-checks-reading` ("That is not a verdict"). Where: prose and code.

**T9. Runs of one-idea sentences.**
Cells: `title` ("$L_2$ is a mediator ... One regression on both offers cannot handle it.
Adjustment for $L_2$ blocks ... Omission of $L_2$ leaves ... A sequential method adjusts ..."),
`protocol-reading` ("Death before readmission is a competing event. Disenrollment is censoring
under a hypothetical strategy. No navigation decision follows either event."),
`refutation-heading` ("A placebo offer must give a null difference. A column of noise must leave
the estimate where it was."), `failure-reading` ("Both designs run. Only the protocol records
that the question changed."). Where: prose.

**T10. Checklists of what is not concluded.**
Cells: `interpret` (the "does not support | because" table plus the sentence listing five
unverified assumptions plus the refutation paragraph), `refute-limits` (a four-row table of
checks that do not run, with roadmap IDs). Where: prose.

**T11. Abstract vocabulary.**
"the law" (see B6), "the reading"/"step readings" (`method-evidence`), "the functional"
(`failure-*`), "the identification" (`identify-reading`), "mechanisms" (`method-evidence`,
`identify` output), "the design places every column at its node" (`identify-heading`). Where: prose.

**T12. Backticks on output tokens.**
Cells: `assessment-reading` (`passed`, `completed`, `n_followed`, `epsilon`, ...),
`refute-checks-reading` (`L0`, `descriptive`, `noise_nodes=True`), `failure-reading` (fingerprints),
`data-reading` (`NaN`), `estimate-reading`. Where: prose.

**T13. Same template every step.**
Headings "Step 1" to "Step 11", every step followed by a "What this output tells you" cell, then
"Method evidence" and "Where to go next". Where: prose (structure).

**T14. Spaced double hyphens in library output.**
Cell `estimate` output: "cross-fitting: none -- nuisances fitted in sample", "R ltmle-compatible
heuristic -- inspect truncation diagnostics". Where: output.

### Minor

**M1.** `data` output: `age` values like -0.807 and 1.262. The page never says the covariates are
standardized, so "mean age 0.140" in `association-reading` reads oddly. Where: output, prose.

**M2.** Three names for the same period: `_p1`/`_p2` (columns), `t=1`/`t=2` (output, code), and
"day 30"/"day 60" (readings). Plus "plan", "regimen", "regime" (`RegimeMean`, `regimens:` in
output, `cif_regimen`). Where: prose, code, output.

**M3.** `data` code comment: "The generator names readmission 'relapse'." An internal detail I
did not need. Where: code.

**M4.** `association` code: `frame["navigation_p2"].notna()` used as "at risk entering period 2",
and `~frame["navigation_p2"].eq(0)` counts NaN as a follower. Correct but needs a moment.
Where: code.

**M5.** Seeds 53, 41 and 61 with no word on why they differ. Where: code.

**M6.** Roadmap IDs X82, F13, F16 in `refute-limits` and `sensitivity-heading` mean nothing to
me. Where: prose.

**M7.** `/tmp/ipykernel_2276/1013341599.py:13:` and the echoed source line in every warning.
Where: output.

**M8.** "Kish", "effective n", "max truncated share" in the `estimate` summary footer, and
`effective_n` printed to four decimals in `assessment` output. Where: output.

**M9.** `refute-checks-reading`: "Each test refits the analysis 20 times, the default", while the
code passes `n_replicates=20` only for `bootstrap_stability`. Slowed me down. Where: prose, code.

**M10.** `setup-reading` spends a whole cell on the version number. Where: prose.

**M11.** `estimate-heading`: "Its hazards contain a `tanh` term, and each cause is a hazard times
a cause share" is detail about the simulation that I cannot use. Where: prose.

**M12.** `sensitivity-heading` says the benchmark refits "without one recorded covariate at a
time", but the output prints the same SparseInfluenceWarning three times around the table, which
hides the table. Where: output.

## Quiz answers

**Q1. What decision or question does this analysis answer?**
Whether offering navigation at discharge and again on day 31 (the "always" plan), compared with
never offering it, lowers the share of patients with an unplanned readmission within 60 days,
counting death as something that prevents readmission and imagining that nobody disenrolled.
Cells: `title`, `plan`, `interpret`.

**Q2. The answer, with uncertainty, in manager words.**
Readmission by day 60: about 2.2 more readmissions per 100 patients under always-navigation, with
a 95% range from about 1.3 fewer to 5.8 more per 100. The data do not show that navigation
changes readmission. Navigation does cut deaths before readmission by about 14 per 100 (10.7 to
16.8), and more patients reach day 60 alive and not readmitted (about 11.5 per 100 more). A
missing confounder as strong as age could flip the sign of the readmission difference.
Cells: `contrasts-reading`, `interpret`, `sensitivity-reading`. Note: the "per 100" phrasing is my
conversion; the page gives only proportions.

**Q3. Why is the simple comparison wrong here?**
Offers go to patients at higher risk (older, lower readiness, more identified needs), and the
simple share drops disenrolled patients, who are not a random subset because disenrollment
depends on navigation and needs. On this data the naive day-30 readmission difference even has
the wrong sign. Also, `identified_needs` is caused by the first offer and drives the second, so
one regression on both offers cannot be right.
Cells: `association-heading`, `association-reading`, `title`.

**Q4. What must be true, and which conditions can the data not check?**
Each recorded offer is the declared navigation version (consistency); one patient's offers do not
affect another's (no interference); the recorded history (`age`, `baseline_readiness`,
`identified_needs`, earlier offer) holds every common cause of the offers and the events
(sequential exchangeability); staying enrolled depends only on that history (independent
censoring); every kind of patient has some chance of following each plan and staying enrolled
(positivity). Also the offer and enrollment models must be right, because the outcome models are
misspecified. Only positivity can be partly checked, through the support report (weights,
effective sample). None of the others can be checked from the data.
Cells: `plan` (assumptions table), `assessment-reading`, `estimate-heading`, `interpret`.
Note: I can list them, but the plain meaning of each is only in the table's middle column, and
"consistency" is opaque there.

**Q5. Which lines would you change for your own data?**
Inferred, not stated by the page: replace `make_longitudinal_competing(...)` and the rename dict
in `data`; set `navigation_nodes`, the `outcome=` mapping, `censoring=` and `plans` in
`identify`; rewrite the protocol fields in `protocol`; possibly the learners in `estimate`. The
page does not say which lines are the ones to change or how the columns must be coded (NaN after
an event, the 1 carried forward), other than the description in `data-reading`.
Cells: `data`, `data-reading`, `protocol`, `identify`, `estimate`. Probably partly wrong, since
the page gives no hint.

**Q6. What should you not conclude?**
Not a claim about readmission in a world where nobody dies; not a claim about other navigation
schedules; not a coverage claim from one dataset; a near-zero readmission difference does not
mean navigation leaves each patient's readmission risk unchanged, because preventing deaths keeps
more patients at risk; the refutation tests do not test unmeasured confounding.
Cells: `interpret`, `failure-reading`, `refutation-heading`.

**Q7. Why does treating death as ordinary dropout (censoring) answer a different question?**
Censoring at death treats each patient who died as if they would have stayed at risk of
readmission. The result is readmission risk in a hypothetical world where death is prevented,
which the program cannot create and which needs extra assumptions (no unmeasured common cause of
death and readmission, a defined intervention that prevents death, and an assumed order of death
and readmission within a period). This page's question is the readmission share in the real
world, where a patient who dies can no longer be readmitted. Because more patients die under
"never", the shortcut inflates the never-plan risk most (0.2285 to 0.2879) and turns a small
increase (+0.022) into a reduction (-0.018).
Cells: `title` ("Death is not missing data"), `plan` (simpler-estimand table), `failure-heading`,
`failure-reading`, `interpret`. I can answer this, but only by skipping the quadrature and
functional material in `failure-*`.

## Structure

From the headings alone:
1. Time-to-event TMLE: readmission when death competes
2. The situation / The causal graph
3. The question and the estimand
4. Why this method
5. Step 1: set up
6. Step 2: the data
7. Step 3: association first
8. Step 4: write the protocol
9. Step 5: design and identification
10. Step 6: estimate the incidences
11. Step 7: compare the plans
12. Step 8: the failure mode, coding death as censoring
13. Step 9: diagnostics, what the fit can check
14. Step 10: refutation, what a refit can show
15. Step 11: how much a recorded cause moves the estimate
16. Method evidence
17. What the analysis shows
18. Where to go next

As I would describe it: a long theory preface, eleven numbered method steps in the library's own
order, a maintainer section, and the answer at the end.

Headings that did not predict their content:
- "Time-to-event TMLE" (TMLE unknown to me; the readmission part is clear).
- "The question and the estimand" ("estimand" unknown; it also holds the assumptions).
- "Why this method" (a feature/cost table of jargon).
- "Step 3: association first" (I did not know "association" meant "the naive comparison").
- "Step 4: write the protocol" (no idea what a protocol is here or why I write it).
- "Step 5: design and identification" (both words are library terms).
- "Step 6: estimate the incidences" ("incidences" means per-plan risk levels; not the answer).
- "Step 8: the failure mode" (failure of what? It is actually the most important contrast).
- "Step 10: refutation" (library term; three cells of output that end with no verdict).
- "Step 11: how much a recorded cause moves the estimate" (cryptic; it is a sensitivity check).
- "Method evidence" (for maintainers).

"At a glance": the page has none. Nothing gave me the answer before the code; the answer appears
only in "What the analysis shows" at the very end.

## Top five changes

1. Open with the answer in plain words and percentage points: navigation did not measurably
   change 60-day readmission (+2.2 per 100, range -1.3 to +5.8), it cut deaths by about 14 per
   100, and a missing confounder as strong as age could flip the readmission sign. Then say why
   death must not be treated as dropout.
2. Replace the notation, the symbol table and the graph tables with the column names and short
   plain sentences; define hazard, cumulative incidence, confounder, mediator and each assumption
   in one plain line where it first appears; drop "law", "estimand", "identify", "nuisance",
   "targeting", "rung", "registry", "review probe" from the main path.
3. Cut or fold the library-internal steps: make the protocol step one short cell with a sentence
   on why it matters, merge "design and identification" into the fit, and move refutation details,
   generated-outcome tests, the functional/quadrature material and "Method evidence" into a
   Details block or another page.
4. Mark the lines to change for my own data, and state the data coding rules (one row per
   patient, NaN after an event or disenrollment, what 1 means in the enrollment columns), plus
   what learners to use when the true models are unknown.
5. Remove the "What this output tells you" template and the re-typed output tables; after each
   output, give the one number that matters and what it means, including thresholds for the
   diagnostics (when a weight or effective sample is too small) and what to do about the
   SparseInfluenceWarning.

