# X88 wave B: answer key and claim ledger for msm-projections.ipynb

Base: cleverly-tmle main b0a533eb. Rewrite branch: claude/project-thread-me576q (first draft df777fb; round 2 at d745600; round 3 at 4b27823; final at c8c90f6 after the round 3 fixes).

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | How much the average 30-day transition score would rise per assigned navigation contact if every eligible patient got the same schedule, summarized as one straight line through the three schedules' averages (low 1, medium 2, high 6 contacts), for adults going home from a participating hospital. | title, plan |
| Q2 | About 0.27 score units per assigned contact, 95% interval 0.252 to 0.286 (sampling variation only; in a simulation for the page the interval covered 94% of the time, slightly under 95%). The three averages (-0.004, 0.64, 1.46) go beside it, because the line does not fit. | title, trend-reading, interpret |
| Q3 | Staff chose schedules using discharge risk and age, which also affect the score. Medium patients had higher risk (raises the score) and were younger (age lowers it), so the raw medium average (1.324) sits above high (0.808) while the true order is the reverse (0.60 vs 1.44). | association-heading, association-reading |
| Q4 | Consistency, no interference, and no unmeasured confounding (the data cannot check these); overlap/positivity (partly checkable, flagged: 1.2% at the cap, high group ESS 0.477, slope under each cap stable). Both models reasonably accurate for the interval. Optional (Go deeper): the slope is a summary, so its meaning depends on the declared coding and equal weights. In the worst case (the confounder's two effects aligned), a confounder as strong as discharge risk or age could erase the trend; at the alignment the recorded characteristics show, the range stays above zero. | identify-reading, estimate-arms-reading, assessment-reading, sensitivity-heading, sensitivity-reading, interpret |
| Q5 | The data cell (load own frame, drop `truth`/`population` lines), `CONTACTS_30D` (the number each schedule stands for), the protocol fields, the column names in `PointTreatment`, the learners in `TMLEMethod`, `contacts_design` (or a coding of your own), the benchmark covariate list. | data, protocol, identify, estimate-arms, trend, sensitivity |
| Q6 | Not the gain from one extra contact (title, interpret); nothing about schedules beyond six contacts; not which schedule to choose (costs, optional); in the worst case not robust to a missing confounder as strong as discharge risk or age; (optional, Go deeper) the refit checks give no pass or fail and cannot detect a missing confounder; one simulated sample is not a general performance claim. | title, interpret, sensitivity-reading, refute-reading |
| Q7 | "A board member drafts 'each extra contact raises the score by 0.27.' Is that right? What would you write instead, and which output on the page backs it up?" Answer: no. 0.27 is the best straight line through the three schedules' counterfactual averages, with each schedule counting equally, not a constant per-contact effect. Write the trend as a summary, for example 'across the three schedules, the average score rises by about 0.27 per assigned contact on a best-fitting line; the line misses medium, so the three averages (-0.004, 0.64, 1.46) are reported beside it, and it says nothing beyond six contacts.' The backing output is the miss contrast at medium (-0.2084, interval -0.2566 to -0.1602, excludes zero), which on real data is the formal check; the estimated gains per contact printed by failure-mode (0.644, then 0.206) are an accepted second route; the true gains 0.60 and 0.21 printed by the data cell are known only because the data are simulated. | title, data-reading, estimate-arms (output), failure-mode (output), failure-reading, interpret |

## Claim ledger

Fates: kept, simplified (new cell named), moved to Details (dropdown in the named cell), moved to a linked page, dropped (reason).

| old cell | claim | fate |
| --- | --- | --- |
| title | an MSM projection fits a declared working model to counterfactual means; this notebook fits a straight line in assigned contacts to three cadence means | simplified: plan ("the least-squares line through those three averages ... marginal structural model (MSM) projection") |
| title | the technical reference gives the projection, its clever covariate, the algorithm | dropped from the opening (redundant: method-evidence and saturated-reading link the technical entry) |
| title | staff assign one of three cadences at the discharge-home order; not randomized; contacts 1, 2, 6 | simplified: title, plan |
| title | variables table: W before assignment, A at time zero, Y at 30 days, Y^a never observed for every a | simplified: plan (counterfactual mean in words), data-reading (measured before the assignment), protocol-reading (time zero) |
| title | completed contacts, readmission, death occur after assignment, are not recorded, must not be adjusted for | kept: plan |
| title | arrow table: risk and age into cadence and score make them confounders; support need only into score, not a confounder, included to explain outcome variance | simplified: plan |
| title | absent arrows: no unmeasured confounding (judgment, sensitivity asks), no interference (protocol supports with reserved capacity), no post-assignment node (mediator, competing event) | simplified: plan (missing arrow), identify-reading (judgment); "reserved capacity" dropped (the protocol output prints it); mediator/competing-event labels dropped (the plain reason "the schedule can change them" carries it) |
| title | no censoring node, every patient has a score | dropped: redundant (no missing outcomes; the page never introduces censoring) |
| title | effect does not vary with covariates in this law; no effect modifier; real program would need to check | dropped: no reading uses it; the equal-weight projection does not depend on modification here |
| title | the graph says nothing about the shape of the cadence effect; a straight line is a choice of summary | simplified: failure-reading ("best straight-line summary"), msm-step-coding (coding sets the question) |
| title | "What you will learn" table | dropped: headings carry the map (R1/R13) |
| plan | board wants one number for its report: how mean score changes with assigned contacts | kept: title, plan |
| plan | target population, interventions analyzed as assigned | simplified: protocol-reading, interpret |
| plan | estimand formula with h(a) = 1 | simplified: plan (least-squares line, each schedule counting equally); formula form moved to Details (failure-reading, fixed contrast) |
| plan | slope has a value whether or not means lie on a line; then a summary, not the effect of one more contact | kept: title, interpret ("0.27 is not the gain from any one contact"); failure-reading keeps "best straight-line summary ... between one and six contacts" |
| plan | naive difference biased by confounding (observed order reversed) | kept: association-reading |
| plan | three means or two contrasts give no single per-contact number; stay the primary result | simplified: estimate-arms-reading ("These averages are the main result"), interpret (report the three averages) |
| plan | outcome regression contact coefficient depends on covariate model, does not target E[Y^a] | dropped: the page no longer compares with a regression coefficient; point-treatment TMLE covers the regression trap |
| plan | stabilized-IPW weighted slope uses h(a)=P(A=a), a different estimand when shares differ and line does not fit | simplified: share-weight-reading (share weight moves the slope to 0.2593); the IPW framing dropped (the share-weight section makes the point) |
| plan | four identification assumptions and their basis | simplified: identify-reading |
| plan | comparisons table | dropped: each section states its own comparison |
| plan | why this method: point treatment; multinomial g, positivity per cadence; MSM with known design and uniform weight; lack-of-fit contrast and saturated control; no missing-outcome model; in-sample fits | simplified: estimate-arms-heading (TMLE, models, in sample), trend-heading (known design, equal weights), failure-heading (contrast), saturated-heading; "no missing-outcome model" dropped (redundant) |
| plan | three costs of the projection | simplified: failure-reading, msm-step-coding-reading |
| plan | terms table | simplified: each term defined where used |
| setup-heading | fits pass learners, folds, seed; rerun reproduces | kept |
| setup-reading | outputs from the printed version | kept |
| data-heading | make_multi_arm draws a three-arm confounded law with known means; columns renamed | kept: data-heading |
| data-reading | each row one discharge; cadence is a text label; published truths use generator labels | simplified; the label-provenance note dropped (API detail) |
| data-reading | covariates independent standard normal; risk and age enter both, support need only score | simplified: data-reading (standardized scale), plan (graph); independence dropped (no reading uses it) |
| data-reading | score has no unit and no documented range | kept: data-reading ("no fixed range and no good or bad direction"; round 1's "higher is better" dropped as unsupported) |
| data-reading | true means 0 (-0.0000), 0.60, 1.44; gain per contact 0.60 then 0.21; no line through all three; misspecified on purpose | simplified: the gains kept; the three true means printed by the data cell and read in association-reading |
| data-reading | real program has no truth; comparisons are a teaching device | simplified: data cell comment, At a glance ("data are simulated"), interpret |
| association-heading | definition of confounder | simplified: plan |
| association-reading | observed medium 1.324 above high 0.808; truth reverses 0.60 vs 1.44 | kept |
| association-reading | confounder means 0.532/-0.387, -0.343/0.474; directions of their effect | kept (prose instead of table) |
| association-reading | a trend fitted to observed means would summarize the confounding | dropped: redundant with the reversal sentence (cut for the word budget) |
| association-reading | shares 0.272, 0.368, 0.360 used later | moved: share-weight section prints the shares |
| protocol-heading | StudyProtocol records design before models; fingerprint carried by results; starts from navigation_protocol; replace lists three strategies | simplified: protocol-heading |
| protocol-reading | first line gives schema and fingerprint; six fields changed; point-treatment reads the others | simplified: protocol-reading ("The first line gives the format version and the ID"), protocol-heading ("edits six fields"), estimate-arms-reading ("The last line repeats the description's ID") |
| protocol-reading | outcome synthetic, no range; time zero before assignment; assigned regardless of completed contacts; hypothetical strategy for death | kept: protocol-reading |
| protocol-reading | hypothetical strategy: real analysis treats death as censoring, needs exchangeability and positivity for death; no deaths here | simplified: protocol-reading ("With deaths, the recorded characteristics would also have to explain who dies", linking index.md "The shared study design", which also states the positivity half) |
| protocol-reading | no documented range means no q_bounds; used for in-sample fit | simplified: estimate-arms-heading |
| protocol-reading | protocol has no field for contact mapping, working model, weight; typed estimand owns them | dropped: library-internal design note |
| identify-heading | ordinary point-treatment design with three levels; CounterfactualMean asks one mean per cadence | kept |
| identify-reading | formula averages Q over all patients once per cadence; needs Q and g | simplified |
| identify-reading | positivity names all three levels; each needs positive probability where target places mass | simplified: identify-reading ("every kind of patient had a real chance of each schedule") |
| estimate-arms-heading | linear Q and multinomial logistic g correctly specified for this law | simplified: "match how these data were simulated" |
| estimate-arms-heading | settings table | simplified: bullet list |
| estimate-arms-heading | in sample because cross-fitted continuous outcome needs q_bounds and finite-dimensional learners make the data-reuse condition plausible | simplified: estimate-arms-heading ("fit each model on all rows, which is safe for simple regressions like these because they barely overfit"; cross-fitting a continuous score needs its known range) |
| estimate-arms-heading | link to cross-fitting tutorial | dropped: replaced by the point-treatment link for flexible models (cross-fitting is linked from where-next of point-treatment and the index) |
| estimate-arms-heading | targeting: small update to Q weighted by g removing first-order bias | simplified: "a correction step uses the treatment model to remove the bias the outcome model leaves" |
| estimate-arms-reading | medium 0.6399 (0.5641, 0.7156) vs 0.60; high 1.4642; low -0.0038 | kept (medium); low and high in interpret |
| estimate-arms-reading | each interval contains its truth on this draw; one draw is not coverage | simplified: kept the containment; the one-draw caveat stated once in interpret |
| estimate-arms-reading | interval from the influence curve | dropped from main path (the interval condition is stated in plain words) |
| estimate-arms-reading | fit carries the fingerprint | kept: "The last line repeats the description's ID" |
| trend-heading | design function returns design matrix per cadence; terms name the columns; weights unset sets h=1 | kept |
| trend-reading | identification line adds two assumptions: known working model and weights; invertible Gram matrix | simplified |
| trend-reading | configuration lines have the same meaning as in point-treatment; fluctuation solves one score equation per coefficient | simplified: "The header lines record settings, such as a rescaling of the score to 0 to 1 for the correction step; you can skip them" (the cross-page dependency dropped) |
| trend-reading | slope 0.26875 per contact; intercept -0.1068 at zero contacts | kept |
| trend-reading | simultaneous bands, critical value 2.107 vs 1.960; quote pointwise for slope alone | simplified (critical value dropped) |
| trend-reading | support label experimental; no registered study covers this configuration; no coverage claim | kept |
| trend-reading | probe: 3,762 of 4,000 draws covered, 0.9405; probe does not isolate the cause | kept (94%, 0.9405); "does not isolate the cause" dropped (no reader action) |
| trend-reading | slope as fixed contrast (-2, -1, 3)/14 | moved to Details (failure-reading) |
| msm-step-coding-heading | contact counts are the program's decision; coding sets the question; step coding 0, 1, 2 | kept (now under Go deeper) |
| msm-step-coding-reading | slopes 0.2688 vs 0.7341, population 0.2657 and 0.7200 | kept |
| msm-step-coding-reading | step coding counts medium to high as one unit, contacts as four; neither line through the means; board asks per contact | kept |
| msm-step-coding-reading | each interval contains its population slope on this draw | dropped: redundant (the printed table shows both) |
| msm-step-coding-reading | per-step slope is half of high minus low; 0.7200 = 1.44/2; fitted 1.4681/2 = 0.734 | dropped: arithmetic aside; the callback keeps the identity. UNPRINTED 0.734 removed |
| msm-step-coding-reading | write the coding in the design function; labels sort as high, low, medium | kept |
| failure-heading | the working model is wrong for this law; projection value vs cadence mean; mechanism is the falling gain per contact | kept |
| failure-reading | population line misses medium by about 0.19 (-0.1857), overshoots low 0.1486, high 0.0371 | simplified: medium miss kept; low/high in the printed table |
| failure-reading | absolute fitted miss 0.2092; contrast estimate -0.2084 with interval (-0.2566, -0.1602) excludes zero, rejects a line through all three; contains population miss | kept (the containment of the population miss dropped as redundant) |
| failure-reading | with three cadences and two coefficients, a miss at one means a miss at all | moved to Details (failure-reading) |
| failure-reading | misses in ratio 4 : -5 : 1 | dropped: redundant with the printed table |
| failure-reading | contrast uses the joint influence curve; differs from the fitted miss by 0.0008 because fits target separately | moved to Details (failure-reading; -0.2084 vs -0.2092) |
| failure-reading | population projection intercept -0.1171, slope 0.2657 = fixed contrast; both intervals contain their projection | simplified: true slope printed and in Details; intercept containment dropped (redundant) |
| failure-reading | read slope as best linear summary, not effect of one more contact; nothing about ten contacts | simplified: "between one and six contacts"; the per-contact clause sits in title and interpret (cut here as a repeated caveat) |
| share-weight-heading | weight sets how much each cadence counts; share weight; 1:10:1 fixed known weight | kept (Go deeper) |
| share-weight-reading | uniform 0.2657 vs share 0.2593; only the weight moved | kept |
| share-weight-reading | shift 0.0065 vs SE 0.0086 describes one slope, not a difference; illustration, not a test | simplified: "compares two true values, and it is not a test of two fitted slopes" |
| share-weight-reading | 1:10:1 population 0.2400; fitted 0.2398 (0.2214, 0.2582); each contains its own and not the other | kept |
| share-weight-reading | change of weight or terms changes the estimand; misspecified model still defines a parameter; interval validity needs causal and nuisance conditions | simplified: "Choose the weight from the question"; the other two dropped as redundant with identify-reading and estimate-arms-reading |
| share-weight-reading | declare weights known only when not data-dependent; shares and fitted-g weights do not qualify; such a fit omits the weight's term, SE can be too small or too large; technical entry names the term | kept |
| saturated-heading | saturated model has one coefficient per cadence, cannot be misspecified; fitted beside the ATE contrasts | kept |
| saturated-reading | intercept equals low mean; coefficients equal contrasts 0.6437, 1.4681; influence curves agree within 1e-12; intervals match | kept |
| saturated-reading | reparameterization of the per-cadence report; fallback for a board that does not commit to spacing | kept |
| saturated-reading | a saturated check cannot see a component that vanishes when the model fits (weight, link curvature); technical entry describes checks | simplified (weight kept; link curvature dropped: this page has no link) |
| assessment-heading | include_retargets runs the truncation curve; truncation clips probabilities; curve retargets without refitting; support report describes positivity in the fitted model | simplified |
| assessment-reading | status table: one warning, support; score check passed; completed is not a pass; deferred rows run on request; refute and sensitivity need an estimand | simplified: "checks that need attention: support"; PASS line read; the deferred ledger is no longer printed (R12); the estimand requirement is said at refute-heading |
| assessment-reading | 36 units (1.20%) at the bound; warns above 1%; high ESS/n 0.477 | kept |
| assessment-reading | largest clever covariate 268.5 = 6 / smallest fitted g[high] | dropped from prose (no longer printed; the callback keeps the identity): the ESS reading carries the concentration |
| assessment-reading | score-equation check rows | simplified: the PASS line |
| assessment-reading | truncation curve slope between 0.2654 and 0.2700; largest bound clips 0.6093 and moves at most 0.0033; does not verify positivity | simplified (0.6093 and 0.0033 printed; "does not verify" carried by the "smooth over thin edges" sentence) |
| assessment-reading | support report cannot show true probabilities; about 1 in 100 true probability of high or medium below 0.01 | kept, sourced to the probe `shortfall.py` (round 2; round 1 named truth.py) |
| refute-heading | refute refits on changed data against a stated reference; needs an estimand; 20 refits each | kept (moved under Go deeper in round 2; interpret keeps that the data cannot check confounding) |
| refute-heading | check table: placebo (permutation, exact 0), subset (70%, scatter reference), random_common_cause (noise, no reference) | simplified: bullets |
| refute-heading | placebo reference exact for the slope under three conditions (intercept, identity link, product weight), checked on fitted arrays; intercept not 0 | moved to Details (refute-reading) |
| refute-reading | no check prints a verdict; registry calibrates on other fits; scope sentence names the differences; point refutation study covers two-arm ATE | simplified: "gives a pass or fail only when a simulation study backs the check for this kind of fit, and none covers this one" |
| refute-reading | placebo mean -0.00029724, spread 0.008957, t -0.1484, p 0.884, SE/SD 0.9241 | simplified: mean -0.0003 kept; t printed; others dropped (restated output) |
| refute-reading | subset 0.0063258 vs 0.0056268, ratio 1.1242, p 0.391, inside chance | simplified: 0.0063 vs 0.0056; ratio printed; "inside chance" dropped for length (the reading says all three behave as expected) |
| refute-reading | noise moves -0.001259 SE, spread 0.04875 | simplified: -0.0013 kept |
| refute-reading | negative-control outcome needs an unaffected measure; none recorded | moved to Details (refute-reading) |
| refute-reading | none tests whether risk, age, support need block every common cause | kept: refute-heading ("None can detect a missing confounder") |
| generated-heading | generated outcome draws a declared law and refits; GaussianAdjustmentOutcome f(W)+c(a)+e; effects set to true means; declared, not the data's law | simplified |
| generated-heading | true slope of declared law = projection of effects = 0.26571 | simplified: 0.2657 |
| generated-heading | dummy_outcome independent noise (0); simulated_outcome observed covariates and cadences; plasmode resampled covariates and frozen treatment model | simplified: plasmode "redraws their schedules from a logistic model of the schedule, fitted once to these data" (verified: `_point_generated.py` fits an unpenalized LogisticRegression once) |
| generated-reading | L1 readings; 20 below minimum 400; no verdict; all nine readings outside because intervals cross band edges | simplified |
| generated-reading | table of means, biases, SE ratios, coverages | simplified: means kept; the rest printed or dropped (restated output) |
| generated-reading | five point values inside their bands; simulated_outcome bias interval contains 0; SE ratio 1.366 interval excludes 1 | dropped: the reading now says the point values say little at 20 refits; the callback keeps the counts |
| generated-reading | 400-draw run gives SE ratio 0.927 | dropped: unprinted probe number with no reader action. UNPRINTED 0.927 removed |
| generated-reading | 400 draws takes about 40 seconds on a four-core machine | kept (machine detail dropped) |
| generated-reading | checks show the estimator recovers a declared slope, not that the data satisfy the causal assumptions | simplified: refute-heading states the checks cannot detect a missing confounder |
| sensitivity-heading | sensitivity analysis asks how strong a confounder must be; reads RV of each ATE contrast and the slope; limit sentence | kept; benchmark comparison added (pilot lesson 4) |
| sensitivity-reading | RV assumes rho=1; equal outcome- and treatment-side strength moves estimate to zero; confidence-limit value; partial R² shares | simplified: sensitivity-heading names each side and the worst-case alignment, and reads the RV as "a confounder weaker than that on both sides cannot erase the trend; one strong on a single side still can"; rho defined in Details |
| sensitivity-reading | RVs 0.204/0.181, 0.420/0.394, 0.394/0.367; medium vs low reaches zero at the weaker strength | simplified: the slope's 0.394 and 0.367 kept ("a factor weaker than 0.394 on both sides cannot pull the slope to zero (0.367 for its lower 95% limit)"); the arm-contrast RVs dropped in round 3 (the board asks about the trend; the contrasts are fitted under Go deeper) |
| sensitivity-reading | slope bound uses the Riesz representer weighting each cadence by centred contact count over fitted probability | moved to Details (sensitivity-reading) |
| sensitivity-reading | slope confidence-limit value descriptive; limit_licensed False; OVB limit study registers one MSM row (binary treatment and outcome, modifier) | simplified: "False means no simulation study checks the slope's limits for this kind of fit"; the study details dropped (the limit sentence and study page give them) |
| sensitivity-reading | bound needs E[1/g] finite per cadence; finite here (truth.py) | moved to Details |
| sensitivity-reading | E-value reads an arm contrast; applies to contrasts, not slope | moved to Details |
| (new) sensitivity-reading | benchmarks: risk and age cf_d 0.57; in the worst case a confounder as strong as either leaves a range below zero; tipping cf_d 0.18 at cf_y=1 (the score-side-maximal case); at each benchmark's own rho (-0.34, -0.44) the range stays above zero; slope refitted without risk 0.148; support need cf_d 0; risk cf_y capped at 1 | new, from the printed benchmark, aligned bound and bisection (callback `_check_sensitivity`, with the witness that the rho=1 range crosses zero while the aligned range does not) |
| surface-heading | robustness value is worst case; simulated_confounding builds a common cause; swap of high and low labels in the upper s tail; outcome strength subtracts multiple of latent; each cell refits | simplified; the tail and sign mechanics moved to Details |
| surface-heading | arm_pair needed for three cadences; benchmark covariates risk and age | kept |
| surface-reading | table of cells: -0.0771/-8.98 SE, -0.1696/-19.74 SE, -0.1661/-19.33 SE | simplified: largest move -0.1696 (-19.74) kept |
| surface-reading | calibration lines a scale not a match; sign opposite to +0.916; treatment calibration 0.300 has no conversion | moved to Details (surface-reading) |
| surface-reading | slope positive in every cell, smallest 0.0991 | kept |
| surface-reading | induced association -0.0393, -0.1027; treatment cells with outcome 0 still move the slope, so relabeling not confounding | simplified: kept the relabeling conclusion; associations printed |
| surface-reading | outcome 0.9 adds less than 0.004; outcome alone -0.0124 (-1.44 SE) carried by a chance correlation 0.0372 | simplified: -0.0124 (-1.44) kept; 0.0372 in Details; "less than 0.004" dropped (redundant) |
| surface-reading | surface qualitative, not a bound, no adjusted interval; OVB bound is the worst-case counterpart | kept (Details, and "the number to report stays the bound") |
| method-evidence | fits use one draw; registered studies measure methods over repeated draws | kept (one-draw caveat once in interpret) |
| method-evidence | ordinary multi-arm TMLE study for the arm means; point-treatment MSM study for the trend; another law | kept (with what each covers) |
| method-evidence | no registered study covers three cadences, fitted nuisances, or simultaneous bands | kept |
| method-evidence | refutation readings descriptive; point refutation study covers two-arm ATE; generated readings L1 | simplified: stated in refute-reading and generated-reading |
| method-evidence | review probe is a script, not a registered study | simplified: "a simulation for this page" |
| interpret | slope meaning, population and intervention, uncertainty, line inadequate, support of the reading, diagnostics flagged, confounding tolerance, unverified assumptions | simplified: interpret prose; "what supports the reading" list dropped (each section gives it) |
| interpret | report the three means or contrasts beside the slope | kept |
| interpret | not-supported conclusions: per-contact effect; ten contacts; choose high; robust to confounding; refits show unbiased; covers at 95% in general | simplified: interpret (not the gain from any one contact, beyond six, worst-case confounding as strong as recorded ones, 94% in the page's simulation, overlap flag, both models accurate, one sample); "choose high", "refits show unbiased" and "the slope is in that score's units" dropped for the word budget |
| where-next | longitudinal MSM projection: design receives horizon; codes regimens; cross-fits by default with one pooled update per node | simplified ("cross-fits by default" dropped: a detail of another page) |
| where-next | sequential offers and time-to-event pages estimate the per-regimen parameters | kept |

## Review rounds

| round | commit | persona | accuracy | fixed in |
| --- | --- | --- | --- | --- |
| 1 | df777fb | persona-1.md (13 blocking) | accuracy-1.md (approve with changes, 3 major) | d745600 |
| 2 | d745600 | persona-2.md (14 blocking, mostly vocabulary) | accuracy-2.md (approve with changes, 1 major) | 4b27823 |
| 3 | 4b27823 | persona-3.md (7 main-path blocking; B1-B5, B7 addressed; B6 cf_d's meaning stays as its plain definition) | accuracy-3.md (approve with changes, 1 major: sufficient vs necessary RV reading) | c8c90f6 |

Stopped after round 3 (pilot expectation). The remaining persona flags are library vocabulary under Go deeper (level L1, calibration scales, label-swap mechanism) and the abstract meaning of `cf_d`, which the page defines and benchmarks against the recorded characteristics.
