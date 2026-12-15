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
| 1 | X147 study API and data, X168 discrete survival, X182 catalog and label cross-check |
| 2 | X158 dose-response and MSM, X159 EP learner |
| 3 | X151 sampling designs, X152 estimand extensions, X153 C-TMLE and DR-TMLE, X154 adaptive TMLE, X157 incremental, X160 targeting curves and ranking |
| 4 | X162 mediation, X164 SDR, X165 learned regimens and blips, X170 continuous-time survival, X173 generated refutations, X179 nuisance validation tools, X183 datasets |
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
| 4 | X147-F2 | major: C-TMLE listed for RR, OR and EY crashes at its default `selection_estimand` (`findings/X147-F2.md`) | fix merged (same thread as X147-F1) | none |
| 5 | X151-F11 | major: `keep_learners` crashes designs, X151; fixed (#1024) | tests, merged | none |
| 6 | X146-F9 | major, X166 (X146-F1-3, F8 merged) | merged, tests | none |
| 9b | X150-F8 | major: `n_jobs=4` peaks at 10.5 designs above input at R1 (`findings/X150-F8.md`). Owner: X136 | X136 fix merged | none |
| 9e | X163-F9 | major: LTMLE at R1 with CatBoost holds 8.3 designs above the input (5.8 the library's history copies); `n_jobs=4` holds 21.8 ([finding](external-review/library-audit-2026-12-06/findings/X163-F9.md)). Owner: X136 (`n_jobs`, with X150-F8); serial fixed by X137 #1097 (R1 5.51 designs, line 8) | `n_jobs`: X136 fix merged and R1 jobs4 rerun under the lines | X150-F8 |
| 9f | X163-F10 | major: LTMLE with its default learners does not finish in 5 h at 100k x 100, and nothing states the cost before the fit ([finding](external-review/library-audit-2026-12-06/findings/X163-F10.md)). Owner: X138 | cost statement before the fit naming a cheaper option (or a cheaper validated default), longitudinal guide cost note, merged | none |
| 9h | X157-F7 | major: guard refuses parallel IPSI. Owner: X157 | IPSI and SDR shares refit with a fixed fold term; audit cell 3.4x to 1.80-1.97x; fixed (cleverly-tmle #1149; X157 archived, `archive/INDEX.md`) | none |
| 1j | X167-F1 | blocker: a Deep LTMLE fit (`LTMLE(joint_learner=TDTransformer())`) pads every token to the baseline width in float64 and copies the panel whole several times: about 120 designs above the input, 0.39 GB per 1,000 units (about 39 GB at R0), about 540 designs at `n_jobs=4`; the memory guard has no joint term ([finding](external-review/library-audit-2026-12-06/findings/X167-F1.md)). Owner: X167 thread | compact token storage with padded batches built on demand (inputs bit-identical), guard joint term within 1-2x of measured, R0/R1/`n_jobs=4` under 8 designs and 3 GB, fixed (cleverly-tmle #1141; plan archived with X167, `archive/INDEX.md`) | none |
| 1e | X154-F1 | blocker: default adaptive TMLE OOMs at 10k x 100, no guard ([finding](external-review/library-audit-2026-12-06/findings/X154-F1.md)). Owner: X141 | byte guard before any learner, merged | none |
| 9e | X154-F2, F3 | major: adaptive TMLE lasso over 40 min at 1,000 x 20 ([F2](external-review/library-audit-2026-12-06/findings/X154-F2.md)). Owner: X141 | faster exact solver, merged | X154-F1 |
| 9g | X165-F1 | major (Eric 12-09): SNMM fits a blip feature whose rows never take some treatment level and reads `supported`; the standardized eigenvalue cannot see it ([finding](external-review/library-audit-2026-12-06/findings/X165-F1.md)). Owner: X165, cleverly-tmle #1090 | count refusal before any learner, identification-ratio warning, witnesses, merged | none |
| 9i | X165-F2 | major: `BlipProjection` with fewer than 40 clusters raises at the default `simultaneous=True` ([finding](external-review/library-audit-2026-12-06/findings/X165-F2.md)). Owner: X165, cleverly-tmle #1090 | reports no band under the t reference, test, merged | none |
| 9l | X162-F2 | major: a mediation fit holds 3.6 designs above the input, linear in n: 10.2 GB at 1M x 100 ([finding](external-review/library-audit-2026-12-06/findings/X162-F2.md)). Owner: X136 | 1M x 100 extrapolation at or under 8 GB, R0 and R1 rerun, merged | none |
| 9m | X164-F6 | major: an SDR repeated-outcome fit holds about 6 designs of a 415-column one-hot history: 17.4 GB at 1M x 100; p20 at 8.4 designs ([finding](external-review/library-audit-2026-12-06/findings/X164-F6.md)). Owner: X136 (`n_jobs`); serial fixed by X137 #1143 (3.4 designs at 1M; ladder at or under 8 designs plus fold records, `rows/X137/part4/evidence-part4.md`) | `n_jobs` under the same line | none |
| 9n | X165-F10 | major (Eric 12-09): SNMM intervals cover 0.68 when the treatment is near-deterministic on a feature's rows; the F1 warning flags 12 of 47 such fits ([finding](external-review/library-audit-2026-12-06/findings/X165-F10.md)). Owner: X165 | floor K = 5 merged (tmle #1138); 2-fold fix (refusal + repeats) tmle #1142 merged; few-fold study after 0.2.11 | X165-F1 |
| 9o | X165-F3, F4, F5, F7, F9 | minor: refusal, note and doc texts (findings F3-F9). Owner: X165, cleverly-tmle #1096 | merged | X165-F1 |
| 9p | X169-F1 | major: `SurvivalCTMLE`'s default greedy selection runs M(M+1)/2+1 targeting solves per path (M = 2w+1) and is unusable at R0 (about 7.9 days per horizon, 20 horizons by default); `planned_fits` counts only the initial hazard fits and nothing states the cost ([finding](external-review/library-audit-2026-12-06/findings/X169-F1.md)). Owner: X169 | `planned_fits` counts the selection solves, cost stated before the selection naming cheaper estimators, guide cost line, merged | none |
| 9r | X170-F3 | blocker: the default `ContinuousSurvivalTMLE` walk is about quadratic in n (the nuisance phase is linear). The walk and the switched variance's final pass cost about n x M. One core: 212 s at 10k, 1,537 s at 30k. Runner C's R0 was killed at 3 h inside its first fit (projected about 4.2 h), almost all of it library overhead, far past max(30 min, 5 x the R1 learner time). Neither `planned_fits` nor the docs state the cost ([finding](external-review/library-audit-2026-12-06/findings/X170-F3.md)). Owner: X170 | a cheaper final pass and off-grid diagnostic (or a factored walk), or the cost stated before the fit with a named cheaper supported option; R0 re-measured under the overhead line, merged | none |
| 9s | X170-F4 | major (runner C R0 peak 8.9 GB on a 16.9 GB machine, under the 12 GB blocker line): the default memory budget keeps walk blocks up to about 0.65 x free RAM. That is 9.4 GB at 30k and 4.5 GB at 10k, and a 1 GB budget gives the same wall at both ([finding](external-review/library-audit-2026-12-06/findings/X170-F4.md)). Owner: X170 | after the F3 fix, a problem-sized default budget or a measured, stated trade-off; R0 peak under 3 GB or stated, merged | none |
| 1k | X166-F1 | blocker (extrapolated): `ParametricGFormula` held every stacked model's (n, P) curve projection for the whole fit: 4.00 GB at 20k x 100, about 13 GB at R0 ([finding](external-review/library-audit-2026-12-06/findings/X166-F1.md)). Owner: X166 | curve built from score blocks, no projection kept (20k x 100: 1.41 GB), mutation witness, merged (cleverly-tmle #1158) | none |
| 1l | X153-F1 | blocker: default greedy C-TMLE caches every candidate's propensity; 12.2 GB at R0 at 2.4% of its fits ([finding](external-review/library-audit-2026-12-06/findings/X153-F1.md)). Owner: X153 | cache eviction and lazy fold scoring merged, R0 rerun flat | none |
| 9x | X153-F2, F8 | major: default greedy C-TMLE about 20 h at R0 with no cost statement; a selector path keeps every candidate's arrays, 3.1 GB at R0 ([F2](external-review/library-audit-2026-12-06/findings/X153-F2.md), [F8](external-review/library-audit-2026-12-06/findings/X153-F8.md)). Owner: X153 | cost statement and path trim merged | X153-F1 |
| 9t | X166-F9 | major: `SequentialIPW` at R0 peaks at 8.15 GB, 21.9 designs: each mechanism factor keeps an (n, P) projected score for the whole fit ([finding](external-review/library-audit-2026-12-06/findings/X166-F9.md)). Owner: X166 | factor scores rebuilt per curve pass, R0 rerun under the major line, merged | none |
| 9u | X166-F8 | major: with `treatment_learner=GLM()` on the binned density route the longitudinal memory guard predicts 0.30 to 0.32 times the traced peak in range ([finding](external-review/library-audit-2026-12-06/findings/X166-F8.md)). Owner: X166 (plan `rows/X166/fixes/F8/plan.md`) | GLM allowance fitted on the 83-cell grid, record tests and mutations, guard docs corrected, merged | none |
| 9t | X171-F5 | major: on continuous event times the default `ContinuousLongitudinalTMLE` fit is unusable at R0 (about 10 days, quadratic walk) with no cost stated before it runs ([F5](external-review/library-audit-2026-12-06/findings/X171-F5.md)). F6 (cache ceiling) merged in cleverly-tmle #1144. Owner: X171; the `CostWarning` it raises comes from X138, so the F5 PR (cleverly-tmle `claude/x171-f5`, implemented and reviewed, calibration registered in `rows/X171/fixes/F5/calibration/`) opens after X138's #1098 merges | F5 PR merged | X138 part A (#1098) |
| 9u | X179-F1 | major: `learners()` with its default swap set refits the default learner library 3 times, about 365 to 650 times the fit (439 s at n = 500 on a 0.4 s fit; over 49 min at n = 3,000), and the plan prices it as "9 refits" with no time or learner-fit count ([finding](external-review/library-audit-2026-12-06/findings/X179-F1.md)). Owner: X179 | the swaps' cost stated before they run (time and learner fits, X138's cost statement) naming `alternatives=` as the cheaper route, and a default flexible alternative chosen on its merits (plan review); R1-default measured; merged | none |
| 9v | X179-F4, F7 | major: the history check builds an `n x (1 + 4p)` spline basis and its SVD twice per node: about 14 designs above the input at R0 (11.6 GB at 1M x 100), and on LTMLE at R0 566 s against a 133 s fit, past its printed estimate; `plan_only` runs the basis pass too ([F4](external-review/library-audit-2026-12-06/findings/X179-F4.md), [F7](external-review/library-audit-2026-12-06/findings/X179-F7.md)). Owner: X142 (same chokepoint as its density coverage test; evidence `rows/X142/audit-evidence-X179.md`) | basis and SVD once per call in row blocks (blocked TSQR), the estimate covers the basis cost, results equal to rounding, R0 under the time and memory lines, merged | none |
| 9w | X179-F2, F3, F5, F6 | minor: the default GLM swap fails on the classifier ratio route; `flagged=False` and the censored PIT's `passed=True` read as a pass; refusal article; a TR sentence says `learners()` refuses continuous-time survival ([F2](external-review/library-audit-2026-12-06/findings/X179-F2.md), [F3](external-review/library-audit-2026-12-06/findings/X179-F3.md), [F5](external-review/library-audit-2026-12-06/findings/X179-F5.md), [F6](external-review/library-audit-2026-12-06/findings/X179-F6.md)). F2, F6 and F3's learner half fixed by cleverly-tmle #1157 (merged 2026-12-15); F5 fixed on main by `with_article` ("a snmm" kept, pinned by its test). Open: F3's censored PIT half, owner X131 Part C (`claude/x131c-on21` 39c185dd) | X131 Part C merged | none |
| 9x | X182-F13 | major: clustered rows other than T12 key no cluster size ([finding](external-review/library-audit-2026-12-06/findings/X182-F13.md)). Owner: X182, tmle `claude/x182-f13` (strict, Eric 12-15) | merged, recompute test | none |
| 9y | X182-F18 | major: a clustered score assessment ignores cluster sizes ([finding](external-review/library-audit-2026-12-06/findings/X182-F18.md)). Owner: X182 | merged, witness | X182-F13 |
| 9z | X158-F9 | major: the dose-response curve and the continuous-dose MSM are refused at 100k x 100 by default; at 17 bins the curve takes 1,641 s overhead and 6.9 GB (22 designs), the MSM 8.8 GB (29 designs) ([finding](external-review/library-audit-2026-12-06/findings/X158-F9.md), evidence `rows/X142/audit-evidence-X158.md`). Owner: X142 | both fit at R0 by default or refuse only what would not fit; 17-bin overhead and peak under the section 4 lines; R1 confirmed; merged | X95 (curve route `max_memory_bytes`) |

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
| 114 | X133 Falsification test of rate double robustness (Liu, Mukherjee and Robins HOIF test) for cross-fitted point TMLE fits (TMLE estimators only, Eric 2026-11-30); pilot and derivation gates; scope `rows/X133/scope.md` | split approved by Eric 2026-12-02; claimed and queued (features rank 19d, after X132); split reviewed; progress `rows/X133/progress.md` | none (queued) | when a thread is free: read Liu, Mukherjee and Robins (arXiv 1904.04276) first-hand via the local research thread, then run gate 1 (the pilot) |
| 117 | X136 Covariate-matrix copies, memory preflight and saved size on point-treatment routes at 1M rows x hundreds of features (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); planning (thread "Cut memory of parallel nuisance fits (X136)"); Part A (X150-F8) plan rev 1 | none | plan review; Part A PR; then Parts B (copies) and C (saved size, Eric's call) |
| 118 | X137 Longitudinal history designs and pooled stacks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X137/scope.md`. Audit parts done and merged: X168-F5 (#1026, #1097, #1130), X163-F9 serial (#1097), X165-F11 (#1140), X157-F6 and X164-F6 (#1143); handoff `rows/X137/progress.md` | none | paused until 0.2.11 ships (Eric 12-10): sequential baselines, g-formula, panel ingestion, hazard walk time; Deep LTMLE moved to X167-F1 |
| 119 | X138 Built-in learner kernels and default-stack cost at wide p (scaling review 2026-12-03) | in progress (thread "Audit LTMLE regimes, MSMs and panels", after X163 closed, claimed 2026-12-07); part A plan `rows/X138/plan.md` (cost of the default library stated before the fit, from `planned_fits`; closes X163-F10 and its witnesses); part B (kernels) after | none | PAUSED after 0.2.11: cleverly-tmle #1098 merged (cost machinery, COSTS empty, warning inert); laptop calibration (Eric OK), then the COSTS PR; handoff `rows/X138/progress.md` |
| 121 | X140 Collaborative covariate searches (C-TMLE, survival C-TMLE) at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X140/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X153, X169) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 122 | X141 Wide dictionaries: adaptive TMLE, Riesz representer, blip projection (scaling review 2026-12-03) | claimed 2026-12-07 (thread "Cut adaptive TMLE memory (X141)"); part 1 = adaptive TMLE (X154-F1 blocker, X154-F2, X154-F3, byte guard included); code done and merged with main (`claude/project-thread-dy0om6` @ `129134cb`); C1 trial passed on the laptop, selective and trial rerun in the cloud in six shards (`rows/X141/brief-c1-cloud.md`, design review 9 ready); code PR after C1; F2 speed in a second PR (Eric 2026-12-07); Riesz and blip parts wait for X155, X159, X165 evidence | none | C1 cloud runners |
| 123 | X142 Continuous-treatment densities and density checks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X142/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X156, X158, X166, X179) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 124 | X143 Sensitivity, balance and refutation at wide p (scaling review 2026-12-03) | in progress (thread "Cut sensitivity analysis memory (X143)", claimed 2026-12-07); part 1 merged: X175-F2 and X176-F2 fixed (cleverly-tmle #1048, plans #1442); part 2: X181-F4 balance over time at 100k, bitwise rewrite on branch `claude/x143-part2` over #1046, plan rev 7 `rows/X143/plan-part2.md`, median-of-five gate passed; merged as cleverly-tmle #1068 (85d4d087), X181-F4 fixed; part 3: point `covariate_balance` at one table copy, merged as cleverly-tmle #1159 (284e64dd); part 4 (plug-in nu2 stack) plan rev 3 in review, `rows/X143/plan-part4.md`, decision D4 with Eric | thread "Cut sensitivity analysis memory (X143)" | X181 thread closes fix-table row 11b; X143 next: part 4 code, then part 5 cells (C11, C12); C13 open under X179-F1 |
| 125 | X144 Opt-in double cross-fitting for point TMLE: each nuisance on its own split, targeting on a third, roles rotated; other routes refuse; scope `rows/X144/scope.md` | queued: Eric approved 2026-12-04 (decision card in thread "Assess paper for nuisance handling") to start after the no-new-rows pause lifts | none | when rows reopen: read McClean et al. (arXiv 2403.15175) and Newey and Robins (arXiv 1801.09138) first-hand via the local research thread, then the plan |
| 128 | X147 Study API and data ingestion (adversarial audit, wave 1) | waiting on X145 (thread "Audit Study API and data ingestion"); C1-C3, C6, C7 done; F1-F3 fixed (#1007, #1004); minors F4-F12 merged (#1013); F13 merged (#1069, #1147) | X145 fuzzer | read C4/C5 when the X145 fuzzer lands |
| 132 | X151 Point sampling designs (wave 3) | #1152 and #1154 merged, v0.2.11 published, row open | X151 | Register the 12 deferred records after release. Separate 0.2.12 work covers F5 validation and D13/T13 support. See `rows/X151/progress.md`. |
| 134 | X153 Collaborative TMLE and DR-TMLE (adversarial audit, wave 3) | fixing (thread "Audit C-TMLE and DR-TMLE (X153)"): F1-F8 filed, coverage `rows/X153/coverage.md`; X140 evidence `rows/X140/audit-evidence-X153.md` | X153 thread | F1 fix PR, then F2/F8, then the minors PR (F3-F7)
| 135 | X154 Adaptive TMLE with external data, and adaptive IPTW (adversarial audit, wave 3) | fixing (thread "Audit adaptive TMLE (X154)"); audit done (`rows/X154/coverage.md`); minors (#1047) and F6 (#1063) merged; F1-F3 with X141 | X141 | close when X141 merges F1-F3 |
| 139 | X158 Dose-response curve and MSM projections (adversarial audit, wave 2) | audit and fixing (thread "Audit dose-response curves (X158)"): C1 promises, probes p01-p11 at 4e57880a; F1 blocker fixed (cleverly-tmle #1030, merged); F2 major fixed with the integral dose-MSM targeting, `T16.dose_identity` and `T16.dose_logit` licensed "calibrated at n = 8,000" (#1122, merged); minors F3-F5 fixed (#1043, merged); A1 alarm ran and filed F6 major, fixed with the weighted fluctuation, node-Kish floor 60 and vanishing score-weight cap (#1151, merged); idle cleverly-tmle branches `claude/x158-f2-ckpt`, `claude/x158-f2-mapfix` (prune) | none | F6 merged (cleverly-tmle #1151, 14ca3dc2; fix-table 9d closed); prune the F6 run, checkpoint and results branches listed in `rows/X158/progress.md`; scale cells; findings review |
| 146 | X165 Learned regimens, separable effects, blip projections and the SNMM (adversarial audit, wave 4) | release work done (thread "Deliver audit row X165"): findings F1-F10 fixed in cleverly-tmle #1090, #1096, #1138, #1142 (F6 with X182, F8 with X168-F2) | none | after 0.2.11: the few-fold study (`snmm_few_folds`, design review, runner, `G42.repeated` support row), then close; handoff `rows/X165/progress.md` |
| 147 | X166 Non-TMLE auxiliaries (adversarial audit, wave 5) | fixing (thread "Audit positivity, truncation and balance (X177)", claimed 2026-12-07; findings F1-F4, F6-F9, F5 merged into X182-F4); scope `rows/X166/scope.md` | none | F1 #1158, F9, F8 (runner grid), minors PR (F2, F3, F4, F6, F7); then close |
| 150 | X169 Survival C-TMLE, the risk-curve C-TMLE and SurvivalDRTMLE (adversarial audit, wave 5) | fixing (thread "Deliver audit row X169"): audit at tmle 4b50873d done (promises, probes, coverage); findings X169-F1, F2 major, F3, F4 minor (findings review 1 done); plans `rows/X169/fixes/F1/plan.md`, `F2/plan.md`; scope `rows/X169/scope.md` | none | F2 merged (cleverly-tmle #1150), F3/F4 (#1133) and F1 item 1 (#1134) merged; F1 items 2-3 wait on X138 part A (cleverly-tmle #1098); handoff `rows/X169/progress.md` |
| 151 | X170 Continuous-time survival and competing risks (adversarial audit, wave 4) | auditing (thread "Deliver audit row X170"): audit at tmle f29d9f85 done except scale runner cells (promises, probes p01-p06, coverage); findings X170-F1, F2 minor, F3 time blocker, F4 memory major (settled by runner C); scope `rows/X170/scope.md` | none (runner C registered in `rows/X170/scale/ladder-C/`; A and B skipped for the release) | implementation (minors PR F1+F2, F3 fix after 0.2.11); handoff `rows/X170/progress.md` |
| 152 | X171 Continuous-time longitudinal TMLE (adversarial audit, wave 5) | fixing since 2026-12-10: F6, F8, minors F1-F4 and F7 and the F7 regeneration merged in cleverly-tmle #1144 (2026-12-11); F5 implemented on `claude/x171-f5`, waits on X138 #1098; scope `rows/X171/scope.md`, handoff `rows/X171/progress.md` | X138 part A (#1098) | F5 PR after #1098 merges |
| 160 | X179 Nuisance validation tools (adversarial audit, wave 4) | auditing (thread "Audit nuisance validation tools", claimed 2026-12-07; resumed 2026-12-15); findings F1-F7 filed and reviewed, fix table 9u-9w; coverage `rows/X179/coverage.md`; handoff `rows/X179/progress.md` | none | R1 scale cells (runners A/B on `rows/X179/scale/brief.md`, running), F1 fix plan; minors merged (#1157) |
| 163 | X182 Catalog, support-label and docs cross-check (adversarial audit, wave 1) | fixing (this thread): F5, F7, F8, F9, X151-F12, X156-F8, X150-F6 and minors merged (cleverly-tmle #1010, #1023, #1029, #1044, #1060, #1072, #1074; F8 with study `clustered-in-sample-tmle` and row T12 in #1099) | none | F13/F14; refusal-table cross-check against X145; A7 horizons |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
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
- 2026-12-09 04:xx: plans PR backlog folded (27 PRs from 12-07) with the 12-07 hygiene fixes: X2, X5 and X6 closed (R comparators for X2 and X5 queued as items 82 and 83), closed rows dropped from the audit wave table, stale queue note and rank 19d list trimmed, X130 archive cite 48ba2db.
- 2026-12-09 04:3x: X152, X160 and the other unclaimed audit rows claimed by thread "Work through unclaimed audit rows"; 15:0x X170, X173, X183 to their own threads.
- 2026-12-09 20:1x: fix-table entries whose fix merged removed for the byte budget: 1e X164-F3, F1 (#1093), 1g X182-F10 (#1105).
- 2026-12-09 23:2x: X162 closed: cleverly-tmle #1095 merged (F1, F9, F3-F8); fix-table 1g and 9k removed; 9l (X162-F2 memory) stays with X136, its scale cells in `rows/X136/X162-scale/`.
- 2026-12-10 13:0x: X158-F2 merged (cleverly-tmle #1122, dose MSM licensed calibrated at n = 8,000); fix-table 1d (F1, #1030), 9c (F2) and 9f (F3-F5, #1043) removed.
- 2026-12-10: X152 closed (cleverly-tmle #1089 F2, #1103 F1/F3/F4); fix-table 1f, 9j and 1h removed; scale cells moved to rows/X136/X152-scale.
- 2026-12-10 15:xx: X173 closed (cleverly-tmle #1121 F1-F6, #1129 F6 level-study docs; F6 inconclusive per plan 5.2 branch 3, J1/B1 straddle 0.10); evidence, F5/F6 plans, F6 study code and outputs, and scale tables moved to rows/X143/x173/.
- 2026-12-10: X171 audit done (thread "Deliver audit row X171"): majors F5, F6 (plan rows/X171/fixes/F5/plan.md rev 2), F8; minors F1-F4, F7; fix-table 9t, 9u, 9v added; row status fixing.
- 2026-12-11: X171 cleverly-tmle #1144 merged (F6 2 GiB cache ceiling, F8 nuisance-phase cuts and `longitudinal_nuisance_bytes`, minors F1-F4 and F7, the `continuous_time_longitudinal` regeneration that closed the Fix-21-censoring-variance carried row); fix-table 9u and 9v removed; 9t now F5 only, waiting on X138 #1098.
- 2026-12-11: X182-F8 confirmed done for 0.2.11: cleverly-tmle #1099 merged 2026-12-10 (3b2c9c21) with the `clustered-in-sample-tmle` study (135 of 135 property rows pass) and row T12.
- 2026-12-11 20:4x: X161 closed: cleverly-tmle #1091 (F2-F5) and #1094 (F1) merged; fix-table 1g and 9j removed.
- 2026-12-15: X158-F6 fix-table 9d removed (cleverly-tmle #1151 merged 2026-12-12); X158 findings review run, scale cells measuring.
- 2026-12-15 23:4x: X158-F7, F8 (blockers, dose-curve label with a lowered floor or an unmeasured kernel) fixed by cleverly-tmle #1167 (ec7e03db). X158-F9 (scale major) to X142 as fix-table 9z. X158 closed; evidence kept in `external-review/library-audit-2026-12-06/evidence/X158/`.
- 2026-12-15: X153 audit done (thread "Audit C-TMLE and DR-TMLE (X153)"): blocker F1 (greedy cache memory), majors F2, F8, minors F3-F7; fix-table 1l and 9x; X140 evidence `rows/X140/audit-evidence-X153.md`.
- 2026-12-15 23:0x: X143 part 3 merged (cleverly-tmle #1159): point `covariate_balance` at 1.06 table copies (main 3.04), values bitwise.
