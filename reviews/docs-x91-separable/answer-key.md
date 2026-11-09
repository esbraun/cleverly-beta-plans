# Answer key: docs/examples/separable-effects.ipynb

Tutorial T1 of `DOCS-X90-X91-plan.md` section 4. Branch `claude/project-thread-1nxiuy` of
cleverly-tmle. The page is new, so the claim ledger lists the page's own claims (fate: new) rather
than claims of an earlier version.

## Q7

Q7 (replaced after the accuracy reviewer rejected the first draft as a copy of Q2). No patient got
the supplement. How does the page estimate that plan anyway, and what must be true for that to
work?

Answer: it combines the readmission chance of high-dose patients still alive with the death chance
of no-pill patients, so it reads both groups (2,150 patients in the last month). It needs three
things the data cannot check: the two parts can be given apart; the fluid part changes death only
through readmission and the potassium part changes readmission only through death; and no
unrecorded factor affects both events. Cells: `plan`, `estimate-heading`, `estimate-reading`,
`identify-reading`.

## Q1 to Q6

Q1. Decision or question: for adults sent home after a heart-failure admission, how the high dose of
the water pill rather than no pill changes the risk of readmission and of death before readmission
by day 90, and how much of the readmission drop would remain if a potassium supplement blocked the
pill's potassium part. Cells: `title`, `plan`.

Q2. Answer: had every patient stayed in follow-up, the high dose changes readmission by -18.6 per
100 patients (95% CI -21.6 to -15.5) and death before readmission by +23.4 per 100 (20.7 to 26.2).
The fluid part alone gives -13.6 per 100 (-16.8 to -10.3); the other -5.0 is patients who died
first. Cells: `title`, `effects-reading`, `interpret`.

Q3. Simple comparison: doctors gave the high dose to patients with more prior admissions (who are
readmitted more) and less often to older patients, so the simple difference -0.1358 falls short of
the true -0.1770; the simple shares also count patients who left follow-up as having neither event;
and no simple comparison can estimate the supplement plan, which no patient got. Cells:
`association`, `association-reading`.

Q4. Conditions: age and prior admissions hold every common cause of the dose, of leaving follow-up
and of either event; every kind of patient had a chance of each compared dose and of staying in
follow-up (overlap); a well-defined treatment and no interference (printed). For the supplement
plan: the two parts can be given apart; the fluid part changes death only through readmission and
the potassium part changes readmission only through death; no unrecorded factor raises both events.
The data cannot check any of these; the weight check partly probes overlap. Cells: `identify`,
`identify-reading`, `title`, `assessment-reading`.

Q5. Lines to change: the `make_heart_failure` call (load one row per patient with the baseline
columns, dose, day and event code) and every line marked "simulation only"; `heart_failure_protocol`
(build `StudyProtocol`); the `TimeToEvent` column names, `grid=` and `causes=`; the plans and the
`Separable` arms; the learners, and `cross_fitting` with flexible learners; the confounders left out
in the sensitivity loop. Cells: `data`, `protocol`, `identify`, `estimate`, `sensitivity`.

Q6. Do not conclude: that -18.6 is the pill's benefit on readmission; that the supplement plan's
answer holds unless the supplement blocks the potassium part and nothing else (needs outside
evidence such as a trial); that the result is free of a missing confounder (the estimates lean on
prior admissions); that the risks are risks had death been prevented; that one simulated sample
shows the method works in general; that -13.6 holds whatever order is chosen within a month (the readmission-first order gives
-16.5). Cells:
`effects-reading`, `interpret`, `sensitivity-reading`, `order-reading`, `where-next`.

## Claim ledger

Every claim is new. Each numeric claim is pinned by
`tests/unit/tutorial_semantics/separable_effects.py`.

| cell | claim | fate | evidence |
| --- | --- | --- | --- |
| title | high dose vs no pill: readmission -18.6 (-21.6, -15.5), death +23.4 (20.7, 26.2) per 100 | new | `effects` output; `_check_effects` |
| title | fluid part -13.6 (-16.8, -10.3); the other -5.0 from patients who died first | new | `effects` output |
| title | the estimates rest on uncheckable conditions: no hidden confounding of dose and events; isolation of each part; the supplement blocks only the potassium part; no unrecorded factor affects both events | new (fixed after accuracy review) | Stensrud et al. 2022; technical reference "Separable effects" |
| title | true changes -17.7, +23.1, -13.1 and each interval contains its value | new | `heart_failure_truth`; `covers` in `_check_effects` |
| plan | competing events; the estimand is each event's first-event risk by day 90 under three plans | new | `TimeToEvent(causes=)`, cif rows |
| plan | dose given more with prior admissions, less at 75+; both change each event | new | `src/cleverly/datasets/heart_failure.py` law; `association` output |
| plan | the absent arrows let the supplement plan combine the high-dose readmission hazard with the no-pill death hazard | new | identification (8) of Stensrud et al. 2022 |
| data-reading | `day` is the event day, or the last check that found neither | new | `_check_data` |
| association-reading | simple readmission difference -0.1358 short of true -0.1770 | new | `_check_association` |
| association-reading | simple shares count those who left as neither | new | `pd.crosstab` on recorded events |
| protocol-heading | the protocol does not change the estimate | new | `StudyProtocol` is recorded only |
| identify-reading | the supplement plan adds three conditions; data cannot check them | new | technical reference "Separable effects" |
| estimate-heading | `survival_model="hazard"` and one-step targeting are what a separable plan requires | new | refusals in `src/cleverly/longitudinal` separable path |
| estimate-heading | `CrossFitting(enabled=False)` suits simple models | new | G49.in_sample is in-sample |
| estimate-reading | high dose readmission 0.1935, no pill 0.3792; `t=3` is day 90; p-values test zero | new | `estimate` output; `_check_fit` |
| estimate-reading | the supplement plan's 2,150 = high-dose plus no-pill patients | new | `_check_fit` |
| estimate-reading | the bands are marked experimental | dropped: the output note [1] says it | `estimate` output note [1] |
| effects-reading | potassium part -5.0 (-5.8, -4.1) is patients who died first | new | `_check_effects` |
| effects-reading | death: potassium part +22.5 of +23.4; fluid part +1.0 because patients avoiding readmission stay at risk of death | new | `_check_effects`; `_day90(2,0)` death above `_day90(0,0)` |
| effects-reading | every estimate reads supported: a simulation study checks this fit | new | support row G49.in_sample |
| assessment-heading | weights are one over the predicted chance of following the plan and staying, times, for the supplement plan, the ratio of event-free chance under the plan to that on the patient's own dose | new (fixed after accuracy review) | `src/cleverly/longitudinal/separable.py` weight; longitudinal-tmle.md "Influence curve" |
| assessment-reading | score equations passed; max weight 15.2; at least 80.3%; nothing truncated | new | `_check_assessment` |
| assessment-reading | a clean check does not prove overlap or correct models | new | identify output note [1] |
| refutation-heading | none of the checks can detect a missing confounder or a broken separable condition | new | refutation design |
| refute-reading | placebo -0.0020; scatter ratio 0.91, 0.7 to 1.3 typical over 20 refits; verdict descriptive | new | `check_refits` |
| refute-reading | outcome-swap checks do not run on a supplement plan | new | dummy_outcome and plasmode refuse separable fits |
| sensitivity-heading | the E-value covers the whole medicine, not the fluid part | new | evalue refuses non-static arms; `_check_evalue` |
| evalue-reading | RR 0.510; E-value 3.33; limit 2.88; assumes the factor does not change censoring; limit descriptive | new | `evalue` output; `_check_evalue` |
| evalue-reading | simulated confounding refuses because its confounder raises both events | new | CapabilityError "common cause of both events" |
| sensitivity-reading | leaving out prior_admissions moves the fluid part -0.1359 to -0.0814 (3.3 SE), whole 3.1 SE; older under 0.5 SE | new | `_check_sensitivity` |
| interpret | population, conditions, and the supplement claim needs outside evidence | new | protocol; Stensrud et al. 2022 |
| method-evidence | the separable-effects study checks this fit at 16,000 with a binary covariate and saturated models; no external comparator found | new | `docs/technical-reference/method-evidence/separable-effects.md` |
| order-reading | death-first -13.6 (true -13.1), readmission-first -16.5 (the other order's formula value -15.8); the simulated clinic counts deaths first; with real data the order is a choice the data cannot settle; order matters on a coarse grid | new (fixed after accuracy review) | `_check_order`; `heart_failure_truth` docstring |
| where-next | longitudinal-survival follows a treatment offered at two points with death competing and also shows readmission had death been prevented; discharge-to-readmission has no competing event | new (fixed after accuracy review) | those notebooks' `title`, `plan`, `failure-heading` cells |
| title, interpret | had every patient stayed in follow-up | new | censoring handled as hypothetical; protocol |
| interpret | -13.6 counts a death first within a month | new | `Separable(first="death")` |
| plan (moved from estimate-heading) | high-dose survivors show the readmission chance under the fluid part (no potassium path to readmission); no-pill patients show the death chance with potassium level (no fluid path to death) | new | identification (8); longitudinal-tmle.md "Separable effects" |
| estimate-reading | the bands are experimental because no simulation study checks them | dropped: the output note [1] says it | `estimate` output note [1] |
| assessment-reading | the 0.01 floor does not cap the supplement plan's extra weight factor; no predicted chance hit the floor | new | longitudinal-tmle.md "Influence curve"; `share_truncated` 0 |
| refutation-heading | placebo draws doses at random in the observed proportions; subset spread compared with the SE for 70% samples | new | `validation/_markov_placebo.py`; writing-for-readers library words |
| identify-reading | only a trial that gave the two parts apart could test the supplement's conditions | new | Stensrud et al. 2022 |
| effects-reading | reading -18.6 as the benefit counts deaths as a benefit | new | potassium-part row of `effects` |
| refute code comment | the SparseInfluenceWarning comes from the death contrast; two placebo refits stop short of target | new | probe of warning sources during authoring |

Dropped during the word-budget trim, both redundant: data-reading "The supplement row of the true
risks describes a world the data never show" (the data-heading and plan cells say it), and
protocol-reading "The third version line says what the supplement plan must mean in practice"
(the printed protocol shows it).
| title | as given, the high dose costs more deaths (+23.4) than the readmissions it saves (-18.6) | new | `effects` output |
| title | the other within-month order gives -16.5 | new | `order` output |
| estimate-heading | right dose and follow-up models can offset an error in one of the two hazard models | new | longitudinal-tmle.md "Robustness" |
| estimate-reading | `followed` counts patients matching the plan, event-free and in follow-up in the last month | new | `n_followed` in the support report |
| data-reading | standard-dose patients help fit the models though no plan uses that dose | new | pooled hazard and dose models |

Also dropped during trims, as redundant: sensitivity-reading "A missing factor can be stronger than
either, or push the other way" (the sentence before says a confounder as strong could move the
estimates as far); evalue-reading "Leaving out each recorded characteristic in turn shows how much
each one carries" (the next cell's code comment says it).
