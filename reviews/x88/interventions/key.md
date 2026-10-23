# X88 wave B: answer key and claim ledger for interventions.ipynb

Base: cleverly-tmle main b0a533eb (after #455). Rewrite branch: claude/project-thread-42ot6c.
Owner: cloud thread 42ot6c. The rewrite keeps every fit, learner, seed, size, and the order of
random draws; it changes markdown, prints (R12), and adds one sensitivity cell computation
(benchmarks of three covariates and a bisection for the screen, no change to any fit).

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | Which of three proposed navigation standards to adopt, by how much each would change the average 30-day transition score: the screen (offer only to patients above the average discharge risk) against offering to no one; the nudge (double each patient's odds of an offer) against current practice; the raise (half a level more navigation intensity, within a capacity of 5) against current practice, on separate data. | title, plan |
| Q2 | Screen: +0.115 on the 0-to-1 score (95% CI 0.105 to 0.124) against no offer, about two thirds of the 0.171 that offering everyone gives (the screen gives up 0.056, 0.048 to 0.065). Nudge: +0.025 (0.023 to 0.027) against current practice. Raise: +0.777 (0.751 to 0.803) on a separate composite score against current practice. Intervals cover sampling variation only. The three do not rank the proposals. | title, regime-fit-reading, incremental-fit-reading, dose-fit-reading, interpret |
| Q3 | Teams offered navigation more often to flagged (higher-risk) patients (0.581 against 0.383), and patients like them would score higher even without navigation, so the raw difference (0.199) exceeds the true effect of offering everyone (0.163). Also, offer-everyone is not any of the proposals. | data-reading, why-not-ate |
| Q4 | Consistency, no interference, no unmeasured confounding (the data cannot check these); overlap for the screen and the raise (partly checkable; the checks, which read the fitted models, found no problem for the screen or the capped raise); for the nudge, no overlap condition but an accurate treatment model, because the policy is built from it; the rule, multiplier, raise, and capacity fixed in advance; both models reasonably accurate for the intervals. | identify-reading, incremental-identify-reading, dose-identify-reading, regime-fit-reading, interpret |
| Q5 | The data cells (load own frame; drop `truth`, `law`, `dose_truth` lines); the study description (`StudyProtocol`, ten fields); column names, adjustment set and the rule in `identify`; the learners and `q_bounds` in `regime-fit`; the multiplier in `Incremental(2.0)`; the raise, cap, and columns in `dose-identify`; the learners and `density_bins` in `dose-fit`; the benchmark covariates in `bound`. | code comments in data, protocol, identify, regime-fit, dose-data, dose-identify, dose-fit, bound |
| Q6 | Do not rank the proposals (different references; the raise on other data and scale); the answers hold only for this cut-off, multiplier, raise, and capacity; the nudge answer does not cover running the nudge with estimated odds; the raise is not a dose-response value; nothing here bounds confounding for the nudge or the raise; the checks that break the result cannot detect a missing confounder; a hidden factor that explained all the remaining score variation would need an offer-side strength of only about 0.17, below `prior_utilization`'s 0.206, to pull the screen's lower limit to zero; a ranking needs one baseline, a joint interval, and costs; one simulated sample is not a general performance claim. | interpret, incremental-identify-reading, bound-reading, refute-heading |
| Q7 | "Offering navigation to everyone raises the average score by 0.171. Why can't the office use that number to judge the screen, the nudge, or the raise, and what does each proposal need from the data instead?" Answer: the office cannot staff offer-to-all; the effect is larger for higher-risk patients, so the screen's value depends on whom it picks (it keeps 0.115 of 0.171) and no rescaling gives it; the nudge and the raise start from what each patient gets today, against current practice. Needs: the screen, a real chance of the option the rule assigns for each kind of patient (overlap for the rule) plus outcome and treatment models; the nudge, no overlap condition, but an accurate model of today's offer chances, because the policy is built from them; the raise, a recorded continuous level, raised levels that occur among similar patients (overlap at the raised level, checked by the effective sample size and the density), a conditional density of the level, and a capacity fixed in advance. | why-not-ate, identify-reading, regime-support-heading, incremental-identify-reading, dose-identify-reading, shift-support-reading |

## Claim ledger

Fates: kept (cell), simplified (new cell and wording), moved to Details (dropdown in the named
cell), moved to a linked page, dropped (reason). Old cells refer to b0a533eb.

| old cell | claim | fate |
| --- | --- | --- |
| title | three proposals, each changes a different part of current practice and defines a different causal quantity | simplified: plan, why-not-ate |
| title | screen = offer only above population-average discharge risk; nudge = double each patient's current odds while teams keep their judgment; raise = +0.5 intensity unless above capacity 5 | kept: plan |
| title | office fixes rule, multiplier, raise, capacity before seeing data | kept: plan |
| title | two synthetic datasets; columns and outcome scales; raise needs a continuous exposure so uses its own data; do not compare its numbers | simplified: dose-data-heading, title |
| title | data have W, A, Y only; each proposal asks about a counterfactual score no row records | dropped: the potential-outcome framing is replaced by plain questions (plan); the reader needs the quantity, given in words |
| title | graph and arrow table: W → A (all covariates in offer data; risk and caseload in intensity data); W → Y; `caregiver_support` enters only Y (precision covariate) | simplified: plan graph prose. Which covariates enter A and the precision-covariate note: dropped (no reading uses them; the adjustment set is unchanged) |
| title | effect on logit scale grows with discharge_risk and depends on prior_utilization; intensity data quadratic in intensity; effect modification is why the screen keeps most of the gain | simplified: why-not-ate (higher-risk patients gain more here), data-reading via the 0.648 share in the output; quadratic Q: dose-fit-heading ("the outcome model matches how these scores were simulated") |
| title | no unrecorded common cause; data cannot test; the OVB bound in point-treatment is the analysis for an ATE | simplified: plan, identify-reading; the "no step measures it" sentence dropped because it is no longer true (bound runs on the regime contrasts) |
| title | no node after A other than Y; completed contacts and length of stay are not adjusted for | dropped from the rewrite's main path for the word budget; the protocol output still states "Analyze the offer regardless of completed contacts". (Restore in plan if the accuracy review asks.) |
| title | no deaths, censoring, or missing scores; a real program needs them (shared study design) | dropped: redundant with the protocol output's intercurrent-event line; the shared design link is in where-next via the index |
| plan | target population; each proposal is a contrast of mean 30-day scores between two counterfactual worlds; formula table | simplified: plan (plain questions) and interpret (population); formulas dropped (the reader needs the comparison, given in words) |
| plan | screen fit also estimates offer-to-all (ATE); office compares screen with offer to all; reference worlds differ, so do not rank | kept: regime-fit-heading, regime-fit-reading, title, interpret |
| plan | why the ATE does not answer: staffing; effect varies with risk so no rescaling; nudge has no static contrast; raise is not a dose-response value and needs support at every W | simplified: why-not-ate. "Not a dose-response value" dropped from main text (implied by "start from what each patient gets today"); restore in interpret if the accuracy review asks |
| plan | identification table: consistency, no interference, NUC needed by all; positivity by proposal (none for the nudge); policy fixed before the data | simplified: identify-reading, incremental-identify-reading, dose-identify-reading |
| plan | Kennedy (2019) Section 3.2 identifies the nudge without positivity | simplified: incremental-identify-reading (no overlap needed); locator dropped from the main text; Section 3.3 kept in nudge-model |
| plan | MTP section states the raise's support condition | kept as a link in dose-fit-heading Details |
| plan | method table: known rule adds no estimation term; nudge targets g as well as Q; raise's clever covariate is a density ratio, so it estimates a conditional density; cap declared | simplified: identify-reading (rule fixed in advance), incremental-identify-reading (policy built from today's chances), dose-fit-heading (density), dose-identify-reading (cap from staffing) |
| plan | gradient boosting for Q with 3-fold cross-fitting; q_bounds keep predictions in range; intensity fit in sample | kept: regime-fit-heading, dose-fit-heading |
| plan | terms table | simplified: each term defined where used |
| setup | fits pass learners, folds, seeds so a rerun reproduces | kept: setup-heading |
| setup-reading | outputs came from the printed version | kept |
| data-heading | navigation_data draws from nonlinear_bounded_dgp; law.expectation gives population values; screen truth computed in the cell | simplified: data-heading; generator name dropped (API detail) |
| data-reading | covariates independent standard normal; screen flags 1521 of 3000 | simplified: standardized scale; 1521 kept. Independence dropped (no reading uses it) |
| data-reading | current practice offers 0.581 vs 0.383; offer depends on W so the raw comparison is confounded | kept, with the new unadjusted-difference print (0.199 vs 0.163) |
| data-reading | law keeps offer probabilities in [0.05, 0.95], so each assigned arm has positive probability | moved to Details (regime-support-reading: "the simulated teams never offer with a probability below 0.05") |
| data-reading | values table: ATE 0.163, screen 0.105, share kept 0.648; screen keeps more than half because effect grows with risk | simplified: title (two thirds), why-not-ate; 0.648 is printed in the data output |
| protocol-heading | StudyProtocol records design before models run; starts from navigation_protocol; replace changes three fields | simplified: protocol-heading |
| protocol-reading | fingerprint printed; every result carries it | simplified: protocol-heading ("an ID that ties each result to the description"); hash not restated |
| protocol-reading | three fields changed; offer to none reuses the usual-support version; time zero unchanged | simplified: protocol-reading (options); version reuse dropped (implementation detail; the callback still asserts it) |
| protocol-reading | protocol states the rule in words; cannot check the Rule; reviewer must compare | kept: protocol-reading |
| identify-heading | Static, Rule, rule_kind="known"; fit accepts only known; reference is offer to none | simplified: identify-heading; "a fit accepts only this value" dropped (API constraint the reader does not need) |
| identify-reading | required nuisances Q and g; positivity for the regime; known function so no IC term | simplified: identify-reading; regime-fit-heading names the two models |
| regime-fit-heading | settings table and reasons: Q nonlinear; degree-2 logistic g not correctly specified (step in age); cross-fitting; q_bounds required for a cross-fitted continuous outcome; seed | simplified: regime-fit-heading bullets. "Not correctly specified (step in age)" and "q_bounds required or the fit refuses": dropped for the budget; the first is covered by nudge-model (calibration cannot show the right form) — accuracy reviewer to confirm |
| regime-fit-heading | contrast uses the joint influence curve because both estimates come from the same rows | simplified: regime-fit-heading ("its own interval"); failure-reading keeps the shared-rows reason |
| regime-fit-reading | summary names stacked CV-TMLE over 3 folds, propensity bound [0.0114, 0.9886] | simplified: bound moved to Details (regime-support-reading); construction dropped from prose (printed in the summary) |
| regime-fit-reading | estimates table; each interval contains its population value; screen by a narrow margin (0.10533) | kept: regime-fit-reading (numbers), narrow margin dropped for the budget |
| regime-fit-reading | probe: 117 of 120 coverage per regime | moved to Details (regime-fit-reading) |
| regime-fit-reading | offer to all instead of screen adds 0.056; costs offers to 1479 unflagged | kept |
| regime-fit-reading | simultaneous bands, critical value 2.212; use when a report reads both | simplified: regime-fit-reading |
| regime-fit-reading | support label experimental; no registered study covers this configuration | simplified: regime-fit-reading; method-evidence |
| regime-support-heading | a rule needs positivity only where it assigns; report reads the fitted g | simplified: identify-reading, regime-support-heading |
| regime-support-reading | needs attention empty; column meanings | simplified: new plain-labelled print and reading |
| regime-support-reading | bound 0.0114 caps a weight at about 88; max ratios 15.58, 35.73, 26.06 below the cap; truncation leaves weights unchanged | moved to Details (regime-support-reading) |
| regime-support-reading | targeting also updates Q at the assigned arm; the bound limits that update for rows with g below 0.0114 | dropped: a mechanics note with no reading the reader acts on; the Details states the cap and that it changed no weight |
| regime-support-reading | offer to all has the smallest ESS (947.7) because it needs offers where practice rarely offers; screen largest | kept |
| regime-support-reading | numbers describe the fitted model; min g 2.664e-06 vs law floor 0.05; that row's arm is usual support so no weight | moved to Details (regime-support-reading) |
| incremental-identify-heading | nudge assigns no fixed arm; campaign; teams keep their ranking; odds twice the current odds | kept: plan, incremental-identify-heading |
| incremental-identify-heading | reuses data and design; protocol changes three fields; Incremental(1.0) current practice, (2.0) doubles | kept |
| incremental-identify-reading | fingerprint 17aa1c666565ec98 | simplified: printed only |
| incremental-identify-reading | no positivity: clever covariate between 1/2 and 2 however small g | kept: incremental-identify-reading, incremental-fit print |
| incremental-identify-reading | the intervention is a functional of the law, so the fit targets g | simplified: incremental-identify-reading |
| incremental-identify-reading | not doubly robust; Kennedy (2019) Section 3.3; incremental section gives both properties | simplified: incremental-identify-reading; citation and link kept in nudge-model |
| incremental-identify-reading | in practice the program estimates g; sources do not establish inference for that realized policy | simplified: incremental-identify-reading ("this analysis does not cover the uncertainty of that step") |
| incremental-fit-reading | 0.025 (0.023, 0.027), population 0.024, 0.9 SE; probe recomputes 0.024137 | kept; 0.024137 dropped (the printed 0.024 suffices) |
| incremental-fit-reading | score-equation check has two fluctuation rows, both solved | dropped from the print and prose: machinery the reader cannot act on (the callback still asserts both rows solved) |
| incremental-fit-reading | calibration slope 0.9353 finds no problem; does not show the law's form | kept (0.94, SE 0.05) |
| incremental-fit-reading | probe table: degree-2 logistic 116/120, +0.00011 (0.00008), slope 0.93; booster 110/120, +0.00066 (0.00008), slope 0.94; booster eight MC SEs high; calibration did not separate; real analysis needs flexible calibrated g | moved to Go deeper (nudge-model) as prose; the advice kept in incremental-fit-reading |
| dose-data-heading | office sets an intensity at discharge; +0.5 unless above 5; make_shift_dose; four policies | simplified: plan, dose-data-heading |
| dose-data-reading | index with no physical zero; 5.1% below zero (law 5.6%) | simplified: dose-data-reading (5.1%); 5.6% dropped (UNPRINTED entry removed) |
| dose-data-reading | protocol calls the exposure an index; intensity given W normal with SD 1 | simplified: shift-support-heading ("these simulated levels" for the exp(-δ²) reference) |
| dose-data-reading | ey_policy, ate_policy; capped and uncapped +0.5 differ 0.7761 vs 0.8125 | kept |
| dose-identify-heading | keeps population, eligibility, horizon; changes six fields; outcome scale stated; treatment_kind continuous; Shift semantics; cap has no default | simplified: dose-identify-heading; "cap has no default" dropped (the code states every cap) |
| dose-identify-reading | fingerprint; strategies in fit order; protocol cannot check cap=5.0 | simplified: printed ID only; the reviewer check is stated once for the rule (protocol-reading) |
| dose-identify-reading | required nuisances Q and treatment density | simplified: dose-fit-heading (density) |
| dose-identify-reading | positivity for the assigned dose; an upper cap alone does not ensure it | kept |
| dose-identify-reading | policy known function; cap from staffing plan; a cap fitted from data is a different parameter | kept |
| dose-identify-reading | delta= and intermediate= assumptions do not apply | simplified: the print skips them (code comment says why) |
| dose-fit-heading | settings: degree-2 polynomial Q correctly specified for this law; real analysis does not know Q; registered study uses it; booster density, pooled hazard over bins, depth 2 etc.; scikit-learn early stopping above 10,000 rows | simplified: dose-fit-heading; early-stopping note moved to Details |
| dose-fit-heading | in-sample targeting; cross-fitted density ratio noisier; probe 3.91 vs 0.98; cross-fitted fit would need q_bounds | moved to Details (dose-fit-heading) |
| dose-fit-heading | fit can raise PositivityWarning, recorded and printed | simplified: dose-fit-reading |
| dose-fit-reading | two warnings for uncapped policies; rows above observed max 7.11; Q extrapolates; capped moves no row above 5 | kept |
| dose-fit-reading | absence of a warning is not a support check | kept |
| dose-fit-reading | estimates table; each interval contains its population value; +1.0 widest 0.131 vs 0.052, 0.048 | simplified: capped estimate and truth kept; the full table prints; widths dropped from prose for the budget |
| dose-fit-reading | result carries fingerprint 52fa85ddd9f40bc1 | dropped: the print is removed (R12); the callback asserts it on the result |
| failure-heading | capped and uncapped differ only above 4.5; two estimands; the gap measures the capacity's cost; contrast with joint IC | kept |
| failure-reading | cap holds back 2.5%; population gap 0.036; estimate 0.038 (0.029, 0.047) | kept |
| failure-reading | gap SE 0.0047 below each SE 0.0133, 0.0123; shared rows; do not judge a gap against one estimate's SE | kept (0.0133 quoted; 0.0123 printed) |
| failure-reading | gap small because few reach the cap; a fact about these data; capacity inside the bulk would separate more; office must state capacity; MTP section on estimated caps | kept; the link moved to dose-fit Details |
| shift-support-heading | one entry per policy; estimated density ratio; true Kish fraction exp(-δ²) for normal SD 1 | kept |
| shift-support-reading | needs attention names support; 2 and 3 zeros outside the bin range; describe fitted model; true density positive | kept |
| shift-support-reading | ESS table 100, 67.6, 70.9, 25.4 vs 100, 77.9, 36.8; larger raise strains; max ratio 43.3; smaller raise, cap, or larger sample reduces strain | simplified: shift-support-reading (67.6, 25.4, 36.8; advice); 43.3 printed only |
| shift-support-reading | estimated ratios more dispersed than true; mean ratio 1.04, 1.03, 1.08 runs high; probe coverage 114 to 117 of 120; means 1.03 to 1.05 vs 1.00 to 1.01 | moved to Details (shift-support-reading) |
| refute-heading | refute refits on changed data; placebo and subset, 20 refits each; other contrasts and random_common_cause skipped for cost; placebo on the nudge has null zero | moved to Go deeper (refute-heading), simplified; the nudge-null sentence dropped (cost note kept) |
| refute-regimes-reading | no verdict; registry has no row; nearest row named | simplified to the guide's plain wording |
| refute-regimes-reading | placebo mean +0.0009427, t 0.7714, p 0.45 | simplified (0.0009 against 0.1147; t printed) |
| refute-regimes-reading | subset 0.0026376 vs 0.0031383, ratio 0.84046 | simplified (0.0026 vs 0.0031) |
| refute-regimes-reading | reported SE averages 0.884 of the placebo spread; 20 draws estimate a spread within about a sixth | simplified: "within about a sixth" kept; 0.884 dropped (no longer printed; a 20-draw SE ratio the page does not use) |
| refute-regimes-reading | neither tests NUC; negative-control outcome needs a measure the offer cannot affect and the fit does not adjust for; prior_utilization is an adjustment column | simplified: refute-regimes-reading |
| generated-heading | generated-outcome check: replaces outcome, refits, compares with a declared truth | kept |
| generated-heading | per-contrast process table; Gaussian process refuses a bounded fit; plasmode uses a frozen model that is the true mechanism; raise has no plasmode (X82) | simplified: generated-heading; roadmap id dropped |
| generated-heading | 10 draws; about a minute and a half; warnings silenced | kept (10 refits; the warnings note is a code comment) |
| generated-reading | no verdict; 10 below the minimum of 400; L1; L2 needs 400 draws, over an hour | simplified: "descriptive", band set for 400 refits, over an hour |
| generated-reading | truths and means table; bias in SD units with intervals | simplified: generated-reading |
| generated-reading | marks outside the band reflect the draw count, not bias | simplified ("with 10 refits each interval is far wider than the band") |
| generated-reading | nudge se_ratio 0.6573, coverage 0.9, wide intervals | dropped: no longer printed (R12); 10-draw readings carry no conclusion |
| generated-reading | screen and raise withhold SE ratio and coverage (covariate part of the curve) | dropped: no longer printed |
| generated-reading | generated truths differ from real-data estimates; the check asks whether the estimator recovers the given number | simplified: generated-heading ("a simulated one whose true effect we know") |
| generated-reading | 400-draw probe: raise and screen null inside; screen and nudge outside the bias band; triage with fractional-logit; nudge inconclusive; two untested candidates | moved to Details (generated-reading), with the README numbers 0.495 and 0.2136 |
| sensitivity-heading | no diagnostic detects an unmeasured confounder; sensitivity analysis; two tools table | simplified: sensitivity-heading, surface-intro |
| bound | default-strength bound (cf_y = cf_d = 0.03, rho 1): bias 0.006909, bounds [0.10782, 0.12163]; offer to all 0.0099309 | dropped: a default strength is not a finding about these data; replaced by benchmarks against three recorded covariates (pilot lesson 4) |
| bound-reading | RV 0.3938, RVa 0.3647 (screen); 0.4050, 0.3777 (offer to all) | kept (0.394, 0.365; 0.405 in Details); RVa for offer to all printed only |
| bound-reading | no verdict; nearest registered row ate_regime[coin vs always] | simplified: Details ("no simulation study covers these limits for a regime contrast") |
| bound-reading | bound refuses the nudge (tilts the mechanism) and the raise (fitted density); E-value needs a discrete arm contrast | kept: bound-reading (main) and Details |
| (new) | benchmarks: prior_utilization 0.290 / 0.206, lower limit 0.0439; tipping cf_d about 0.17 at cf_y = 1; discharge_risk cannot be benchmarked because the rule reads it | new: bound, bound-reading, title |
| surface-intro | grid flips treatment of the top 10% latent; no outcome strength because a bounded fit's outcome strength is on the logit scale | kept: surface-intro |
| sensitivity-reading | flip moves screen to 0.085688, -6.1 SE; induced association 0.0415 small; latent does not enter score; misclassification | kept |
| sensitivity-reading | surface qualitative, not a bound; NUC rests on the recorded common causes; reviewer must judge e.g. caregiver availability | simplified: sensitivity-reading; the judgment point kept in bound-reading |
| sensitivity-other-reading | nudge -6.4 SE (flip carried into the tilt); raise -0.9 SE (dose perturbation); neither a bound; nudge has no bound | kept |
| method-evidence | three registered studies, each on another law (raise: the intensity law with another curvature); each supplies g or the density exactly | kept |
| method-evidence | checks are descriptive; generated outcomes below 400; review probe is not a registered study | simplified across the Go deeper readings |
| interpret | each estimate answers one proposal for the program population; pointwise Wald intervals | simplified: interpret |
| interpret | what each means and does not mean (other population or cut-off; estimated g; other multiplier; dose-response; other capacity) | simplified: interpret ("holds only for its own cut-off, multiplier, raise, and capacity"); incremental-identify-reading (estimated odds) |
| interpret | raise not comparable; screen and nudge have different references; a joint interval is needed; cleverly fits one class at a time | simplified: interpret ("do not rank"); the joint-interval sentence dropped for the budget (accuracy reviewer to confirm) |
| interpret | cost not recorded | kept |
| where-next | sequential pricing; MSM projections; point-treatment runs the bound this page cannot run | simplified; the "cannot run" clause dropped because it is no longer true (the bound runs on the regime contrasts) |

## Revisions

- Round 1 (accuracy-1): Q4 overlap wording, Q6 bound wording corrected; Q2 and Q6 claims (sampling variation only; not a dose-response value) restored on the page.
- Round 3 (accuracy-3): key still holds. Touch-ups: Q1/Q7 read "unit"/"intensity" for "level" and "unless that would pass the limit of 5"; Q5 adds the failure-mode comment; Q6 adds that the interval omits the error of a fitted odds model, and "one simulated sample" now sits in nudge-model; Q7 adds the two-thirds evidence in why-not-ate. Stale ledger rows are listed in accuracy-2 section 4 and accuracy-3.
