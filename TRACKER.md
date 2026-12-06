# Tracker

Open work only: what is in flight, the priority order, the open rows, the local study queue, the
next free IDs and recent log lines. Read [README.md](README.md) first. A finished row leaves this
file in the PR that closes it ([guide/process.md](guide/process.md#closing-a-row)); its history is
in [archive/](archive/INDEX.md).

Edit only your own row's lines and add log lines at the end of the log. Row order numbers and IDs
never change.

## Priority

### Adversarial audit (Eric, 2026-12-06, first priority)

Roster approved by Eric 2026-12-06 21:46Z ("Approve, audits first"): rows open below; in-flight rows keep their threads but take compute only after wave 1 is staffed. Eric asked for a broad
adversarial sweep of every estimator, refutation, sensitivity analysis and plot: broken behavior
against what the docs, labels and catalog promise, and unusable slowness at 100,000+ rows and
100+ features with a scalable learner. Plan, checklists and thresholds:
[external-review/library-audit-2026-12-06/](external-review/library-audit-2026-12-06/README.md);
roster X145 to X183 (row order 126 to 164) in its `roster.md`. The audit rows rank first. Their
confirmed blockers and majors join the fix table below as `<ID>-F<n>` entries; the scaling rows
below take the audit's 100k x 100 evidence per chokepoint (plan section 7).

| wave | rows |
| ---: | --- |
| 0 | X145 harness, composition fuzzer, support cross-check |
| 1 | X146 learners, X147 study API and data, X148 results and saved artifacts, X149 inference, X150 point TMLE, X163 LTMLE, X168 discrete survival, X172 refutation (row-set and noise), X182 catalog and label cross-check |
| 2 | X156 MTPs and densities, X158 dose-response and MSM, X159 EP learner, X175 omitted-variable sensitivity, X176 sensitivity bounds, X177 positivity and balance, X178 diagnostics, X180 result plots, X181 diagnostic plots |
| 3 | X151 sampling designs, X152 estimand extensions, X153 C-TMLE and DR-TMLE, X154 adaptive TMLE, X155 Riesz, X157 incremental, X160 targeting curves and ranking |
| 4 | X161 learned rules, X162 mediation, X164 SDR, X165 learned regimens and blips, X170 continuous-time survival, X173 generated refutations, X179 nuisance validation tools, X183 datasets |
| 5 | X166 non-TMLE auxiliaries, X167 Deep LTMLE, X169 survival C-TMLE, X171 continuous-time longitudinal, X174 structural refutations |

### Fixes first (Eric, 2026-11-11)

After the work in flight finishes, the fix rows take threads and study compute before any feature
row. Runner briefs for fix studies are headed "PRIORITY: fix study". A feature row starts only when
every unblocked fix row has a thread. A defect that a fix thread finds outside its own cells joins
the fix table at the rank its harm sets.

Within the fixes, confirmed defects come first, then intervals that cover below their level on
outputs labelled `supported`, then intervals already labelled experimental, then test-design
faults, then shipped options that no registered study measures. A red cell closes only by its
owner's acceptance in the roadmap's Red-cell owners table. Prefer a correction that improves the
interval users get, with its own registered study, over a rerun at a larger size. The red-cell
rule holds: no margin, law, budget or cell changes to pass a test.

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 1 | X147-F1 | blocker: `treatment_adjustment` naming a column dropped as a duplicate empties the treatment model; biased estimate reads `supported` (`findings/X147-F1.md`) | fix merged with a regression witness | none |
| 2 | X163-F4 | LTMLE: a structural positivity violation (non-followers with g near 0) gives a `supported` estimate and no warning; point warns ([finding](external-review/library-audit-2026-12-06/findings/X163-F4.md)). Owner: X163 thread | a node-level check over every at-risk unit warns and reports, with a regression test and a deliberate-mutation witness, merged | none |
| 3 | X163-F1 | Longitudinal containers crash on string and categorical covariates (integer-category `Categorical` silently read as codes); point one-hot encodes ([finding](external-review/library-audit-2026-12-06/findings/X163-F1.md)). Owner: X163 thread | encoded as the point family does, wide and long panel, with tests, merged | none |
| 4 | X147-F2 | major: C-TMLE listed for RR, OR and EY crashes at its default `selection_estimand` (`findings/X147-F2.md`) | fix merged (same thread as X147-F1) | none |
| 5 | X147-F3 | major: a missing numeric cluster id becomes one more cluster (`findings/X147-F3.md`) | fix merged with a regression test (X147 thread) | none |
| 6 | X172-F2 | major: the placebo on a case-control (design I) fit permutes within outcome strata, keeps the treatment-outcome link and flags every sound analysis ([finding](external-review/library-audit-2026-12-06/findings/X172-F2.md)). Owner: X172 thread | unrestricted permutation on design I with an exact-law witness and a within-strata mutation control replacing `test_placebo_permutes_within_strata`, merged | none |
| 7 | X172-F1 | major: a continuous negative control on a point fit with a classifier outcome learner crashes with a raw scikit-learn error after the other tests' refits ([finding](external-review/library-audit-2026-12-06/findings/X172-F1.md)). Owner: X172 thread | refused in preflight (or a declared regression learner), `planned_refits` refusing the same, docs sentence fixed, merged | none |

Not scheduled as fix work: owners whose reading finds no defect and whose interval errs wide or
already reads experimental or refused. They close only when their study regenerates for another
reason: `X19-competing-calibration`, `X13-finite-sample`, the three `X26-` owners,
`mtp-point-calibration`, `mtp-pricing-learned-density`, `mtp-longitudinal-limits`,
`X92-paired-conservative`, `X45-finite-sample`, `X39-below-tail-size`, `X16-plugin-variance`,
`RM18-fixed-weights`, `X41-negative-control` (a declared negative
control), `adaptive-iptw-flexible-learner` and `X20-bootstrap`.
`F18`, `F19` and `F27` need new theory and stay future investigations.

### Scaling at wide p (Eric, 2026-12-03, priority)

Eric asked where 1M rows with several hundred features breaks down and called the resulting rows
priority. They rank below the adversarial audit and the fix table, and ahead of the feature rows. Each
takes the audit's 100k x 100 evidence for its chokepoints as it is filed (audit plan section 7),
confirms the 1M x 500 diagnoses, and writes a comparison plan under the scaling review procedure. Findings and clean passes:
[external-review/scaling-review-2026-12-03/](external-review/scaling-review-2026-12-03/README.md).

| rank | row | chokepoints | why this rank |
| ---: | --- | --- | --- |
| S2 | X136 Covariate-matrix copies, memory preflight and saved size on point routes | about 3.1 copies of X plus the frame on every point fit, no preflight, `n_jobs` copies, fingerprint copies, X saved twice | every user's default path |
| S3 | X138 Built-in learner kernels and default-stack cost | GLM Gram-Schmidt and alias checks, screener, L1 path, candidate-major SuperLearner gathers, no cost gate; default forests about 900-1,700 CPU-h | the learners every route calls |
| S4 | X137 Longitudinal history designs and pooled stacks | R+2 live history designs and per-(fold, regimen, node) rebuilds, sequential baselines, g-formula projections, pooled stacks, panel ingestion loop, Deep LTMLE padding | blocker on 16 GB for every longitudinal route |
| S5 | X143 Sensitivity, balance and refutation | benchmark-covariate calibration about 50 copies of X, plugin nu2 stack, quantile LP, balance copies, refuter per-draw copies | first diagnostics users run |
| S6 | X142 Continuous-treatment densities and density checks | binned density never fits at p 500, sparse route off above p about 22, ratio and `DoseSecondOrder` copies, coverage test SVD | refuses cleanly today |
| S7 | X140 Collaborative covariate searches | greedy C-TMLE p(p+1)/2 fits per branch and unbounded cache; SurvivalCTMLE 2p^2 solves | mostly guards and memory; the search is the analysis |
| S8 | X141 Wide dictionaries | adaptive TMLE p^2/2 dictionary, Riesz J^d dictionary, blip kron design | partly intrinsic; refuses or needs analysis choices |

### Features after the fixes (Eric, 2026-11-05, updated 2026-11-11)

Rows are scored for routine use by four audiences: marketing, clinical trials, policy and
performance evaluation, and applied economics. Reach (0 to 4, counts twice), default path (0 to
2), unlocks (0 to 2), readiness (0 to 2) and cost (0 to 1). A dependency goes first; a wrong
published number jumps the queue; a missing comparator never lowers a score; readiness and cost
order rows within a tier only.

| rank | tier | item | note |
| ---: | ---: | --- | --- |
| 7 | 2 | X6 continuous-time survival and competing risks | row 58, what X91 part G (merged #636) left open: the early-time SE finding, one-cause and >2-cause studies, result methods (curve, ratio, RMST), bootstrap, time-varying treatment, `concrete` comparator |
| 14 | 3 | X11 remaining parts | |
| 17 | 5 | X5 mediation | on R1 where it helps |
| 18 | 5 | X2 replicate-weight designs | |
| 19d | 5 | X131 survival nuisance calibration, then X132 inverse-weight calibration and tested balance, then X133 rate double-robustness falsification test | Eric approved the split 2026-12-02; rows 112 to 114, queued behind the open rows (P1 4b, R1, X94, X54 (l), X5 PR 2, X2 PR 2, X130, X6 (a2), X11 (b2)(2)). Order follows the survey's priority (X131 high, X132 and X133 medium); none depends on an open row except X132 Part C's `mediation` (after X5) |
| 20 | 6 | on demand: X10, X28, X36, X50 to X53, X55, X57, X58, X60 to X66, X7 comparator and follow-ups, X78, X82 remaining parts, X85, X87, X92 remaining requests, X95, X98, X105 | start when a user or a higher row needs one |

Ranks 1 to 4c (P1, X90, X92, X93) and 11 (X76, now Fix-8) are done or moved, and ranks 12 and 13
(X71, X73) were removed with the other non-TMLE items (Eric, 2026-11-14); the numbers stay so older
references still resolve.

### Proposed, waiting for new rows to reopen

- Harness: offer R1's control-variate SE-ratio leg (R1 plan rev 8, 5.1; implemented in cleverly-tmle `tests/studies/riesz_sizing.py`) in `guide/studies.md` "Sizing" and method-benchmarking for any study with an exact efficient influence curve. Open question: opt in per study, or replace the empirical leg where available. Existing verdicts are not moved. Origin: R1 rev 8, adopted for R1 by Eric 2026-11-30; the coordinator raises it with Eric.

## In flight

None outside the open rows below. Band-finite-sample wave 2 closed on 2026-11-28: it read flip
under the paired rule and was installed with cleverly-tmle #629 (see `archive/INDEX.md`).

## Open rows

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 43 | X94 part D: opt-in improved Deep LTMLE joint fit (full-path targets, seed ensemble, stacked initial) and study S-d `deep-ltmle-stack` | PAUSED 2026-12-05 (usage). S-d primary DONE and read: registers with a conservative SE (risk_always) and a 0.22 SD learner-remainder bias limit on ate_t5 (`rows/X94/sd-primary-reading.md`); artifacts on cleverly-tmle `claude/project-thread-icanou` 04b9844fd6 | cloud thread "Fix joint learner interval width" | after the pause: red-cell owner rows, method-evidence page, support row, cleverly-tmle PR. Handoff `rows/X94/progress.md` |
| 58 | X6 Continuous-time survival and competing risks: what X91 part G left open (roadmap X6 (a) to (f)) | plan `rows/X6/plan.md`; progress `rows/X6/progress.md` (copied 2026-11-28 from plans branch `claude/project-thread-jceyf4`). Merged: C (#664), assessment (#657), A (#723), B (#725), D (#730, bootstrap, every kind experimental), jump bound (#732), bootstrap declaration (#744), band-less bootstrap speedup (#746), in-sample supported from 1,000 units (#751), bootstrap registration (#891, in-sample record 12/12 gated rows pass; harness `account_failures` fix and recount), bootstrap lesson (#897), cross-fitted bootstrap record (#966, reported), E1 and E2 continuous-time longitudinal TMLE with its study (#863, #871, #872; the one lost E2 fit accepted by exception, Eric 11-26). F `concrete` phase (#967; item 64 record, all three gated readings pass). Open: (a2) corrected first-quartile interval, plan `rows/X6/plan-a2.md` rev 7; declared run done 12-03 (f3b7e3cd): no-ship (no first-quartile gain over shipped), all gates pass; no-ship applied and record registered, PR A2 #987 merged 12-03 | cloud thread "Continue X6 part (a2)" (h3vi15); earlier "Add continuous-time survival and competing risks"; bootstrap registration: cloud thread "Register X6 bootstrap results" | none for (a2) until a derived candidate exists; idle branches claude/x6-a2-run, -pilot, -shard-1..4 go to hygiene |
| 63b | X11 (b2)(2), the other compositions of roadmap part (b2): survival or repeated outcomes, non-binary nodes, msm=, SDR/IPSI, another regimen beside it, repeats, n_folds=1, weights, id=, Markov order, one-step, a selector as node-1 regression, the optimal-rule value at more than two nodes | blocked on a source audit; split from row 63 on 2026-11-30 | none | the source audit |
| 96 | X126 Informative visit processes (self-censoring) and pooled longitudinal curves: parked, not scheduled and not a roadmap item (Eric, 2026-11-25) | parked; pick-up notes `rows/X126/scope.md`, full detail in `rows/X126/sources.md` and `sources-2.md` | none | do not claim without a new decision from Eric |
| 104 | X2 Replicate-weight designs | claimed 2026-11-29; roadmap X2. Sources `rows/X2/sources.md`, `sources-local.md` (plans #979). Plan rev 6.1 `rows/X2/plan.md` (reviews `plan-review*.md`, loop ended; X129 learner policy applied): `ReplicateDesign` (BRR, Fay, JK1, JKn, bootstrap, other), linearized replicate variance by default, opt-in GLM refit (`replicate_refit_plugin`); two PRs. PR 1 code on cleverly-tmle `claude/project-thread-xe2yph` (implementation reviews `impl-review*.md`, loop ended). S1 `replicate-weight-tmle` declared (`rows/X2/s1-declaration.md`; 2 shards, about 111 CPU-h with margin; design reviews `design-review*.md`, review 6 queue as is); pilot read clean (`rows/X2/s1-pilot-reading.md`); S1 run, read and registered (`rows/X2/s1-reading.md`: 54/54 gated green, floor stays 15, 12 rows `T59`; post-run review `post-run-review.md` remediated). Progress `rows/X2/progress.md` | cloud thread "Deliver X2 roadmap row" | PR 1 merged (cleverly-tmle #951, 11-30); PR 2 merged (cleverly-tmle #979, 12-02: LTMLE, SDR, IPSI and binned-survival replicate variances; S2 `replicate-weight-ltmle` registered, rows `G67`). Python studies done; open only for the R comparators (non-blocking, local queue). Idle branches to prune: tmle `claude/project-thread-fx9gox-s2-run`, `-s2-run-ckpt`, `-s2-pilot` |
| 105 | X5 Natural and interventional mediation effects | claimed 2026-11-29; roadmap X5 (Díaz et al. 2021, `medoutcon`; Hejazi et al. 2023 IPSI, `medshift`). Plan rev 9.0 `rows/X5/plan.md`; PR 1 cleverly-tmle #948 merged 2026-11-30; PR 2 (IPSI) #983 merged 2026-12-03 (475340fe), studies `mediation-incremental` and `mediation-incremental-slow-g` registered (all gated rows pass). Progress `rows/X5/progress.md` | idle; open: the R `medoutcon` and `medshift` comparator runs (local, non-blocking) and the remaining compositions in roadmap X5 | queue the comparator runs on the local RC queue when capacity is free; X132 Part C's `mediation` is unblocked |
| 109 | X54 Few-cluster intervals: part (l), cells for the other estimates below the default floors | claimed 2026-11-29 after parts (j) and (k) closed (cleverly-tmle #921, plans #1077); roadmap X54 part (l): ATT, ATC, `rr`/`or`, a second `LTMLE` contrast, dynamic regime mean, survival and competing-risk curves, working-model coefficients, other panel designs. Plan `rows/X54/plan.md` (studies S-l1 `few-cluster-point-estimands`, S-l2 `few-cluster-longitudinal-designs`, S-l3 `few-cluster-longitudinal-msm`; three PRs). Progress `rows/X54/progress.md` | cloud thread "Measure few-cluster floors for other estimates" | PR 0 merged (#942); confirmation not confirmed (`diag/l-confirm/`). PR 1 merged (cleverly-tmle #949). S-l1 merged (cleverly-tmle #1001, 2026-12-05): ATE floors 9/9/8/9, arm mean 15, `POINT_ESTIMAND_FLOORS` for 121 keys. Next: S-l2 and S-l3 (about 5,000 CPU-h together); PAUSED 2026-12-05 (usage). Eric asked for a shorter redesign first: notes in `rows/X54/study-shortening-l2-l3.md`. Hand-off notes are in progress.md, 2026-12-05 03:4x |
| 112 | X131 Survival nuisance calibration: censored PIT (D-calibration) of the fitted survival and censoring curves, global then local, then longitudinal and continuous-longitudinal forms; TMLE estimators only (Eric 2026-11-30); scope `rows/X131/scope.md` | in progress (thread "Resume X131 Parts B and C"); Part A done: censored PIT merged 2026-12-04 (cleverly-tmle #991, ee5d248d; study `survival-calibration-continuous`, all gates pass), engine underflow fixes #986 and #989, bootstrap underflow screen and rerun of the 52 flagged bootstrap fits #1000 (db62f9e7; no verdict moved); plan `rows/X131/plan.md`, rerun plan `rows/X131/plan-bootstrap-rerun.md`; progress `rows/X131/progress.md` | #981, #986, #989, #991, #1000 | Parts B and C resumed 2026-12-06 (thread "Resume X131 Parts B and C"); Part B plan `rows/X131/plan-B.md` rev 1, plan review next; then Part C plan |
| 113 | X132 Inverse-weight calibration and tested balance: binned inverse-weight identity and intervals on the balance tables, per mechanism and node; TMLE estimators only (Eric 2026-11-30); scope `rows/X132/scope.md` | Part A (`point`) merged 2026-12-04 (cleverly-tmle #998, 73047960; study `inverse-weight-calibration`, 19 gated cells pass). Parts B (`plan-B.md` rev B4, longitudinal and blip) and C (`plan-C.md` rev C4, remaining families and designs) planned and reviewed, final for implementation (Eric chose to plan them, 2026-12-04); progress and handoff `rows/X132/progress.md` | none (Eric chose separate families, 2026-12-04) | Part B merged 2026-12-05 (cleverly-tmle #1003, 7fec4e78; study `inverse-weight-calibration-longitudinal`, 106 gated cells pass); Part C families code in progress on the row branch (2.1 to 2.5, 2.7), paused at Eric's usage pause 2026-12-05; next: targeted tests, docs, review, P0-C
| 114 | X133 Falsification test of rate double robustness (Liu, Mukherjee and Robins HOIF test) for cross-fitted point TMLE fits (TMLE estimators only, Eric 2026-11-30); pilot and derivation gates; scope `rows/X133/scope.md` | split approved by Eric 2026-12-02; claimed and queued (features rank 19d, after X132); split reviewed; progress `rows/X133/progress.md` | none (queued) | when a thread is free: read Liu, Mukherjee and Robins (arXiv 1904.04276) first-hand via the local research thread, then run gate 1 (the pilot) |
| 117 | X136 Covariate-matrix copies, memory preflight and saved size on point-treatment routes at 1M rows x hundreds of features (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X136/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X147, X148, X150, X151, X152, X160, X161, X162, X164) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 118 | X137 Longitudinal history designs and pooled stacks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X137/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X157, X163, X164, X165, X166, X167, X168) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 119 | X138 Built-in learner kernels and default-stack cost at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X138/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X146) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 121 | X140 Collaborative covariate searches (C-TMLE, survival C-TMLE) at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X140/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X153, X169) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 122 | X141 Wide dictionaries: adaptive TMLE, Riesz representer, blip projection (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X141/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X154, X155, X159, X165) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 123 | X142 Continuous-treatment densities and density checks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X142/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X156, X158, X166, X179) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 124 | X143 Sensitivity, balance and refutation at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X143/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X172, X173, X174, X175, X176, X177, X178, X179, X181) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 125 | X144 Opt-in double cross-fitting for point TMLE: each nuisance on its own split, targeting on a third, roles rotated; other routes refuse; scope `rows/X144/scope.md` | queued: Eric approved 2026-12-04 (decision card in thread "Assess paper for nuisance handling") to start after the no-new-rows pause lifts | none | when rows reopen: read McClean et al. (arXiv 2403.15175) and Newey and Robins (arXiv 1801.09138) first-hand via the local research thread, then the plan |
| 126 | X145 Audit harness, composition fuzzer and support cross-check (adversarial audit, wave 0) | approved 2026-12-06; scope `rows/X145/scope.md` | none | build the harness, fuzzer and support cross-check |
| 127 | X146 Learners, cross-fitting and the user-learner contract (adversarial audit, wave 1) | approved 2026-12-06; scope `rows/X146/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 128 | X147 Study API and data ingestion (adversarial audit, wave 1) | audit in progress (thread "Audit Study API and data ingestion"); C1-C5, C7 probed at cleverly-tmle 7fec4e78; findings review clean; F1-F3 in the fix table, minors F4-F11 for a batch PR; scale cells wait on X145 | none | scale cells with the X145 harness and `rows/X136/audit-evidence-X147.md`; F3 fix; minors PR |
| 129 | X148 Result surfaces, summaries and saved artifacts (adversarial audit, wave 1) | audit phase (thread "Audit result surfaces and saved artifacts"); C1-C5 and C7 done on main 7fec4e78, findings X148-F1 to F9 (8 minor, 1 nit, no blocker or major) | none | scale cells on the X145 harness and `rows/X136/audit-evidence-X148.md`; fuzzer and cross-check readings; findings review; minors PR |
| 130 | X149 Inference plumbing (adversarial audit, wave 1) | approved 2026-12-06; scope `rows/X149/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 131 | X150 Point TMLE: core targets and targeting options (adversarial audit, wave 1) | audit phase ("Audit point TMLE core targets"); findings X150-F1 to F6, review clean, no blocker or major | none | C6 on X145 harness; X136 evidence; minors PR |
| 132 | X151 Point sampling designs (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X151/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 133 | X152 Point estimand extensions (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X152/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 134 | X153 Collaborative TMLE and DR-TMLE (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X153/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 135 | X154 Adaptive TMLE with external data, and adaptive IPTW (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X154/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 136 | X155 Riesz-representer TMLE, point and longitudinal (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X155/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 137 | X156 Continuous modified treatment policies and densities (adversarial audit, wave 2) | approved 2026-12-06; scope `rows/X156/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 138 | X157 Incremental and known stochastic interventions (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X157/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 139 | X158 Dose-response curve and MSM projections (adversarial audit, wave 2) | approved 2026-12-06; scope `rows/X158/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 140 | X159 Conditional effects and the EP learner (adversarial audit, wave 2) | approved 2026-12-06; scope `rows/X159/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 141 | X160 Targeting curves, external scores and exposure ranking (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X160/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 142 | X161 Learned and optimal treatment rules (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X161/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 143 | X162 Mediation (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X162/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 144 | X163 LTMLE: end of study, regimes, MSMs and panel ingestion (adversarial audit, wave 1) | audit in progress (thread "Audit LTMLE regimes, MSMs and panels"); C1-C5, C7 probed at cleverly-tmle 7fec4e78; findings review 1 done: X163-F1, F4 (major, fix table), F2, F5 (minor), F3 (nit, to X149); scale cells wait on X145 | none | fix X163-F4 then F1 (plans under rows/X163/fixes/); scale cells with the X145 harness |
| 145 | X164 SDR and repeated outcomes (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X164/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 146 | X165 Learned regimens, separable effects, blip projections and the SNMM (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X165/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 147 | X166 Non-TMLE auxiliaries (adversarial audit, wave 5) | approved 2026-12-06; scope `rows/X166/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 148 | X167 Deep LTMLE and the torch layer (adversarial audit, wave 5) | approved 2026-12-06; scope `rows/X167/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 149 | X168 Discrete-time survival and competing risks (adversarial audit, wave 1) | approved 2026-12-06; scope `rows/X168/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 150 | X169 Survival C-TMLE, the risk-curve C-TMLE and SurvivalDRTMLE (adversarial audit, wave 5) | approved 2026-12-06; scope `rows/X169/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 151 | X170 Continuous-time survival and competing risks (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X170/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 152 | X171 Continuous-time longitudinal TMLE (adversarial audit, wave 5) | approved 2026-12-06; scope `rows/X171/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 153 | X172 Refutation: row-set and noise tests (adversarial audit, wave 1) | audit: non-scale checks done, findings review 1 clean (plans #1381 and this PR); F1, F2 major, F3 to F9 minor; claimed by thread "Audit refutation row-set and noise tests" | X145 (scale cells only) | fix X172-F2 then F1; scale cells (C6) when X145's harness lands; then the minors PR |
| 154 | X173 Refutation: generated-outcome tests (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X173/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 155 | X174 Refutation: longitudinal and survival structural tests (adversarial audit, wave 5) | approved 2026-12-06; scope `rows/X174/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 156 | X175 Omitted-variable sensitivity and simulated confounding (adversarial audit, wave 2) | approved 2026-12-06; scope `rows/X175/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 157 | X176 Sensitivity bounds (adversarial audit, wave 2) | approved 2026-12-06; scope `rows/X176/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 158 | X177 Positivity, truncation and balance (adversarial audit, wave 2) | approved 2026-12-06; scope `rows/X177/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 159 | X178 Diagnostics core (adversarial audit, wave 2) | approved 2026-12-06; scope `rows/X178/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 160 | X179 Nuisance validation tools (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X179/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 161 | X180 Plots: result displays (adversarial audit, wave 2) | approved 2026-12-06; scope `rows/X180/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 162 | X181 Plots: diagnostic displays (adversarial audit, wave 2) | approved 2026-12-06; scope `rows/X181/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 163 | X182 Catalog, support-label and docs cross-check (adversarial audit, wave 1) | approved 2026-12-06; scope `rows/X182/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 164 | X183 Shipped datasets and their truths (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X183/scope.md` | none | claim in wave order; read the plan, then promises.md |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |

Statuses were checked on the local machine on 2026-11-28 (read only). Every other local run since
2026-11-10 is already committed and pushed. Items 54 (band wave 2, installed #629) and 61
(`learned-rule-ep-declared`, registered #753) are done.

## IDs

Next free: **X184**, **F44**, **Fix-21**, queue **69**, row order **165**. Take the next one and bump
this line in the same plans PR.

## Log

Newest last. One dated line per event of an open row; lines of closed rows move to the archive.

- 2026-11-14 04:2x: X11 (j3), (k2), (f3) opened (Eric 04:14Z, via the coordinator) and claimed by cloud thread "Add learned-rule TMLE value compositions" (n5dquw) as row 63; (b2) stays blocked.
- 2026-11-14 04:3x: Eric removed the roadmap items that only extend non-TMLE estimators: X71, X72, X73, X74, F35, F36 (thread "Pick next roadmap rows to open"; cleverly-tmle roadmap PR). Their refusals redirect to LTMLE, SDR or IPSI.
- 2026-11-14 08:1x: X11 PR 1 (j3, k2) merged as cleverly-tmle #654 (main cfe5678c); PR 2 (f3) implementation reviewed (no blockers), fixes applied; the known-g weighting defect went to Fix-16.
- 2026-11-14 15:1x: X11 (j3), (k2), (f3) done: #654 and #665 merged (main fe2f8a59); study learned-rule-optimal-compositions passed and registered as rows T57. Row 63 stays open, unclaimed, as the home of rows/X11/ for the remaining parts.

- 2026-11-23 19:xx: Eric (weekly hygiene thread): X94 gets a roadmap item at tier 5, rank 19c after X99 (cleverly-tmle roadmap PR); end-to-end release permission is now standing (`guide/decisions.md`).
- 2026-11-25 18:2x: X126 (readings of Díaz arXiv:2610.09234 and Susmann et al. arXiv:2509.26554) parked at Eric's request: not a roadmap item, not in the priority tiers; pick-up notes `rows/X126/scope.md`.
- 2026-11-26 05:xx: stale-branch cleanup (thread "Clean up stale branches", Eric 04:19Z, "regular, not ad hoc"): weekly `branch-hygiene` workflow and `tools/branches.py`; rules in `guide/process.md` "Branches".
- 2026-11-28 02:xx: tracker brought up to date after a branch sweep of both repos (thread "Review status and pick up work"): X54, P1 (but 4b), X106 (but the D follow-up), X121 (but b2) and X122 (but a) state from merged PRs; X6 and X54 progress copied from their plans branches; band wave 2 line closed (#629); queue items 54 and 61 done, items 62 to 66 added from the rows' progress files.
- 2026-11-28 06:1x: branch cleanup, part 2 (local thread "Clean up stale git branches", Eric 05:27Z, "a process other agents can pick up"): `tools/branches.py` also deletes branches whose changed files all read the same on main and honors cleverly-tmle `.github/branch-keep.txt`; cleverly-tmle `docs/development/pull-requests.md` gets a "Branches" section; `TMLE_BRANCH_TOKEN` is still unset, so the weekly job only lists cleverly-tmle. One-time sweep (Eric 06:10Z): 68 finished or stale cleverly-tmle branches deleted, each archived at `refs/archive/branches/<branch>/20261128`; 46 kept.
- 2026-11-28 06:2x: X11 (f4), (j4), (n2) claimed by cloud thread "Deliver X11 learned-rule extensions" (Eric 06:15Z, via the coordinator); planning.
- 2026-11-29 04:1x: X2 claimed (row 104) by cloud thread "Deliver X2 roadmap row"; source audit next.
- 2026-11-29 04:2x: X2 cloud source audit written; blocked sources sent to the local research thread; plan rev 1 next.
- 2026-11-29 05:2x: X2 local sources merged (plans #979); plan rev 1 written (replicated influence-curve variance, full refit refused); plan review next.
- 2026-11-29 05:4x: X2 plan review 1: amend then implement (2 blockers: df rule under recalibrated replicates, PSU groups from zero patterns; 6 majors incl. ship the GLM full-refit route per the X54 jackknife precedent); remediation next.
- 2026-11-29 06:xx: X2 plan rev 2 adopts all 17 review-1 findings (full GLM refit now ships opt-in; new S1 and S2 laws); repeat review next.
- 2026-11-29 07:0x: X6 item 62 passed (12/12 gated rows); its red accounting row was a harness defect. Registration in review.
- 2026-11-29 09:2x: X6 bootstrap registration merged as cleverly-tmle #891 (main 8e7ce69d): `continuous-survival-bootstrap` registered, queue item 62 done; X116 W1 delivered.
- 2026-11-29 06:xx: X2 repeat review 2: amend then implement (1 blocker: df under PSU-level calibration; 3 majors); plan rev 3 adopts all; repeat review 3 next.
- 2026-11-29 17:5x: X2 repeat review 3: amend then implement (1 blocker: refit route must keep the measured small-J jackknife refusal; 1 major: refusal gate); plan rev 4 adopts all; narrow review 4 next.
- 2026-11-29 18:1x: X2 review 4: amend then implement (1 major: refit floor must read each estimate's df); plan rev 5 adopts all; narrow review 5 next.
- 2026-11-29 18:3x: X2 review 5: minors only; plan rev 6 folds them in; plan review done, implementation of PR 1 next.
- 2026-11-29 18:4x: X11 (n2) done: PR 2 limits and `learned-rule-ovb-limits` registration merged as cleverly-tmle #894, PR 3 benchmarks as #904 (which also fixed two failures red on main: the X75 tilt table and the #905 tier list). Row 63 holds only the blocked (b2).
- 2026-11-29 18:5x: X11 (b2)(1) (learned rules at more than two nodes) claimed by thread "Extend learned rules past two nodes"; row 63 now separates (b2)(1) from (b2)(2), which stays blocked on a source audit.
- 2026-11-29 21:xx: X2 PR 1 code pushed to cleverly-tmle `claude/project-thread-xe2yph` @ 65fd7a8dc; implementation review next.
- 2026-11-29 22:xx: X2 implementation review 1 (2 blockers, 4 majors) remediated @ 30e6cdeca; repeat review next.
- 2026-11-29 23:0x: X54 reopened as row 109 for part (l) (parts (j), (k) closed: cleverly-tmle #921, plans #1077); plan next.
- 2026-11-30 01:3x: X131, X132 and X133 opened as rows 112 to 114 from the X130 survey (`guide/learner-assessment/survey.md`), at Eric's ask for rows of nuisance-validation tools.
- 2026-11-30 01:5x: X130 plan rev 7 remediates Opus plan review 6; X131 to X133 scopes remediate split review 3.
- 2026-11-30 01:2x: X6 plan rev 8 (nuisance rule); #897 merged.
- 2026-11-30 03:2x: X11 row 63 split: (b2)(1) stays row 63 (declared run of `learned-regimen-ltmle-three-node` since 00:55Z after plan rev 9 and two study design reviews, plans #1098); (b2)(2) becomes row 63b, blocked on a source audit.
- 2026-11-30 12:xx: X99 implementation review 2 (0 blockers, 4 majors) remediated @ df989d8a; plan rev 6.3 records the PR 2 test layout, the shipped Markov window's M16 numbers and the fold-own scaling range. Main's cache-budget census failure (learners/library.py, from #935) reported to the coordinator for X94.
- 2026-11-30 19:3x: X11 (b2)(1) done: cleverly-tmle #947 merged (main d298e201) with `learned-regimen-ltmle-three-node` and its adaptive arm `learned-regimen-ltmle-three-node-adaptive` registered on G66. Row 63 archived on its own; `rows/X11/` stays for row 63b.
- 2026-12-01 13:5x: X6 item 63 registered (cleverly-tmle #966); PR F (item 64) open as #967.
- 2026-12-01 15:5x: X6 PR F merged as cleverly-tmle #967 (item 64 registered); X6 left with (a2) only.
- 2026-12-02 01:1x: Eric approved the X131 to X133 split; rows 112 to 114 claimed (progress files made) and queued at features rank 19d behind the open rows.
- 2026-12-02 10:4x: X6 (a2) picked up by cloud thread "Continue X6 part (a2)" (h3vi15); candidate found on committed fits, plan `rows/X6/plan-a2.md` rev 1 written; plan review next.
- 2026-12-02 13:0x: X131 picked up by thread "Add survival nuisance calibration (X131)" (p97afc); Part A plan rev 1 written; plan review next.
- 2026-12-03 04:2x: X132 picked up by thread "Deliver roadmap row X132" (nzzhpp); Part A plan rev 1 in progress.
- 2026-12-03 08:5x: X136 to X143 claimed (rows 117 to 124) by cloud thread "Review scalability to a million rows" for Eric's wide-feature (1M rows x hundreds of features) scaling review; Eric calls them priority. Detail follows in the next plans PR.
- 2026-12-03 09:xx: scaling review delivered (thread "Review scalability to a million rows"): findings, clean passes and area reports in `external-review/scaling-review-2026-12-03/`; X136 to X143 scoped (`rows/<ID>/scope.md`) and ranked S1 to S8 in the new priority section "Scaling at wide p"; unowned, ready for threads.
- 2026-12-03 13:xx: X132 Part A plan closed (rev 8), code and implementation reviews done; P0 pilot brief sent to a cloud runner.
- 2026-12-04 02:1x: X144 (opt-in double cross-fitting for point TMLE) opened as row 125 from the assessment of McGrath and Mukherjee (arXiv 2212.14857v4); Eric chose to queue it until the no-new-rows pause lifts.
- 2026-12-06 20:2x: X131 Parts B and C resumed after the pause lifted (thread "Resume X131 Parts B and C"); Part B plan rev 1.
- 2026-12-06 20:xx: adversarial library audit planned (thread "Plan adversarial library audit rows", Eric 19:59Z): IDs X145 to X183 and row order 126 to 164 reserved (plan rev 8 after reviews 1 to 8); plan in `external-review/library-audit-2026-12-06/`; rows join Open rows after Eric approves the roster.
- 2026-12-06 21:5x: Eric approved the audit roster ("Approve, audits first"); X145 to X183 open as rows 126 to 164 with `rows/<ID>/scope.md`; X136 to X143 next steps point at the audit's evidence.
