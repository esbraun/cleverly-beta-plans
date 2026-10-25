# X68 N4: answer key, claim ledger and label probe for schedules-and-intensity.ipynb

Branch: cleverly-tmle `claude/project-thread-n3dxu8` (from main 20603e72; not yet committed at
round 1). Reader's view: `schedules-and-intensity.reader.md` beside this file, regenerated each
round. Mechanical report: `schedules-and-intensity.report.md`.

Word budget: 2,600 (`--budget 2600`). The page carries two analyses (an odds tilt over three
schedules, and a joint raise of two doses with its failure mode), the same reason the guide gives
for `interventions`, `sequential-offers` and `sequential-pricing`. Round 1: 2,561 words.

## Label probe (plan rule 3.2)

Every fit ran on the page's own laws (`make_contact_schedules(n=3000, seed=24)`,
`make_navigation_doses(n=3000, seed=23)`), with the page's learners. Scratch probes and the
committed sweep (`reviews/notebook-review/probes/schedules-and-intensity/` in cleverly-tmle) record
them, and the callback asserts every label the page shows.

| part | fit | label | row |
| --- | --- | --- | --- |
| odds tilt, main | TMLE, `Incremental` over three schedules, linear outcome, multinomial logistic treatment model, in sample, `Targeting(q_bounds=(0, 1))` | supported | T35.in_sample |
| odds tilt, not shown | the same, five folds | supported | T35.cross_fitted |
| odds tilt, not shown | the same without `q_bounds`, in sample | experimental (nearest T36, differing on family) | |
| odds tilt, not shown | a binary top-box outcome | experimental | |
| simultaneous bands of the tilt summary | | experimental (the summary's own note [1]) | |
| dose raises, main | TMLE, `JointPolicy` over two continuous doses, `ratio="classifier"` with a logistic classifier, binary outcome, in sample | supported | T33.classifier |
| dose raises, not shown | the same with a continuous outcome | experimental (nearest T33.classifier, differing on outcome) | |
| failure mode | `result.contrast(both - hours - minutes)` | experimental ("Row T33.classifier licenses no derived estimate") | |

Deviations from plan 2.4, with reasons:

- **New law for part 1, not `make_multi_arm`.** T35 needs a declared outcome range on an in-sample
  continuous fit, so the score must be bounded. `make_multi_arm`'s outcome is unbounded Gaussian. The
  new `make_contact_schedules` draws a Beta score on (0, 1) with a logistic three-level schedule,
  and higher discharge risk raises the chance of the intensive schedules and lowers the score, so
  the naive answer understates the truth three to six times. Exact truths by Gauss-Hermite
  quadrature, checked by Monte Carlo and two mutation controls (`tests/unit/test_datasets_schedules.py`).
- **New law for part 2.** `make_navigation_doses`: two normal doses whose means rise with risk, a
  logistic success law with a positive dose interaction (0.35 h m), and caps at 7 hours and 70
  minutes. Caps sit high enough that the capped fraction (1.6%) stays below the 5% support warning.
- **Support check.** The plan asked the thread to confirm a joint-policy support check. The page
  uses `result.diagnostics.support()` (moved, capped fraction, mean and max ratio, effective
  sample size), and `result.assess()` reports no attention. `min_density` is None on the
  classifier route, so the page does not print it.

## Sensitivity choice (plan rule 3.1, `example-notebooks.md` table)

- The omitted-variable bound refuses both fits: the `ipsi` axis (the tilt reads the treatment
  mechanism) and a continuous-dose shift. The page says so in one sentence.
- `simulated_confounding()` runs on both. The tilt fit declares `q_bounds`, so only a
  treatment-only grid applies (`ConfounderStrengthGrid(treatment=(0, 0.1), outcome=(0,))`, with
  `arm_pair=("high", "low")`). For the doses the per-component grid adds 0.1 U hours and 1.0 U
  minutes (a tenth of each conditional SD) with no outcome strength, matching the
  `interventions` page. The reading says these cells measure recording error, not confounding,
  as the table requires. A probe with a binary outcome strength (0.5) moved the dose estimate by
  11 SE even with no treatment strength: on a binary outcome the outcome axis flips outcomes, so
  it attenuates the effect rather than confounding it, and it would mislead this reader.
- Refutation (placebo, random common cause, subset) runs on both.

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | Two policy questions for a transition program: (a) how much would the average 30-day transition score change if each patient's odds of the more intensive contact schedules were doubled (medium and high, or high only) while the team keeps choosing, compared with current practice; (b) how much would the share of successful transitions change if every patient got 0.5 more navigator hours and 5 more pharmacist minutes (each up to a limit), alone or together, compared with current practice. | title, plan, dose-heading |
| Q2 | Doubling the high odds: +0.021 on the 0-to-1 score (95% CI 0.019 to 0.023); medium and high doubled: +0.015 (0.013 to 0.016). Both raises: +7.5 percentage points of successful transitions (6.2 to 8.7); navigator alone +0.028, pharmacist alone +0.029. Intervals cover sampling variation only. | title, estimate-reading, dose-estimate-reading, interpret |
| Q3 | The team gives more intensive schedules and larger doses to higher-risk patients, who do worse, so raw comparisons mix the treatment's benefit with risk: +0.0050 and +0.0036 against true +0.0147 and +0.0208 for the tilts; +0.0049 against true +0.0731 for both raises. | association-reading, dose-association-reading, title |
| Q4 | Judgment only: consistency (same contacts and doses mean the same for everyone), no interference, no unmeasured confounding (the characteristics capture what drove the team's choices; no bound applies to either fit). The tilt needs no positivity, but it needs a correct treatment model, and its interval also needs the outcome model not to be badly wrong (Details). The raises need the raised doses to be ones similar patients get (positivity for the assigned dose, helped by the limits), a fixed rule, a raise invertible on each piece, and the weights or the outcome model close to right. Recording errors matter (a high-low swap in the top 10% tail moves the tilt 4.6 SE); credit this as "recording errors matter" only. | identify-reading, estimate-reading Details, dose-identify-reading, sensitivity-reading, interpret |
| Q5 | The data lines (`make_contact_schedules`, `make_navigation_doses`, drop `truth` and `dose_truth`), the `TILTS` labels and factors, the outcome, treatment and covariate names in `PointTreatment`, the protocol fields, the learners, `q_bounds` for the score's known range, the dose columns, raise sizes and caps in `Shift`. | data, protocol, identify, estimate, dose-data, dose-identify, dose-estimate |
| Q6 | Not the effect of putting everyone on the high schedule; not the effect of doses beyond the observed range or the limits; not that the two raises can be added up; not a bound on a missing confounder; refutation gives no pass or fail; one simulated sample does not show the method works in general; the difference estimate is experimental. | interpret, failure-reading, sensitivity-reading, refutation-reading |
| Q7 | "Why does the page estimate the two raises together rather than estimating each raise and adding the effects, and how far can you trust the extra part?" Answer: the two services help each other (in the simulated law, more navigator time helps more with more pharmacist time). Added up, the single raises give +0.0573; together +0.0747; the difference +0.0175 (0.0135 to 0.0214) is what one-at-a-time analysis misses (over 400 draws the added-up estimate fell below the lower end of the joint interval 394 times). The difference reads experimental because no validation study covers a contrast built from several estimates; the three plan estimates read supported, and the difference's interval covered its truth on 379 of 400 draws. Raising both at once also leans harder on a few patients (largest weight 14.3, effective sample size 1,780), so its interval is the widest. | failure-heading, failure-reading and its Details, dose-support-reading, interpret |

Grading Q7: three points. (a) The interaction, with the added-up and joint numbers or the
difference. (b) The difference is experimental while the plan estimates are supported, with the
reason (no study covers a derived contrast). (c) The cost of the joint raise: larger weights and a
smaller effective sample size. A link to the interval width is optional (accuracy review 1).

## Claim ledger

A new page has no earlier claims, so the ledger lists every scientific claim with its source.

| cell | claim | source |
| --- | --- | --- |
| title, estimate-reading | high doubled +0.0209 (0.0190, 0.0228), medium and high +0.0146; truths +0.0208, +0.0147 | estimate output; callback `_check_tilt_fit` |
| title, dose-estimate-reading | both raises +0.0747 (0.0625, 0.0869), truth +0.0731; single raises +0.0284, +0.0289 | dose-estimate output; callback `_check_dose_fit` |
| title, failure-reading | the joint effect exceeds the single effects added up, because the doses interact | `schedules.py` success law (+0.35 h m); failure-mode output; `test_the_two_doses_interact` |
| title | simple comparisons understate both answers several times over | association and dose-association outputs (2.9x, 5.8x, 15x); callback |
| plan | odds example 0.2/0.5 = 0.4, doubled 0.8; each patient keeps a chance of every schedule | arithmetic; `q_delta(a|W) > 0` wherever `g(a|W) > 0` (point-treatment-tmle.md, "Incremental propensity-score interventions") |
| plan | graph: W confounds A and Y; U has no arrow into A by assumption | `schedules.py` laws (schedule and doses depend on W only) |
| data-reading | true arm means 0.652, 0.478; tilt truths | data output; `contact_schedules_truth` |
| association-reading | high-schedule patients have the highest risk; risk lowers the score; raw averages flatter than true | association output; `_score_mean` (-0.6 W1); callback `_check_schedules` |
| protocol-reading | six changed fields; a tilt draws the schedule with the changed chances | callback `changed_fields`; protocol output |
| identify-reading | the tilt needs no positivity; changed chances built from current chances | identify output; Kennedy (2019) Thm 1; point-treatment-tmle.md "Incremental propensity-score interventions" |
| estimate-heading | linear outcome model is too simple (the law is a logistic mean) | `schedules.py` `_score_mean` |
| estimate-heading | `q_bounds` keeps predictions in range | `Targeting` docstring (the label requirement is recorded in the label probe, not on the page) |
| estimate-reading | every summary line glossed; bands experimental per note [1] | estimate output |
| estimate Details | remainder is a product: error of the tilted mean (both models) times the treatment-model error; a correct g keeps the estimate centred, a correct Q alone does not; a wrong Q can still make the interval too narrow (89 to 91%) | point-treatment-tmle.md, "The remainder is exact" (`R = E[(m̂ - m0)(D̂ - D0)/D̂]` and the rate condition ‖ĝ−g₀‖(‖ĝ−g₀‖+‖Q̂−Q₀‖)=o_P(n^{-1/2})); `categorical-incremental.md` `single_robustness` cells (0.894, 0.907) |
| estimate Details | treatment model has the law's form; outcome model is wrong | `schedules.py` (multinomial logit in W; Beta mean is expit-linear) |
| estimate Details | sweep: 377, 378 of 400 covered; SE/SD 1.03, 0.99; supported 400 of 400 | `sweep.log`; callback `_assert_sweep_log` |
| assessment-reading | weights lie in [0.5, 2] for factors 1 and 2; ESS 2,788 and 2,712; AUC 0.62 to 0.72 | assessment output; `IncrementalSupport.guaranteed` (min δ/max δ, max δ/min δ) |
| dose-heading | a raise that would pass the limit leaves the dose unchanged | `Shift` docstring ("a unit whose shifted dose would exceed it keeps its own") |
| dose-data-reading, dose-association-reading | means 4.0 h and 40.0 min; simple answer +0.0049; risk bands | dose outputs; callback |
| dose-identify-reading | positivity for the assigned dose; known rule; raise invertible on each piece | dose-identify output; Díaz et al. (2023) Assumption 4 (piecewise); point-treatment-tmle.md "Vector treatments" route table (the classifier route never evaluates the inverse; stated in the dose Details) |
| dose-estimate-heading | the weight is the ratio of raised-dose to current-dose density given W; the classifier route estimates it by stacked classification | point-treatment-tmle.md "Vector treatments" (`ratio="classifier"`: Díaz et al. 2023, Section 5.4) |
| dose-estimate Details | the logistic classifier nearly matches the law (normal doses, linear means; the cap breaks exact linearity) | `schedules.py` dose law; log ratio of a shifted normal is linear in (a, W) |
| dose-heading | success = day-30 score at least 0.7 | protocol definition (`navigation_protocol` outcome); the law draws success directly as Bernoulli |
| dose-estimate Details | sweep: 384, 379, 372 of 400; SE/SD 1.04, 1.02, 0.98 | `sweep.log` |
| dose-support-reading | moved 98.4%, kept 1.6%; mean weight about 1; max 6.8 to 14.3; ESS 1,780; widest interval | dose-support and dose-estimate outputs; callback |
| failure-reading | difference +0.0175 (0.0135, 0.0214), experimental because no study licenses a derived estimate | failure-mode output; label probe |
| failure Details | 379 of 400; SE/SD 0.97; 394 of 400 | `sweep.log` |
| refutation-reading | placebo t -0.17, -0.07; rcc within 0.01 SE; subset 1.26, 0.80; verdict descriptive; sweep SEs within 4% of the spread | refutation output; callback `check_refits`; `sweep.log` (0.97 to 1.04) |
| sensitivity-reading | the swap moves the tilt because it blurs the outcome difference between high and low | accuracy review 1, F2 quadrature (swapped Q with true g 0.0164; swapped g with true Q 0.0219) |
| sensitivity-heading, -reading | 10% tail swap of high and low; dose noise a tenth of each conditional SD; -4.6 and -0.2 SE; these are recording-error checks; the bound refuses both fits | sensitivity output; `simulated_confounding` docstring (`_flip_mask`, `A' = A + k U`); `example-notebooks.md` sensitivity table; validation-methods.md (misclassification) |
| interpret | conditions and scope | as above |
| method-evidence | T35 study: four baseline values, saturated nuisances, primary n 8,000, exact truths only, no comparator; T33 study: flag and dose, n 2,000, classifier on the true log ratio, `lmtp` pending | `categorical-incremental.md` (lines 7-12, 151); `vector-modified-treatment-policies.md` (status table; cell `point_vector_classifier__correctly_specified`; Limits row "the classifier is a one-feature oracle") |

## Claims added in rounds 2 and 3

| cell | claim | source |
| --- | --- | --- |
| title | doubling the odds takes a 20% chance of high to about 33% | q = 2p/(1+p) = 0.4/1.2 (accuracy-2) |
| title | the 0.17 true gap between all-high and all-low | data output (0.652 - 0.478) |
| estimate-heading | refit with a flexible learner out of fold; a difference beyond about a standard error means the simple model missed part of the choice | T35.cross_fitted matches any learner (`_support_rows.py`); accuracy-2 row 2 |
| dose-association-reading | the adjusted straight-line regression gives +0.0616, short of +0.0731 | dose-association output; callback (`added < adjusted_both < truth`); with an H×M term +0.074 (accuracy-2) |
| dose-support-reading | weights average 1 when the classifier is right; ESS reported without a pass mark; smaller raises or tighter limits shrink the large weights | `PolicySupport.mean_ratio`; `assessment.py` ("reported, never graded"); accuracy-2 |
| refutation-reading | a ratio from 20 refits is noisy | `refute.py` default 20 replicates; 95% range about 0.69 to 1.31 (accuracy-2) |
| sensitivity-reading | about 7% of patients change; the estimate stays positive (+0.0165); the bound is unavailable because an odds change is defined by the current chances | sensitivity output; `_flip_mask`, `_swap_arms`; `omitted_variable.py` refusals |
