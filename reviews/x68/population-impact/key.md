# X68 N1: answer key and claim ledger for population-impact.ipynb

Base: cleverly-tmle main `fa202b44`. Page branch: `claude/project-thread-4x14x3` (first commit
`7aa5b394`). Reader's view: `population-impact.reader.md` beside this file, regenerated each round.

Word budget: `--budget 2600`. The page carries two analyses, as plan section 2 allows: the
population impact (current practice, the gain, what current practice achieves, their shares, the
ATE failure mode, the ratios) and the controlled direct effect with the 7-day visit held fixed,
with its own conditions and overlap reading. The first mechanical report read 2,225 main-path words; after persona round 3 and the accuracy fixes it reads 2,596.

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | Whether to extend the navigation offer to every eligible patient going home: how much the 30-day top-box rate would rise over current practice (the gain), and what current practice already achieves over offering no one. A second question: does the offer still help when every patient's 7-day primary-care visit is held at yes? | title, plan |
| Q2 | Offering everyone would raise the top-box rate by about 0.096 (95% interval 0.074 to 0.117) over the 0.5756 of current practice, counting patients who never answer; current practice already adds about 0.087 over no one. With the visit held at yes the offer still adds 0.1153 (0.0586 to 0.1720). The intervals are valid in large samples when the models are reasonably accurate. | title, estimates-reading, direct-reading, interpret |
| Q3 | The respondents-only difference (0.1241) compares offered with not offered, not everyone with today, and the offered patients had higher discharge risk (0.302 vs -0.233), which lowers the chance of a top box; the respondents' rate (0.5869) overstates today's rate because high-risk patients answer less often. The ATE (0.1828) is also the wrong number: it splits into what current practice already collected (0.0872) and what is left to gain (0.0956). Only the 0.563 of patients not offered today can still gain, and in these simulated data they gain less than those already offered (true 0.1412 against 0.1957), because discharge teams already favor high-risk patients, for whom the offer does more. | association-reading, failure-reading |
| Q4 | Well-defined treatment and no interference (rest on the study design; not checkable by the data); no hidden confounding of the offer and the transition (not checkable); outcome missing at random given the offer and characteristics (not checkable); overlap of the offer and of answering (partly checkable). Today's rate alone needs only the survey conditions. The direct effect adds: no hidden confounding of the visit and the transition; a real chance of a visit for every kind of patient in both arms (the held level, yes); outcome missing at random given the offer, the visit and the characteristics; overlap of the offer at each compared level; and that answering does not depend on the visit given the offer and characteristics (the graph draws no arrow from the visit to answering). A persona who names the first two, or the page's "include" list, is correct. Sensitivity: the gain survives a confounder as strong as discharge risk, but one that explains all remaining outcome variation needs only a weight-side strength of 0.016; erasing the gain through non-response needs an odds factor of 7.03 in both arms at once. | plan, identify-reading, direct-heading, tilt-reading, sensitivity-reading, interpret |
| Q5 | The data cell (load own frame, NaN for missing outcomes, a 0/1 response column, drop truth); the protocol fields; the column names, `covariates` list and response column in the identify cell; the learners in the estimate cell; `intermediate=` naming the visit column, and the held level `intermediate=1.0`, for the direct effect; `arm_gamma` in the tilt cell; the benchmark covariates in the sensitivity cell; the generated-outcome effect and adjustment scale. | data, protocol, identify, estimate, direct-heading, direct-effect, tilt, sensitivity, generated-outcomes |
| Q6 | Not that the ATE is the gain from extending the offer; not that the visit explains a share of the effect (the direct effect holds the visit at one level, and the answer at "no" could differ); not that the survey is missing at random or that no confounder exists (the checks cannot show either); the refutation and generated-outcome checks give no pass or fail; the E-value is about everyone against no one and is not a bound on the gain; the difference between the direct effect and the ATE has no interval here; one simulated draw does not show how the methods perform in general. | failure-reading, direct-reading, assessment-reading, refutation-reading, evalue-reading, interpret |
| Q7 | "Why does the page leave the 7-day visit out of the data for the gain, and how does the direct-effect analysis use it instead?" Answer: the offer makes the visit more likely, so the visit is affected by the offer and part of the offer's effect may run through it. Adjusting for it would remove that part of the gain, and the no-hidden-confounding condition asks that no adjusted column is affected by the offer. The direct effect does not adjust for the visit: `intermediate=` holds every visit at yes and compares offer with no offer, which needs its own added conditions (visit overlap and no hidden confounding of the visit and the transition, among others). | plan, identify, direct-heading, direct-effect |

## Claim ledger

A new page has no "before" claims, so this ledger lists every scientific claim of the page with
its source. "callback" means `tests/unit/tutorial_semantics/population_impact.py`; "law" means
`src/cleverly/datasets/population_impact.py`; "law test" means
`tests/unit/test_datasets_population_impact.py`.

| cell | claim | source |
| --- | --- | --- |
| title | a quarter of patients never answer | stored output `data` (0.758); callback `_check_law` |
| title | the gain 0.0956 (0.0739, 0.1173) over today's 0.5756; current practice adds 0.0872 | stored output `estimates` |
| title | the ATE 0.1828 compares everyone with no one and counts what current practice collected | stored output `failure-mode`; identity in failure-reading Details; callback `_check_estimates` |
| title | with every visit held at yes the offer still adds 0.1153 | stored output `direct-effect` |
| title | a hidden factor that predicts the transition strongly could erase the gain with a link to the offer weaker than that of discharge risk | stored output `sensitivity` (0.016 against 0.047); callback `check_refits`; accuracy-review witness: tipping cf_d 0.032 at cf_y = 0.5, still below 0.047 |
| title | the confounding assumption is the more fragile of the two on this page's checks | tipping cf_d 0.016 below discharge risk's 0.047 (a confounder weaker than a measured one suffices) against an odds factor of 7.03 needed in both arms at once for the survey; a comparison of the two checks, not of one scale |
| title | true gain 0.0799 | stored output `estimates`; law truth `-par[reference=1]` |
| plan | discharge teams favor high discharge risk | law `propensity` (coefficient 0.7); callback `_check_law` |
| plan | gain = rate if everyone offered minus today's rate; what current practice achieves = today's rate minus the rate if no one; both are PAR with a reference | `docs/technical-reference/point-treatment-tmle.md` "Population interventions" (PAR = E(Y) - E(Y^a0)) |
| plan | the offer makes the visit more likely | law `visit_probability` (coefficient 1.2 on A); callback `_check_law` |
| plan | the controlled direct effect holds the visit at one level and compares offer with no offer | `point-treatment-tmle.md` "Missing outcomes and controlled direct effects" (CDE at a specified level, not a mediation decomposition); `ControlledDirectEffect` docstring |
| plan | graph arrows: W to A, Z, Y, R; A to Z, Y, R; Z to Y; no Y or Z to R | law structural equations; callback `_check_law` (each drawn arrow moves its child, each absent arrow moves nothing) |
| plan | without an arrow from Y to R, non-responders answer like comparable respondents (missing at random) | law: response reads (A, W) only; law test `test_the_observed_draw_recovers_current_practice_under_missing_at_random` |
| data-reading | the gain is the gap between 0.6440 and 0.5641 | stored output `data` |
| association-reading | offered respondents 0.1241 more often top box; offered patients higher risk (0.302 vs -0.233), which lowers the chance of a top box | stored output `association`; law `outcome_probability` (-0.6 on risk) |
| association-reading | the respondents' rate 0.5869 overstates today's 0.5641 because high-risk patients answer less often | stored outputs `association`, `data`; law `response_probability` (-0.6 on risk); callback `_check_comparison` |
| protocol-heading | four fields change | callback `changed_fields` assertion |
| protocol-reading | in real data a death gives a recorded "not top box" without a survey, so recording would depend on survival, which the response model does not see | protocol composite strategy; response model reads (A, W) only |
| title | top box is the best rating on the survey scale; transition navigation is a bedside plan and two navigator contacts | protocol output `Versions` line; law docstring |
| title | from 0.5756 to about 0.67, about 10 more top-box patients per 100 | stored outputs `estimates` (0.5756 + 0.0956) and `sensitivity` (0.6711); 0.0956 x 100 |
| plan | the gain does not adjust for the visit, because adjusting would remove the part of the gain that runs through it | stored output `identify` (no adjusted column may be affected by the offer); law (A to Z to Y path); callback asserts the visit is not in `adjustment` |
| identify-reading | the protocol's last two reasons are the argument for well-defined treatment and no interference | stored output `protocol` (Rationale line) |
| identify-reading | the two overlap rows for recorded outcomes ask for answering under the offer, and offer and answer together | stored output `identify` (rows 6 and 7); identification assumptions (response positivity, product positivity) |
| identify-reading | note [1]'s further condition is technical and adds nothing to defend | `identification.assumptions` on the page's draw: "the observed outcome is complete; under missingness at random the natural-course mean needs an additional outcome/missingness score equation" |
| estimate-heading | a learner is any scikit-learn classifier; `HistGradientBoostingClassifier` is a flexible choice | `ModelSpec` docstring (scikit-learn estimators); the method-evidence pages fit trees |
| estimate-reading | `Rows: 4,000` shows every patient was kept, including the 967 missing outcomes | stored output `estimate` (4,000 rows, 3,033 observed) |
| estimates-reading | `supported` covers this estimator with missing outcomes and cross-fitting, with other models | callback `_check_estimates` (T26.binary); method-evidence table |
| direct-heading | `cleverly` does not cross-fit this fit with missing outcomes | label probe (refused); `reviews/x68/X68-plan-review.md` probe table |
| assessment-heading | the caps apply to each model's chances; a chance near zero gives a few patients huge weights | stored output `estimate` (probability limits); `point-treatment-tmle.md` clever covariate 1/(g pi) |
| assessment-reading | a check needing attention or a `FAIL` means fixing the models or data before reporting | `assessment.attention` semantics in `cleverly.assessment`; score-equation report |
| tilt-reading | the offer itself multiplies the odds of a top box by about 2 | stored output `ratios` (odds ratio 2.1379) |
| sensitivity-heading | `cf_d` is roughly how strongly the confounder tracks who gets the offer beyond the recorded characteristics | `validation-methods.md` omitted-variable bounds (share of the Riesz-representer second moment; the representer is built from the inverse offer and response probabilities) |
| generated-outcomes-reading | ten refits are a rough check; the dummy interval only just excludes 0, with a mean 0.0081 from the truth, too few refits to call a bias | stored output (lower end 0.005); callback `0.0 < dummy.lower < 0.01`; `_readings.py` normal interval over R draws |
| title | a much stronger unrecorded cause of the outcome could erase the gain; the question for staff is whether one exists | stored output `sensitivity` (tipping cf_d 0.016 at cf_y = 1 against discharge risk's cf_y 0.041, cf_d 0.047) |
| title | with every visit guaranteed, offering everyone instead of no one still raises the share by 0.1153 | stored output `direct-effect` (CDE with `contrast=ATE(reference=0)`) |
| protocol-reading | this page does not cover deaths; they need another design | a death recorded as an observed "not top box" makes recording depend on the outcome, so MAR given (A, W) fails; no N1 configuration models death separately |
| estimate-reading | the p-value tests a gain of zero | summary table p-value of `par` against 0 |
| assessment-reading | the correction step adjusts the outcome model until its weighted errors average zero, which the interval relies on | `point-treatment-tmle.md` targeting step (solves the efficient-score equation); score-equation report `scores.passed` |
| tilt-heading | the code calls each option an arm | `arm_gamma` docstring of `missingness_tilt` |
| sensitivity-reading | the gain survives confounders like the recorded ones, but not a much stronger unrecorded cause that also sways the offer | stored output `sensitivity` (all benchmark ranges above 0; tipping 0.016); "support at home" is an illustrative example only |
| identify-heading | `PopulationAttributableRisk(reference=1)` is today's rate minus the everyone-offered rate | `PopulationAttributableRisk` definition `E[Y] - E[Y^reference]` |
| identify-reading | well-defined treatment and no interference rest on the shared study design; no hidden confounding and MAR cannot be checked; overlap partly | `docs/examples/index.md#the-shared-study-design` (linked); stored output `identify` (checkable column: "no" for the first four, "partly" for overlap) |
| identify-reading | today's rate needs only the two survey conditions | `NaturalCourseMean` docstring ("makes no exchangeability assumption"); callback `_check_setup` |
| estimate-heading | TMLE fits outcome, treatment and response models; the correction step weights respondents by one over their chances of the offer and of answering | `point-treatment-tmle.md` missing-outcome arm mean (clever covariate 1{A=a0}/(g pi)) and "PAR and PAF with missing outcomes" (the natural-course part weights respondents by 1/pi only); the page's one-sentence simplification describes the arm part |
| estimate-heading | treatment and response logistic models have the true form | law; callback `_check_law` (logits linear in W) |
| estimate-reading | gain 0.096 (0.074, 0.117); every patient kept | stored output `estimate` |
| estimate-reading | the interval is valid in large samples when the models are reasonably accurate | `point-treatment-tmle.md` "Stacked CV-TMLE for arm-indexed targets" and the PAR stack conditions |
| estimates-reading | shares 0.1661 and 0.1515; each interval holds its truth; `supported` means a study covers the fit | stored output `estimates`; callback `_check_estimates` (labels and rows T26.binary) |
| estimates-reading | today's top-box rate would be 0.1515 lower, as a share, without the offer | PAF(reference=0) = [E(Y) - E(Y^0)] / E(Y), an excess fraction; the page avoids the etiologic reading ("come from the offer"), which would need no harm |
| failure-reading | the ATE splits into 0.0872 + 0.0956 = 0.1828 | stored output `failure-mode`; identity E(Y1)-E(Y0) = [E(Y)-E(Y0)] + [E(Y1)-E(Y)]; callback asserts equality to 4 decimals |
| failure-reading | the ATE interval misses the true gain 0.0799 | stored output; callback |
| failure-reading | only 0.563 not offered can gain; they gain less (0.1412 vs 0.1957) because teams favor high-risk patients, for whom the offer does more | stored output; law (A x risk interaction 0.4); law test identities `-par[1] = P(A=0) ATC`, `par[0] = P(A=1) ATT`; callback `_check_law` (effect at high risk larger) |
| failure-reading Details | gain = P(A=0) ATC; achieved = P(A=1) ATT; they sum to the ATE; each interval from its own fit | law test `test_the_derived_truths_follow_from_the_rates` |
| failure-reading Details | the fits start from the same models but each corrects for its own quantity, so the identity need not hold exactly; here it holds to the printed digits | `point-treatment-tmle.md` "PAR and PAF with missing outcomes" (each parent keeps its own fluctuation; the points need not equal one substitution); callback asserts the 4-decimal match on this draw |
| ratios-reading | RR 1.3742 (1.2846, 1.4700); OR 2.1379 further from 1 whenever the rate rises, gap large for a common outcome | stored output `ratios`; OR = RR (1-p0)/(1-p1) > RR when p1 > p0 |
| direct-heading | the in-sample fit is the setup its study checks | `_support_rows.py` T30 (splitting in_sample; cross-fitted CDE with MAR refused, review probe in `reviews/x68/X68-plan-review.md`) |
| direct-heading | the added conditions include visit overlap, no hidden confounding of the visit and the transition, and answering not depending on the visit, as the graph assumes | `visit_study.identify(held_at_yes).identification.assumptions` on the page's draw: intermediate confounding, intermediate positivity at 1, MAR given (A, Z, W), overlap at each compared level, and the observation-mechanism restriction "responded is independent of pcp_visit_7d given (A, W)"; `point-treatment-tmle.md` controlled-direct-effect identification; plan graph (no arrow from Z to R) |
| direct-reading | 0.1153 (0.0586, 0.1720) contains 0.1160; the offer does more than produce the visit | stored output `direct-effect`; callback |
| direct-reading | different fits, so no interval for the difference; holding at no could differ; not a share explained | `example-notebooks.md` comparison rules; `point-treatment-tmle.md` (not a mediation decomposition) |
| assessment-heading | caps 0.0095 for the offer and 0.01 for answering | stored output `estimate` (probability limits); callback (`support.bounds`, `nuisance_bound`) |
| assessment-reading | nothing needs attention; no cap reached; chances 0.025 and 0.268; slopes near 1; PASS | stored output `assessment`; callback `_check_assessment` |
| assessment-reading | the direct-effect fit is thinner (0.0045), which widens its interval | stored output; callback (triple min below half the joint min; direct interval wider than the ATE's) |
| tilt-heading | the tilt moves the logit of the unobserved outcome by gamma times the arm multiplier, without refitting | `missingness_tilt` docstring; `docs/technical-reference/validation-methods.md` sensitivity section |
| tilt-reading | gain reaches zero at 1.950 (odds factor 7.03); the offered-only direction never erases it in [-8, 8] | stored output `tilt`; callback `_check_tilt` (sign change around the tip) |
| sensitivity-heading | today's rate cannot be biased by a hidden confounder of the offer; the everyone-offered rate can | `NaturalCourseMean` docstring; OVB applies to arm-indexed linear estimands |
| sensitivity-reading | as strong as discharge risk: gain between 0.0623 and 0.1289; outcome-side strengths 0.041 or less; 0.016 at cf_y = 1, below 0.047 | stored output `sensitivity`; callback `check_refits` |
| sensitivity-reading Details | cf_y and cf_d definitions; rho = 1; point range ignores sampling error | `validation-methods.md` omitted-variable bounds |
| interpret | a guaranteed 7-day visit would not replace the offer, which still helps with every visit held at yes | stored output `direct-effect` (CDE at visit = 1 is 0.1153, interval above 0); conditions as in the direct-heading row |
| interpret | the rest summarizes the above | as above |
| method-evidence | the studies and their settings (ten folds, three-level W, trees or exact models, R tmle 2.1.1 with exact predictions) | the four method-evidence pages linked |
| method-evidence | the bound and refutation checks are descriptive here | `ovb-limit-coverage.md` (in-sample O1 response cell); `refuter-calibration-point.md` (complete data); stored verdict `descriptive` |
| refutation-heading | each check refits 20 times | `refute` default `n_replicates=None` gives 20; callback checks `len(test.values) == 20` |
| refutation-heading | the 70% refits should spread about as much as the standard error implies for 70% subsamples of these data (0.0126) | `_readings.subset_reading` (`subset_reference_sd` = se sqrt(1/0.7 - 1)); stored output `refutation` (0.01256) |
| refutation-reading | checks behave as expected; descriptive | stored output `refutation`; callback `check_refits` |
| generated-outcomes-heading | a missing outcome stays missing | `CausalData.with_outcome` docstring (missing replacement values allowed only on rows already unobserved; every other role kept) |
| generated-outcomes-heading | `plasmode` resamples the patients and redraws offers and answers from models fitted once | `PlasmodeLaw` docstring in `src/cleverly/validation/_point_generated.py` (resamples W, frozen treatment model, a missing outcome draws Delta* given (W, A*)) |
| generated-outcomes-heading | 10 refits are the fewest `refute` accepts | `refute` docstring (a budget below ten is refused) |
| generated-outcomes-reading | means near truth; bias in units of the spread of the refit estimates; L1 at ten refits; the band needs 400 | stored output; `_readings.py` (bias over sd); `refute.py` `DEFAULT_OUTCOME_REPLICATES` comment (400 draws); `example-notebooks.md` generated-outcomes row |
| evalue-reading | a weaker link to one can be offset by a stronger link to the other; about everyone against no one, not a bound on the gain | stored output `evalue` (2.09 and 1.89 printed there, note [1]); callback |
| skipped-checks | no pre-offer outcome for a negative control; simulated confounding refused because the response reads the offer (F12) | callback `check_refits` (refusal text names `observation_reads` and F12) |
| skipped-checks | the simulation flips some recorded offers | `ConfounderStrengthGrid` docstring (binary-treatment strengths are flip probabilities) |

## Label probe

`label-probe.md` beside this file records the probe on this page's law (rule 3.2).
