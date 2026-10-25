# N6 model-based-over-time: answer key and claim ledger

## Q7

Revised after the accuracy reviewer's key review (the first Q7 was answered word for word by one
sentence of `failure-reading`).

**Q7. Suppose you had only the g-formula with simple symptom models and the blip model, and no
truth printed. What in the outputs would have warned you that one of them was off, and what kind of
error would the agreement of two methods not catch?**

Answer: the simple-model g-formula gives 12.32 for the gain (62.38 for `always`), the blip model
10.82 (60.29); a gap of about 1.5 to 2 points, against the 0.3 between the right g-formula and the
blip model, and the `supported` label gives no warning. The two methods lean on different models
(symptom and score models against offer models and linear effects), so a gap flags that one is
off. Agreement cannot catch a missing confounder shared by both: dropping a recorded confounder
moves both methods the same way (-6.26 and -6.57 standard errors without the discharge risk). Cells:
`failure-mode`, `failure-reading`, `compare`, `compare-reading`, `sensitivity-reading`.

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
- Q5. Replace the `make_recovery_score` line with your own table; the column names, the
  `LongitudinalTreatment` columns, the plans, the learners, `blip_features`, `RECOVERY_BOUNDS`/`q_bounds` for
  the score's range, and the covariates dropped in the sensitivity cell. Cells: `data`, `identify`,
  `gformula`, `snmm`, `compare`, `sensitivity`.
- Q6. Not a general property of either method (one simulated draw); not that a `supported` label
  means the models are right; not that the comparison of dropped covariates is a bound; not that the
  blip model's effects hold if the effect depends on symptoms; nothing about real patients; not that the program's gain is the same for
  every patient (it is mostly the discharge offer among patients who live alone).
  Cells: `failure-reading`, `sensitivity-reading`, `interpret`, `snmm-heading`.
- Q7. Above.

## Claim ledger

New page: every claim is new. Fate "kept" for all; source for each.

| cell | claim | source |
| --- | --- | --- |
| title | estimates 10.66 (9.51 to 11.82), 49.37, 60.03; 13.39 and 2.00; later 2 to 4 | `gformula-plans`, `snmm` outputs |
| title | wrong models report 12.32 and miss; truth 11.22 | `failure-mode` output |
| title | the g-formula models symptoms and score; the blip model models the offers and a simple effect form (corrected from "both methods model symptoms", key review) | `snmm` signature; `structural-dynamic-effects.md` |
| plan | symptom flag lowers score and is changed by earlier offer; one regression holding flags fixed cuts off part of the effect | generator law (`recovery.py`); standard time-varying confounding argument (Robins 1986), as in weekly-outcomes |
| plan | lives alone causes both symptom flags (arrow added, key review) | `recovery.py` `s1_alone`, `s2_alone` |
| plan Details | each arrow; discharge offer lowers day-10 symptoms only among patients who live alone; day-10 offer a little for all, much more for them | `recovery.py` coefficients (`_symptoms_day10` has no offer main term) |
| data-reading | 0.624 vs 0.132 offered at discharge | `data` output |
| association-reading | -1.83 vs 11.22; 0.754 vs 0.110; 0.638 vs 0.389; more day-10 symptoms | `association` output |
| protocol-reading | follow-up starts at discharge before first offer; death scored 0; nobody dies | `recovery_score_protocol()`; generator docstring |
| identify-reading | adjustment sets; conditions; methods table lists parametric_gformula, not snmm | `identify` output |
| gformula-heading | the g-formula's simulation steps; every model must be right | `docs/user-guide/longitudinal.md` "Simulate the parametric g-formula"; `parametric-gformula.md` |
| gformula-reading | followers 812 and 495; note on correct specification | `gformula` output |
| gformula-plans-reading | all three cover; contrast with joint uncertainty; supported, G29.g2_g5 (now points to "How we know the method works", not the sweep Details) | output; callback |
| gformula-plans-reading | Monte Carlo share 2.7/1.2/0.5%, included in the interval; common random numbers make the difference's share smallest; warning above 10% | output; `longitudinal.md:933-937`; `parametric-gformula.md` "The random numbers" |
| gformula Details | 373/381/377 of 400; shares at most 3.0% and 0.7% | `sweep.log` |
| failure-heading | the default covariate model is main-terms logistic | `ParametricGFormulaMethod` docstring ("None is a main-terms GLM") |
| failure-reading | all three miss; supported anyway; label reads the configuration | output; `_support_rows.py` G29 rows (learner class, not settings) |
| failure Details | always misses on 400/400; gain holds on 71/400; 2.26 overstatement | `sweep.log` |
| snmm-heading | blip definition; fits offer and score models, none of the flags; cross-fitting; conditions: offer models right and linear-in-features (offer-model condition added, key review) | `structural-dynamic-effects.md` "The model", "The estimating equation"; `snmm` signature |
| snmm-reading | 2.00, 13.39, 2.15, 3.84, 2.10; four of five cover; day-10 alone misses 4.8; supported | output; callback |
| snmm Details | 373 to 384 of 400; mean error within 0.05 | `sweep.log` |
| compare-reading | levels agree within 0.3; different models; check fits LTMLE on same rows and folds and refits both on four more fold splits, averaging (10.80 against the single fit's 10.82); the simple-model g-formula sits 12.32 against 10.82; needs q_bounds; 10.80 vs 10.41, p 0.29; small p means model fails, large does not confirm; check experimental (printed) | output; `StructuralNestedMeanResult.check_model` docstring; `longitudinal.md` "Estimate structural blips" |
| compare Details | p below 0.05 on 23 of 400 | `sweep.log` |
| assessment-reading | nothing needs attention; always at time 3: 495, 63.48, 206.5 ("enough for the models here" dropped: no evidence, key review) | `assessment` output |
| refute | placebo t 1.065, rcc 10.822 vs 10.824, rho 1.028, descriptive | `refute` output |
| sensitivity | no longitudinal bound (F16); drop-covariate moves -6.26, -6.57, -7.36, -10.83; not a bound | `assessment` "Not run" rows; output; `example-notebooks.md` sensitivity table (longitudinal row) |
| interpret | more than half of the gain from the discharge offer, most among patients who live alone (43% = 0.35 × 13.39 / 10.8; corrected from "most of the gain", key review) | `snmm` output; ATE = sum of mean blips |
| interpret | intervals cover sampling and, for the g-formula, simulation noise; conditions | `gformula-plans-reading`; the above |
| method-evidence | study coverage and gaps | `method-evidence/parametric-gformula.md` (G2, 2,000 to 8,000, pygformula fixtures, point estimate only); `method-evidence/structural-nested-mean.md` (S3, phi = 1, n = 2,000, ten folds; law H has a baseline feature; EconML 0.17.0 `DynamicDML` 21 paired verdicts, lines 10-13; corrected from "EconML pending", key review) |
