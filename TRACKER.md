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
| 9e | X159-F5 | major: a projection on `interactions(..., order=2)` of 30 modifiers peaks at 4.47 GB at R0 (about 9 copies of its 466-term basis); 70 modifiers passes 14 GB and is killed ([finding](external-review/library-audit-2026-12-06/findings/X159-F5.md)). Owner: X141 (wide dictionaries) | R0 peak under 3 GB, or under 8 basis copies, at 30 and 70 modifiers, merged | none |
| 9d | X158-F6 | major: dose-curve TMLE intervals under-cover at pairs that read `supported` (0.76 to 0.90 on the alarm law at n = 2,000 and 4,000; 0.887 to 0.921 on the registered law at Kish about 73), while the paired one-step covers 0.925 to 0.953; the targeting plug-in drives it ([finding](external-review/library-audit-2026-12-06/findings/X158-F6.md)). Owner: X158 | remediation plan, review, estimator fix accepted on the A1 cells and seeds, label answers the one-step shortfall at dose 4.0, merged | none |
| 4 | X147-F2 | major: C-TMLE listed for RR, OR and EY crashes at its default `selection_estimand` (`findings/X147-F2.md`) | fix merged (same thread as X147-F1) | none |
| 5 | X151-F11 | major: `keep_learners` crashes designs, X151; fixed (#1024) | tests, merged | none |
| 6 | X146-F9 | major, X166 (X146-F1-3, F8 merged) | merged, tests | none |
| 9b | X150-F8 | major: `n_jobs=4` peaks at 10.5 designs above input at R1 (`findings/X150-F8.md`). Owner: X136 | X136 fix merged | none |
| 9d | X168-F5 | major: survival fits hold 13-15 designs, pooled 7-10 GB at R0 (`findings/X168-F5.md`). Owner: X137 | parts 1 (#1026), 2a (#1097), 2b + 2c (PR after #1097): every cell and 1M extrapolation meets Eric's 12-09 lines (`rows/X137/evidence-2bc.md`); closes when the 2b + 2c PR merges | none |
| 9e | X163-F9 | major: LTMLE at R1 with CatBoost holds 8.3 designs above the input (5.8 the library's history copies); `n_jobs=4` holds 21.8 ([finding](external-review/library-audit-2026-12-06/findings/X163-F9.md)). Owner: X137 (serial), X136 (`n_jobs`, with X150-F8) | serial: X137 part 2a #1097 (R1 5.51 designs, line 8), closes on merge; `n_jobs`: X136 fix merged and R1 jobs4 rerun under the lines | X150-F8 |
| 9f | X163-F10 | major: LTMLE with its default learners does not finish in 5 h at 100k x 100, and nothing states the cost before the fit ([finding](external-review/library-audit-2026-12-06/findings/X163-F10.md)). Owner: X138 | cost statement before the fit naming a cheaper option (or a cheaper validated default), longitudinal guide cost note, merged | none |
| 9g | X157-F6 | major: IPSI holds 10-12 designs. Owner: X137 | <8 designs | none |
| 9h | X157-F7 | major: guard refuses parallel IPSI. Owner: X157 | merged | none |
| 1j | X167-F1 | blocker: a Deep LTMLE fit (`LTMLE(joint_learner=TDTransformer())`) pads every token to the baseline width in float64 and copies the panel whole several times: about 120 designs above the input, 0.39 GB per 1,000 units (about 39 GB at R0), about 540 designs at `n_jobs=4`; the memory guard has no joint term ([finding](external-review/library-audit-2026-12-06/findings/X167-F1.md)). Owner: X167 thread | compact token storage with padded batches built on demand (inputs bit-identical), guard joint term within 1-2x of measured, R0/R1/`n_jobs=4` under 8 designs and 3 GB, merged (`rows/X167/fixes/F1/plan.md`) | none |
| 1g | X161-F5 | blocker: a `FrozenLearnedRule` replayed on reordered rows gives another value (0.4533 against 0.5582) that still reads `supported` T24 ([finding](external-review/library-audit-2026-12-06/findings/X161-F5.md)). Owner: X161 thread | a rule frozen from a result binds to its data fingerprint and refuses other data, with reorder tests and a mutation control: cleverly-tmle #1091, merged | none |
| 1e | X154-F1 | blocker: default adaptive TMLE OOMs at 10k x 100, no guard ([finding](external-review/library-audit-2026-12-06/findings/X154-F1.md)). Owner: X141 | byte guard before any learner, merged | none |
| 9e | X154-F2, F3 | major: adaptive TMLE lasso over 40 min at 1,000 x 20 ([F2](external-review/library-audit-2026-12-06/findings/X154-F2.md)). Owner: X141 | faster exact solver, merged | X154-F1 |
| 9g | X165-F1 | major (Eric 12-09): SNMM fits a blip feature whose rows never take some treatment level and reads `supported`; the standardized eigenvalue cannot see it ([finding](external-review/library-audit-2026-12-06/findings/X165-F1.md)). Owner: X165, cleverly-tmle #1090 | count refusal before any learner, identification-ratio warning, witnesses, merged | none |
| 9i | X165-F2 | major: `BlipProjection` with fewer than 40 clusters raises at the default `simultaneous=True` ([finding](external-review/library-audit-2026-12-06/findings/X165-F2.md)). Owner: X165, cleverly-tmle #1090 | reports no band under the t reference, test, merged | none |
| 9j | X161-F1 | major: a plug-in learned-rule fit holds one extra design per arm, about 3 designs above the input at two arms, 4.3 at three; about 11.5 GB at 1M x 100 at R1; `n_jobs=4` 14.9 designs with X150-F8 ([finding](external-review/library-audit-2026-12-06/findings/X161-F1.md)). Owner: X161 thread (X136 scope) | arm designs predicted by row blocks, R0 back to the ATE's 1 design, estimates bit-identical: cleverly-tmle #1094, merged | none |
| 9l | X162-F2 | major: a mediation fit holds 3.6 designs above the input, linear in n: 10.2 GB at 1M x 100 ([finding](external-review/library-audit-2026-12-06/findings/X162-F2.md)). Owner: X136 | 1M x 100 extrapolation at or under 8 GB, R0 and R1 rerun, merged | none |
| 9m | X164-F6 | major: an SDR repeated-outcome fit holds about 6 designs of a 415-column one-hot history: 17.4 GB at 1M x 100; p20 at 8.4 designs ([finding](external-review/library-audit-2026-12-06/findings/X164-F6.md)). Owner: X137, X136 (`n_jobs`) | 1M x 100 at or under 8 GB, every cell at or under 8 designs | none |
| 9n | X165-F10 | major (Eric 12-09): SNMM intervals cover 0.68 when the treatment is near-deterministic on a feature's rows; the F1 warning flags 12 of 47 such fits ([finding](external-review/library-audit-2026-12-06/findings/X165-F10.md)). Owner: X165 | plan + study, merged | X165-F1 |
| 9o | X165-F3, F4, F5, F7, F9 | minor: refusal, note and doc texts (findings F3-F9). Owner: X165, cleverly-tmle #1096 | merged | X165-F1 |
| 9p | X169-F1 | major: `SurvivalCTMLE`'s default greedy selection runs M(M+1)/2+1 targeting solves per path (M = 2w+1) and is unusable at R0 (about 7.9 days per horizon, 20 horizons by default); `planned_fits` counts only the initial hazard fits and nothing states the cost ([finding](external-review/library-audit-2026-12-06/findings/X169-F1.md)). Owner: X169 | `planned_fits` counts the selection solves, cost stated before the selection naming cheaper estimators, guide cost line, merged | none |
| 9q | X169-F2 | major: one full-set g2 censoring fit peaks 5.24 GB (4.5 stack copies) above the input at 100k x 100; about 52 GB at 1M; no memory guard ([finding](external-review/library-audit-2026-12-06/findings/X169-F2.md)). Owner: X169 (X140 scope) | one-copy stack, same optimum, calibrated guard, R0 under 3 GB, merged | none |
| 9r | X170-F3 | blocker: the default `ContinuousSurvivalTMLE` walk is about quadratic in n (the nuisance phase is linear). The walk and the switched variance's final pass cost about n x M. One core: 212 s at 10k, 1,537 s at 30k. R0 is projected at about 4.2 h, almost all of it library overhead, far past max(30 min, 5 x the R1 learner time). Neither `planned_fits` nor the docs state the cost ([finding](external-review/library-audit-2026-12-06/findings/X170-F3.md)). Owner: X170 | a cheaper final pass and off-grid diagnostic (or a factored walk), or the cost stated before the fit with a named cheaper supported option; R0 re-measured under the overhead line, merged | runner C R0 cell |
| 9s | X170-F4 | major (provisional; blocker if the R0 peak passes 12 GB): the default memory budget keeps walk blocks up to about 0.65 x free RAM. That is 9.4 GB at 30k and 4.5 GB at 10k, and a 1 GB budget gives the same wall at both ([finding](external-review/library-audit-2026-12-06/findings/X170-F4.md)). Owner: X170 | after the F3 fix, a problem-sized default budget or a measured, stated trade-off; R0 peak under 3 GB or stated, merged | runner C R0 cell |
| 9t | X171-F5, F6 | major: on continuous event times the default `ContinuousLongitudinalTMLE` fit is unusable at R0 (about 10 days, quadratic walk) with no cost stated before it runs ([F5](external-review/library-audit-2026-12-06/findings/X171-F5.md)); with no budget its cache fills about two thirds of free memory ([F6](external-review/library-audit-2026-12-06/findings/X171-F6.md)). Owner: X171; shared `CostWarning` (X138), `_memory.py`/`_chunked.py` (X170) and `_planned_fits.py` (X147) edits routed through those owners | plan `rows/X171/fixes/F5/plan.md` implemented, calibration study registered, merged | none |
| 9u | X171-F8 | major: the continuous-time longitudinal nuisance phase holds about 10 frame-sized copies; about 19 to 20 GB at 1M x 100 (R0 measured 2.6 GB peak) ([finding](external-review/library-audit-2026-12-06/findings/X171-F8.md)). Owner: X171, with X137 and X136 | 1M x 100 extrapolation under 8 GB and R0 under 3 GB, same probe at three n; guard recalibrated; merged | none |
| 9v | X171-F1, F2, F3, F4, F7 | minor: raw `ValueError` refusals, no provenance, `regimes=` naming, label-table text, arm relabeling moves estimates (findings F1-F4, F7). Owner: X171, one minors PR | merged with witnesses | none |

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
| 134 | X153 Collaborative TMLE and DR-TMLE (adversarial audit, wave 3) | auditing (thread "Audit C-TMLE and DR-TMLE (X153)"); scope `rows/X153/scope.md` | X153 thread | promises.md (C1), then probes |
| 135 | X154 Adaptive TMLE with external data, and adaptive IPTW (adversarial audit, wave 3) | fixing (thread "Audit adaptive TMLE (X154)"); audit done (`rows/X154/coverage.md`); minors (#1047) and F6 (#1063) merged; F1-F3 with X141 | X141 | close when X141 merges F1-F3 |
| 138 | X157 Incremental and known stochastic interventions (adversarial audit, wave 3) | fixing (thread "Audit incremental interventions (X157)"); F1-F3, F10 fixed; minors #1073; F6 to X137 | none | F7 |
| 139 | X158 Dose-response curve and MSM projections (adversarial audit, wave 2) | audit and fixing (thread "Audit dose-response curves (X158)"): C1 promises, probes p01-p11 at 4e57880a; F1 blocker fixed (cleverly-tmle #1030, merged); F2 major fixed with the integral dose-MSM targeting, `T16.dose_identity` and `T16.dose_logit` licensed "calibrated at n = 8,000" (#1122, merged); minors F3-F5 fixed (#1043, merged); A1 alarm ran and filed F6 major (fix table, estimator); idle cleverly-tmle branches `claude/x158-f2-ckpt`, `claude/x158-f2-mapfix` (prune) | none | F6 implementation phase (plan Rev 4 reviewed: weighted fluctuation, node-Kish floor 60 provisional, continuous MSM initial-Q residual; `rows/X158/fixes/F6/plan.md`); then F6 acceptance study; scale cells; findings review |
| 142 | X161 Learned and optimal treatment rules (adversarial audit, wave 4) | fixing (thread "Deliver audit row X161"): audit at tmle 7f92b9e2 done (promises P1-P32, probes, coverage, findings review 1, R0, R1, fuzzer); findings X161-F1 (major, memory) to F5 (blocker); F2-F5 in cleverly-tmle #1091, F1 in #1094; scope `rows/X161/scope.md` | none | merge #1091 and #1094 after red main (#1088); close-out |
| 145 | X164 SDR and repeated outcomes (adversarial audit, wave 4) | auditing and fixing (thread "Deliver audit row X164"); F1, F3 in #1093; F2, F4 in #1101; F6 (scale memory) to X137; A1 routed to the 128k rung; scope `rows/X164/scope.md` | none | merge #1093, #1101; read A1 at 128k |
| 146 | X165 Learned regimens, separable effects, blip projections and the SNMM (adversarial audit, wave 4) | fixing (thread "Deliver audit row X165"): audit at tmle 7f92b9e2 done (promises P1-P34, probes, coverage, findings review 1); findings X165-F1 to F9 (F1, F2 major; Eric 12-09: F1 major). F1+F2 in cleverly-tmle #1090; C6 scale ladders running | none | merge #1090, then the minors PR (F3-F7, F9; F8 with X168-F2); handoff `rows/X165/progress.md` |
| 147 | X166 Non-TMLE auxiliaries (adversarial audit, wave 5) | auditing (thread "Audit positivity, truncation and balance (X177)", claimed 2026-12-07); scope `rows/X166/scope.md` | none | promises.md, probes, findings, coverage |
| 148 | X167 Deep LTMLE and the torch layer (adversarial audit, wave 5) | in progress 2026-12-10, thread "Deliver audit row X167"; scope `rows/X167/scope.md` | none | probes C2-C6, then findings and coverage |
| 149 | X168 Discrete-time survival and competing risks (adversarial audit, wave 1) | audit (thread "Audit discrete-time survival and competing risks"): C1-C7, T9 done (CatBoost R1, R2, threads, default and SurvivalDRTMLE cells read); F6 fixed (#1021); F7 fixed (cleverly-tmle #1085, merged); F4 fixed (#1104, merged); F5 major (fix table, X137), F1, F2 minor, F3 nit | none | minors PR |
| 150 | X169 Survival C-TMLE, the risk-curve C-TMLE and SurvivalDRTMLE (adversarial audit, wave 5) | fixing (thread "Deliver audit row X169"): audit at tmle 4b50873d done (promises, probes, coverage); findings X169-F1, F2 major, F3, F4 minor (findings review 1 done); plans `rows/X169/fixes/F1/plan.md`, `F2/plan.md`; scope `rows/X169/scope.md` | none | implementation of F2 and F1 (F1 items 2-3 wait on X138 part A), then minors PR (F3, F4); handoff `rows/X169/progress.md` |
| 151 | X170 Continuous-time survival and competing risks (adversarial audit, wave 4) | auditing (thread "Deliver audit row X170"): audit at tmle f29d9f85 done except scale runner cells (promises, probes p01-p06, coverage); findings X170-F1, F2 minor, F3 time blocker, F4 memory major (provisional); scope `rows/X170/scope.md` | scale runner C (R0 and n; A and B skipped for the release, `rows/X170/brief-scale.md`) | read runner C cells, settle F4, then implementation (minors PR F1+F2, F3 fix); handoff `rows/X170/progress.md` |
| 152 | X171 Continuous-time longitudinal TMLE (adversarial audit, wave 5) | fixing since 2026-12-10, thread "Deliver audit row X171": audit done; majors F5 (unusable default at R0, no cost statement), F6 (cache fills two thirds of free memory), F8 (nuisance phase about 19 to 20 GB at 1M x 100); minors F1-F4, F7 (arm relabeling); scope `rows/X171/scope.md`, handoff `rows/X171/progress.md` | none | F5/F6 calibration brief and implementation (plan `rows/X171/fixes/F5/plan.md`), F8 attribution, minors PR |
| 155 | X174 Refutation: longitudinal and survival structural tests (adversarial audit, wave 5) | audit done 2026-12-10 by thread "Deliver audit row X174": no blocker or major; minors F1 (checkpoint), F2 (z label); R1 runner pending; scope `rows/X174/scope.md` | none | implementation phase: batched minors fix (F1, F2), then fold R1 and close-row |
| 160 | X179 Nuisance validation tools (adversarial audit, wave 4) | auditing (thread "Audit nuisance validation tools", claimed 2026-12-07); scope `rows/X179/scope.md` | none | promises.md (C1), probes, findings; first finding from X156: `learners()` swaps check refits with the default Super Learner |
| 163 | X182 Catalog, support-label and docs cross-check (adversarial audit, wave 1) | fixing (this thread): F5, F7, F9, X151-F12, X156-F8, X150-F6 and minors merged (cleverly-tmle #1010, #1023, #1029, #1044, #1060, #1072, #1074); F8 study `clustered-in-sample-tmle` ready, runner requested (`rows/X182/fixes/F8-study/`) | none | F8 run, then register T12; refusal-table cross-check against X145; A7 horizons |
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


- 2026-12-07 09:3x: X177 claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07 09:3x: X158 claimed (thread "Audit dose-response curves (X158)").
- 2026-12-07 10:4x: X158-F1 (blocker, T16.dose_identity label) and X158-F2 (major, continuous-dose MSM estimand) filed.
- 2026-12-07 18:2x: X166 claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07 late: X158-F6 (major, dose-curve TMLE under-covers at `supported` pairs) filed from the A1 alarm study.
- 2026-12-07 10:3x: X158 F1 fix PR cleverly-tmle #1030 opened; F2 plan Rev 2; minors F3-F5 filed.
- 2026-12-07 10:1x: X143 claimed (thread "Cut sensitivity analysis memory (X143)"); first part fixes X175-F2 and X176-F2.
- 2026-12-07 16:3x: X143 part 1 merged (cleverly-tmle #1048, plans #1442): X175-F2 and X176-F2 fixed; fix-table entry 9e (X175-F2) removed.
- 2026-12-07 17:2x: X143 part 2 merged (cleverly-tmle #1068): X181-F4 fixed, balance over time at 100k 22 s median, 0.68 GB, values bitwise.
- 2026-12-07 18:3x: X153 claimed (thread "Audit C-TMLE and DR-TMLE (X153)").
- 2026-12-07 02:3x: Fix-21 opened (row order 166) from X131 Part C P0: continuous-time hazards read follow-up past the last target; plan rev 1, thread "Fix continuous-time censoring fit window".
- 2026-12-07 16:3x: Fix-21 is row order 166; Eric chose code first.
- 2026-12-09 04:xx: plans PR backlog folded (27 PRs from 12-07) with the 12-07 hygiene fixes: X2, X5 and X6 closed (R comparators for X2 and X5 queued as items 82 and 83), closed rows dropped from the audit wave table, stale queue note and rank 19d list trimmed, X130 archive cite 48ba2db.
- 2026-12-09 03:4x: X164 claimed by thread "Deliver audit row X164" (re-points the claim in #1484).
- 2026-12-09 04:3x: X152, X160 and the other unclaimed audit rows claimed by thread "Work through unclaimed audit rows"; 15:0x X170, X173, X183 to their own threads.
- 2026-12-09 05:2x: X164-F3 (blocker) and X164-F1 (major) filed; fix cleverly-tmle #1093 (fix-table 1e). Eric chose a declared study for X164 alarm A1.
- 2026-12-09 05:xx: X161 fixing (thread "Deliver audit row X161"): X161-F5 blocker and F1 major in the fix table; fixes in cleverly-tmle #1091 (F2-F5) and #1094 (F1).
- 2026-12-09 20:1x: fix-table entries whose fix merged removed for the byte budget: 1e X164-F3, F1 (#1093), 1g X182-F10 (#1105).
- 2026-12-09 23:2x: X162 closed: cleverly-tmle #1095 merged (F1, F9, F3-F8); fix-table 1g and 9k removed; 9l (X162-F2 memory) stays with X136, its scale cells in `rows/X136/X162-scale/`.
- 2026-12-10 05:2x: X168-F7 merged (cleverly-tmle #1085); fix-table 9g removed.
- 2026-12-10 06:4x: X168-F4 merged (cleverly-tmle #1104); fix-table 3b removed.
- 2026-12-10 13:0x: X158-F2 merged (cleverly-tmle #1122, dose MSM licensed calibrated at n = 8,000); fix-table 1d (F1, #1030), 9c (F2) and 9f (F3-F5, #1043) removed.
- 2026-12-10: X152 closed (cleverly-tmle #1089 F2, #1103 F1/F3/F4); fix-table 1f, 9j and 1h removed; scale cells moved to rows/X136/X152-scale.
- 2026-12-10 15:xx: X173 closed (cleverly-tmle #1121 F1-F6, #1129 F6 level-study docs; F6 inconclusive per plan 5.2 branch 3, J1/B1 straddle 0.10); evidence, F5/F6 plans, F6 study code and outputs, and scale tables moved to rows/X143/x173/.
- 2026-12-10: X171 audit done (thread "Deliver audit row X171"): majors F5, F6 (plan rows/X171/fixes/F5/plan.md rev 2), F8; minors F1-F4, F7; fix-table 9t, 9u, 9v added; row status fixing.
