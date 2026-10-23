# X88 wave B: answer key and claim ledger for cross-fitting.ipynb

Base: cleverly-tmle main b0a533eb (after the pilot #455). Rewrite branch:
`claude/project-thread-ejbx32`. Baseline review: `reviews/x88/baseline/cross-fitting.md`.

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | Whether offering transition navigation to every eligible patient going home from a participating hospital, rather than to no one, would change the average 30-day transition score (the ATE). | title, plan |
| Q2 | It would raise the average score by about 0.157 (about 0.16) on the 0-to-1 scale, 95% interval 0.147 to 0.168, sampling variation only. The team analysis is a separate simulated dataset with a different (top-box) outcome; its lesson is that a real network's reported analysis must declare teams. | title, estimate, estimate-reading, interpret |
| Q3 | Staff offered navigation more often to patients with higher discharge_risk, who score higher anyway, so the raw gap (0.185) exceeds the true effect (0.163). | data, data-reading |
| Q4 | Not checkable from the data: the recorded characteristics capture every common cause (no unmeasured confounding), an offer means the same plan for everyone (consistency), one patient's offer does not change another's score (no interference); and team practice must not change who gets the offer. Partly checkable: overlap (positivity). The interval also needs both models reasonably accurate, and, with teams, the team column declared and enough teams. | plan, identify-reading, estimate-reading, team-clusters-reading, interpret |
| Q5 | The data cell (load own frame, drop truth lines, the covariates list); the protocol (StudyProtocol, ten fields); the outcome and treatment names in PointTreatment; the learners and q_bounds in the estimate cell (binary: no q_bounds; continuous with no known range: an in-sample fit, CrossFitting(enabled=False), with models that cannot memorize their rows); cluster= for a group column; the benchmark covariates in the sensitivity-benchmarks cell. | data, protocol, identify, estimate, team-clusters, sensitivity-benchmarks |
| Q6 | Not the effect of completing the calls; not that every patient or team benefits (about 46% of teams in the team data have a negative average effect); the checks that try to break the result (Go deeper) cannot detect a missing confounder and give no pass or fail for boosted fits; do not prefer the tighter in-sample interval; a patient-level interval is too narrow when patients share teams. | refutation-reading, failure-mode-reading, team-clusters-reading, sensitivity-reading, interpret |
| Q7 | See below. | failure-mode-heading, failure-mode-reading, team-clusters-heading, team-clusters-reading |

Q7: "A colleague fits the same boosted models on all patients and predicts those same patients, and gets a tighter interval. Why should you not report it? And what else must change when patients share navigator teams?"

Answer: a boosted model fits its training rows closely, so its errors there look too small, and TMLE builds the standard error from them: the in-sample standard error is 0.73 times the out-of-fold one, and over 200 simulated repeats the in-sample interval contained the truth 153 times against 188 (it missed about one time in four). With teams, declare the team column (`cluster=`): each team stays in one fold, so no patient's predictions come from models trained on teammates (without it one team spans all 5 folds), and the standard error comes from team totals, 1.54 times larger here. A simulation study with teams of 10 found the patients-as-units interval covering 0.84125 against 0.9475. The number of teams sets the interval: 40 or more the usual interval, 10 to 39 a t-based one, 3 to 9 that t-based one marked experimental, fewer than 3 a point estimate only.

## Claim ledger

Fates: kept, simplified (new cell), moved to Details (dropdown in the named cell), moved to Go deeper (named section), moved to a linked page, dropped (reason).

| old cell | claim | fate |
| --- | --- | --- |
| title | regional network offers navigation; staff record four baseline variables at the discharge-home order; outcome at day 30; navigator teams deliver the offer | simplified: title, plan |
| title | variables table (unit, time zero, W, A, Y, counterfactual outcomes) | simplified: plan graph legend and data-reading; counterfactual notation dropped (the reader needs the quantity in words, given in plan) |
| title | staff do not assign at random; patients with different W get the offer at different rates | simplified: title ("Staff chose who got the offer"), data-reading |
| title | data synthetic with known truth, compared only to teach; steps 2-6 use a no-team law, step 7 a team law | simplified: title, team-clusters-heading |
| title | graph: W→A, W→Y confounders, adjust for all four | kept: plan |
| title | A→Y: the estimand measures this effect | kept: plan |
| title | U (team) → Y and modifies A→Y; outcomes dependent within a team; team becomes the independent unit | simplified: plan (team changes how much the offer helps), team-clusters-heading |
| title | no U→A: U is not a confounder, adjustment for W still identifies; with U→A no cluster declaration removes the bias | first half kept: plan; second half moved to Go deeper (surface-heading); see note 1 |
| title | no interference arrow | kept: identify-reading names conditions, interpret states it |
| title | no hidden common cause; data cannot verify; sensitivity measures strength | kept: plan, sensitivity |
| title | readmission and death after time zero, not in W; post-treatment adjustment removes part of the effect; death scored as worst; no censoring | dropped from this page: the point-treatment example covers post-offer variables; the protocol output still prints the death rule and the score regardless of readmission. Reason: redundant with the linked example and the printed protocol |
| title | decisions table | dropped: a table of contents (tell); the headings carry it |
| plan | sponsor's question; network-wide extension decision; ATE definition | simplified: plan |
| plan | target population, intervention, counterfactual outcome, estimand table | simplified: plan (ATE in words), protocol-reading (offer regardless of completed calls) |
| plan | estimand is the number the question asks for; link to Estimands | dropped: the page no longer uses the word "estimand" in prose; the link stays reachable from the point-treatment example. Reason: redundant |
| plan | simpler quantities: raw difference mixes effect with W difference | kept: data-reading with the printed 0.185 |
| plan | effect among offered describes selected patients | dropped: redundant with the point-treatment example, which prints ATT and ATC |
| plan | effect in one team describes one team; teams differ | simplified: interpret (46% of teams negative) and team Details |
| plan | identification formula psi = E_W[Q(1,W)-Q(0,W)] | simplified: identify-reading in words |
| plan | assumption table and how each is checked | simplified: identify-reading (only positivity partly checkable), interpret (the three uncheckable ones in plain words) |
| plan | why this method: point-treatment TMLE, no longitudinal | dropped: method-choice rationale for a statistician; the title and plan show one decision and one outcome |
| plan | static contrast; stochastic/shift would answer another question | dropped: same reason |
| plan | nonlinear Q and g need flexible learners; product rate condition | simplified: data-reading (curves and interactions need flexible models); rate condition moved to Details (estimate-reading, failure-mode-reading) |
| plan | flexible learners can fail the in-sample complexity condition; cross-fitting removes it | moved to Details: failure-mode-reading; the plain reason is the failure-mode-heading |
| plan | score in [0,1], declared q_bounds needed for cross-fitted continuous outcome | simplified: estimate-heading, estimate code comment |
| plan | cluster= role: whole teams per fold and team totals in the variance; enough teams | kept: team-clusters-heading, team-clusters-reading |
| plan | no missing outcome; no MSM | dropped: redundant (no missing outcomes; one contrast) |
| plan | Donsker; cross-fitting does not repair a slow learner, poor support, or confounding; CV-TMLE reference lists remaining conditions | moved to Details: failure-mode-reading; reference linked in where-next |
| plan | terms table (nuisance, targeting, outer fold, influence curve, cluster) | simplified: each defined where used (estimate-heading, identify-reading, team-clusters-heading); influence curve only in Details |
| setup-heading | fits pass learners, folds, seed explicitly so reruns reproduce | kept |
| setup-reading | outputs came from the printed version | kept |
| data-heading | navigation_data draws from make_nonlinear_bounded | simplified: generator name dropped (API detail) |
| data-reading | covariates independent standard normal | simplified: "standardized scale"; independence dropped (no reading uses it) |
| data-reading | Q and g nonlinear; effect varies with discharge_risk and prior_utilization; a main-terms model cannot represent them | simplified: data-reading (curves and interactions); effect heterogeneity dropped (not used by any reading on this page) |
| data-reading | true propensity between 5% and 95% | dropped from main text; Details (sensitivity-reading) keeps that nu^2 is finite only implicitly. Reason: replaced by the fitted overlap reading, which is what the reader can check |
| data-reading | score support belongs to the instrument | simplified: estimate-heading, protocol-reading |
| data-reading | law draws patients independently | kept: estimate-reading |
| data-reading | true ATE 0.163 | kept |
| protocol-heading | shared design; navigation_protocol unchanged | simplified: protocol-heading |
| protocol-reading | fingerprint same as the point-treatment page | simplified: protocol-heading (ID ties results to the description); the same-ID cross-page claim dropped from prose (the callback still asserts it) |
| protocol-reading | interference unit is the individual; shared team is a statistical dependence not interference; StudyProtocol has no field; cluster declaration cannot repair interference; competition for slots changes the estimand | simplified: protocol-reading (shared team is dependence, not interference); "a cluster declaration cannot repair interference" and the "competition for slots" sentence dropped for length, since interpret keeps the no-interference condition. See note 2 |
| identify-reading | summary prints formula, two nuisances, four assumptions; nothing names folds or learners | simplified: identify-reading; "nothing names folds" dropped (library design note) |
| estimate-heading | settings table | simplified: bullet list |
| estimate-heading | five folds keep the page fast; default ten | dropped for length: the code shows n_folds=5, and the default changes no decision on this page |
| estimate-heading | q_bounds fixes outcome scale before folds; without it held-out rows set the scale; cleverly refuses; declared_support name | simplified: estimate-heading and code comment (the refusal stated in the code comment, with its reason, the range would come from held-out patients; why the range is needed: the correction step works on the rescaled score; unbounded continuous outcome: in-sample with models that cannot memorize) |
| estimate-heading | default HGB classifier below 10,000 rows; link to development page | simplified: estimate-heading says extreme probabilities make extreme weights, so the treatment model is shallow and regularized; the 10,000-row threshold and link dropped |
| estimate-reading | construction line: stacked CV-TMLE, pooled targeting | simplified: the estimate code comment (psi is the estimate, p_value tests zero, the setup lines need no change); construction detail dropped (machinery) |
| estimate-reading | truncation bound 5/(sqrt(n) ln n) at n=3000; no unit reaches it | moved to Details (estimate-reading); "no unit reaches it" kept in assessment-reading |
| estimate-reading | 0.15731, SE 0.005444, CI [0.14664, 0.16798] contains 0.163 | kept (rounded) |
| estimate-reading | interval treats patients as independent; holds because no teams | kept |
| estimate-reading | probe 188 of 200, SE/SD 0.93 | moved to Details (failure-mode-reading table) |
| failure-mode-heading | same learners and support with CrossFitting(enabled=False) selects ordinary TMLE | kept |
| failure-mode-heading | in-sample vs CV-TMLE table: same estimand; complexity condition | simplified: Details |
| failure-mode-heading | mechanism: overfitting; residuals too small; variance too small; data reuse adds bias | kept: failure-mode-heading (plain), Details (bias) |
| failure-mode-reading | in-sample SE 0.73x; both cover; 1.9 and 1.0 SEs from truth | kept |
| failure-mode-reading | 200-draw table: 153 vs 188, 0.70 vs 0.93, -0.0024 vs 0.0003 | moved to Details |
| failure-mode-reading | in-sample misses about one in four; calibrated one in 20 | kept |
| failure-mode-reading | 90% of draws ratio 0.68 to 0.73 | moved to Details |
| failure-mode-reading | registered study: n=500, unpruned tree, 0.5225 vs 0.945; no coverage for other learners or laws | moved to Go deeper (method-evidence) |
| team-clusters-heading | 200 teams of 15; team practice changes gain | kept |
| team-clusters-heading | make_clustered: second law, two covariates, binary top-box outcome; risk difference; not the score ATE | simplified: the "different scale" clause cut; the second dataset and the top-box effect imply it |
| team-clusters-heading | team factor does not change who gets the offer | kept: plan |
| team-clusters-heading | 46% of teams negative mean effect (truth.py) | kept: interpret, Details |
| team-clusters-heading | units table (estimand, folds, variance) | simplified: team-clusters-heading prose |
| team-clusters-heading | shared effect modification; influence values move together; variance understates | simplified: team-clusters-heading |
| team-clusters-heading | logistic learners; true propensity main-terms logistic; Q misspecified (U enters through A interaction); estimate relies on correct propensity | main path (team-clusters-heading: the outcome model is deliberately too simple, the correction step leans on the true treatment model); the mechanism in Details |
| team-clusters-heading | binary outcome needs no declared support | kept: estimate code comment ("A binary outcome needs no q_bounds") |
| team-clusters-heading | protocol changes only the outcome field; new fingerprint printed | kept: the print label "ID of the team study description (new, since the outcome changed)"; the code comment says only the outcome changed |
| team-clusters-reading | 0.1237 and 0.1256 differ only because folds regroup; SE 1.54x; both cover 0.104 | kept; "both cover" left to the output's covers-truth column (a repeated caveat, persona T7) |
| team-clusters-reading | one team spans 5 folds without declaration; training rows not independent of predicted row; with it, 1 fold | simplified: team-clusters-reading |
| team-clusters-reading | both target the same population risk difference; patient variance ignores between-team variation | simplified |
| team-clusters-reading | registered clustered study: teams of 10, 0.84125 vs 0.9475; design effect grows with team size, not the number for 15 | kept (main) and Details (team size) |
| team-clusters-reading | m/(m-1) factor | moved to Details |
| team-clusters-reading | team-count rule table (40+, 10-39 t, <10 point only, fewer than folds) | simplified: prose; "fewer than folds" moved to Details. The base table was wrong below 10 teams; the rewrite gives 3 to 9: t interval marked experimental, fewer than 3: point estimate only (`_inference_status.py`, accuracy-1 finding 1) |
| repeated-folds-heading | fold split random; report dependence; repeats= runs complete estimator, median, variance includes spread | moved to Go deeper ("Does the random fold split matter?") |
| repeated-folds-reading | median 0.1567, SE 0.0055; single SE 0.005444 | moved to Go deeper (single-split SE given as "about the same") |
| repeated-folds-reading | SD 0.0004 = 0.0679 of SE; fold draw moves less than sampling; imprecise; no threshold; repeated evidence link | moved to Go deeper |
| assessment-heading | lists checks; support, nuisance, score reports; in-sample support | simplified |
| assessment-reading | Returned results are calculations, not passes | dropped: the trimmed print no longer shows that block |
| assessment-reading | score check passed, nothing needs attention | kept |
| assessment-reading | calibration slope 0.9611 | kept: printed 0.96, prose "near 1" |
| assessment-reading | smallest g 0.0239; no unit at the bound; treated ESS 82.5% | kept |
| assessment-reading | in-sample ESS 89.6% | simplified: 0.90 for the treated (printed per arm) |
| assessment-reading | calibration slope from logistic recalibration of out-of-fold propensities; 1 = spread matches | simplified: assessment-heading |
| assessment-reading | probe slope 0.90 to 1.01 | moved to Details |
| assessment-reading | ESS ratio is share of rows the weights are worth; no derived threshold | simplified: assessment-reading; "no threshold" replaced by warning signs (see note 3) |
| assessment-reading | reports describe fitted model; 0.0063 below 0.1 vs law 1.9%; under on 196 of 200; slope near 1 does not show tail | kept (main) and Details |
| assessment-reading | in-sample more even; higher on all 200; overfit propensities near observed arms; no reason to prefer | kept: assessment-reading (overfit probabilities near each patient's actual offer) and Details (200 of 200) |
| 1aa01f74 | refute refits on changed data | simplified: refutation-heading, now under Go deeper |
| 1aa01f74 | checks table (rcc with seed_spread, subset, held-design generated outcome, clustered plasmode) | simplified: bullets; generated outcomes moved to Go deeper |
| 1aa01f74 | five seconds per refit; default 20; team plasmode at 400 because GLM | kept: refutation-heading, plasmode-heading |
| 23c93e87 | neither prints verdict; registry calibrates on other methods; nearest row TMLE; replicate count and learner differ | simplified: refutation-reading, under Go deeper (no study backs random_common_cause for any fit, or subset for boosted models and 5 refits); the refutation Details dropdown removed; callback asserts the scope sentence |
| 23c93e87 | rcc -0.165 SE; paired spread 0.09499; seed spread 0.2008; mean ~4 SE from zero; consistent but less than a fold draw; imprecise | kept in Go deeper (refutation-reading): -0.165 SE, less than a new split; steady across refits; dropdown removed. "imprecise" and the printed 0.2008 and 0.0950 dropped from prose (restated digits, persona round 3 tell); the outputs print them |
| 23c93e87 | subset 0.0035138 vs 0.0035642, ratio 0.98586 (p=0.843); SE on scale; cannot indicate bias | simplified: 0.0035 vs 0.0036; p-value dropped (no decision uses it); "cannot detect a missing confounder" kept |
| 71659ec2 | BoundedAdjustmentOutcome draws Beta on q_bounds with held covariates and treatments; truth 0.1382 | moved to Go deeper (bounded-heading) |
| 71659ec2 | 10 refits average 0.13788; bias -0.07536 SD units [-0.6952, 0.5444]; SE ratio and coverage withheld (covariate part); 10 below 400, no verdict | moved to Go deeper (bounded-reading); the withheld reason in plain words, with its condition (the simulated effect varies across patients) |
| 71659ec2 | probe at 400 draws: 2,071 s; mean 0.13804; bias -0.03615 [-0.1341, 0.06185] inside; verdict passed; declared law only | moved to Details (bounded-reading) |
| dc7bd9d7 | team fit binomial; Bernoulli outcome; plasmode resamples whole teams; frozen treatment model; truth 0.11614; 28 s | moved to Go deeper (plasmode-heading); the frozen treatment model described as a logistic model fitted once (it is an unpenalized logistic regression, `_point_generated.py`) |
| dc7bd9d7 | bias 0.02134, SE ratio 0.9906, coverage 0.945 all inside; verdict passed; resembles the data, not their truth | moved to Go deeper (plasmode-reading) |
| dc7bd9d7 | no team intercept; cluster_sd only for Gaussian (roadmap X82) | corrected in Go deeper (plasmode-reading): the simulated outcomes have no team dependence at all, so the pass covers independent teammates only; roadmap id dropped (contributor detail) |
| affef4ed | bootstrap_stability applies to the repeated fit; not run (16 s per refit) | dropped: the check is not run, and naming an unrun check gives the reader nothing to act on; see note 4 |
| affef4ed | placebo left to the point-treatment tutorial | kept: bounded-reading (the shuffled-offer check, placebo) |
| affef4ed | negative control needs an unaffected measure; none | kept: bounded-reading, as a separate sentence (accuracy-2 finding 2) |
| affef4ed | no plasmode on the boosted fit (5 s, 400 draws) | kept: plasmode-heading |
| affef4ed | none tests no unmeasured confounding | kept: refutation-reading (Go deeper) |
| sensitivity-heading | no fold construction checks NUC; how strong must a confounder be | kept |
| sensitivity-heading | terms table cf_y, cf_d, rho, RV, nu^2 | simplified: sensitivity-heading (plain); definitions in Details |
| sensitivity-heading | bound scales with sqrt(sigma^2 nu^2); nu^2 finite; law nu^2 4.83 | moved to Details (4.83 kept; the scale formula dropped: the code no longer prints sigma^2, and the RV recomputation sits in the callback) |
| sensitivity-heading | default strengths 0.03 not calibrated; point-treatment page calibrates | replaced: this page now benchmarks all four recorded characteristics (lesson 4 of the pilot); the default-strength bound appears only for the repeated fit in Go deeper |
| sensitivity-reading | RV 0.419, RVa 0.398; at default strengths bounds exclude zero | kept (RV); default-strength sentence replaced by the benchmark bounds |
| sensitivity-reading | fitted nu^2 4.5363 below law 4.83; DR estimate expectation; reads low with propensity error; mean 4.50; 7% low makes bias scale ~3% low; RV 0.409 at law nu^2 | moved to Details; the 7%/3% arithmetic dropped (implied by 0.409 vs 0.419) |
| sensitivity-reading | numbers hold under the OVB model, worst-case alignment, fitted propensity; do not show no stronger confounder | simplified: worst case in the heading; "only people who know the program can judge" replaces the negative statement |
| 416596d8 | E-value 3.092 and 2.936; risk ratio 1.844; sd 0.2326; Chinn conversion approximations | moved to Go deeper (evalue-reading) |
| 416596d8 | equal-strength reading; recorded variables accounted for | moved to Go deeper |
| 416596d8 | E-value and RV measure the same assumption on two scales; neither tests existence | moved to Go deeper (evalue-reading: "Neither ... shows whether such a confounder exists"); the two-scales clause dropped for length |
| 5d478c62 | repeated fit bounds by median rule; [0.14773, 0.16557]; one-sided [0.13872, 0.17454]; RV 0.4134, 0.3925; agree to first decimal; no verdict on limits | moved to Go deeper (repeated-bounds-reading); interval numbers dropped (no decision uses them; the callback asserts them) |
| 5d478c62 | confidence-limits line appears only for median-rule; silence says nothing | the line kept (repeated-bounds-reading); the silence sentence dropped, since the single-split default bound is no longer printed |
| 2cc94633 | latent_level=cluster draws one value per team; flips treatment and outcome in upper tail | moved to Go deeper (surface-heading) |
| 2cc94633 | moves between -0.021569 and +0.02645; 0.88 of team SE; association at most 0.0142; misclassification | moved to Go deeper (surface-reading; "less than one team-level standard error") |
| 2cc94633 | qualitative; no bound; does not show no stronger team confounder | moved to Go deeper |
| 2cc94633 | "the level where the teams confound" (baseline flag B11) | fixed: the surface is framed as "what if team practice did sway who got the offer?" |
| method-evidence | one draw; registered studies table (stacked study on this law; clustered study on the team law) | moved to Go deeper (method-evidence prose) |
| method-evidence | no study uses boosted learners or five folds | kept |
| method-evidence | refutation readings descriptive; point-treatment refutation study covers other laws (20 covariates, 2,000 units) | simplified: covers other simulated data and models |
| method-evidence | review probe is not a registered study | simplified: "a simulation we ran for this page" wording |
| method-evidence | technical entry link | kept |
| interpret | estimate 0.15731 of the maximum score in the no-team law | kept (about 0.16) |
| interpret | population and intervention; not completed navigation | kept |
| interpret | Wald interval from the influence curve; independent patients | simplified: interval covers sampling variation; independence stated in estimate-reading |
| interpret | with teams: must declare; team interval [0.0667, 0.1845]; registered 0.84125 | simplified: interpret (must declare), team-clusters-reading (0.84125) |
| interpret | evidence list | dropped: the sections carry their own evidence |
| interpret | unverified assumptions incl. product-rate condition | kept: interpret (three), estimate-reading (both models reasonably accurate) |
| interpret | not every patient or team benefits (46%); no coverage claim for other learners; no stronger confounder | kept: interpret (46%); the one-sample sentence dropped as a repeated caveat (persona T7), since method-evidence says which studies back the method and that none uses this page's models |
| where-next | cross-fitting addresses only data reuse; product-rate condition; known mechanism removes it; DR-TMLE listed cases; collaborative TMLE | simplified: where-next; "a known assignment mechanism removes it" dropped for length (the CV-TMLE reference states it) |

Notes:

1. The plan cell keeps the first half: the team is not a confounder because it is assumed not to
   change who gets the offer. The second half, that if it did, declaring teams would not remove
   the bias, sits in surface-heading (moved after accuracy-2), and the surface section
   stress-tests that case.
2. Interference by competition for navigator slots: the no-interference condition stays in
   identify and interpret; the slot example was dropped for length.
3. "cleverly derives no threshold for the ESS ratio" is replaced by the qualitative warning signs,
   which are accurate (no number is given as a threshold).
4. `bootstrap_stability`: dropped as an unrun option.

## Amendments after accuracy-3

- surface-reading: the M9 clause now says the flip barely ties the hidden variable to a near-even offer at any strength (`simulated_confounding` docstring; association falls from 0.0142 to 0.0084).
- sensitivity: nu^2 is labelled as the estimated (doubly robust) average squared weight.
