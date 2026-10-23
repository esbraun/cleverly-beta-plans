# X88 pilot: answer key and claim ledger for point-treatment-tmle.ipynb

Base: cleverly-tmle main b20827c6. Rewrite branch: claude/project-thread-dzkeym.

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | Whether offering transition navigation to every eligible patient going home from a participating hospital, rather than to no one, would change the average 30-day transition score (the ATE). | title, plan |
| Q2 | It would raise the average score by about 0.167 on the 0-to-1 scale, 95% interval 0.156 to 0.177 (sampling variation only). | title, estimate, estimate-reading, interpret |
| Q3 | The teams offered navigation more often to patients with higher discharge_risk, who would score higher anyway and also gain more, so the raw difference (0.198) exceeds the true effect (0.163). | association, association-reading |
| Q4 | Consistency, no interference, no unmeasured confounding (none checkable from data); overlap/positivity (partly checkable). Plus models reasonably accurate for the interval. | identify-reading, estimate-reading, interpret |
| Q5 | The data cell (load own frame, drop truth lines); the `covariates` list in the association cell; the protocol (StudyProtocol, ten fields); the outcome and treatment names in PointTreatment; the learners and q_bounds in the estimate cell; the benchmark names in the sensitivity cell. | data-heading, association-heading, protocol-heading, identify-heading, estimate-heading, sensitivity-heading |
| Q6 | Not the effect of completing the calls; not the ATT; not other hospitals; the checks that try to break the result cannot detect a missing confounder; a confounder that changes the weights far more than any recorded characteristic could overturn it; one simulated sample is not a general performance claim; the refutation checks give no pass or fail. | interpret, refutation-heading, refutation-reading, sensitivity-reading |
| Q7 | Q7 (amended by the accuracy review, round 1): "The main fit uses gradient boosting for both models. What happens to the estimate and its interval if you replace one of them, or both, with a plain linear or logistic model, and what does that mean for choosing models on your own data?" Answer: with one model flexible, TMLE stays close (misses 0.002 and 0.005, both intervals contain 0.163); with both linear it misses by 0.019 and the interval excludes the truth; a plain regression misses by 0.015. A real analysis cannot tell which model is right, so use flexible models for both. | failure-heading, failure-reading |

## Claim ledger

Fates: kept, simplified (new sentence or cell), moved to Details (dropdown in the named cell), moved to a linked page, dropped (reason).

| old cell | claim | fate |
| --- | --- | --- |
| title | the tutorial writes the question as an estimand and fits TMLE; the reference page gives parameter, influence curve, algorithm | simplified: estimate-heading names TMLE; reference link dropped from title (redundant: method-evidence links the CV-TMLE technical entry) |
| title | the offer is a bedside plan and two navigator contacts within 30 days; discharge teams decided, using a recorded risk process, not randomized | simplified: plan and title |
| title | variables table (W, A, Y timing; Y between 0 and 1; Y1/Y0 counterfactual, each patient shows one) | simplified: plan graph and data-reading; counterfactual notation dropped (the reader needs the quantity, given in words) |
| title | graph and arrow table: all four covariates enter g and Q; effect varies with covariates; no U by construction; no post-offer node | simplified: plan prose under the graph; functional forms moved to Details (failure-reading) |
| title | all four covariates are confounders; analysis must block the paths | simplified: plan |
| title | no mediator, censoring, missing outcome, death in this law | simplified: protocol-reading says no deaths; others dropped (redundant with the graph) |
| title | outcome mean is expit of a sum, so every covariate modifies the effect on the score scale; discharge_risk and prior_utilization also on the logit scale | dropped: theory not used by any reading; the effect-heterogeneity fact that matters is kept as ATT differs from ATE (plan, data-reading) |
| plan | sponsor decision; the question; ATE target population, intervention regardless of completed contacts | simplified: plan, protocol-reading |
| plan | ATT is a past-rollout question, ATC an extension question; three differ because effect varies with discharge_risk which drives the offer | simplified: plan (ATT differs because teams picked patients who gain more), data-reading (att, atc values) |
| plan | regression coefficient equals ATE only if regression correct and no effect modification | simplified: failure-heading (equals the average effect only when the linear model is right). Effect-modification clause dropped as covered by "right" model in this law |
| plan | identification assumptions table and how each is assessed | simplified: identify-reading |
| plan | "Why this method" table: point treatment needs no LTMLE; static contrast, true propensity in [0.05, 0.95] so no stochastic policy needed | dropped: method-choice rationale for a statistician; the propensity range claim is replaced by the fitted overlap reading (assessment-reading). UNPRINTED 0.05/0.95 entries removed |
| plan | no missing-outcome or censoring model needed | dropped: redundant (no missing outcomes in data) |
| plan | flexible learners because nonlinear nuisances | kept: failure-reading, estimate-heading |
| plan | cross-fitting because flexible learners overfit; registered study | simplified: estimate-heading, method-evidence |
| plan | q_bounds and logistic fluctuation keep predictions on scale | simplified: estimate-heading |
| plan | Wald interval from targeted influence curve | moved to Details (estimate-reading) |
| plan | terms table | simplified: each term defined where used (estimate-heading, identify-reading) |
| setup | fits pass learners, folds, seed explicitly so rerun reproduces | kept: setup-heading |
| setup-reading | outputs came from the printed version | kept |
| data-heading | synthetic law with known answer; real analysis has no truth; navigation_data draws make_nonlinear_bounded | simplified: data-heading; generator name dropped (API detail) |
| data-reading | scores in [0,1]; covariates independent standard normal, real ones correlated | simplified: standardized scale; independence dropped (no reading uses it) |
| data-reading | ATE 0.163, ATT 0.177, ATC 0.151; estimand choice changes the answer | kept |
| association-reading | 0.198 vs 0.163; discharge_risk 0.226 vs -0.219 | kept |
| association-reading | two mechanisms: untreated selection and effect growing with discharge_risk | simplified |
| protocol-heading | StudyProtocol records design in target-trial terms; fingerprint; navigation_protocol; real analysis uses StudyProtocol with ten fields | simplified: protocol-heading (ID ties results to the description) |
| protocol-reading | first line gives schema version and fingerprint | dropped: the persona does not need the schema line; the ID is mentioned once |
| protocol-reading | time zero before offer so eligibility cannot depend on offer; offer regardless of completed contacts; death counts as worst; no deaths in law | simplified: protocol-reading (eligibility clause dropped for length; the time-zero fact kept) |
| protocol-reading | outcome field is the evidence for q_bounds, fit cannot recover it | simplified: protocol-reading |
| protocol-reading | protocol does not store the contrast; typed estimand owns it | dropped: library-internal design note for contributors (example-notebooks.md keeps it) |
| identify-reading | formula E_W[Q(1,W)-Q(0,W)], needs Q and g | simplified: identify-reading in words |
| identify-reading | shared design supports consistency and no interference; unrecorded team judgment violates NUC and no estimator repairs it; also evaluate site, team, calendar, language | kept (identify-reading, sensitivity-heading) |
| estimate-heading | settings table | simplified: bullet list |
| estimate-heading | default HGB classifier too extreme below 10,000 rows | kept |
| estimate-reading | stacked CV-TMLE construction, pooled targeting | dropped from prose (the summary prints it; the persona flagged it as machinery) |
| estimate-reading | truncation bound [0.0114, 0.9886] | moved: truncation-heading |
| estimate-reading | 0.167, SE 0.0055, CI contains truth | kept |
| estimate-reading | probe 189 of 200, SE/SD 0.98, probe not a registered study | moved to Details |
| estimate-reading | asymptotically valid under positivity, independence, rate condition | simplified (both models reasonably accurate) + Details exact condition |
| failure-heading | double robustness via product remainder | simplified: failure-heading (either model right); product in Details |
| failure-heading | four estimators, expected behavior table | simplified: bullet list |
| failure-heading | plug-in equals regression coefficient; no IC interval | kept (coefficient), no-interval in Details table |
| failure-reading | misses 0.015, 0.002, 0.005, 0.019, both-linear CI excludes | kept |
| failure-reading | probe table over 200 draws; both-linear miss is bias; targeting with wrong g can move wrong Q further | moved to Details |
| failure-reading | summary.log labels TMLE fits as "Step 8" | dropped: a navigation note about the probe file's labels, no longer meaningful without step numbers |
| failure-reading | caution table: real analysis does not know which is consistent; one inconsistent: point can stay consistent, IC interval need not be valid, DR-TMLE in listed cases; one law not general | simplified: failure-reading + Details |
| failure-reading | flexible learners make consistency more likely, no guarantee | moved to Details |
| assessment-heading | support report, nuisance calibration, score check | simplified |
| assessment-reading | no attention; no unit at bound; min g 0.070385; ESS 0.869/0.903; slope 0.9564 SE 0.0662 not different from 1; verdict | simplified (rounded; new print with plain labels) |
| assessment-reading | slope below 1 means too extreme | kept |
| assessment-reading | fitted 0.0027 below 0.1 vs law 1.9%; no positivity verdict | kept |
| assessment-reading | score-equation check cannot show unbiasedness | dropped from prose: the output line is printed; the persona flagged it as machinery |
| truncation | default rule 5/(sqrt n log n); flat to 0.05; 0.2 moves to 0.1674; less than one SE; flat curve does not verify positivity | kept; rule in Details; section moved under Go deeper for the main-path budget |
| refutation-heading | refute alters data in a known way; no refutation sees an unmeasured confounder; table of tests; 60 refits | simplified |
| refutation-reading | L0 descriptive, no pass or fail; registry has no row; scope sentence names method TMLE | simplified to the guide's plain wording; scope-sentence detail dropped (library internals) |
| refutation-reading | placebo mean 0.0000, t 0.0208; leakage interpretation | simplified (t dropped from prose; printed) |
| refutation-reading | rcc shift -0.0206 SE; no reference law | simplified; "no reference law" dropped (replaced by descriptive wording) |
| refutation-reading | subset 0.0037 vs 0.0036, ratio 1.0209; cannot detect bias | simplified; "cannot detect bias" generalized to "none can detect a missing confounder" |
| refutation-reading | 100-draw probe numbers | moved to Details |
| generated-outcomes-reading | definition; declared law not page's law; Beta draw on q_bounds; truth 0.0923; means; bias interval; band; L1; calibrated at 400 | simplified, under Go deeper |
| generated-outcomes-reading | 400-draw probe results | moved to Details |
| generated-outcomes-reading | Gaussian law refused for this fit | simplified (the simulated score has to stay between 0 and 1) |
| sensitivity-heading | cf_y, cf_d, rho, RV, benchmark definitions; Chernozhukov gains as proxies | moved to Details; plain definitions in the main text |
| sensitivity-reading | RV 0.445, RVa 0.425; benchmark table; bounds exclude zero | simplified |
| sensitivity-reading | clipped cf_y = 1, finite bound because cf_d 0.0282 | moved to Details; main text keeps the consequence |
| sensitivity-reading | limitation table: nu^2 reads low, 5%, RV 0.431; 200-draw probe; benchmark is an analogy | moved to Details |
| sensitivity-reading | bound does not cover a confounder that changes the offer more than discharge_risk; program must judge | kept |
| evalue-reading | E-value 3.23/3.07; trade-off; standardization by 0.2324, RR 1.913 approximate; cannot say large; not a bound | kept, under Go deeper |
| simulated-confounding-reading | surface not a bound; axes definitions; anchor 0.1666; moves; induced association; misclassification; calibration rows; qualitative | simplified, under Go deeper; definitions in Details |
| simulated-confounding-reading | outcome axis moves at treatment 0 by chance association 0.0146 | moved to Details |
| method-evidence | registered study, this page's law; no study uses boosted learners or five folds; review probe not registered study; technical entry | simplified |
| interpret | answer, uncertainty, population and intervention, supporting evidence, unverified assumptions | simplified |
| interpret | does not support: completing contacts; ATT; other hospitals; stronger confounder; pass verdict; general performance | simplified (pass verdict in refutation-reading) |
| where-next | cross-fitting at network scale; collaborative for assignment variables; estimands; save/load; index | simplified |

## Round-1 accuracy findings and their fixes

Accuracy review 1 (REVISE; key APPROVE WITH CHANGES) is in `accuracy-1.md`. Fixes in the second draft:
plasmode draws offers from a logistic model fitted once (go-deeper); sensitivity strengths defined per side,
the benchmark condition in the main sentence, the tipping weight-side strength (about 0.24 at cf_y = 1) printed
by the sensitivity cell and asserted in check_refits; method-evidence rewritten to the registered study's actual
cells and moved under Go deeper (budget); weight cap, weights and effective sample size defined on the main path,
the PASS line read; L1 explained by the 400-refit minimum; "may not keep its 95% coverage"; "when the linear model
is right"; subset "for samples of that size"; covariates list named; the estimands link restored; truth.py named;
overlap added to the conclusion; "from the influence curve" restored in Details.

## Round-2 findings and their fixes

Persona 2 (9 blocking, 10 tells) and accuracy re-check 2 (APPROVE WITH CHANGES: N1 to N4). Fixes in the third draft:
the "for your own data" hints became code comments (data, protocol with the ten StudyProtocol keywords, identify,
estimate, sensitivity), which also frees main-path words; the protocol says it records the score's range, which
you pass to the fit as q_bounds (N4); the remaining protocol fields are read; "propensity" is defined; the
overlap reading says why the thin-edge gap matters little (true probabilities stay above 0.05); the outcome
model's R^2 is printed and read; the robustness value is compared with the benchmarks; rho = 1 is named as the
worst case (N2); the 0.2198 sentence is removed (N1) and the cf_y cap explained; nu^2 and gain are named as
inputs; "either benchmarked characteristic" (N3); At a glance states the sensitivity finding; one repeated
one-sample caveat removed from the estimate and failure Details; the stress surface states its purpose and
takeaway; headings "How strong would a confounder be on a risk-ratio scale?" and the grouped-patients link.
Retained tells: probe numbers in Details dropdowns (the guide puts probe numbers there).

## Round-3 findings and their fixes

Persona 3 (8 blocking, 2 of them under Go deeper; 12 tells; quiz Q1 to Q7 correct) and accuracy re-check 3
(APPROVE WITH CHANGES: R1 to R3). Round 3 is the last persona round under the guide, so the open flags go to
the maintainer with the pull request. Fixes in the fourth draft:

- R1 and the At a glance flag: the tipping strength is compared with all four recorded characteristics ("more
  than three times as much as any recorded characteristic"), with a test witness over the four benchmarks; At a
  glance says what the strength measures ("sway who got the offer").
- R2: the flexible-model caveat is restored in the failure-reading Details.
- R3: "at most 0.0578 over the strengths tried".
- The robustness value is read (first as "a confounder would need both strengths that large to erase the effect", which
  is false: one strong side can erase it. Corrected in cleverly-tmle #458 to "a confounder weaker than that on both
  sides cannot erase the effect", after interventions accuracy-1 E1).
- `cf_d` is the share of the weights' variation that only the confounder adds.
- "required nuisances" reads as helper models: outcome and offer.
- The protocol cell's comment gives each field a plain meaning.
- The "estimate with it left out" print line is removed.
- The generated-outcomes comment says how to choose the declared outcome's parameters for your own data.
- The simulated-confounding section states its question.
- Narration tells cut: "This cell compares", "Below,", "Three fields fix what the answer means.", "which
  Details explains"; one repeat of the missing-confounder caveat removed from the sensitivity heading.

Retained, with reasons in the pull request: the missing-confounder caveat at the plan, identify, refutation and
conclusion (each states what that step cannot show); probe numbers in Details (the guide puts them there);
backticked output tokens (they are the strings the reader searches for in the output); the simulated-confounding
grid numbers (Go deeper, read against the printed grid).
