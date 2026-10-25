# Answer key and claim ledger: `discharge-to-readmission` (X68 N7)

Page: `docs/examples/discharge-to-readmission.ipynb` on cleverly-tmle branch
`claude/project-thread-y8dzu1`. Cell ids below are the notebook's.

## Q7

**Q7. Why can't one regression on both decisions answer the team question, and what does the page
do instead?**

Answer: a readmission by day 30 is a result of the first decision (the offer lowers it) and a cause
of the second (it makes the call more likely and is itself the outcome). Adjusting for it hides the
part of the offer's effect that runs through early readmissions; leaving it out leaves the call
confounded. The page declares the two decisions in order, with `readmitted_30` in the history of the
call only (`time_varying=((), ("readmitted_30",))`), and fits longitudinal TMLE backward: it models
day-90 readmission given everything known at the call, then carries that prediction back to
discharge, so early readmission adjusts the call without hiding the offer's effect through it.
Grade on (a) the result-and-cause explanation and (b) the two-decision declaration with
`readmitted_30` in the call's history only, fitted by the backward method. Cells:
`team-data-reading`, `team-identify`, `team-identify-reading`.

## Answers to Q1 to Q6

- **Q1.** Two questions. First: how does offering navigation at discharge, against offering it to no
  one, change the chance of an unplanned readmission by day 30, 60 and 90, had every patient stayed
  in follow-up? Second: in a program run by 100 navigator teams, what is the effect on day-90
  readmission of the offer plus a day-30 call against neither, with an honest interval when
  teammates share risk? Cells: `text` (At a glance), `plan`.
- **Q2.** Offering navigation to every patient lowers readmission by day 90 by 17.5 per 100 patients
  (95% CI 12.9 to 22.2 fewer), and by 9.4 and 13.6 per 100 by day 30 and 60. The offer plus the call
  lowers day-90 readmission by 13.2 per 100 (95% CI 8.2 to 18.1 fewer), with teams as the
  independent unit. Both are causal only under the four conditions, which the data cannot fully
  check. Cells: `text`, `curve`, `curve-reading`, `failure-mode`, `interpret`.
- **Q3.** Offered patients more often lived alone and had more prior admissions, both of which raise
  readmission, so the offer went to patients at higher risk and the simple difference is pulled
  toward zero. It also counts patients who left follow-up as not readmitted. Across 400 samples it
  averaged −0.1294 against −0.1539, about a sixth short, a gap more data would not close; on the
  page's own sample it happened to land near the truth. Cells: `association`,
  `association-reading`.
- **Q4.** Well-defined treatment (an offer means the same contacts), no interference (one patient's
  offer does not change another's readmission), no hidden confounding (the recorded characteristics
  hold every common cause of the decisions, of leaving follow-up and of readmission), and overlap
  (every kind of patient had a chance of each option and of staying in follow-up). The data cannot
  check the first three; the weight check partly checks overlap. The intervals also need correct
  treatment and censoring models, and for the team fit, teams independent of each other. Cells:
  `identify-reading`, `estimate-reading` (Details), `assessment-reading`, `team-identify-reading`,
  `interpret`. Partial credit is not given for naming only "no confounding".
- **Q5.** In `data`, load one row per patient with the characteristics, offer, day and event code,
  and delete the "simulation only" lines; in `protocol`, build a `StudyProtocol` for the study; in
  `identify`, change the column names and the grid of check days; in `estimate`, swap the learners
  and keep the default cross-fitting with flexible learners; in `team-data`/`team-identify`, the
  team column, decisions, follow-up columns and `cluster=`; in `sensitivity`, the confounders to
  leave out; in `evalue`, the two risks at the reported day. Cells: comments in `data`, `protocol`,
  `identify`, `estimate`, `team-data`, `team-identify`, `sensitivity`, `evalue`.
- **Q6.** Not that the result is causal if a confounder is missing (the team answer leans heavily on
  `discharge_risk`); not how much of the team effect comes from the call rather than the offer; not
  anything about other schedules; not how death should count with real data (the simulation has no
  deaths); not that the method works in general from one sample; not that `supported` means the
  setup is right (the independent fit also reads `supported`); not that passing refutation checks
  rules out a missing confounder. Cells: `interpret`, `failure-reading`, `sensitivity-reading`,
  `refutation-heading`.

## Review settings the plan asks the record to give

- **Budget.** `--budget 2600`, the author's choice under the plan's rule for this page (X68 plan
  2.7 asks for `--budget 2600` with the reason recorded). The guide names 2,600 for
  `interventions`, `sequential-offers` and `sequential-pricing`, which carry two or three analyses;
  this page also carries two (the time-to-event fit and the clustered two-decision fit). The page
  is not added to the guide's list or to `BUDGETS` here, because those are shared files outside a
  page PR (plan 3.7). Mechanical report: 2,518 of 2,600.
- **Label probe (rule 3.2).** On the page's own laws: the first fit's six risks read `supported`,
  row `G14.continuous_time`; the clustered team fit reads `supported`, row `G05.cross_fitted`; the
  same fit without `cluster=` reads `supported`, row `G02`. The callback pins all three
  (`_check_first_fit`, `_check_teams`).
- **Smallest rung.** The point-treatment survival study's binned cell is n = 2,000 with four
  checks, as on the page; it fits saturated cell means, where the page fits logistic main effects,
  and the page says so. The clustered cross-fitted study runs 100 clusters of 40, as on the page,
  with the true treatment and censoring probabilities, which the page also says.
- **Sensitivity choice.** The first fit reads the E-value of the day-90 risk ratio, which
  `cleverly` derives for a time-to-event fit (labelled descriptive at the limit). The team fit has
  no E-value (refusal names roadmap F16) and neither fit has simulated confounding (F13), so both
  fits also get leave-one-characteristic-out refits, read as a comparison only.
- **Refutation limits.** `placebo`, `subset`, `random_common_cause` run on both fits at 20 refits
  and read `descriptive`. `dummy_outcome` and `simulated_outcome` run on the first fit with
  `LogisticHazardOutcome`; on the team fit an end-of-study longitudinal panel takes Gaussian
  processes only, so the binary outcome is refused, and the page says so. They read `descriptive`
  because 20 draws are below the calibrated minimum of 400. `plasmode` refuses the held design
  (first fit) and, on the team fit, the binary end-of-study outcome (it would also refuse the
  clustered panel); there is no negative-control outcome in the data.
- **Probe denominator.** The probe divides both fits' mean SE by the team-declared fit's SD. The
  two fits' SDs both print 0.0258, so the quoted 0.7131 is unaffected; kept as run.
- **Dropdown.** One, "what the intervals assume", 98 words: the influence-curve interval's
  conditions, the conservative-variance case, and the probability floor. No main-path explanation.

## Claim ledger

A new page has no "before" claims, so the ledger lists every scientific claim of the page with its
source. "Output" means the stored output of the named cell; "callback" means
`tests/unit/tutorial_semantics/discharge_to_readmission.py`; "probe" means
`reviews/notebook-review/probes/discharge-to-readmission/probe.log` in cleverly-tmle.

| # | cell | claim | source |
| --- | --- | --- | --- |
| 1 | text | offering to all changes day-90 readmission by −17.5 per 100 (CI −22.2 to −12.9) | output `curve`; callback `_check_first_fit` |
| 2 | text | offer plus call changes it by −13.2 per 100 (CI −18.1 to −8.2) | output `failure-mode` |
| 3 | text | the second interval treats each team as the independent unit | `team-identify` `cluster="team"`; output `team-estimate` `Clusters: 100` |
| 4 | text | treating patients as independent gives an SE 0.72 times as large and a too-narrow interval | output `failure-mode`; probe coverage 0.8275 |
| 5 | text | both answers causal only if recorded characteristics capture every common cause of decisions, leaving follow-up and readmission; data cannot check | output `identify` conditions table |
| 6 | text | each interval contains its true value (−15.4, −13.0) | outputs `curve`, `failure-mode`; callback `covers` |
| 7 | plan | the quantity is each plan's risk by day 30/60/90 had every patient stayed in follow-up; effect is the difference | protocol `intercurrent_event_handling[0]`; `RegimeMean` |
| 8 | plan | living alone and prior admissions raise both the offer and readmission (confounders) | output `association`; generator `make_point_survival` law |
| 9 | plan | checks on days 15/30/60/90; leaving follow-up after a check is censoring | `data` grid; callback `_check_data` (censoring days ⊂ checks) |
| 10 | plan | nobody dies in the simulation; the protocol counts death as a readmission | `make_point_survival` (single cause); `protocol` cell |
| 11 | plan | second program: day-30 call, 100 teams, target day-90 share under "offer and call" vs "neither" | `team-data`, `team-identify` |
| 12 | setup-heading | every fit sets its seeds, so reruns match | `Runtime(random_state=41)`; `execute_notebook.py --check` |
| 12a | data-reading | `prior_admissions` counts admissions in the past year, 0 to 3 | `survival_point.py` (W2 uniform on 0 to 3); callback `_check_data` |
| 13 | data-reading | `day` is the readmission day when `readmitted` is 1, else the last check that found the patient not readmitted | `make_point_survival(continuous_event_time=True)` layout; callback `_check_data` |
| 14 | data-reading | row 1 readmitted on day 9.3; row 2 left after day 30; rows 0, 3 reached day 90 | output `data`; callback |
| 15 | data-reading | 275 patients left before day 90 | output `data` (133+83+59); callback |
| 16 | data-reading | with no offer, 0.596 would be readmitted by day 90 | output `data` (0.5958) |
| 17 | association-reading | offered patients more often lived alone (0.562 vs 0.410), more prior admissions (1.742 vs 1.325) | output `association`; callback |
| 18 | association-reading | so the offer went to higher-risk patients, pulling the simple difference toward zero | output `association` (simple > true at every day); callback `_check_association` |
| 19 | association-reading | simple shares count a patient who left follow-up as not readmitted | `association` code |
| 20 | association-reading | across 400 samples the simple difference averaged −0.1294, about a sixth short, not removed by more data | probe; callback `_check_probe_log` |
| 21 | protocol-heading | the description does not change the estimate; each result carries its ID | `assert_protocol_recorded` in callback |
| 22 | protocol-reading | code changes three fields: outcome, horizon, intercurrent events | callback `changed_fields` |
| 23 | protocol-reading | hypothetical strategy: answer describes what would have happened had everyone stayed in follow-up | protocol text; ICH E9(R1) |
| 24 | protocol-reading | counting death as readmission keeps a plan from looking better because its patients die first | composite strategy, ICH E9(R1) |
| 25 | identify-heading | the grid must hold every day a patient can leave; a row last seen between two checks is refused | `longitudinal-tmle.md` "Time-to-event input" refusal table |
| 26 | identify-reading | each row becomes one readmission indicator per check; offer adjusted for both characteristics | output `identify` |
| 27 | identify-reading | the four conditions, their plain meanings; the data cannot check three; overlap partly | output `identify` |
| 28 | estimate-heading | LTMLE works backward from day 90 one check at a time, fits an outcome model, then corrects with treatment and censoring models | `longitudinal-tmle.md` "End-of-study regimen means", "Hazard-based survival targeting" |
| 29 | estimate-heading | when treatment and censoring models are right, errors in the outcome model do not bias the estimate | double robustness, `longitudinal-tmle.md` lines 1217-1219 (van der Laan and Gruber 2012, Thm 2) |
| 30 | estimate-heading | `pseudo_learner` must be a regression model because its target is a probability | `ModelSpec` docs; output "linear regression for earlier time points" |
| 31 | estimate-heading | `CrossFitting(enabled=False)` fits every model on all rows, suits simple models | `CrossFitting` docstring |
| 32 | estimate-reading | offered day-90 risk 0.437 vs 0.612; `t` counts checks, t=2 is day 30, t=3 day 60 | output `estimate` |
| 33 | estimate-reading | p-values test only whether a risk is zero | summary p-value convention |
| 34 | estimate-reading | 515 offered patients were still in follow-up and not yet readmitted when the last interval (day 60 to 90) began | output `estimate` plan table; callback `_check_assessment` (515 = offered with day > 60) |
| 35 | estimate-reading | simultaneous bands cover all six at once, are wider, and are marked experimental | output `estimate` and its note [1] |
| 36 | estimate-reading (Details) | interval valid in large samples under overlap, independent patients, correct treatment and censoring models (parametric fits on all rows); this simulation's laws are not exactly logistic, so the models are close, not exact | `longitudinal-tmle.md` lines 1222-1224; `inference.md` line 34; `survival_point.py` `treatment_probabilities`, `_dropout` |
| 37 | estimate-reading (Details) | with outcome models wrong and those two right, SE can be too large | `longitudinal-tmle.md` lines 1222-1224; `point-treatment-tmle.md` line 1076 (Moore and van der Laan 2009) |
| 38 | estimate-reading (Details) | `[0.01, 1]` floors each predicted chance of following a plan and staying in follow-up | output `estimate`; `longitudinal-tmle.md` lines 114-120 and 1004 (`g_bounds` on the cumulative product) |
| 39 | curve-reading | `result.contrast` gives a difference with an SE that allows for both risks from the same patients | `CausalResult.contrast` (delta method on the joint curve) |
| 40 | curve-reading | the offer lowers readmission at every check, −9.4 to −17.5; no interval near zero | output `curve`; callback |
| 41 | curve-reading | every interval contains its true value | output `curve`; callback `covers` |
| 42 | assessment-heading | correction step weights each follower by one over its predicted chance; effective sample size defined | `longitudinal-tmle.md` |
| 43 | assessment-reading | nothing needs attention; `score_equations passed`; a failure would mean outcome-model bias may remain | output `assessment`; callback |
| 44 | assessment-reading | largest weight 4.3, not-offered in the last interval (day 60 to 90); every group ≥ 91.6% of its size | output `assessment`; callback |
| 45 | assessment-reading | no patient at the 0.01 floor | output `share_truncated` 0; callback |
| 46 | assessment-reading | warning signs; numbers come from the fitted models and cannot show they are right | output `identify` note [1] |
| 47 | teams-heading | 100 teams of 40; the team offers at discharge and decides the day-30 call | `make_team_readmission`; output `team-data` |
| 48 | teams-heading | teammates share part of their risk | `readmission.py` team component; `test_the_team_component_correlates_teammates` |
| 49 | team-data-reading | `discharge_risk` standardized (0 average) | `readmission.py` (standard normal) |
| 50 | team-data-reading | a day-30 readmission happens before the call and counts as a day-90 readmission (row 2) | `readmission.py`; `test_the_observed_layout_is_monotone_and_ordered_in_time`; callback |
| 51 | team-data-reading | row 3 left between day 30 and 90, day-90 outcome missing | output `team-data`; callback |
| 52 | team-data-reading | the offer lowers early readmission; early readmission makes the call more likely | `readmission.py` `_LAW` (early: offer −0.5; call: early +0.6) |
| 53 | team-data-reading | one regression on both decisions fails either way | Robins (1986) g-methods; `longitudinal-tmle.md` "What this solves" |
| 54 | team-identify-reading | protocol adapts the two-decision description and changes six fields, the condition reasons included | callback `changed_fields` |
| 55 | team-identify-reading | `time_varying=` places `readmitted_30` before the call only | `team-identify` code; output `team-estimate` "later: readmitted_30" |
| 56 | team-identify-reading | `cluster="team"` makes the team the unit; SE from team totals | `longitudinal-tmle.md` "Clusters" |
| 56a | team-identify-reading | the fit works backward: models day-90 readmission at the call, then carries the prediction back to discharge; early readmission adjusts the call without hiding the offer's effect through it | `longitudinal-tmle.md` "End-of-study regimen means" (sequential regression) |
| 56b | team-identify-reading | the four conditions of the first fit apply at each decision | output `identify` conditions ("at each time"); sequential exchangeability |
| 57 | team-estimate | with `cluster=`, each team stays inside one fold | `longitudinal-tmle.md` "Clusters" table, outer split |
| 58 | team-estimate-reading | −0.132 (CI −0.181 to −0.082); `Clusters: 100` | output `team-estimate`; callback |
| 59 | team-estimate-reading | each patient's predictions come from models trained on other teams, as in the clustered study | "Clusters" table; clustered study page |
| 60 | team-estimate-reading | largest weight 58.2 among "neither", larger because the plan sets two decisions and the chances of following both multiply; worth 704 | output `team-estimate`; the first fit has one decision |
| 61 | failure-heading | leaving out `cluster=` treats 4,000 patients as independent | `failure-mode` code |
| 62 | failure-reading | nearly the same estimate; SE ratio 0.72; interval −16.8 to −9.7 narrower than −18.1 to −8.2 | output `failure-mode`; callback |
| 63 | failure-reading | both print `supported`; the label reads the declared setup | output `failure-mode`; callback labels and rows |
| 64 | failure-reading | across 400 samples, team coverage 0.9525, independent 0.8275 | probe; callback |
| 65 | failure-reading | 20 to 39 teams widen the interval for few teams; below 20 no interval | `longitudinal-tmle.md` "Clusters" (t with J−2; few_cluster_plugin below 20) |
| 66 | sensitivity-heading | E-value meaning; reads the risk ratio at one day | output `evalue` |
| 67 | evalue-reading | offered risk 0.714 times not-offered; 2.15 to explain away; 1.87 for the interval end nearest no effect | output `evalue`; callback `_check_evalue` |
| 68 | evalue-reading | the bound assumes the confounder does not change who leaves follow-up | output `evalue` note [3]; callback |
| 69 | evalue-reading | no simulation study backs the interval-end E-value for this fit; read as description | output `evalue` warning [1]; callback |
| 70 | evalue-reading | no such bound yet for the team fit | `evalue` refusal (roadmap F16) |
| 71 | evalue-reading | leave-one-out only compares; a missing factor can be stronger or push the other way | design of the refits |
| 72 | sensitivity-reading | dropping `discharge_risk` moves −0.1319 to −0.0279, 4.1 SEs; a confounder as strong could move it as far | output `sensitivity`; callback |
| 73 | sensitivity-reading | every other move under one SE; first program largest 0.94 for `prior_admissions` | output `sensitivity`; callback |
| 74 | sensitivity-reading | each move also includes the change to the censoring model | the reduced design drops the covariate from every model |
| 75 | interpret | restates 1, 2 with "had every patient stayed in follow-up"; holds for adults discharged home; rests on four conditions and the treatment and censoring models; team answer leans on `discharge_risk` | claims 1, 2, 5, 36, 72; protocol population |
| 76 | interpret | the team analysis does not split the call from the offer; neither covers other schedules; with real data decide how death counts; one sample shows nothing general | scope of `RegimeContrast(schedules)` |
| 77 | method-evidence | point-treatment survival study checks the first fit's simulation, binned onto four checks, 2,000 patients, with saturated cell-mean models rather than the page's logistic ones; other cells compared with `survtmle`, binned cell with truth only | `method-evidence/point-treatment-survival.md` line 166; `tests/studies/point_survival_properties.py` `learners("both_correct")` |
| 78 | method-evidence | clustered study checks the team fit at 100 clusters of 40, on a simulation with a continuous measurement before the second decision | `method-evidence/clustered-cross-fitted-longitudinal-tmle.md` |
| 79 | method-evidence | that study gives the true treatment and censoring probabilities; its independent-rows control shows a too-narrow interval like the page's mistake | same page (SE ratio about 0.53-0.57) |
| 80 | method-evidence | few-cluster study measures 20 and 30 clusters | `method-evidence/few-cluster-cross-fitted-longitudinal-tmle.md` |
| 81 | method-evidence | the probe: −0.1556 vs −0.1539, coverage 0.9600; SE over SD 0.9915 and 0.7131 | probe; callback |
| 82 | refutation-heading | what placebo, random_common_cause, subset do and expect; none detects a missing confounder | `validation-methods.md`; `refute` docstring |
| 83 | refute-reading | placebo means −0.0035 and 0.0019; noise column barely moves; scatter ratios 1.0014, 1.2928; 1 ideal | output `refute`; callback `check_refits` |
| 84 | refute-reading | `descriptive`: pass/fail only where a study backs the check; that study used out-of-fold predictions, other learners, no teams | output `refute` evidence text; callback |
| 85 | refute-generated | the hazard parameters' meanings | `LogisticHazardOutcome` docstring |
| 86 | refute-generated | the warning silenced is about few at-risk rows and does not touch the bias reading | `SparseInfluenceWarning`; bias uses point estimates |
| 87 | refute-generated-reading | means near truth (−0.1195 vs −0.1167); bias in SDs; pass needs interval inside ±0.2; a verdict needs 400 refits, so 20 read descriptive | output `refute-generated`; `_readings.py` `DEFAULT_BAND_REPLICATES = 400`; `refute.py` "below the calibrated minimum"; callback |
| 88 | refute-generated-reading (not run) | plasmode has no draw for a held offer or a yes-or-no end-of-study outcome; generated-outcome checks draw only continuous outcomes for a two-decision fit | `refute` refusals (held baseline decision; binomial vs gaussian; Gaussian-only held-history truth) |
| 89 | refute-generated-reading (not run) | negative-control outcome defined; data hold none | `refute` requires an array |
| 90 | refute-generated-reading (not run) | simulated confounding has no derivation for time-to-event or censored fits; E-value none for the team fit | `simulated_confounding` refusals (F13); `evalue` refusal (F16) |
| 91 | where-next | the survival tutorial treats death as a competing event, offers at two decisions; reference sections exist | `longitudinal-survival.ipynb`; `longitudinal-tmle.md` headings |

## Ledger revision after the persona rounds

Fates of claims changed after round 1, and rows for claims added since. Sources as above.

| # | cell | claim or change | fate and source |
| --- | --- | --- | --- |
| 7 | plan | "The effect is the difference between the two plans" | dropped: redundant with the next sentences and the curve cell (budget) |
| 14 | data-reading | rows 2, 0 and 3 described | dropped: visible in the printed head (budget); callback still pins them |
| 15 | data-reading | 275 left before day 90 | dropped: printed by `data` (133+83+59) |
| 16 | data-reading | 0.596 readmitted with no offer | dropped: printed by `data` |
| 21 | protocol-heading | "each result carries its ID" | simplified: "each result keeps a copy of it" (`assert_protocol_recorded`) |
| 22 | protocol-reading | three changed fields | simplified to "It changes the outcome, the horizon and the intercurrent events" |
| 46 | assessment-reading | the weight check reads fitted models | kept: "A clean check reads fitted models, so it does not prove overlap or that they are right" |
| 92 | plan | time zero is the discharge order, when follow-up starts; the offer comes just after | `protocol` output "Time zero" |
| 93 | plan | leavers can still be readmitted, so the target counts readmissions the data hide | censoring definition; protocol hypothetical strategy |
| 94 | protocol-heading | passing the description is optional | `study.py` `protocol=None` |
| 95 | identify-heading | `identify` checks the columns can answer the question and lists conditions; `RegimeMean` gives `ey_regime` | output `identify` |
| 96 | identify-heading | a leaving day between checks is refused because moving it onto either check biases the risk | `longitudinal-tmle.md` lines 756-763; `test_both_off_grid_censoring_conventions_are_biased` |
| 97 | identify-reading | well-defined treatment is "consistency"; the methods table lists the methods that answer it | protocol rationale; output `identify` |
| 98 | estimate-heading | simple models need no cross-fitting because they cannot memorize their rows | `longitudinal-tmle.md` line 1005; `cv-tmle.md` lines 7-16 (Donsker condition) |
| 99 | curve-reading | in this sample the fitted day-90 difference is farther from the truth than the simple one, inside its interval; over 400 samples only the fitted one averaged the truth | callback `_check_first_fit`; probe bias lines |
| 100 | assessment-reading | score equations solved; `nuisance_models` records the fitted models | output `assessment` |
| 101 | assessment-reading | a weight near 100 means a patient at the 0.01 floor; `cleverly` flags the fit when more than 5% of a group sit at the floor at a check | `validation/longitudinal.py` weight = 1/bounded product; `assessment.py` line 3908 |
| 102 | teams-heading | team quality moves only readmission here; if it also moved the decisions it would confound; shared risk is not interference | `readmission.py` docstring and generator |
| 103 | team-data | follow-up coding: 1 if followed at the next check after the decision; early readmission counts as followed to day 90 | `readmission.py` table and generator |
| 104 | team-identify-reading | `RegimeContrast` asks for the difference directly | outputs |
| 105 | team-estimate-reading | simulation studies back the team interval only for cross-fitted fits | `_support_rows.py` G05.cross_fitted vs G05.in_sample (bootstrap only) |
| 106 | team-estimate-reading | team weight check: attention none, no patient at the floor, smallest share 64.3% | output `team-estimate`; callback `_check_teams` |
| 107 | failure-reading | `supported` means simulation studies have checked this kind of fit; coverages about 95% and 83% | `_support.py` line 94; probe |
| 108 | evalue-reading | a factor twice as common among offered patients and doubling the risk could not explain the effect away but could pull the interval to no effect (1.87) | output `evalue`; VanderWeele and Ding (2017) |
| 109 | evalue-reading | the warning and note [4]: no study checks the interval end or the derived risk ratio | output `evalue` |
| 110 | refute-reading | scatter ratios 1.00 and 1.29; 20 refits easily give 0.7 to 1.3 | output `refute`; chi-square with 19 degrees of freedom |
| 111 | refute-generated-reading | a verdict needs 400 refits and no study backs one for a fit with several checks, so even 400 read descriptive | `_interpretation.py` VERDICT_EVIDENCE scope (one time point); refute evidence text; callback |
