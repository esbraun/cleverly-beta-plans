# N6 model-based-over-time: answer key and claim ledger

## Q7

**Q7. Why does the page fit a second method (the blip model) instead of trusting the g-formula's
`supported` label?**

Answer: the `supported` label says only that a simulation study checks this kind of fit (method,
model types, three decisions); it does not say the models are right for these data. The section on
a wrong process model shows main-terms symptom models still read `supported` while all three
intervals miss. On real data no truth is printed, so the defence is a second method that rests on
different models (the blip model fits no symptom model; it relies on the offer models and linear
effects), whose agreement is reassuring and whose disagreement would flag a problem; plus
`check_model()` against LTMLE. Cells: `failure-reading`, `compare-reading` (and `snmm-heading`).

## Quiz answers

- Q1. Two questions about three navigation offers (discharge, day 10, day 20): the mean day-30
  recovery score if all patients got all three offers against none; and how much each single offer
  adds (by living situation). Cells: `title`, `plan`.
- Q2. All three offers raise the mean score by about 10.66 points (95% CI 9.51 to 11.82), from
  49.37 to 60.03 on a 0 to 100 scale; the discharge offer adds about 13.39 points for patients who
  live alone and 2.00 for others; later offers 2 to 4 each. Cells: `title`, `gformula-plans-reading`,
  `snmm-reading`.
- Q3. Offered patients differ: more live alone, higher discharge risk, more day-10 symptoms (the
  navigators offer to those patients), and these lower the score under any plan; the simple
  difference is -1.83 against a true 11.22. Also: a single regression holding the symptom flags
  fixed would cut off the part of the effect that works through preventing symptoms. Cells:
  `association-reading`, `plan`.
- Q4. No hidden confounding at each decision (cannot be checked), each offer is the declared
  contact (cannot), no interference (cannot), overlap (partly checked by the weights); plus each
  method's models: the g-formula needs every symptom and score model right, the blip model the offer
  models and effects linear in living alone (partly checked by the method agreement and
  `check_model`). Cells: `identify-reading`, `interpret`.
- Q5. The column names in `make_recovery_score` replacement (load your table), the
  `LongitudinalTreatment` columns, the plans, the learners, `blip_features`, `q_bounds` for the
  score's range, and the covariates dropped in the sensitivity cell. Cells: `data`, `identify`,
  `gformula`, `snmm`, `compare`, `sensitivity`.
- Q6. Not a general property of either method (one simulated draw); not that a `supported` label
  means the models are right; not that the comparison of dropped covariates is a bound; not that the
  blip model's effects hold if the effect depends on symptoms; nothing about real patients or cost.
  Cells: `failure-reading`, `sensitivity-reading`, `interpret`, `snmm-heading`.
- Q7. Above.

## Claim ledger

New page: every claim is new. Fate "kept" for all; source for each.

| cell | claim | source |
| --- | --- | --- |
| title | estimates 10.66 (9.51 to 11.82), 49.37, 60.03; 13.39 and 2.00; later 2 to 4 | `gformula-plans`, `snmm` outputs |
| title | wrong models report 12.32 and miss; truth 11.22 | `failure-mode` output |
| plan | symptom flag lowers score and is changed by earlier offer; one regression holding flags fixed cuts off part of the effect | generator law (`recovery.py`); standard time-varying confounding argument (Robins 1986), as in weekly-outcomes |
| plan Details | each arrow | `recovery.py` coefficients |
| data-reading | 0.624 vs 0.132 offered at discharge | `data` output |
| association-reading | -1.83 vs 11.22; 0.754 vs 0.110; 0.638 vs 0.389; more day-10 symptoms | `association` output |
| protocol-reading | follow-up starts at discharge before first offer; death scored 0; nobody dies | `recovery_score_protocol()`; generator docstring |
| identify-reading | adjustment sets; conditions; methods table lists parametric_gformula, not snmm | `identify` output |
| gformula-heading | the g-formula's simulation steps; every model must be right | `docs/user-guide/longitudinal.md` "Simulate the parametric g-formula"; `parametric-gformula.md` |
| gformula-reading | followers 812 and 495; note on correct specification | `gformula` output |
| gformula-plans-reading | all three cover; contrast with joint uncertainty; supported, G29.g2_g5 | output; callback |
| gformula-plans-reading | Monte Carlo share 2.7/1.2/0.5%, included in the interval; common random numbers make the difference's share smallest; warning above 10% | output; `longitudinal.md:933-937`; `parametric-gformula.md` "The random numbers" |
| gformula Details | 373/381/377 of 400; shares at most 3.0% and 0.7% | `sweep.log` |
| failure-heading | the default covariate model is main-terms logistic | `ParametricGFormulaMethod` docstring ("None is a main-terms GLM") |
| failure-reading | all three miss; supported anyway; label reads the configuration | output; `_support_rows.py` G29 rows (learner class, not settings) |
| failure Details | always misses on 400/400; gain holds on 71/400; 2.26 overstatement | `sweep.log` |
| snmm-heading | blip definition; fits offer and score models, none of the flags; cross-fitting; linear-in-features condition | `structural-dynamic-effects.md` "The model", "The estimating equation"; `snmm` signature |
| snmm-reading | 2.00, 13.39, 2.15, 3.84, 2.10; four of five cover; day-10 alone misses 4.8; supported | output; callback |
| snmm Details | 373 to 384 of 400; mean error within 0.05 | `sweep.log` |
| compare-reading | levels agree within 0.3; different models; check refits LTMLE on same rows and folds; needs q_bounds; 10.80 vs 10.41, p 0.29; small p means model fails, large does not confirm; check experimental | output; `StructuralNestedMeanResult.check_model` docstring; `longitudinal.md` "Estimate structural blips" |
| compare Details | p below 0.05 on 23 of 400 | `sweep.log` |
| assessment-reading | nothing needs attention; always at time 3: 495, 63.48, 206.5 | `assessment` output |
| refute | placebo t 1.065, rcc 10.822 vs 10.824, rho 1.028, descriptive | `refute` output |
| sensitivity | no longitudinal bound (F16); drop-covariate moves -6.26, -6.57, -7.36, -10.83; not a bound | `assessment` "Not run" rows; output; `example-notebooks.md` sensitivity table (longitudinal row) |
| interpret | conclusion and conditions | the above |
| method-evidence | study coverage and gaps | `method-evidence/parametric-gformula.md` (G2, 2,000 to 8,000, pygformula fixtures, point estimate only); `method-evidence/structural-nested-mean.md` (S3, phi = 1, n = 2,000, EconML pending) |
