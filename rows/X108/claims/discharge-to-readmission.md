# Claim ledger: discharge-to-readmission

Main-path words: 3,176 before, 1,975 after (budget 2,000). Round 2 (review fixes D1 to D4, persona Q7) and round 3 (round-2 verification) each kept 1,975.

Structural change: `interpret` and `method-evidence` (which holds `## Go deeper`) moved up to sit
directly after `failure-reading`. So the section "How much could a missing confounder move the
answers?" (`sensitivity-heading`, code `evalue`, `evalue-reading`, code `sensitivity`,
`sensitivity-reading`) and its subsection "A made-up confounder" (`simulated-confounding-heading`,
code `simulated-confounding`, `simulated-confounding-reading`) now come after "Go deeper", as two
level-three lessons (`sensitivity-heading` demoted from `##` to `###`). No code cell moved: the
code-cell order is unchanged, and only markdown cells changed position. The text of the moved
cells is unchanged apart from that heading level.

| cell | claim (short) | fate |
| --- | --- | --- |
| title | navigation = transition plan and two navigator contacts in 30 days after discharge | reworded ("bedside" and "help with medicines, appointments, warning signs" dropped: description, not a claim) |
| title | question: readmission by day 30, 60, 90 when some leave follow-up | kept |
| title | second program: team day-30 call, teammates share part of their risk | reworded |
| title | nobody randomized either decision | kept |
| title | day-90 change -17.5 per 100 (CI -22.1 to -12.8), had everyone stayed in follow-up | kept |
| title | team program -13.2 per 100 (CI -18.1 to -8.2), team as independent unit | reworded |
| title | treating patients as independent gives too narrow an interval | reworded |
| title | causal only if recorded characteristics capture every common cause of decisions, dropout, readmission; untestable | kept |
| title | team answer rests mostly on one risk score | kept |
| title | true changes -15.4 and -13.0; each interval contains its value | kept |
| plan | one decision just after discharge order, when follow-up starts | reworded ("time zero" label dropped) |
| plan | target: each plan's risk by day 30/60/90, all offered or none, all stayed in follow-up | reworded |
| plan | target counts readmissions after a patient leaves | reworded |
| plan | living alone / prior admissions raise offer and readmission; confounders defined | reworded |
| plan | checks on days 15/30/60/90; leaving after a check hides later readmission = censoring | reworded |
| plan | nobody dies in simulation; with real data death counts as readmission | dropped (repeats `protocol-reading` "Death counts as a readmission" and `interpret` "Nobody dies in this simulation") |
| plan | second program: day-30 call, 100 teams, target offer-and-call vs neither by day 90 | reworded |
| setup-heading | seeds fixed, reruns print the same numbers | reworded |
| data-heading | `make_point_survival` draws 2,000 patients and returns the true answers | reworded |
| association-reading | offered patients at higher risk, pulls simple difference toward zero | reworded |
| association-reading | simple shares count leavers as not readmitted | kept |
| association-reading | day-90 simple near truth by luck; 400-sample mean -0.1294, a sixth short, not removed by more data | kept |
| protocol-heading | study description: who, start, plans, dropout and death; optional; does not change estimate; copied into result | reworded |
| protocol-reading | changes outcome, horizon, intercurrent events (defined) | kept |
| protocol-reading | leaving follow-up is censoring under a hypothetical strategy | kept |
| protocol-reading | death counts as readmission so a plan cannot look better by deaths | kept |
| identify-heading | `TimeToEvent` names columns, `grid=` check days | reworded |
| identify-heading | grid must hold every dropout day; patient leaving between checks refused, since moving the day biases risk | kept (sentence kept verbatim so its prose-ledger row still matches) |
| identify-heading | plan = regimen; `RegimeMean` asks each plan's risk at 30/60/90; `identify` lists conditions | kept |
| identify-reading | one readmission indicator per check; offer adjusted for both characteristics | reworded |
| identify-reading | four conditions (consistency, no interference, no hidden confounding at each time, overlap at each time) | kept |
| identify-reading | data cannot check first three; weight check partly checks overlap | kept |
| identify-reading | methods table lists methods; page uses TMLE explained next | dropped (not a claim the reader needs; the next heading introduces TMLE) |
| estimate-heading | TMLE works backward; outcome model plus correction step using treatment and censoring models | reworded |
| estimate-heading | right treatment and censoring models remove outcome-model bias | kept |
| estimate-heading | `pseudo_learner` must be regression because it predicts a chance, not 0/1 | reworded |
| estimate-heading | `treatment_learner`, `censoring_learner`; `CrossFitting(enabled=False)` suits simple models | reworded |
| estimate-reading | day-90 risk 0.437 offered vs 0.612 not; `t` counts checks | kept |
| estimate-reading | p-values test only whether a risk is zero | moved to Details ("Details: reading the intervals") |
| estimate-reading | 515 offered still at risk entering day 60 to 90 | kept |
| estimate-reading | simultaneous bands wider, experimental | moved to Details ("Details: reading the intervals") |
| estimate-reading | note [1]: intervals on log-odds scale, stay in 0 to 1, can be off-centre | moved to Details, reworded |
| estimate-reading (Details) | interval validity conditions, floor 0.01, SE can be too large | kept (dropdown retitled "Details: reading the intervals") |
| curve-reading | `result.contrast` difference with SE allowing shared patients | reworded |
| curve-reading | lowers readmission at every check, -9.4 to -17.5 per 100, no interval near zero | kept |
| curve-reading | numbers under figure = patients still at risk, the 515 | dropped (repeats `estimate-reading`'s 515 at-risk count; figure label) |
| curve-reading | fitted day-90 farther from truth than simple in this sample, inside interval; only fitted averaged truth over 400 | kept |
| assessment-reading | nothing needs attention; `score_equations passed`; failure means bias may remain | reworded |
| assessment-reading | `nuisance_models` records fitted models | dropped (not a claim the reader needs; a check name in the printed list) |
| assessment-reading | largest weight 4.3, not offered, day 60 to 90; every group at least 91.6% | kept |
| assessment-reading | no patient at 0.01 floor | kept |
| assessment-reading | warning signs; flag when more than 5% of a group at floor | reworded |
| assessment-reading | weight near 100 means a patient at the floor | dropped (follows from the 0.01 floor in the same paragraph) |
| assessment-reading | clean check does not prove overlap or correct models | reworded |
| teams-heading | 100 teams of 40; team offers and decides day-30 call | reworded |
| teams-heading | teammates share risk because the team runs care well or badly | reworded |
| teams-heading | team quality moves only readmission here; otherwise a confounder needing a measure | kept |
| teams-heading | shared risk is not interference; outcomes move together, not independent | reworded |
| team-data-reading | row = patient, time order; `discharge_risk` standardized | kept |
| team-data-reading | readmission by day 30 before call, counts as day-90 readmission | reworded ("is itself the outcome" dropped: repeats this sentence) |
| team-data-reading | early readmission is a result of the first decision and confounder of the second | reworded |
| team-data-reading | one regression on both decisions fails either way | kept |
| team-identify-reading | protocol counts early readmission as outcome, keeps it in call history | reworded |
| team-identify-reading | `LongitudinalTreatment`, `time_varying=` places `readmitted_30` before the call | reworded |
| team-identify-reading | `RegimeContrast` asks for the difference, vs `RegimeMean` | reworded (comparison with `RegimeMean` dropped) |
| team-identify-reading | `cluster="team"`: team is the unit, SE from team totals | kept |
| team-identify-reading | backward fit lets early readmission adjust the call without hiding the offer's effect through it | reworded |
| team-identify-reading | four conditions apply at each decision | kept |
| team-estimate-reading | -0.132; `Clusters: 100` | kept |
| team-estimate-reading | cross-fitting defined (models trained on other teams); team interval backed only for cross-fitted fits | reworded ("like out-of-fold predictions in cross-validation" analogy dropped; duplicate "so this fit uses cross-fitting" removed) |
| team-estimate-reading | largest weight 58.2, larger because chances multiply | reworded |
| team-estimate-reading | nothing flagged, no patient at floor, every group at least 64.3% | reworded |
| failure-reading | same estimate; independent SE 0.72 times, interval too narrow | kept |
| failure-reading | `supported` = simulation-checked kind of fit; label reads declared setup, cannot know teams | reworded |
| failure-reading | 400 samples: 95% vs 83% coverage | kept |
| failure-reading | declare `cluster=`; 20 to 39 teams widens; below 20 none | reworded |
| interpret | offer lowers readmission every check; -17.5 (CI -22.1 to -12.8) had all stayed | kept |
| interpret | team -13.2 (CI -18.1 to -8.2), teams as units | kept |
| interpret | holds for adults discharged home under four conditions and the models; team answer leans on `discharge_risk` | kept (now points to "Go deeper", where that refit lives) |
| interpret | limits: call vs offer split, other schedules, death handling, one sample | kept |
| sensitivity-heading, evalue-reading, sensitivity-reading | E-value 0.714 / 2.15 / 1.87, refit moves (4.1 SE, 0.94 SE) | moved after Go deeper ("How much could a missing confounder move the answers?"), text unchanged |
| simulated-confounding-heading, simulated-confounding-reading | made-up confounder surface and team refusal | moved after Go deeper ("A made-up confounder"), text unchanged |

## Round 2: review fixes (pr3-accuracy-big D1 to D4, pr3-persona-round-1 Q7)

Only markdown changed; no cell moved.

| cell | claim (short) | fate |
| --- | --- | --- |
| failure-reading | few-cluster rule | corrected: below 40 teams the interval widens (t reference); round 3 replaced "below 20 labeled experimental" (false for this cross-fitted always-vs-never fit, floor 4) with "with very few teams labeled experimental", linking inference.md#few-clusters |
| failure-reading | `supported` label reads only the declared setup | reworded |
| interpret | first-program E-value: an unrecorded factor needs risk ratio 2.15 with offer and readmission to explain the day-90 effect away | added (summary of `evalue-reading`, after Go deeper) |
| interpret | leaving out `discharge_risk` moves team estimate 4.1 SE; a confounder that strong could erase most of the team effect; no such bound for the team fit | added (replaces "leans on `discharge_risk`"; summary of `sensitivity-reading` and `evalue-reading`) |
| interpret | refits with random offers, noise column, 70% subsets behaved as expected; none detects a missing confounder | added (summary of `refute-reading` and `refutation-heading`) |
| interpret | no check can confirm well-defined treatment, no interference, or no missing confounder | added |
| interpret | answers hold if the treatment and censoring models are right | reworded (was "under ... the treatment and censoring models") |
| title | team answer rests on one risk score: a confounder that strong could erase most of the team effect | reworded (plain consequence added) |
| title | treating patients as independent gives too narrow an interval | dropped (repeats `failure-reading` and the team-unit clause kept in the same sentence) |
| title | day-90 change -17.5 per 100 (CI -22.1 to -12.8) | reworded |
| plan | target counts readmissions that patients who left would have had, which the data hide | reworded (D4) |
| plan | second program: day-30 call, 100 teams, target offer-and-call vs neither | reworded |
| teams-heading | 100 teams of 40; team offers and decides day-30 call | reworded (the offer and call decisions are stated in `plan`) |
| teams-heading | team quality moves only readmission here; otherwise a confounder needing a measure | reworded |
| curve-reading | in the figure the two plans' risks pull apart over time | added back (D3) |
| curve-reading | `result.contrast` difference with SE for shared patients | reworded |
| data-reading | `prior_admissions` counts past-year admissions, 0 to 3 | dropped (past-year admissions stated in `plan`; the range is in the printed data) |
| association-reading | offer went to higher-risk patients, pulls simple difference toward zero | reworded (both characteristics raise readmission, so the difference is pulled toward zero) |
| protocol-reading | leaving follow-up is censoring under a "hypothetical strategy", the target above | dropped (repeats `plan`'s target and censoring definition) |
| identify-reading | one readmission indicator per check (`readmitted@15`) | dropped (output detail, not a claim the reader needs); offer adjusted for both characteristics kept |
| estimate-reading | 515 at risk entering day 60 to 90 | reworded |
| assessment-reading | 5% floor flag; other warning signs | moved to Details ("Details: warning signs in the weights") |

## Round 3: round-2 verification fixes (pr3-accuracy-round-2)

Only markdown changed; no cell moved.

| cell | claim (short) | fate |
| --- | --- | --- |
| failure-reading | with very few teams `cleverly` labels the interval experimental; link to clusters rules for the counts | reworded (replaces the wrong "below 20" rule) |
| assessment-reading | warning signs: a few huge weights or an effective sample far below the group size | moved back to the main path from Details; the 5% floor flag stays in Details |
| interpret | E-value 2.15 holds for a factor that does not change who leaves follow-up | reworded (condition added) |
| interpret | `cleverly` has no such bound for the team fit | reworded (now follows the E-value clause it refers to) |
| interpret | planted made-up confounder never became tied to the offer, so it says little | added (summary of `simulated-confounding-reading`) |
| team-estimate-reading | `Clusters: 100` confirms the fit counts teams | dropped (restated output; team unit stated in `team-identify-reading`) |
| team-identify-reading | `RegimeContrast` asks for the plans' difference | dropped (not a claim the reader needs; the class name and `team-estimate-reading` show it) |
| protocol-heading | description optional, changes no estimate, copied into each result | reworded |
| estimate-reading | 515 offered patients at risk entering day 60 to 90 | dropped (restated output of the plan table) |
| curve-reading | over 400 samples only the fitted difference averaged the truth | reworded |
