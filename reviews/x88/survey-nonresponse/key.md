# X88 wave B: answer key and claim ledger for survey-nonresponse.ipynb

Base: cleverly-tmle main b0a533eb (after X86 (f) and the pilot #455). Rewrite branch:
claude/project-thread-qoefkt. Baseline review: `baseline.md` (34 blocking, 24 tells, 12 minor).

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | Whether offering transition navigation to every eligible patient, rather than to no one, would change the average 30-day transition score of every eligible patient, including those who never return the survey (the ATE over the whole population). | title, plan |
| Q2 | It would raise the average score by about 0.148 on the 0-to-1 scale, 95% interval 0.138 to 0.158 (sampling variation only), valid only if non-responders resemble comparable respondents and no hidden confounder exists. | title, estimate-reading, interpret |
| Q3 | Two problems. The offer was not randomized (discharge teams chose by discharge risk and age), so the analysis adjusts for them. And a quarter of scores are missing, with non-responders higher-risk and the effect smaller at higher risk, so averaging over respondents only (0.172) overstates the effect for everyone. | plan, association-reading, failure-reading |
| Q4 | Missing at random (non-responders score like respondents with the same offer and characteristics; no unrecorded cause of both answering and the score) and no unmeasured confounding: neither checkable. Consistency and no interference: judgment. Overlap / positivity of offer and response: partly checkable (Check the fit). Models reasonably accurate for the interval. | plan, identify-reading, assessment-reading, interpret |
| Q5 | The data cell (load own frame with NaN for missing outcomes, drop truth lines); `covariates` (association cell); the study description (StudyProtocol fields; say non-responders belong to the population and give the MAR reason); outcome, treatment, covariates and response column in PointTreatment; learners and q_bounds in the estimate cell; the benchmark covariates. | data, association-heading, protocol, identify, estimate, bound |
| Q6 | Not the effect among respondents; not proof that the survey is missing at random; not valid if deaths before day 30 or post-offer variables (contact attempts) drive response; the break-the-result checks cannot detect a hidden confounder or MAR failure and give no pass or fail; a hidden factor as strong as discharge risk could erase the result; one simulated sample is not a general performance claim. | interpret, refutation-reading, bound-reading, protocol-reading, title |
| Q7 | "Why does the estimate on respondents only differ from the answer the sponsor wants, and when would the two agree?" Answer: the respondents-only fit (0.172) estimates the average effect among patients like the respondents (0.171), who have lower discharge risk and gain more from navigation; the sponsor wants the average over every eligible patient (true 0.147). The two agree when the characteristics that predict answering do not also change the size of the effect. It still needs missing at random. | failure-heading, failure-reading, association-reading |

## Claim ledger

Fates: kept, simplified (new cell), moved to Details (dropdown in the named cell), moved to a
linked page, dropped (reason). Cell ids are the old notebook's.

| old cell | claim | fate |
| --- | --- | --- |
| title | program offers navigation at discharge; survey day 30, closes day 45; about a quarter never return it; sponsor asks for effect on every eligible patient | kept: title (At a glance), plan |
| title | reuses the point-treatment program; adds missing outcomes | simplified: title |
| title | situation table (population, time zero, W, A, Δ, Y in 0..1, Y(a) unobserved under both arms and when Δ=0) | simplified: plan graph legend and data-reading; potential-outcome notation moved to Details (failure-reading) |
| title | synthetic data; truth known; truth comparisons are teaching devices | simplified: title, data-heading, data comment |
| title | graph: W1,W2 -> A; W1,W2,W3 -> Y; A -> Y; W1,W3 -> Δ; A -> Δ | simplified: plan graph (W grouped) and the sentence listing which W drive what |
| title | effect falls as W1 rises (W1 modifies the effect) | kept: association-reading, failure-reading |
| title | W3 is not a confounder of A, Y but must be in the adjustment set because it is a common cause of Δ and Y | kept: plan |
| title | absent arrows: Y -> Δ / hidden Δ-Y cause (MAR, uncheckable; kept in the graph's "not drawn" line and plan prose); hidden A-Y cause (NUC, uncheckable); interference (uncheckable) | kept: plan ("not drawn"), identify-reading |
| title | W3 -> A and W2 -> Δ absent in the law but identification does not use them | dropped: redundant once the graph groups W and every model adjusts for all of W |
| title | no death node because the law draws no deaths | kept: protocol-reading |
| plan | decision and question; ATE over every eligible patient | kept: plan |
| plan | target population, intervention, counterfactual, estimand table | simplified: plan prose |
| plan | respondent-only average is a different quantity (conditional effect standardized to respondents); not an effect in a fixed subgroup because response is post-offer and A -> Δ | simplified: failure-reading; formal target in Details. "Not a fixed subgroup" kept as "the shortcut still needs MAR because answering depends on the offer" (Details) |
| plan | identification formula: inner regression on respondents, outer mean over everyone | simplified: identify-reading |
| plan | assumptions table: consistency, no interference, NUC, MAR (judgment), treatment positivity, response positivity (partly checkable) | simplified: identify-reading |
| plan | why this method: point treatment; missingness declared with response model; double robustness (Q or g·π); flexible Q; cross-fitting; q_bounds required for cross-fitted continuous outcome | simplified: estimate-heading bullets; double robustness and rate condition in Details (estimate-reading). "q_bounds required" dropped: the API enforces it and the reader sets it anyway |
| plan | clever covariate formula; 1/π reweights respondents to the population; solves EIF equation; rate condition; link to technical reference | simplified: estimate-heading (weights by one over chance of offer and answering); rate condition in Details; formula dropped (the technical reference has it, linked from method-evidence via the technical entry) |
| plan | terms table | simplified: each term defined where used |
| setup-heading | fits pass learners, folds, seed | kept |
| setup-reading | version caveat | kept |
| data-heading | 4,000 draws; renaming; default strength gives curvature, effect falling with risk, strong risk-response link | simplified: data-heading; strength detail dropped (API detail, the facts are kept in plan) |
| data-reading | response rate 0.763; 949 missing as NaN; true ATE 0.1466 | kept |
| association-reading | non-responders mean discharge_risk 0.781 vs -0.229; prior utilization 0.056 vs -0.215; follow W1 -> Δ, W3 -> Δ | kept |
| association-reading | effect falls with risk and respondents have lower risk, so respondent average > ATE | kept |
| protocol-heading | StudyProtocol records design; starts from navigation_protocol; three fields change | kept: protocol-heading; field meanings in code comment |
| protocol-reading | fingerprint 1f8351d839cc8afe; fit carries same | kept |
| protocol-reading | composite death rule; no deaths so no effect; in real data death row would make response depend on survival and MAR given A, W fails; needs a regression on survival; this fit has one response model on A, W | simplified: protocol-reading (a death gives a recorded score without a survey, so recording depends on survival, which the response model does not account for) and interpret |
| protocol-reading | non-response is not an intercurrent event; StudyProtocol has no missing-data field; MAR in assumption_rationale; response column declared as a design role | simplified: protocol-reading ("no field for a missing-data rule"); the intercurrent-event remark dropped (library design note for contributors) |
| protocol-reading | program adjustment set names medication burden and site; a real protocol keeps them | dropped: redundant with the shared study design (examples index), linked in identify-reading; the printed protocol does not name them (accuracy-1 m3) |
| identify-heading | responded declared with missingness=; missing rows stay because they belong to the target population | kept |
| identify-reading | formula fits Q on respondents and averages over all; required nuisances Q, g, π; assumptions match; no output can check MAR or NUC | kept: identify-reading |
| estimate-heading | settings table and reasons | simplified: bullets |
| estimate-heading | logistic g and π have true form here; flexible learner safer default | kept |
| estimate-heading | q_bounds come from the instrument, not the observed scores | kept |
| estimate-reading | 4000 rows, 3051 observed | kept |
| estimate-reading | stacked CV-TMLE line: out-of-fold nuisances, one pooled fluctuation | dropped from prose: machinery line, the fold idea is in the bullet (pilot precedent) |
| estimate-reading | clipping bounds [0.009532, 0.9905] and [0.01, 1] | moved to Details (estimate-reading) |
| estimate-reading | 0.1478, SE 0.0052, CI contains 0.1466; one covered interval is not coverage evidence; probe 478 of 500 | kept; probe in Details; the one-interval caveat folded into the single one-draw statement in interpret (R10) |
| failure-heading | complete-case shortcut; two fits target different quantities (table with τ) | simplified: failure-heading/reading; τ in Details |
| failure-heading | targets differ only when a predictor of response also modifies the effect; discharge risk does both | kept |
| failure-heading | complete-case fit still needs MAR (conditions on Δ=1, response depends on arm) | kept (main) with reason in Details |
| failure-heading | study carries no protocol because rows no longer match the population | moved to a code comment |
| failure-reading | 3051 of 4000; 0.1722, CI (0.1621, 0.1823) excludes ATE | kept |
| failure-reading | target for these respondents 0.1711; population 0.173; 0.2 SE away; estimates its own target well, wrong target | kept; 0.173 in Details |
| failure-reading | probe: 0/500 cover ATE, 480/500 (0.960) cover target; mean 0.00043 above, MC SE 0.00023 | moved to Details |
| failure-reading | does not show complete-case always biased; equal targets when effect does not vary with response predictors | simplified: "agree only when..." |
| assessment-heading | assess collects operations; include_retargets; arguments configure the missingness ops | simplified: code comment |
| assessment-reading | status table: score equation passed; completed is not a pass; deferred rows run on request | simplified: the last printed line confirms the correction step ran; status table no longer printed (R12) |
| assessment-reading | propensity 0.1807 to 0.8336, none truncated | simplified: closest to 0 or 1 is 0.166, none capped |
| assessment-reading | response probability min 0.0382; joint min 0.0081 | kept |
| assessment-reading | r2 0.7421, calibration slopes 0.9861, 0.9972, no finding | kept (rounded) |
| assessment-reading | positivity is a property of the product g·π; clever covariate max 81.76; table min counts the other arm so can lie below 1/81.76 | simplified: assessment-heading (chances over both options, the correction divides by them). 81.76 replaced: it is taken over all rows, including non-responders (no Δ mask, accuracy-1 M2); the page now prints the respondents' largest weight, 41.2 |
| assessment-reading | out-of-fold measures; do not show correct specification; support report describes fitted g, π; not evidence for identification assumptions | kept |
| refutation-heading | refute refits; three defaults 20 refits; table of what each check changes and should return | simplified: bullets |
| refutation-heading | verdict only where registry covers; point refutation study covers GLM, 5 folds, n ≥ 2000, fully observed outcomes; this fit differs | simplified: refutation-reading (no study backs a pass or fail for this kind of fit) and method-evidence |
| refutation-reading | placebo mean +0.0009203 sd 0.006121, t 0.6724 p 0.509, SE/SD 0.9123 not resolvable with 20 | simplified: refutation-reading (mean and t only; SE/SD dropped: 20 draws cannot resolve it, and the subset ratio carries the SE reading) |
| refutation-reading | subset 0.0034151 vs 0.0034171, ratio 0.99941 p 0.917; cannot indicate bias | kept (rounded); "none of these checks can reveal a bias" |
| refutation-reading | random common cause +0.04526 SE, spread 0.08908; no verdict | kept (rounded); spread dropped (restated output) |
| refutation-reading | negative control needs pre-offer score; refute refuses control equal to an adjustment column | moved: Go deeper "Two checks this page cannot run" |
| refutation-reading | simulated_confounding refused because response reads the offer; observation_reads; F12 | moved: same section |
| refutation-reading | held design keeps covariates, offers, response; missing stays missing; BoundedAdjustmentOutcome Beta draw; Gaussian refuses q_bounds; declarations table; 10 draws minimum, default 400 | moved to Go deeper "Test the method on a score with a known effect"; Gaussian refusal dropped (API detail the reader never meets) |
| generated-outcomes-reading | 10-draw readings table; all outside bands; L1; bands need 400 | simplified: generated-outcomes-reading |
| generated-outcomes-reading | 400-draw probe table; simulated_outcome bias interval outside band; 0.00056 below truth ≈ a tenth of the SE; held-design sd 0.004196 below SE; boosted learner the likely cause; control not run; dummy and plasmode inside | moved to Details (generated-outcomes-reading) |
| generated-outcomes-reading | simulated_outcome withholds SE ratio and coverage because the logistic link varies the contrast over rows | moved to Details |
| generated-outcomes-reading | generated truth 0.10287 differs from ATE; check asks recovery on this design, not correctness of the recorded effect | kept: generated-outcomes-reading |
| sensitivity-heading | MAR untestable; how far must one stated departure go; pattern mixture shifting unobserved means | simplified: sensitivity-heading; "pattern mixture" term in Details |
| sensitivity-heading | gamma is a logit shift, scale fixed by q_bounds; arm_gamma keeps usual support at MAR; worry that failed patients do not answer; plug-in without retargeting; tipping gamma definitions; CI reuses SE | simplified: heading (log-odds, usual support fixed, worry); plug-in and SE reuse in Details |
| sensitivity-heading | move = mean of (1 − π̂(1,W)) × shift; divide by mean non-response; weighted by non-response chance; gamma 30 at floor | simplified: the mean-drop column; weighting and gamma 30 in Details |
| sensitivity-reading | gamma 0 reproduces 0.1478; falls to 0.0174 at 4, 0.0037 at 8; point tipping None; interval 4.921 | kept |
| sensitivity-reading | MAR mean 0.727; shift 0.688; floor estimate 0.0025; carries outcome model error | kept |
| sensitivity-reading | usual support at MAR; a departure raising its unobserved scores reaches 0 sooner; curve does not show why; analyst judges plausibility | kept |
| sensitivity-reading | probe: interval reached 0 on 485 of 500; tipping 3.17 to 5.48; point reached 0 on 358; floor margin is a property of the draw | moved to Details |
| evalue-heading | E-value, robustness value, benchmark: what each answers; neither reads MAR | simplified: bound-heading (OVB on main path), evalue-heading (Go deeper) |
| evalue-heading | E-value standardizes by MAR plug-in of population sd; plug-in fits one more regression so the assessment defers it | simplified: evalue-reading (sd estimated for all patients under MAR); deferral dropped (the status table is no longer printed) |
| evalue-reading | RR 1.706 (1.644, 1.77); E-value 2.8039 / 2.6735; Chinn and square-root approximations; experimental; no verdict for the limit | simplified: evalue-reading |
| evalue-reading | RV 0.3881, RVa 0.3612; definition (residual variation and representer second moment) | kept (rounded); representer in Details |
| evalue-reading | limit_licensed False; registry rows cover binary, logistic, no cross-fitting | simplified: method-evidence (studies cover binary outcomes) and Details |
| evalue-reading | benchmark table: discharge_risk cf_y 1, cf_d 0.361, bound (-0.0759, 0.3716); age 0.872/0.032, (0.0974, 0.1982); prior 0.128/0.000, (0.1478, 0.1478) with limits | kept: bound output and reading |
| evalue-reading | discharge_risk gain 1.272 clips cf_y to 1; bound includes 0 | kept |
| evalue-reading | prior_utilization cf_d clipped to 0 because its gain is negative (refit noise); zero-width bound stresses nothing, not evidence of robustness | kept: bound-reading (tests nothing), reason in Details |
| evalue-reading | no unmeasured confounder in the simulation, so bounds are stress tests; a real analysis cannot check a hidden confounder is as weak as an observed covariate | kept: bound-reading |
| new | tipping weight-side strength at cf_y = 1 by bisection (0.17), compared with all three benchmarks | new (pilot lesson 4) |
| method-evidence | registered study covers the method on another law; no study fits a misspecified learner on continuous covariates | simplified: method-evidence |
| method-evidence | refutation readings descriptive; refutation study covers fully observed outcomes, not boosted learners | kept |
| method-evidence | E-value and OVB limit studies cover binary outcomes | kept |
| method-evidence | review probe is not a registered study | simplified: probes are named "a simulation we ran for this page (script ...)" |
| interpret | what the estimate means; population and intervention; uncertainty (Wald, influence curve); evidence; unverified assumptions; not supported (respondent effect, MAR claim, deaths, general claim) | simplified: interpret |
| interpret | strongest assumption untestable; failure example; 0.688 below; report as conditional on survey argument | kept: interpret, sensitivity-reading |
| interpret | response model reads only baseline variables; post-offer variables or survival need a sequential regression | simplified: interpret ("this fit's response model does not account for it") |
| where-next | censoring takes the place of non-response; time-to-event example; index | kept |
