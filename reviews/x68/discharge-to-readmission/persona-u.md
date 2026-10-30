# Persona review U: discharge-to-readmission

Reader: data scientist, five years of Python/pandas/scikit-learn, regression, CV, CIs, p-values;
no formal causal inference; never used cleverly; must explain the answer to a manager tomorrow.
Read only the rendered page and the tells table.

## 1. Flags

### Blocking (3)

| cell | quoted text | why it blocks |
| --- | --- | --- |
| estimate: output | "Censoring: day>=15, day>=30, day>=60, day>=90; each plan keeps every unit observed" | No reading explains this line. I cannot tell whether `day>=15` is a filter, a rule for who counts as still followed, or something I set. "each plan keeps every unit observed" sounds like nobody is dropped, which contradicts the 515-of-2,000 "followed" figure in the same output. |
| assessment-reading | "The correction step reached its target: the average remaining correction is zero (`score_equations passed`)" | "Remaining correction" is never defined, so I can't say what passed or what I would look at if it failed. The consequence ("outcome-model bias may remain") helps, but I could not explain this check to my manager. |
| team-data (code comment) | "1 if still followed at the next check after that decision (day 30 for the offer, day 90 for the call) ... a patient readmitted by day 30 counts as followed to day 90 ... After a patient leaves follow-up, every later column is missing." | These are the coding rules I need to build my own columns, but the page gives no reason for them, in particular why an early readmission counts as "followed to day 90". If I get this wrong on my own data I can't tell, and no line says what happens if I code it differently. |

### Tells

| cell | quoted text | tells-table row |
| --- | --- | --- |
| team-estimate-reading | "This fit uses cross-fitting: ... Simulation studies back the team interval only for cross-fitted fits, so this fit uses cross-fitting." | one fact said twice in three sentences (repeated statement) |
| association-reading, curve-reading, interpret, identify output note [1], assessment-reading | "In this sample ... by luck"; "In this sample the fitted day-90 difference lies farther from the truth"; "One simulated sample of each program does not show how the method performs in general"; "a clean result does not prove overlap" / "A clean check reads fitted models, so it does not prove overlap" | repeated defensive caveats |
| method-evidence (Go deeper, last paragraph) | "averaged -0.1556 against the true -0.1539, and its interval covered 0.9600 of the samples ... (ratio 0.9915) ... (0.7131)" | output restated digit by digit; "about 96%" and "about 0.99 vs 0.71" would carry it |
| evalue-reading | "So an unrecorded factor, such as frailty or support at home, twice as common among offered patients and doubling the risk of readmission could not explain the effect away, though it could pull the interval to no effect (1.87); whether one that strong is plausible is a judgment about the program." | stacked qualifiers in one sentence; I had to read it three times |
| method-evidence | "It checks the page's readings and does not validate the method." | abstract vocabulary ("readings"), plus an "X, not Y" habit |
| method-evidence (first paragraph) | "Its models fit the mean of each group of patients with the same characteristics, rather than this page's logistic models. That setting is compared with the known truth; the study's other settings, with visits at fixed times, are also compared with `survtmle`" | "X rather than Y" contrast, and "That setting" is abstract |

### Minor

| cell | quoted text | note |
| --- | --- | --- |
| at-a-glance | "The team answer rests mostly on one risk score." | Which score, and why that matters, only comes 900 lines later. Name `discharge_risk` here, or say "if that score misses a cause of readmission, the answer could shrink a lot". |
| identify-heading | "`RegimeMean` asks for each plan's mean risk (`ey_regime`)" | `ey_regime` appears once and is never needed again. |
| identify: output | "Answered by: adjusting for history" | "history" isn't defined for a single offer at discharge. |
| identify: output / identify-reading | Methods table (tmle, sdr, ipsi, gcomp, ipw, parametric_gformula); "this page uses TMLE, explained next" | The next section says what TMLE does but not why I'd pick it over g-computation or IPW. The doubly-robust sentence partly answers this and could say so. |
| protocol-reading | "Leaving follow-up is censoring under a 'hypothetical strategy', the target described above." / "(composite strategy)" | These are labels with no plain meaning beyond the example. Fine, but they slowed me down. |
| estimate-heading | "`pseudo_learner` then predicts each patient's chance of a readmission by the later day from earlier information" | I understood that it must be a regressor, but not why there are two outcome learners, or whether I'd ever change this one. |
| Details: what the intervals assume | "Each interval comes from how much each patient moves the estimate." | Vague. Does it mean a sandwich or influence-based SE? A one-word name would help. |
| curve-reading / at-a-glance | estimate -17.5 vs true -15.4 | The page is honest about it, but a manager will ask "so is it 17 or 15?". A sentence saying the interval is what to report would help. |
| team-identify-reading | "adapts the shared two-decision description" | What shared description? The link is in an earlier cell (protocol-heading), not here. |
| team-estimate-reading | "every group worth at least 64.3% of its size" | No threshold is given, so I can't tell whether 64% is fine or borderline. The "needs attention: none" line is the only verdict. |
| sensitivity-reading | "Each move also includes the change to the censoring model." | Why that matters for reading the move isn't said. |
| interpret | "under the four conditions and the treatment and censoring models" | This should say "and if the treatment and censoring models are about right". As written, it reads as a fragment. |
| evalue: output | "[4] The validation study licenses no derived estimate for this estimate." | Library wording. The reading translates it, but only loosely. |
| method-evidence | "`reviews/notebook-review/probes/discharge-to-readmission/`" | I'd have no access to this path from the docs site. |
| setup / data | `from dataclasses import replace` | Used much later (protocol, team-estimate). It's a one-line hint, but its purpose isn't obvious when it first appears. |

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Does offering discharge navigation change the chance of an unplanned readmission by days 30, 60
and 90, compared with offering it to no one, had everyone stayed in follow-up? And, in a second
program with navigator teams, what is the effect of "offer at discharge plus a day-30 call"
against "neither" on readmission by day 90, with honest uncertainty when patients share a team?
Cells: at-a-glance, plan.

**Q2. What is the answer, with its uncertainty, in manager words?**
Offering navigation to everyone would mean about 17.5 fewer readmissions per 100 patients by day
90 (95% CI 12.9 to 22.2 fewer). In the team program, offer plus call means about 13.2 fewer per
100 (95% CI 8.2 to 18.1 fewer), with the interval computed by team. Both hold only if the recorded
characteristics capture every common cause. Cells: at-a-glance, curve: output, failure-mode:
output, interpret.

**Q3. Why is the simple comparison wrong here?**
The offer went to higher-risk patients (those who live alone or had more prior admissions), which
pulls the simple difference toward zero. The simple shares also count patients who left follow-up
as not readmitted. Across 400 simulated samples, the simple day-90 difference averaged -0.1294
against a truth of -0.1539, and more data would not close that gap. In this one sample it landed
near the truth by luck. Cells: association: output, association-reading, plan.

**Q4. What must be true, and which conditions can the data not check?**
Four conditions: well-defined treatment (an offer means the same contacts for everyone), no
interference (one patient's offer doesn't change another's readmission), no hidden confounding at
each time (the recorded characteristics hold every common cause of the offer, of leaving
follow-up, and of readmission), and overlap (every kind of patient had a real chance of each
option and of staying in follow-up). The data cannot check the first three. Overlap is checked
only partly, through the weights. In addition, the treatment and censoring models must be about
right for the estimate and the interval. For the team fit, team-level correlation must be
declared with `cluster=`, and the answer leans heavily on `discharge_risk`. Cells:
identify-reading, identify: output note [1], estimate-heading, Details: what the intervals
assume, assessment-reading, interpret, sensitivity-reading.

**Q5. Which lines would you change for your own data?**
- data cell: replace `make_point_survival(...)`, the `rename`, and the `day` conversion with my
  own load; delete the "simulation only" lines (`known`, `truth`). Set `checks` and `horizons`
  (the day and its position among the checks).
- protocol cell: build `cleverly.StudyProtocol(...)` with my own fields.
- identify cell: the column names in `TimeToEvent(...)` and `grid=`; `plans`.
- estimate cell: the learners in `ModelSpec`, and drop `cross_fitting=` for flexible learners.
- team-data and team-identify cells: my own load, `LongitudinalTreatment(...)` column names,
  `cluster=`, and my own protocol.
- evalue and sensitivity cells: the risk names at my reporting day, and the confounders to
  leave out.

Cells: data, protocol, identify, estimate, team-data, team-identify, evalue, sensitivity (code
comments in each).

**Q6. What should you not conclude?**
That the result is causal without the no-hidden-confounding assumption. That the team analysis
says how much comes from the call versus the offer. That it covers other schedules. That death
handling carries over to real data without a decision (competing event versus readmission). That
one simulated sample shows how the method performs in general. That the refutation checks rule
out a missing confounder, since none of them can detect one. That the patient-level (no
`cluster=`) interval is valid. Cells: interpret, refutation-heading, failure-reading,
sensitivity-reading.

**Q7. Why can't one regression on both decisions answer the team question, and what does the page do instead?**
Early readmission (`readmitted_30`) is both a result of the offer and a cause of the call, as well
as part of the outcome. Adjusting for it hides the part of the offer's effect that runs through
it; leaving it out leaves the call confounded. Instead, the page fits backward. It first models
day-90 readmission given everything known at the call (early readmission included), then carries
that prediction back to discharge and adjusts for the baseline characteristics only. It declares
this with `LongitudinalTreatment(..., time_varying=((), ("readmitted_30",)))`, and longitudinal
TMLE does the fit. Cells: team-data-reading, team-identify-reading, team-identify.

## 3. Structure from the headings

Headings: At a glance → The question → The data → Why a simple comparison misleads → Set up the
analysis → Name the columns and the question → Estimate readmission risk by day 30, 60 and 90 →
Check the weights behind the estimate → Patients who share a navigator team → What goes wrong when
teammates are treated as independent → How much could a missing confounder move the answers? →
What we can and can't conclude → Go deeper (How we know the method works; Try to break the
result; Checks that do not apply to these fits) → Where to go next.

From the headings I would describe it like this: answer first, then the question, data,
why naive fails, setup, the estimate, a diagnostic, a second (clustered) program and its common
mistake, sensitivity, conclusions, then the optional depth.

Headings that did not predict their content:
- **The data**: it opens with imports and a version print (the setup cell) before any data.
- **Set up the analysis**: it holds only the study description (`StudyProtocol`), which the page
  itself calls optional. I expected column and model setup, which comes under the next heading.
- **Patients who share a navigator team**: it also introduces a second decision (the day-30 call)
  and the reason one regression fails. That's bigger news than "sharing a team".

Did "At a glance" give the answer before any code? **Yes.** It states both effects with intervals
(-17.5 per 100, CI -22.2 to -12.9; -13.2 per 100, CI -18.1 to -8.2), the key assumption, the
caveat about team clustering, and the reliance on one score, all before the first code cell.
