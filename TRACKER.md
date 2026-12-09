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
| 1 | X147 study API and data, X148 results and saved artifacts, X168 discrete survival, X182 catalog and label cross-check |
| 2 | X158 dose-response and MSM, X159 EP learner |
| 3 | X151 sampling designs, X152 estimand extensions, X153 C-TMLE and DR-TMLE, X154 adaptive TMLE, X157 incremental, X160 targeting curves and ranking |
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
| 1b | X151-F1, F5, F6 | blockers: short `supported` CIs (`findings/X151-F*`), X151; F2 fixed (#1012) | merged | none |
| 3b | X168-F4 | hazard survival fits: X163-F4's follower-only positivity reading ([finding](external-review/library-audit-2026-12-06/findings/X168-F4.md)). Owner: X168 | hazard check over at-risk units, witness, merged | X163-F4 (merged, #1009) |
| 1d | X158-F1 | blocker: a stratified in-sample continuous-dose identity MSM reads `supported` (row `T16.dose_identity`) while its registered slope cells cover 0.83 to 0.86 with SE ratio 0.69 to 0.75 ([finding](external-review/library-audit-2026-12-06/findings/X158-F1.md)). Owner: X158 thread (hot file `_support_rows.py`: X182) | label fix merged with a witness; no `supported` interval until X158-F2 and a calibration cell | none |
| 9c | X158-F2 | major: the continuous-dose MSM plug-in is a trapezoid sum while its clever covariate targets the integral; estimates spread about twice the reported SE and are not doubly robust ([finding](external-review/library-audit-2026-12-06/findings/X158-F2.md)). Owner: X158 | plan, review, fix with a calibration study, merged | X158-F1 |
| 9e | X159-F5 | major: a projection on `interactions(..., order=2)` of 30 modifiers peaks at 4.47 GB at R0 (about 9 copies of its 466-term basis); 70 modifiers passes 14 GB and is killed ([finding](external-review/library-audit-2026-12-06/findings/X159-F5.md)). Owner: X141 (wide dictionaries) | R0 peak under 3 GB, or under 8 basis copies, at 30 and 70 modifiers, merged | none |
| 9d | X158-F6 | major: dose-curve TMLE intervals under-cover at pairs that read `supported` (0.76 to 0.90 on the alarm law at n = 2,000 and 4,000; 0.887 to 0.921 on the registered law at Kish about 73), while the paired one-step covers 0.925 to 0.953; the targeting plug-in drives it ([finding](external-review/library-audit-2026-12-06/findings/X158-F6.md)). Owner: X158 | remediation plan, review, estimator fix accepted on the A1 cells and seeds, label answers the one-step shortfall at dose 4.0, merged | none |
| 9f | X158-F3, F4, F5 | minors: DoseResponseTMLE band settings fail after every learner fit (F3); the short dose-curve summary does not label an experimental band (F4); `tuning()` on a dose fit names a policy it cannot take (F5) ([findings](external-review/library-audit-2026-12-06/findings/)). Owner: X158 (F4 with X148, F5 with X178) | minors PR merged with a test each | none |
| 4 | X147-F2 | major: C-TMLE listed for RR, OR and EY crashes at its default `selection_estimand` (`findings/X147-F2.md`) | fix merged (same thread as X147-F1) | none |
| 5 | X151-F11 | major: `keep_learners` crashes designs, X151; fixed (#1024) | tests, merged | none |
| 6 | X146-F9 | major, X166 (X146-F1-3, F8 merged) | merged, tests | none |
| 9b | X150-F8 | major: `n_jobs=4` peaks at 10.5 designs above input at R1 (`findings/X150-F8.md`). Owner: X136 | X136 fix merged | none |
| 9d | X168-F5 | major: survival fits hold 13-15 designs, pooled 7-10 GB at R0 (`findings/X168-F5.md`). Owner: X137 | X137 part 1 merged with residuals (a), (b), (c) recorded in X168-F5's disposition; F5 closes when part 2 settles (a) and (c) and the cross-fitted pooled 1M cell meets the amended line (b) | none |
| 9e | X163-F9 | major: LTMLE at R1 with CatBoost holds 8.3 designs above the input (5.8 the library's history copies); `n_jobs=4` holds 21.8 ([finding](external-review/library-audit-2026-12-06/findings/X163-F9.md)). Owner: X137 (serial), X136 (`n_jobs`, with X150-F8) | X137 history fix and X136 `n_jobs` fix merged; R1 and R1 jobs4 rerun under the lines | X150-F8 |
| 9f | X163-F10 | major: LTMLE with its default learners does not finish in 5 h at 100k x 100, and nothing states the cost before the fit ([finding](external-review/library-audit-2026-12-06/findings/X163-F10.md)). Owner: X138 | cost statement before the fit naming a cheaper option (or a cheaper validated default), longitudinal guide cost note, merged | none |
| 9g | X157-F6 | major: IPSI holds 10-12 designs. Owner: X137 | <8 designs | none |
| 9h | X157-F7 | major: guard refuses parallel IPSI. Owner: X157 | merged | none |
| 1f | X152-F2 | blocker: a controlled direct effect on an intermediate not coded 0/1 (1/2, strings) holds the sorted upper level for `intermediate=1.0`; in-sample with missing outcomes it reads `supported` ([finding](external-review/library-audit-2026-12-06/findings/X152-F2.md)). Owner: X152 thread (hot file none; also X161's learned-rule `intermediate=`) | level map kept and reported, or non-0/1 refused, with a regression test and a mutation control, merged | none |
| 9j | X152-F1 | major: the complete-outcome natural-course mean fits 20 learners to report `mean(Y)`; 136 s of pure overhead at R1 ([finding](external-review/library-audit-2026-12-06/findings/X152-F1.md)). Owner: X152 thread | no learner when every estimand reads only the observed law, `planned_fits` 0, merged | none |
| 1h | X152-F4 | blocker: with missing outcomes, an arm the target reads that holds rows but no observed outcome gives an extrapolated estimate that reads `supported` (ATE 0.001 against 0.145; per stratum too); cross-fitted, the preflight named a remedy that ran into it ([finding](external-review/library-audit-2026-12-06/findings/X152-F4.md)). Owner: X152 thread | per-arm (and per-stratum) identification refusal with no in-sample remedy, tests and a mutation control: cleverly-tmle #1103, merged | X152-F2 (#1089) merged first |
| 1i | X160-F2 | blocker: `rank_exposures` with default `keep_fits=True` keeps one n×(p+m) design per candidate (memory ~m·n(p+m)); OOM at R0 with 100 candidates ([finding](external-review/library-audit-2026-12-06/findings/X160-F2.md)). Owner: X160 thread | R0 peak linear in m with a regression test and mutation control, merged | none |
| 1g | X161-F5 | blocker: a `FrozenLearnedRule` replayed on reordered rows gives another value (0.4533 against 0.5582) that still reads `supported` T24 ([finding](external-review/library-audit-2026-12-06/findings/X161-F5.md)). Owner: X161 thread | a rule frozen from a result binds to its data fingerprint and refuses other data, with reorder tests and a mutation control: cleverly-tmle #1091, merged | none |
| 1e | X154-F1 | blocker: default adaptive TMLE OOMs at 10k x 100, no guard ([finding](external-review/library-audit-2026-12-06/findings/X154-F1.md)). Owner: X141 | byte guard before any learner, merged | none |
| 9e | X154-F2, F3 | major: adaptive TMLE lasso over 40 min at 1,000 x 20 ([F2](external-review/library-audit-2026-12-06/findings/X154-F2.md)). Owner: X141 | faster exact solver, merged | X154-F1 |
| 9g | X168-F7 | major: `SurvivalDRTMLE` about 20 designs, about 15 GB at 1M, unguarded (`findings/X168-F7.md`). Owner: X168 | packed `r`/`l`, guard term, witness, merged | none |
| 9g | X165-F1 | major (Eric 12-09): SNMM fits a blip feature whose rows never take some treatment level and reads `supported`; the standardized eigenvalue cannot see it ([finding](external-review/library-audit-2026-12-06/findings/X165-F1.md)). Owner: X165, cleverly-tmle #1090 | count refusal before any learner, identification-ratio warning, witnesses, merged | none |
| 9i | X165-F2 | major: `BlipProjection` with fewer than 40 clusters raises at the default `simultaneous=True` ([finding](external-review/library-audit-2026-12-06/findings/X165-F2.md)). Owner: X165, cleverly-tmle #1090 | reports no band under the t reference, test, merged | none |
| 1g | X162-F1 | blocker: a derived estimate of a mediation fit (`ratio`, `contrast`) reads `supported` with no study; a natural block ratio equals `nte_rr`, experimental ([finding](external-review/library-audit-2026-12-06/findings/X162-F1.md)). Owner: X162 | label fix merged with a regression witness | none |
| 1i | X173-F5 | blocker: `refute(tests=("reassignment",))` runs out of memory at R0 (100k x 100): the default propensity library's pairwise member builds a dense 90,000 x 63,190 matrix (42.4 GiB) before any refit ([finding](external-review/library-audit-2026-12-06/findings/X173-F5.md)). Owner: X173 | size bound on the expanding members per `rows/X173/fixes/F5/plan.md`, R0 cell under 3 GB, merged | none |
| 9n | X173-F1 | major: a user `EquivalenceBands(minimum_draws=...)` below 400 licenses an L2 pass or fail of the generated-outcome tests at as few as 10 draws, a certain fail on default bands and a certain pass on wide ones ([finding](external-review/library-audit-2026-12-06/findings/X173-F1.md)). Owner: X173 | verdict threshold fixed at 400 per `rows/X173/fixes/F1/plan.md`, merged | none |
| 9j | X161-F1 | major: a plug-in learned-rule fit holds one extra design per arm, about 3 designs above the input at two arms, 4.3 at three; about 11.5 GB at 1M x 100 at R1; `n_jobs=4` 14.9 designs with X150-F8 ([finding](external-review/library-audit-2026-12-06/findings/X161-F1.md)). Owner: X161 thread (X136 scope) | arm designs predicted by row blocks, R0 back to the ATE's 1 design, estimates bit-identical: cleverly-tmle #1094, merged | none |
| 9k | X162-F9 | major: a mediation fit under severe near-positivity reads `supported` with no warning while point TMLE warns ([finding](external-review/library-audit-2026-12-06/findings/X162-F9.md)). Owner: X162 | warning recorded in `fit_warnings`, witness and good-overlap control, merged | none |
| 9l | X162-F2 | major: a mediation fit holds 3.6 designs above the input, linear in n: 10.2 GB at 1M x 100 ([finding](external-review/library-audit-2026-12-06/findings/X162-F2.md)). Owner: X136 | 1M x 100 extrapolation at or under 8 GB, R0 and R1 rerun, merged | none |
| 9m | X164-F6 | major: an SDR repeated-outcome fit holds about 6 designs of a 415-column one-hot history: 17.4 GB at 1M x 100; p20 at 8.4 designs ([finding](external-review/library-audit-2026-12-06/findings/X164-F6.md)). Owner: X137, X136 (`n_jobs`) | 1M x 100 at or under 8 GB, every cell at or under 8 designs | none |
| 9n | X165-F10 | major (Eric 12-09): SNMM intervals cover 0.68 when the treatment is near-deterministic on a feature's rows; the F1 warning flags 12 of 47 such fits ([finding](external-review/library-audit-2026-12-06/findings/X165-F10.md)). Owner: X165 | plan + study, merged | X165-F1 |
| 9o | X165-F3, F4, F5, F7, F9 | minor: refusal, note and doc texts (findings F3-F9). Owner: X165, cleverly-tmle #1096 | merged | X165-F1 |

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
| 14 | 3 | X11 remaining parts | |
| 19d | 5 | X131 survival nuisance calibration, then X132 inverse-weight calibration and tested balance, then X133 rate double-robustness falsification test | Eric approved the split 2026-12-02; rows 112 to 114. Order follows the survey's priority (X131 high, X132 and X133 medium); none depends on an open row except X132 Part C's `mediation` (after X5) |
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
| 63b | X11 (b2)(2), the other compositions of roadmap part (b2): survival or repeated outcomes, non-binary nodes, msm=, SDR/IPSI, another regimen beside it, repeats, n_folds=1, weights, id=, Markov order, one-step, a selector as node-1 regression, the optimal-rule value at more than two nodes | blocked on a source audit; split from row 63 on 2026-11-30 | none | the source audit |
| 96 | X126 Informative visit processes (self-censoring) and pooled longitudinal curves: parked, not scheduled and not a roadmap item (Eric, 2026-11-25) | parked; pick-up notes `rows/X126/scope.md`, full detail in `rows/X126/sources.md` and `sources-2.md` | none | do not claim without a new decision from Eric |
| 109 | X54 Few-cluster intervals: part (l), cells for the other estimates below the default floors | claimed 2026-11-29 after parts (j) and (k) closed (cleverly-tmle #921, plans #1077); roadmap X54 part (l): ATT, ATC, `rr`/`or`, a second `LTMLE` contrast, dynamic regime mean, survival and competing-risk curves, working-model coefficients, other panel designs. Plan `rows/X54/plan.md` (studies S-l1 `few-cluster-point-estimands`, S-l2 `few-cluster-longitudinal-designs`, S-l3 `few-cluster-longitudinal-msm`; three PRs). Progress `rows/X54/progress.md` | cloud thread "Measure few-cluster floors for other estimates" | PR 0 merged (#942); confirmation not confirmed (`diag/l-confirm/`). PR 1 merged (cleverly-tmle #949). S-l1 merged (cleverly-tmle #1001, 2026-12-05): ATE floors 9/9/8/9, arm mean 15, `POINT_ESTIMAND_FLOORS` for 121 keys. Next: S-l2 and S-l3 (about 5,000 CPU-h together); PAUSED 2026-12-05 (usage). Eric asked for a shorter redesign first: notes in `rows/X54/study-shortening-l2-l3.md`. Hand-off notes are in progress.md, 2026-12-05 03:4x |
| 112 | X131 Survival nuisance calibration: censored PIT (D-calibration) of the fitted survival and censoring curves, global then local, then longitudinal and continuous-longitudinal forms; TMLE estimators only (Eric 2026-11-30); scope `rows/X131/scope.md` | in progress (thread "Resume X131 Parts B and C"); Part A done: censored PIT merged 2026-12-04 (cleverly-tmle #991, ee5d248d; study `survival-calibration-continuous`, all gates pass), engine underflow fixes #986 and #989, bootstrap underflow screen and rerun of the 52 flagged bootstrap fits #1000 (db62f9e7; no verdict moved); plan `rows/X131/plan.md`, rerun plan `rows/X131/plan-bootstrap-rerun.md`; progress `rows/X131/progress.md` | #981, #986, #989, #991, #1000 | Parts B and C resumed 2026-12-06 (thread "Resume X131 Parts B and C"); Part B plan `rows/X131/plan-B.md` rev 1, plan review next; then Part C plan |
| 166 | Fix-21 Continuous-time hazards fitted on the window the targets read (bug from X131 Part C P0: censoring fit read the administrative end of follow-up) | plan rev 2.1 `rows/Fix-21/plan.md`; progress `rows/Fix-21/progress.md`; code branch `claude/project-thread-u176r5` | thread "Fix continuous-time censoring fit window" | implementation, PR next |
| 113 | X132 Inverse-weight calibration and tested balance: binned inverse-weight identity and intervals on the balance tables, per mechanism and node; TMLE estimators only (Eric 2026-11-30); scope `rows/X132/scope.md` | Part A (`point`) merged 2026-12-04 (cleverly-tmle #998, 73047960; study `inverse-weight-calibration`, 19 gated cells pass). Parts B (`plan-B.md` rev B4, longitudinal and blip) and C (`plan-C.md` rev C4, remaining families and designs) planned and reviewed, final for implementation (Eric chose to plan them, 2026-12-04); progress and handoff `rows/X132/progress.md` | none (Eric chose separate families, 2026-12-04) | Part B merged 2026-12-05 (cleverly-tmle #1003, 7fec4e78; study `inverse-weight-calibration-longitudinal`, 106 gated cells pass); Part C families code reviewed, declared study `declared-C.md` rev 2 at tmle 7f60fe2863; next: declared run plus A and B reruns (`brief-declared-C.md`), then the families PR, law CS regeneration, designs PR (2.6)
| 114 | X133 Falsification test of rate double robustness (Liu, Mukherjee and Robins HOIF test) for cross-fitted point TMLE fits (TMLE estimators only, Eric 2026-11-30); pilot and derivation gates; scope `rows/X133/scope.md` | split approved by Eric 2026-12-02; claimed and queued (features rank 19d, after X132); split reviewed; progress `rows/X133/progress.md` | none (queued) | when a thread is free: read Liu, Mukherjee and Robins (arXiv 1904.04276) first-hand via the local research thread, then run gate 1 (the pilot) |
| 117 | X136 Covariate-matrix copies, memory preflight and saved size on point-treatment routes at 1M rows x hundreds of features (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); planning (thread "Cut memory of parallel nuisance fits (X136)"); Part A (X150-F8) plan rev 1 | none | plan review; Part A PR; then Parts B (copies) and C (saved size, Eric's call) |
| 118 | X137 Longitudinal history designs and pooled stacks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X137/scope.md`. Part 1 (X168-F5, survival fit memory) claimed 2026-12-07 by thread "Cut survival fit memory (X137)": plan `rows/X137/plan-survival-memory.md` rev 3 (review 2 remediated; audit README pooled 1M line amended); code on cleverly-tmle `claude/project-thread-4ejr6p` @ 85d53b9a (bit-identical; R0 pooled peak 7.11 to 1.79 GB and 9.82 to 1.61 GB); shadow run and implementation review done (`implementation-review-1.md`, remediated) | none | before/after ladders, then the PR; guard term with X168-F6 (`claude/project-thread-xf4rn5`). Later parts: part 2, per-node result records and the walk's flat n x T set (the whole node-wise peak after part 1: about 11 designs at R0), and row-blocked single-fold pooled prediction (F5 residuals (a) and (c)); LTMLE histories at R = 8, sequential baselines, g-formula, panel ingestion, Deep LTMLE |
| 119 | X138 Built-in learner kernels and default-stack cost at wide p (scaling review 2026-12-03) | in progress (thread "Audit LTMLE regimes, MSMs and panels", after X163 closed, claimed 2026-12-07); part A plan `rows/X138/plan.md` (cost of the default library stated before the fit, from `planned_fits`; closes X163-F10 and its witnesses); part B (kernels) after | none | plan review 1 on part A; calibration probe p02; Eric decision on a cheaper default (A2) |
| 121 | X140 Collaborative covariate searches (C-TMLE, survival C-TMLE) at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X140/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X153, X169) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 122 | X141 Wide dictionaries: adaptive TMLE, Riesz representer, blip projection (scaling review 2026-12-03) | claimed 2026-12-07 (thread "Cut adaptive TMLE memory (X141)"); part 1 = adaptive TMLE (X154-F1 blocker, X154-F2, X154-F3, byte guard included, agreed with X154); plan rev 9 (reviews 1-8; review 8 verdict implement), repeat review next; implementation in progress on the code branch; Riesz and blip parts wait for X155, X159, X165 evidence | none | implementation review running |
| 123 | X142 Continuous-treatment densities and density checks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X142/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X156, X158, X166, X179) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 124 | X143 Sensitivity, balance and refutation at wide p (scaling review 2026-12-03) | in progress (thread "Cut sensitivity analysis memory (X143)", claimed 2026-12-07); part 1 merged: X175-F2 and X176-F2 fixed (cleverly-tmle #1048, plans #1442); part 2: X181-F4 balance over time at 100k, bitwise rewrite on branch `claude/x143-part2` over #1046, plan rev 7 `rows/X143/plan-part2.md`, median-of-five gate passed; merged as cleverly-tmle #1068 (85d4d087), X181-F4 fixed | thread "Cut sensitivity analysis memory (X143)" | X181 thread closes fix-table row 11b; X143 next: the remaining chokepoints from `rows/X143/scope.md` |
| 125 | X144 Opt-in double cross-fitting for point TMLE: each nuisance on its own split, targeting on a third, roles rotated; other routes refuse; scope `rows/X144/scope.md` | queued: Eric approved 2026-12-04 (decision card in thread "Assess paper for nuisance handling") to start after the no-new-rows pause lifts | none | when rows reopen: read McClean et al. (arXiv 2403.15175) and Newey and Robins (arXiv 1801.09138) first-hand via the local research thread, then the plan |
| 128 | X147 Study API and data ingestion (adversarial audit, wave 1) | fixing (thread "Audit Study API and data ingestion"); C1-C3, C6, C7 done; F1-F3 fixed (#1007, #1004); minors F4-F12 merged (#1013); F13 open | none | F13 PR; read C4/C5 when the X145 fuzzer lands |
| 129 | X148 Result surfaces, summaries and saved artifacts (adversarial audit, wave 1) | fixing; F1-F11 in `rows/X148/progress.md`; #1015, #1025 merged; F11 reruns `rows/X148/fixes/F11/brief.md` | none | F11 runs, then PR; C5 |
| 132 | X151 Point sampling designs (wave 3) | fixing | X151 | F1 D2 ran; selection waits on Eric |
| 133 | X152 Point estimand extensions (adversarial audit, wave 3) | fixing (thread "Work through unclaimed audit rows"); audit, coverage and findings review done; F2 in cleverly-tmle #1089, F1, F3, F4 in #1103 | none | merge #1089, #1103; close |
| 134 | X153 Collaborative TMLE and DR-TMLE (adversarial audit, wave 3) | auditing (thread "Audit C-TMLE and DR-TMLE (X153)"); scope `rows/X153/scope.md` | X153 thread | promises.md (C1), then probes |
| 135 | X154 Adaptive TMLE with external data, and adaptive IPTW (adversarial audit, wave 3) | fixing (thread "Audit adaptive TMLE (X154)"); audit done (`rows/X154/coverage.md`); minors (#1047) and F6 (#1063) merged; F1-F3 with X141 | X141 | close when X141 merges F1-F3 |
| 138 | X157 Incremental and known stochastic interventions (adversarial audit, wave 3) | fixing (thread "Audit incremental interventions (X157)"); F1-F3, F10 fixed; minors #1073; F6 to X137 | none | F7 |
| 139 | X158 Dose-response curve and MSM projections (adversarial audit, wave 2) | audit and fixing (thread "Audit dose-response curves (X158)"): C1 promises, probes p01-p11 at 4e57880a; F1 blocker (fix PR cleverly-tmle #1030, CI); F2 major (part A on cleverly-tmle `claude/x158-f2`, in review; study `rows/X158/fixes/F2/study.md` in design review); minors F3-F5 (branch `claude/x158-minors`); alarm A1 (`rows/X158/studies/A1-plan.md` Rev 5, design review 5) | none | merge #1030; F2 review and study; minors PR; A1 run; scale cells; findings review |
| 140 | X159 Conditional effects and the EP learner (adversarial audit, wave 2) | audit (thread "Audit conditional effects and EP learner (X159)"): coverage C1-C7 with verdicts after two findings reviews; F1 blocker fixed in cleverly-tmle #1027 (merged); F2 minor in X149's #1017; F3 blocker fixed in #1040 (merged); F4 blocker, F6 major and minors fixed in #1036 (merged); F5 major (interactions memory) routed to X141; EP outcome-types study piloting (thread "Build EP outcome-type study (X159)") | none | CatBoost scale cells; EP outcome-types (A)+(B) runners (running), then registration and label flip |
| 141 | X160 Targeting curves, external scores and exposure ranking (adversarial audit, wave 3) | fixing (thread "Work through unclaimed audit rows"); F2 in cleverly-tmle #1114, minors on branch `claude/x160-minors`; R1 cells running | none | merge #1114, minors PR; R0/R1 reruns |
| 142 | X161 Learned and optimal treatment rules (adversarial audit, wave 4) | fixing (thread "Deliver audit row X161"): audit at tmle 7f92b9e2 done (promises P1-P32, probes, coverage, findings review 1, R0, R1, fuzzer); findings X161-F1 (major, memory) to F5 (blocker); F2-F5 in cleverly-tmle #1091, F1 in #1094; scope `rows/X161/scope.md` | none | merge #1091 and #1094 after red main (#1088); close-out |
| 143 | X162 Mediation (adversarial audit, wave 4) | audit done (thread "Deliver audit row X162"): C1-C7, T7, tutorial, scale; findings F1 blocker, F2 and F9 major (fix table), F3-F8 minor; reviews 1-3 done; F1, F9 and F3-F8 fixed in cleverly-tmle #1095; F2 owned by X136; progress `rows/X162/progress.md` | none | merge #1095 and this plans PR; close row |
| 145 | X164 SDR and repeated outcomes (adversarial audit, wave 4) | auditing and fixing (thread "Deliver audit row X164"); F1, F3 in #1093; F2, F4 in #1101; F6 (scale memory) to X137; A1 routed to the 128k rung; scope `rows/X164/scope.md` | none | merge #1093, #1101; read A1 at 128k |
| 146 | X165 Learned regimens, separable effects, blip projections and the SNMM (adversarial audit, wave 4) | fixing (thread "Deliver audit row X165"): audit at tmle 7f92b9e2 done (promises P1-P34, probes, coverage, findings review 1); findings X165-F1 to F9 (F1, F2 major; Eric 12-09: F1 major). F1+F2 in cleverly-tmle #1090; C6 scale ladders running | none | merge #1090, then the minors PR (F3-F7, F9; F8 with X168-F2); handoff `rows/X165/progress.md` |
| 147 | X166 Non-TMLE auxiliaries (adversarial audit, wave 5) | auditing (thread "Audit positivity, truncation and balance (X177)", claimed 2026-12-07); scope `rows/X166/scope.md` | none | promises.md, probes, findings, coverage |
| 148 | X167 Deep LTMLE and the torch layer (adversarial audit, wave 5) | claimed 2026-12-09 by thread "Work through unclaimed audit rows" (queued; may move to its own thread); scope `rows/X167/scope.md` | none | read the plan, then promises.md (C1) |
| 149 | X168 Discrete-time survival and competing risks (adversarial audit, wave 1) | audit (thread "Audit discrete-time survival and competing risks"): C1-C7, T9 done (CatBoost R1, R2, threads, default and SurvivalDRTMLE cells read); F6 fixed (#1021); F4, F5, F7 major (fix table), F1, F2 minor, F3 nit | none | F7 fix; F4 after X163-F4; minors PR |
| 150 | X169 Survival C-TMLE, the risk-curve C-TMLE and SurvivalDRTMLE (adversarial audit, wave 5) | claimed 2026-12-09 by thread "Work through unclaimed audit rows" (queued; may move to its own thread); scope `rows/X169/scope.md` | none | read the plan, then promises.md (C1) |
| 151 | X170 Continuous-time survival and competing risks (adversarial audit, wave 4) | claimed 2026-12-09 by thread "Work through unclaimed audit rows" (queued; may move to its own thread); scope `rows/X170/scope.md` | none | read the plan, then promises.md (C1) |
| 152 | X171 Continuous-time longitudinal TMLE (adversarial audit, wave 5) | claimed 2026-12-09 by thread "Work through unclaimed audit rows" (queued; may move to its own thread); scope `rows/X171/scope.md` | none | read the plan, then promises.md (C1) |
| 154 | X173 Refutation: generated-outcome tests (adversarial audit, wave 4) | plan phase done 2026-12-09 (thread "Deliver audit row X173"): findings F1 major, F5 blocker, F2-F4 and F6 minor; coverage `rows/X173/coverage.md`; scale `rows/X143/audit-evidence-X173.md` | none | implementation phase: F5 then F1 fixes and a minors PR (F2, F3, F4, F6), per `rows/X173/progress.md`; R1 runner brief `rows/X143/x173/brief-R1.md` |
| 155 | X174 Refutation: longitudinal and survival structural tests (adversarial audit, wave 5) | claimed 2026-12-09 by thread "Work through unclaimed audit rows" (queued; may move to its own thread); scope `rows/X174/scope.md` | none | read the plan, then promises.md (C1) |
| 160 | X179 Nuisance validation tools (adversarial audit, wave 4) | auditing (thread "Audit nuisance validation tools", claimed 2026-12-07); scope `rows/X179/scope.md` | none | promises.md (C1), probes, findings; first finding from X156: `learners()` swaps check refits with the default Super Learner |
| 163 | X182 Catalog, support-label and docs cross-check (adversarial audit, wave 1) | fixing (this thread): F5, F7, F9, X151-F12, X156-F8, X150-F6 and minors merged (cleverly-tmle #1010, #1023, #1029, #1044, #1060, #1072, #1074); F8 study `clustered-in-sample-tmle` ready, runner requested (`rows/X182/fixes/F8-study/`) | none | F8 run, then register T12; refusal-table cross-check against X145; A7 horizons |
| 164 | X183 Shipped datasets and their truths (adversarial audit, wave 4) | thread "Deliver audit row X183"; plan phase done 12-09: F1-F7 all minor/nit, no fix-table entries; `rows/X183/progress.md` | none | implementation phase: X183 minors PR in cleverly-tmle (F1-F7, folds X165-F8, X168-F2) |
| 165 | RELEASE-0.2.11 PyPI release once all audit work is finished (Eric, 2026-12-07) | planned, gate not met; `rows/RELEASE-0.2.11/plan.md` | cloud thread "Plan release after audit work" | keep the gate status current; cut when it holds |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 69 | X148-F11 `adaptive-tmle-selective` declared rerun | tmle `claude/x148-f11` @ 65a9ed7f | `rows/X148/fixes/F11/brief.md` (selective) | about 23 h at 16 jobs | X148 thread | queued |
| 80 | X141 C1 / `adaptive-tmle-trial` with the equivalence hook | cleverly-tmle `claude/x141-c1-run` @ `f05b5fe5` | [rows/X141/brief-c1.md](rows/X141/brief-c1.md) steps 1-4 | about 7.5 h on 16 cores | X141 thread | ready |
| 81 | X141 C1 / `adaptive-tmle-selective` with the equivalence hook | cleverly-tmle `claude/x141-c1-run` @ `f05b5fe5` | [rows/X141/brief-c1.md](rows/X141/brief-c1.md) steps 5-6 (after 80) | about 25 h on 16 cores | X141 thread | ready |
| 82 | X2 R `survey` 4.5 comparator of the replicate variance arithmetic, `replicate-weight-tmle` (S1) and `replicate-weight-ltmle` (S2) | driver not written | X2 plan rev 6.1, S1 and S2 "Comparator" | small (variance arithmetic only) | next free thread | needs driver |
| 83 | X5 R `medshift` comparator for `mediation-incremental` | driver not written (placeholder reference on main) | X5 plan rev 9.0 | to size | next free thread | needs driver |

Items 82 and 83 are R comparator runs left by rows X2 and X5, which closed on Python evidence
(2026-12-09); each needs its driver written first (plans at the archived row files, `archive/INDEX.md`).

## IDs

Next free: **X184**, **F44**, **Fix-22**, queue **84**, row order **167**. Take the next one and bump
this line in the same plans PR.

## Log

Newest last. One dated line per event of an open row; lines of closed rows move to the archive, and open rows' lines older than five days move there when TRACKER nears its byte budget.


- 2026-12-07 09:3x: X159 claimed (thread "Audit conditional effects and EP learner (X159)").
- 2026-12-07 09:3x: X177 claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07 09:3x: X158 claimed (thread "Audit dose-response curves (X158)").
- 2026-12-07 10:4x: X158-F1 (blocker, T16.dose_identity label) and X158-F2 (major, continuous-dose MSM estimand) filed.
- 2026-12-07 18:2x: X166 claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07 late: X158-F6 (major, dose-curve TMLE under-covers at `supported` pairs) filed from the A1 alarm study.
- 2026-12-07 10:3x: X158 F1 fix PR cleverly-tmle #1030 opened; F2 plan Rev 2; minors F3-F5 filed.
- 2026-12-07 10:1x: X143 claimed (thread "Cut sensitivity analysis memory (X143)"); first part fixes X175-F2 and X176-F2.
- 2026-12-07 10:5x: X159-F1 (blocker, EP label ignores outcome type) filed; fix cleverly-tmle #1027.
- 2026-12-07 16:3x: X143 part 1 merged (cleverly-tmle #1048, plans #1442): X175-F2 and X176-F2 fixed; fix-table entry 9e (X175-F2) removed.
- 2026-12-07 17:2x: X143 part 2 merged (cleverly-tmle #1068): X181-F4 fixed, balance over time at 100k 22 s median, 0.68 GB, values bitwise.
- 2026-12-07 16:4x: X175 closed. cleverly-tmle #1028 (X175-F1, merged; its fix-table entry removed) and #1032 (X175-F3, F4). X175-F2 stays in the fix table with X143. Scale route, specs and records moved to `rows/X143/X175-scale/`.
- 2026-12-07 18:4x: fix-table entries whose fix merged removed to keep TRACKER under its budget: X156-F1 (#1034), X156-F6 (#1042), X156-F8 (#1044), X172-F1 and X172-F10 (#1058), X148-F7 (#1025), X181-F4 (#1068).
- 2026-12-07 18:3x: X153 claimed (thread "Audit C-TMLE and DR-TMLE (X153)").
- 2026-12-07 02:3x: Fix-21 opened (row order 166) from X131 Part C P0: continuous-time hazards read follow-up past the last target; plan rev 1, thread "Fix continuous-time censoring fit window".
- 2026-12-07 16:3x: Fix-21 is row order 166; Eric chose code first.
- 2026-12-09 04:xx: plans PR backlog folded (27 PRs from 12-07) with the 12-07 hygiene fixes: X2, X5 and X6 closed (R comparators for X2 and X5 queued as items 82 and 83), closed rows dropped from the audit wave table, stale queue note and rank 19d list trimmed, X130 archive cite 48ba2db.
- 2026-12-09 03:4x: X164 claimed by thread "Deliver audit row X164" (re-points the claim in #1484).
- 2026-12-09 04:3x: X152, X160 and the other unclaimed audit rows claimed by thread "Work through unclaimed audit rows"; 15:0x X170, X173, X183 to their own threads.
- 2026-12-09: X162 audit (own thread): findings F1 (blocker), F2, F9 (major), F3-F8 (minor); F1 and F9 fixed on its tmle branch.
- 2026-12-09 05:2x: X164-F3 (blocker) and X164-F1 (major) filed; fix cleverly-tmle #1093 (fix-table 1e). Eric chose a declared study for X164 alarm A1.
- 2026-12-09 05:xx: X161 fixing (thread "Deliver audit row X161"): X161-F5 blocker and F1 major in the fix table; fixes in cleverly-tmle #1091 (F2-F5) and #1094 (F1).
- 2026-12-09 20:1x: fix-table entries whose fix merged removed for the byte budget: 1e X164-F3, F1 (#1093), 1g X182-F10 (#1105).
