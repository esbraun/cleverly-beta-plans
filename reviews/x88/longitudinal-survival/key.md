# X88 wave B: answer key and claim ledger for longitudinal-survival.ipynb

Base: cleverly-tmle main b0a533eb (after #455). Rewrite branch: claude/project-thread-rhauxq.
Baseline: `reviews/x88/baseline/longitudinal-survival.md` (17 blocking flags, 14 tells, 12 minor).

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | Whether offering navigation at discharge and again on day 31 ("always"), compared with never offering it, changes the share of patients readmitted within 60 days (and by day 30), counting death before readmission as a competing event and describing everyone had they stayed in the health plan. | title, plan, interpret |
| Q2 | Readmission by day 60 changes by +2.2 per 100 patients, 95% CI -1.3 to +5.8: no clear change. Deaths before readmission fall (-13.8 per 100, CI -16.8 to -10.7) and the share alive and not readmitted rises (+11.5 per 100). The interval covers sampling variation only; a missing factor as strong as `age` could flip the readmission sign. | title, contrasts output, contrasts-reading, interpret, sensitivity-reading |
| Q3 | Offers went to patients at higher risk (older, less ready, more needs), so the followers of each plan differ before the offer; the simple share also drops patients who left the plan, which depended on navigation and needs. The simple day-60 readmission difference is 0.0610 against a true 0.0024, and at day 30 it has the wrong sign. | association-heading, association-reading |
| Q4 | Consistency, no interference, sequential exchangeability (the recorded history holds every common cause of each offer, leaving the plan, and the events): none checkable. Overlap (every kind of patient had a real chance of following the plan and staying enrolled at each step): partly checkable. Also the offer and enrollment models must be right, because the outcome models are deliberately simple. | identify-reading, estimate-heading, assessment-reading, interpret |
| Q5 | The data cell (one row per patient in the stated layout; drop `truth` lines); the protocol fields; the column names, plans and horizons in the identify cell (`outcome=`, `censoring=`, `treatment`, `baseline`, `time_varying`); the learners in the estimate cell (and keep default cross-fitting for flexible learners); the list of characteristics to leave out in the sensitivity cell; the declared event model (intercepts, effects) in the generated-outcome cell. | data, protocol, identify, estimate, sensitivity, refute-generated (code comments) |
| Q6 | Not that navigation leaves the readmission rate among surviving patients unchanged (preventing deaths keeps more patients at risk; separating those paths needs another question); not readmission in a world without death; not other offer schedules; the breaking checks cannot detect a missing confounder; the leave-one-out moves are a comparison, not a bound; one simulated sample says nothing about general performance. | interpret, sensitivity-heading, refutation-heading |
| Q7 | "Why does treating death as ordinary dropout (censoring) answer a different question from the one this page answers?" Censoring at death treats each patient who died as if they would have stayed at risk of readmission, so it estimates readmission in a world where death is prevented, which the program cannot create and which needs extra assumptions (no unrecorded common cause of death and readmission, a defined intervention preventing death, an order of death and readmission within a period). This page asks about the real world, where a patient who dies cannot be readmitted. Because more patients die under never, the shortcut raises the never-plan risk most (0.2285 to 0.2879) and turns the increase 0.0223 into a decrease -0.0180. | failure-heading, failure-mode output, failure-reading and its Details dropdown (order of events, defined intervention) |

## Amendments after round 1

- Q5 adds the generated-outcome cell; Q7 cites the failure-reading Details dropdown (accuracy-1).
- Round 2 moved the "Try to break the result" section (refutation-heading through refute-limits)
  under "Go deeper" as an H3, to meet the 2,000-word main path. Every fate below that names those
  cells now refers to Go deeper.
- refute-checks no longer prints the registry scope sentences; refute-checks-reading states the
  scope (one event type, other learners, out-of-fold predictions) and the Details names the study.
- The always/never plans are called "schedules" on the page, to keep them apart from the health
  plan; the ledger keeps the old word.

## Amendments after round 2

- Q6 updated to the round-1 wording fix (accuracy-2).
- Round 3 moved "Why treating death as dropout answers a different question" after the sensitivity
  section, so the checks on the main result sit together (persona-2 structure note). Renamed
  "Set up the analysis" to "Describe the study and its assumptions" and "Check the fit" to "Check
  the weights behind the estimate".
- sensitivity-reading now says "each move also includes the change to the enrollment model"
  (accuracy-3 finding 1).
- association-reading "remaining groups are not comparable either" shortened to "which depended on
  navigation and needs".

Q7 is the baseline's question, set by (0b) before this thread started, so the author did not choose
it.

## Claim ledger

Fates: kept; simplified (where); moved to Details (dropdown in the named cell); moved to a linked
page; dropped (reason).

| old cell | claim | fate |
| --- | --- | --- |
| title | health plan, navigation at discharge and day 31, question about 60-day readmission | kept: title, plan |
| title | two 30-day periods; readmission ends time at risk; death competes; disenrollment is censoring | kept: plan |
| title | death is not missing data; disenrollment hides, does not prevent | kept: plan |
| title | time order W, A1, C1, (R1, D1), L2, A2, C2, (R2, D2); symbol table | simplified: plan graph names columns; data-reading gives column order; symbols dropped (R11) |
| title | counterfactual R_t^a, D_t^a definitions | simplified: plan defines the quantity in words (share readmitted under each plan had everyone stayed enrolled) |
| title | graph arrows: W confounds both offers; W affects hazards, C1, L2; A1 raises L2; L2 drives A2, C2, R2, D2; A1 and L2 change disenrollment; events end follow-up | simplified: plan graph ("each item can also affect readmission, death, and leaving the health plan") and the needs paragraph; arrow-level detail dropped (the simulation's arrows; no reading depends on which covariate enters which node) |
| title | no unmeasured common cause = sequential exchangeability + independent censoring; no data check | kept: plan graph "assumed absent" line, identify-reading, interpret |
| title | no interference | kept: identify-reading, interpret |
| title | L2 mediator of A1 and confounder of A2; one regression on both offers fails; sequential method adjusts for L2 at second decision only | kept: plan |
| title | effect modifiers; estimands average over them | dropped: no reading uses heterogeneity; the averaged quantity is defined in plan |
| plan | target population: adults discharged home, enrolled at discharge | kept: interpret; protocol output |
| plan | always/never plan rules | kept: plan |
| plan | hypothetical strategy for censoring; suits disenrollment | simplified: plan ("had every patient stayed in the plan"), protocol-reading |
| plan | estimands F_R, F_D, S and definitions | simplified: plan (cumulative incidence in words), contrasts-heading (event-free = one minus both) |
| plan | why report F_D and S: preventing deaths keeps patients at risk; total effect (Young et al.) | simplified: title, interpret; "total effect" term dropped (jargon), citation kept in failure-reading Details |
| plan | simpler estimands fail: naive followers share; death-as-censoring; discharge offer alone | simplified: association section; failure section; plan needs paragraph |
| plan | identification assumptions table with checkability | simplified: identify-reading |
| plan | sequential g-formula identifies each estimand | dropped: theory term; identify output prints it, reading says what the output lists |
| plan | "Why this method" table (LTMLE one regression per node; risk sets; cause-specific recursion with zero carried for death; targeting weights by follow and stay probability; in-sample with Donsker) | simplified: estimate-heading (works backward, correction step uses offer and enrollment models); risk-set and recursion detail dropped (method internals, technical entry linked from method-evidence); Donsker moved to Details as "simple parametric models fitted on all rows" (estimate-reading) |
| plan | outcome= takes one column per period, or a mapping per cause | simplified: identify-heading |
| plan | terms table (node, risk set, nuisance, targeting, influence curve) | simplified: each term defined where used or dropped |
| setup-heading | fits pass learners and seeds explicitly so rerun reproduces | kept |
| setup-reading | outputs from the printed version | kept |
| data-heading | synthetic law with a known answer; renames columns; prints truth | kept |
| data-reading | row 1 disenrolled so later NaN; row 4 readmitted so readmission_p2 carries 1, no day-31 offer | kept |
| data-reading | 451, 457, 253, 2839, 233 counts | kept except 233 (dropped: no reading uses period-2 disenrollment) |
| data-reading | truth table by plan at day 60 | simplified: data-reading quotes death 0.21 vs 0.07 and says readmission is nearly equal (numbers in print) |
| data-reading | navigation lowers the hazard of any event and raises the share that are readmissions; day-30 readmission falls, day-60 rises | simplified: data-reading gives the day-60 numbers; the mechanism sentence dropped for length (the callback still checks it); the day-30 fall is visible in the printed truth |
| data-reading | real program has no known values | kept: data-heading |
| association-heading | naive estimate is the event share among enrolled followers; assumes offers and disenrollment unrelated to risk | simplified: association-heading |
| association-reading | groups differ: age, readiness, needs means | kept (age, needs quoted; readiness in print) |
| association-reading | older age, lower readiness, more needs raise the hazard; offers go to higher-risk patients | kept |
| association-reading | naive vs population differences table | simplified: day-60 readmission 0.0610 vs 0.0024 quoted |
| association-reading | naive day-30 readmission has the wrong sign | kept |
| association-reading | naive share drops disenrolled, who are not a random subset | kept |
| protocol-heading | StudyProtocol records the design; adapts longitudinal_navigation_protocol | kept |
| protocol-reading | fingerprint 9b9cb1dda3683cf0; seven fields changed | simplified: ID mentioned in protocol-heading context and failure-reading; seven-field count dropped (callback still checks) |
| protocol-reading | intercurrent-event handling: death competing, disenrollment hypothetical censoring, no decision after event | kept |
| protocol-reading | protocol stores text only; design must match | simplified: protocol-heading ("does not change the estimate") |
| identify-heading | design places columns; outcome= mapping two causes; censoring=; time_varying places needs before day-31 offer; RegimeMean | kept |
| identify-reading | sequential g-formula; history at day-31 offer; first offer has no needs | simplified: identify-reading |
| identify-reading | required nuisances: outcome regressions and treatment-and-censoring mechanisms | kept in plain words |
| identify-reading | "remaining under observation" = independent censoring for enrollment | simplified: sequential exchangeability bullet covers leaving the plan; overlap covers staying enrolled |
| estimate-heading | settings table: outcome logistic last node, pseudo linear earlier node regressing a predicted probability | simplified: bullet list |
| estimate-heading | treatment and censoring logistic match the true models in this law | kept |
| estimate-heading | in-sample OK because Donsker; with misspecified outcome regressions SE can be conservative | simplified: estimate-heading ("suits simple models"); exact condition and conservative SE moved to Details (estimate-reading); for flexible learners keep default cross-fitting (code comment) |
| estimate-heading | outcome regressions misspecified (tanh, hazard times share); doubly robust; holds by construction; real analysis cannot verify | kept (simplified; tanh detail dropped) |
| estimate-reading | one row per plan, cause, horizon; pointwise 95% intervals | kept |
| estimate-reading | causes reported line; cross-fitting none line | dropped: restates settings |
| estimate-reading | g_bounds floor 0.01; nobody reached it | simplified: assessment-reading ("No patient's predicted chance fell to the 0.01 floor, which caps a weight at 100") |
| estimate-reading | 938 and 671 followers; max weights 14.5, 28.7 | kept (938, 671; 28.7 in assessment-reading) |
| estimate-reading | sparse warning: day-30 death under always, about 42 effective patients, few die early; Wald may under-cover; read as approximation | kept; Kish 42 in Details |
| estimate-reading | simultaneous bands printed; page reads pointwise; method evidence measures bands | simplified: Details (bands cover all eight at once, wider) |
| contrasts-heading | contrast applies delta method to joint influence curve; same patients, correlation | simplified: "standard errors that allow for shares from the same patients" |
| contrasts-heading | event-free = one minus both; not one minus one | kept |
| contrasts-reading | table of differences at day 30 and day 60 | simplified: per-100 print and reading |
| contrasts-reading | readmission intervals contain zero at both horizons; death and event-free exclude | kept |
| contrasts-reading | each of the ten intervals contains its population value; one draw is not coverage | kept ("Every interval contains the true value"); one-draw caveat stated once in interpret |
| failure-heading | shortcut codes death as censoring like one minus KM; cleverly refuses (different_estimand); manual recoding bypasses | kept (refusal code name dropped) |
| failure-heading | targets readmission risk in a world where death is prevented | kept |
| failure-heading | censoring at death treats the dead as at risk; more die under never so never-plan risk rises most | kept (failure-heading, failure-reading) |
| failure-heading | K_t = C_t(1 - D_t) | simplified: words in failure-heading and code comment |
| failure-heading | law defines no world without death; functional by quadrature from structural equations | simplified: "true value ... computed from the simulation's equations" |
| failure-reading | different fingerprints; three fields changed; only the protocol records the change | simplified: "Each result records its question through its study description's ID"; three-field count dropped |
| failure-reading | estimand table: competing 0.0223 (0.0181) target 0.0024; censoring -0.0180 (0.0210) target -0.0403; added assumptions | simplified: failure-reading and Details |
| failure-reading | shortcut reports reduction, competing analysis an increase; never 0.2285 to 0.2879; always 0.2508 to 0.2698 | kept (always numbers in print only) |
| failure-reading | shortcut CI (-0.0592, 0.0231) contains both targets; draw cannot tell apart | moved to Details |
| failure-reading | shortcut not doubly robust; K model misspecified; not consistent for its functional | moved to Details |
| failure-reading | do not read -0.0180 as direct effect; needs world where death prevented | simplified: "about a world where death is prevented, which the program cannot create" |
| failure-reading | order of death and readmission within a period: -0.0403 vs -0.0093; must be defended; no data check | moved to Details |
| failure-reading | no registered study covers this; Young et al. define both | moved to Details |
| assessment-heading | support report describes weights: followers, largest weight, bound | kept |
| assessment-reading | score-equation passed; support and nuisance completed; no attention | simplified |
| assessment-reading | 671 smallest group; max weight 28.7; effective 529; share_truncated 0 | kept |
| assessment-reading | epsilon largest -0.0679 | dropped: printed column removed under R12; the reader cannot act on it (callback still checks) |
| assessment-reading | converged on every row | kept in print |
| assessment-reading | ESS ratio 78.8% | kept |
| assessment-reading | numbers describe fitted models, not population; do not establish exchangeability, censoring, outcome models | simplified: "cannot show those models are right"; exchangeability limit stated in refutation-heading and interpret |
| refutation-heading | refutation changes data in known way; placebo null; noise must not move | kept |
| refutation-heading | tests code path and learners, say nothing about confounding | simplified: "None can detect a missing confounder" |
| refutation-heading | refute reads one estimate; cif level has no placebo null; contrast values not estimates; so RegimeContrast fit | simplified: refutation-heading ("named estimate ... `refute` needs"); cif-level reason dropped (library detail) |
| refute-fit-reading | both give 0.0223, SE 0.0181; new fit adds no estimate | kept |
| refute-checks-reading | 20 refits default; noise_nodes adds noise at every node | simplified: "adds a noise column" (noise_nodes detail dropped) |
| refute-checks-reading | placebo kernel: first-order Markov fitted to observed offers, masked by at-risk pattern | simplified: "random offers that mimic the real ones"; kernel detail dropped (validation reference covers it) |
| refute-checks-reading | placebo mean -0.0006 SD 0.0188, t -0.1327, p 0.8958 | simplified: mean quoted |
| refute-checks-reading | subset scatter ratio 1.1639 p 0.2754 | kept (1.16) |
| refute-checks-reading | random_common_cause 0.0223 to 0.0224, shift 0.0056 SE | simplified: "the noise barely moves the estimate"; statistic column read in refute-checks-reading |
| refute-checks-reading | bootstrap SD 0.0183 vs SE 0.0181 | kept |
| refute-checks-reading | none shows a defect at 20 draws; not a verdict | simplified: "all four behave as expected ... you judge the numbers" |
| refute-checks-reading | scope sentence: registry covers LTMLE survival GLM five folds n >= 1000; fit differs on outcome family competing, in-sample | simplified: "The study behind the placebo and subset checks used one event type, other learners, and out-of-fold predictions"; study named in Details |
| refute-checks-reading | bootstrap_stability has no registered study; random_common_cause no reference law | simplified: refute-checks-reading ("the other two checks have none") |
| refute-checks-reading | seed moves numbers; probe at 100 draws three seeds, ranges | moved to Details |
| refute-generated-reading | three generated-outcome tests replace events with declared hazard draws; keep covariates, offers, enrollment; know truth | moved to Go deeper (generated-heading) |
| refute-generated-reading | original event at a node becomes censoring at that node | kept for dummy_outcome and simulated_outcome: generated-heading ("The first two ... treat that event as the patient leaving follow-up"); plasmode draws new histories |
| refute-generated-reading | laws: dummy reads nothing; simulated reads baseline and offers; plasmode reads history drawn by frozen models | kept, plasmode corrected to the module docstring (resamples baseline rows; redraws needs, offers, enrollment from models fitted once) |
| refute-generated-reading | true values and means | kept (simulated quoted) |
| refute-generated-reading | declared laws are not the page's law | dropped: implied by "simulated events whose true difference we know" |
| refute-generated-reading | bias in SD units; band -0.2 to 0.2; 20 draws too wide; L1; calibrated at 400 | kept ("Below 400 refits `cleverly` states no verdict"; L1 token removed from print) |
| refute-generated-reading | simulated 0.355 outside band, interval covers 0; 400-draw 0.0400 | kept; 400-draw in Details |
| refute-generated-reading | probe at 400 draws, 40 s, intervals; plasmode passed; others no registry row | moved to Details |
| refute-limits | four checks do not apply: NCO refused on survival/competing; future-treatment needs covariate outside history; simulated_confounding no law; E-value/OVB no derivation (roadmap) | kept under Go deeper; roadmap row ids dropped, roadmap file linked (R14) |
| sensitivity-heading | no OVB for longitudinal fit; benchmark refits without one covariate; same data method plans protocol | kept |
| sensitivity-reading | move_in_se = move / SE | kept ("1.75 standard errors") |
| sensitivity-reading | every move positive; dropped covariate leaves offer and enrollment models; mixes confounding and censoring | kept (simplified): "each move also includes the change to the enrollment model" |
| sensitivity-reading | each covariate sends offers to higher-risk patients; omission makes navigation look worse | kept |
| sensitivity-reading | largest death move 0.0175 vs -0.1376 | kept |
| sensitivity-reading | readmission 0.0223, age move 0.0317, could change sign | kept (0.0540, 1.75 SE) |
| sensitivity-reading | benchmark not a bound; can be stronger or opposite | kept (sensitivity-heading) |
| method-evidence | registered studies table: competing-risk LTMLE another law; survival-curve this page's law merged; refuter calibration survival n=1000 five folds | kept (refuter study in refute-checks Details) |
| method-evidence | both studies supply mechanisms exactly; none fits offer and enrollment models from data | kept |
| method-evidence | review probe is not a registered study | simplified: "A simulation we ran for this page" wording |
| method-evidence | technical entry lists evidence and limits | kept |
| interpret | question restated; population; plan; had everyone stayed enrolled; pointwise intervals from influence curve | kept (influence curve in Details) |
| interpret | readmission 0.0223 (-0.0132, 0.0578) no change; rule out below/above | simplified: per-100 numbers |
| interpret | death -0.1376 fewer die; event-free 0.1153 more reach day 60 | kept (title, contrasts-reading, interpret) |
| interpret | read readmission with death; preventing deaths keeps patients at risk; near-zero total effect does not show hazard unchanged; separating paths needs another estimand | kept |
| interpret | refutation prints no verdict; none probes exchangeability | kept (refute-checks-reading, refutation-heading) |
| interpret | does not verify exchangeability, censoring, consistency, interference, models; point estimates rely on offer and enrollment models | kept |
| interpret | not a world without death; not other schedules; no coverage claim from one draw | kept |
| where-next | MSM projections summarize many schedules | kept |
