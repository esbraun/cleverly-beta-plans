# twins-causal-inference: claim ledger

Main-path words: 2,189 before (measured; the brief quoted 2,155), 1,974 after (budget 2,000).
No code cell moved; markdown only.

| cell | claim (short) | fate |
| --- | --- | --- |
| title | real records, no known true effect to check against | dropped (repeats Go deeper "How we know the method works": "These are real data, so no true answer is known") |
| title | causal only if the 18 facts include every common cause; data cannot check | reworded ("Smoking was not assigned" repeats the first paragraph's "Nobody assigned smoking") |
| title | sensitivity: as strong as birth order/alcohol leaves a clear loss; twice could reach no loss | kept |
| title | interval may be a little narrow; only two-live-birth pregnancies, no effect on fetal death | kept |
| plan | each row is one twin pair | kept |
| plan | outcome is the mean of the two birth weights | dropped (stated in the graph legend, `Y = birth_weight_g, the mean of the two recorded weights`) |
| plan | adjusts for every item of C, assuming nothing unrecorded does the same | kept |
| plan | not adjusted for gestational age or prenatal care because smoking can change both | reworded (the mechanism, smoking shortens pregnancies, stays in "Why not adjust for gestational age?") |
| protocol-heading | protocol is optional and does not change the estimate | kept |
| protocol-heading | each result stores the protocol ID (`protocol_fingerprint`) | dropped (not a claim the reader needs on this page) |
| protocol-reading | "no smoking" means no tobacco at any time, never smoked or quit before | kept |
| protocol-reading | records hold only two-live-birth pregnancies | dropped (repeats At a glance and the next sentence's condition) |
| protocol-reading | source dropped pairs with equal weights | reworded |
| protocol-reading | causal only if smoking does not change the chance of two live births with unequal weights | kept |
| identify-reading | estimate predicts each smoking pair's weight with/without smoking using two models | dropped (repeats the fit-heading description of the outcome and treatment models) |
| identify-reading | no hidden confounding is the main assumption; overlap partly checkable; consistency; no interference | kept |
| att-fit-reading | -173.27 g and its 95% interval; Note [1] paragraph | kept (untouched) |
| att-fit-reading | the fit expands each categorical covariate on the `Adjusted for` line into indicator columns | reworded ("one per category apart from a reference" dropped as a detail the reader does not need) |
| att-fit-reading | observed vs counterfactual means; background explains 22 g; large-sample validity | kept |
| association-reading | crude gap, marital status and education confound, birth order works the other way | kept |
| association-reading | a fair comparison compares mothers with the same background | dropped (repeats the plan cell's adjustment paragraph) |
| gestation-heading | gestational age predicts weight; smoking shortens pregnancies so adjusting removes the effect through it | reworded |
| gestation-heading | within-week comparison sets smokers against troubled non-smokers (Hernández-Díaz et al. 2006) | kept (citation kept, wrapper words cut) |
| gestation-heading | the table compares mean weights by week, not effects | dropped (the reading's "The reversal does not show that smoking helps early twins" and "A fit within weeks would estimate neither..." carry it) |
| assessment-heading | calibration slope meaning; limits 0.025 and 0.975; checks cannot detect a missing confounder | kept |
| assessment-heading | overlap check asks whether each smoking mother has non-smoking counterparts | dropped (overlap defined in identify-reading) |
| assessment-reading | two checks need attention: `nuisance_models` (slope), `support` (overlap) | reworded (each name now beside its check) |
| assessment-reading | slope 1.07 suggests a richer learner; estimate carries that caveat | reworded |
| assessment-reading | correction step solved its equations, which the standard error needs | reworded |
| assessment-reading | R², overlap numbers | kept |
| overlap-reading | treatment model is the blend of logistic regression and boosted trees | dropped (repeats the fit-heading bullet on `SuperLearner`) |
| overlap-reading | smoking mothers continue where non-smoking thin out, as the overlap check flagged | reworded |
| overlap-reading | the model sees only recorded facts, cannot show pairs an unrecorded factor sets apart | dropped (repeats assessment-heading "they cannot detect a missing confounder") |
| refute-heading | none of these checks can detect a missing confounder | dropped (repeats assessment-heading's caveat; the sensitivity section addresses it) |
| refute-heading | 20 refits each, about 40 minutes | kept |
| sensitivity-heading | cf_y and cf_d definitions; benchmark refits | kept |
| sensitivity-heading | "Details gives its exact scale" | dropped (pointer, not a claim; the Details block remains) |
| sensitivity-reading | figure axes: cf_d across, cf_y up | reworded |
| sensitivity-reading | alcohol far more common among smokers, explains almost none of birth weight | dropped (the benchmark numbers and "strongest on the smoking side" say this) |
| sensitivity-reading | robustness value, benchmarks, bound, tipping strength, modest margin | kept |
| interpret | no tobacco at any time; a mother who quit partway counts as a smoker | reworded |
| interpret | all other conclusions and conditions | kept |
