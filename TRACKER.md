# Tracker

Open work only: what is in flight, the priority order, the open rows, the local study queue, the
next free IDs and recent log lines. Read [README.md](README.md) first. A finished row leaves this
file in the PR that closes it ([guide/process.md](guide/process.md#closing-a-row)); its history is
in [archive/](archive/INDEX.md).

Edit only your own row's lines and add log lines at the end of the log. Row order numbers and IDs
never change.

## Priority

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
priority. They rank after bug fixes and ahead of the feature rows; each starts with an assessment
and a comparison plan under the scaling review procedure. Findings and clean passes:
[external-review/scaling-review-2026-12-03/](external-review/scaling-review-2026-12-03/README.md).

| rank | row | chokepoints | why this rank |
| ---: | --- | --- | --- |
| S1 | X139 Cox hazard learner and continuous-time survival engines | O(n q^2) non-BLAS Cox Hessian (exact gemm form prototyped 36-140x), stale memory guard refusing fits about 100x early, serial nuisance fits, quadratic walk time, unchunked continuous-time longitudinal TMLE | blocker with a cheap exact fix; false refusals already hit n 5k-20k |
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
| 43 | X94 part D: opt-in improved Deep LTMLE joint fit (full-path targets, seed ensemble, stacked initial) and study S-d `deep-ltmle-stack` | reopened 2026-12-02 after the (a) to (c) close. Plan `rows/X94/plan-d.md` (rev 2, reviewed: implement); code on cleverly-tmle `claude/project-thread-icanou`; implementation review and S-d exploration screen running | cloud thread "Fix joint learner interval width" | review fixes, S-d declaration and design review, pilot brief. Handoff `rows/X94/progress.md` |
| 58 | X6 Continuous-time survival and competing risks: what X91 part G left open (roadmap X6 (a) to (f)) | plan `rows/X6/plan.md`; progress `rows/X6/progress.md` (copied 2026-11-28 from plans branch `claude/project-thread-jceyf4`). Merged: C (#664), assessment (#657), A (#723), B (#725), D (#730, bootstrap, every kind experimental), jump bound (#732), bootstrap declaration (#744), band-less bootstrap speedup (#746), in-sample supported from 1,000 units (#751), bootstrap registration (#891, in-sample record 12/12 gated rows pass; harness `account_failures` fix and recount), bootstrap lesson (#897), cross-fitted bootstrap record (#966, reported), E1 and E2 continuous-time longitudinal TMLE with its study (#863, #871, #872; the one lost E2 fit accepted by exception, Eric 11-26). F `concrete` phase (#967; item 64 record, all three gated readings pass). Open: (a2) corrected first-quartile interval, plan `rows/X6/plan-a2.md` rev 7; declared run done 12-03 (f3b7e3cd): no-ship (no first-quartile gain over shipped), all gates pass; no-ship applied and record registered, PR A2 #987 merged 12-03 | cloud thread "Continue X6 part (a2)" (h3vi15); earlier "Add continuous-time survival and competing risks"; bootstrap registration: cloud thread "Register X6 bootstrap results" | none for (a2) until a derived candidate exists; idle branches claude/x6-a2-run, -pilot, -shard-1..4 go to hygiene |
| 63b | X11 (b2)(2), the other compositions of roadmap part (b2): survival or repeated outcomes, non-binary nodes, msm=, SDR/IPSI, another regimen beside it, repeats, n_folds=1, weights, id=, Markov order, one-step, a selector as node-1 regression, the optimal-rule value at more than two nodes | blocked on a source audit; split from row 63 on 2026-11-30 | none | the source audit |
| 96 | X126 Informative visit processes (self-censoring) and pooled longitudinal curves: parked, not scheduled and not a roadmap item (Eric, 2026-11-25) | parked; pick-up notes `rows/X126/scope.md`, full detail in `rows/X126/sources.md` and `sources-2.md` | none | do not claim without a new decision from Eric |
| 104 | X2 Replicate-weight designs | claimed 2026-11-29; roadmap X2. Sources `rows/X2/sources.md`, `sources-local.md` (plans #979). Plan rev 6.1 `rows/X2/plan.md` (reviews `plan-review*.md`, loop ended; X129 learner policy applied): `ReplicateDesign` (BRR, Fay, JK1, JKn, bootstrap, other), linearized replicate variance by default, opt-in GLM refit (`replicate_refit_plugin`); two PRs. PR 1 code on cleverly-tmle `claude/project-thread-xe2yph` (implementation reviews `impl-review*.md`, loop ended). S1 `replicate-weight-tmle` declared (`rows/X2/s1-declaration.md`; 2 shards, about 111 CPU-h with margin; design reviews `design-review*.md`, review 6 queue as is); pilot read clean (`rows/X2/s1-pilot-reading.md`); S1 run, read and registered (`rows/X2/s1-reading.md`: 54/54 gated green, floor stays 15, 12 rows `T59`; post-run review `post-run-review.md` remediated). Progress `rows/X2/progress.md` | cloud thread "Deliver X2 roadmap row" | PR 1 merged (cleverly-tmle #951, 11-30); PR 2 merged (cleverly-tmle #979, 12-02: LTMLE, SDR, IPSI and binned-survival replicate variances; S2 `replicate-weight-ltmle` registered, rows `G67`). Python studies done; open only for the R comparators (non-blocking, local queue). Idle branches to prune: tmle `claude/project-thread-fx9gox-s2-run`, `-s2-run-ckpt`, `-s2-pilot` |
| 105 | X5 Natural and interventional mediation effects | claimed 2026-11-29; roadmap X5 (Díaz et al. 2021, `medoutcon`; Hejazi et al. 2023 IPSI, `medshift`). Plan rev 9.0 `rows/X5/plan.md`; PR 1 cleverly-tmle #948 merged 2026-11-30; PR 2 (IPSI) #983 merged 2026-12-03 (475340fe), studies `mediation-incremental` and `mediation-incremental-slow-g` registered (all gated rows pass). Progress `rows/X5/progress.md` | idle; open: the R `medoutcon` and `medshift` comparator runs (local, non-blocking) and the remaining compositions in roadmap X5 | queue the comparator runs on the local RC queue when capacity is free; X132 Part C's `mediation` is unblocked |
| 109 | X54 Few-cluster intervals: part (l), cells for the other estimates below the default floors | claimed 2026-11-29 after parts (j) and (k) closed (cleverly-tmle #921, plans #1077); roadmap X54 part (l): ATT, ATC, `rr`/`or`, a second `LTMLE` contrast, dynamic regime mean, survival and competing-risk curves, working-model coefficients, other panel designs. Plan `rows/X54/plan.md` (studies S-l1 `few-cluster-point-estimands`, S-l2 `few-cluster-longitudinal-designs`, S-l3 `few-cluster-longitudinal-msm`; three PRs). Progress `rows/X54/progress.md` | cloud thread "Measure few-cluster floors for other estimates" | PR 0 merged (#942); confirmation not confirmed (`diag/l-confirm/`). PR 1 merged (cleverly-tmle #949). Next: step 5, S-l1. Hand-off notes are in progress.md, 2026-11-30 20:2x |
| 111 | X130 Learner-assessment tools: let users judge their chosen nuisance learners on their own data or a semi-synthetic copy (faithful plasmode, a subsampling SE check against the influence-curve SE, prediction drift across subsample sizes (no fitted rate), overfit gap, outcome, density and ratio calibration, learner sensitivity, one summary call); scope in `guide/x129-assessment.md` section 4 | plan rev 7.1 (`rows/X130/plan.md`: Part A point, Part B continuous dose, observation processes and clusters, Part C longitudinal, Part D the remaining result families and `mediation`; one PR each); sources read first-hand (`sources.md`), local reads in `sources-local.md`; review 7 says implement, its minor and nits remediated (`plan-review*.md`) | thread "Continue X130 after part A" | Part A done (#950, #963, #964, #965). User docs #972 on green CI. Part A3 and Part B plan revisions drafting (`plan-A3.md`, `plan-B.md`), then their reviews; C and D after. Handoff notes in `rows/X130/progress.md` |
| 112 | X131 Survival nuisance calibration: censored PIT (D-calibration) of the fitted survival and censoring curves, global then local, then longitudinal and continuous-longitudinal forms; TMLE estimators only (Eric 2026-11-30); scope `rows/X131/scope.md` | in progress (thread "Add survival nuisance calibration (X131)"); Part A plan rev 8 `rows/X131/plan.md` (chi-square kept; P0 stop rule overridden on pooled evidence, Eric chose proceed; declaration 703e410d design-reviewed); code reviewed clean; Eric chose blind-spot readings for D2/D5; Cox `converged_` fix PR #981; progress `rows/X131/progress.md` | #981 | declared run: two cloud runners on `rows/X131/brief-declared.md` |
| 113 | X132 Inverse-weight calibration and tested balance: binned inverse-weight identity and intervals on the balance tables, per mechanism and node; TMLE estimators only (Eric 2026-11-30); scope `rows/X132/scope.md` | in progress (thread "Deliver roadmap row X132"); Part A (`point`) plan rev 8 (6 plan reviews, closed); code implemented and through 2 implementation reviews on cleverly-tmle `claude/project-thread-nzzhpp`; Eric chose null band and CTMLE numbers only (2026-12-03); progress `rows/X132/progress.md` | none | P0 pilot on a cloud runner (`rows/X132/brief-p0.md`), then declaration, study design review, declared run |
| 114 | X133 Falsification test of rate double robustness (Liu, Mukherjee and Robins HOIF test) for cross-fitted point TMLE fits (TMLE estimators only, Eric 2026-11-30); pilot and derivation gates; scope `rows/X133/scope.md` | split approved by Eric 2026-12-02; claimed and queued (features rank 19d, after X132); split reviewed; progress `rows/X133/progress.md` | none (queued) | when a thread is free: read Liu, Mukherjee and Robins (arXiv 1904.04276) first-hand via the local research thread, then run gate 1 (the pilot) |
| 116 | X135 Pending R comparator runs of registered records (Eric 2026-12-02: keep the local queue moving): (1) `adaptive-iptw` `drtmle`, nothing to run (registered in `adaptive-iptw-pairing`; the pending label is Fix-7 part E's pointer); (2) `mtp-pricing-censored` `lmtp`; (3) `longitudinal-incremental` `npcausal`; (4) `mediation-static` `medoutcon`. Each runs reference-only on the local queue and never blocks a row | (2) declared on cleverly-tmle `claude/project-thread-nybilo` (reference module, runner, censored adapter, NumPy mirror matching all 1,000 committed replicates to 1.2e-12); design `rows/X135/mtp-pricing-censored-design.md` | cloud thread "Prepare pending R comparator runs" | (2) design review, brief, queue item 68; then (3) and (4) |
| 117 | X136 Covariate-matrix copies, memory preflight and saved size on point-treatment routes at 1M rows x hundreds of features (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X136/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | assess the scope, then the comparison plan |
| 118 | X137 Longitudinal history designs and pooled stacks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X137/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | assess the scope, then the comparison plan |
| 119 | X138 Built-in learner kernels and default-stack cost at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X138/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | assess the scope, then the comparison plan |
| 120 | X139 Cox hazard learner and continuous-time survival engines at 1M rows (scaling review 2026-12-03) | thread cmsg_01SGEzGjUnRawkmyRzYxJfL9FnsDQdXCWiidXRzGU7PBYv (2026-12-03); plan rev 2.2 `rows/X139/plan.md` (PR A Cox gemm + guard + threads, PR B longitudinal blocks); PR A implemented and impl-reviewed on branch, 5.1 equivalence run pending | none | 5.1 + K1-K6, then open PR A |
| 121 | X140 Collaborative covariate searches (C-TMLE, survival C-TMLE) at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X140/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | assess the scope, then the comparison plan |
| 122 | X141 Wide dictionaries: adaptive TMLE, Riesz representer, blip projection (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X141/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | assess the scope, then the comparison plan |
| 123 | X142 Continuous-treatment densities and density checks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X142/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | assess the scope, then the comparison plan |
| 124 | X143 Sensitivity, balance and refutation at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X143/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | assess the scope, then the comparison plan |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 68 | X135 (2) / `lmtp` comparator of `mtp-pricing-censored` (R, reference-only) | cleverly-tmle `claude/project-thread-nybilo` @ 01efdac5 | `rows/X135/mtp-pricing-censored-brief.md`: stage 0 (rebuild the cloud-built input caches from ckpt 6c0f632d, after the first attempt stopped on `RefitDrift`), stage 1 (plain smoke and two mutation smokes, `--reference-prefix 4`), then stage 2 `tests/canonical/mtp_pricing_censored/regenerate.py --reference-only --jobs $J --reference-jobs $J --output <new dir> --cache $O/cache-full` | about 1.5 local CPU-h; stop above 10 | `rows/X135/mtp-pricing-censored-design-review.md` (review 1: 1 blocker, 1 major, fixed; re-review below it) | queued 2026-12-03; pending (not blocking). The X135 thread ("Prepare pending R comparator runs") reads and registers |
| 69 | X135 (3) / `npcausal` comparator of `longitudinal-incremental` (R, reference-only) | cleverly-tmle `claude/project-thread-nybilo` @ 01efdac5 | `rows/X135/longitudinal-incremental-brief.md`: stage 1 (plain smoke and two mutation smokes, `--reference-prefix 2`; measure memory per R worker), then stage 2 `tests/canonical/npcausal_longitudinal_incremental/regenerate.py --reference-only --jobs $J --reference-jobs $W --output <new dir> --cache <dir>` | about 150 local CPU-h (stage 2 check, W = 10); stop above 180 | `rows/X135/longitudinal-incremental-design-review.md` (review 1: 3 majors, fixed; re-review: run) | queued 2026-12-03 behind item 68; pending (not blocking). The X135 thread reads and registers |
| 70 | X135 (4) / `medoutcon` comparator of `mediation-static` (R, reference-only) | cleverly-tmle `claude/project-thread-nybilo` @ 6cc330f7 (after two smoke fixes: igraph system libraries, and the matched u learner's mediator density) | `rows/X135/mediation-static-brief.md`: stage 1 (plain smoke with fold export and fold parity, `flipped_treatment`, `permuted_mediators`, and `natural_order` with fold parity `--expect-swaps`, `--reference-prefix 10`, one `--cache` per arm), then stage 2 `tests/canonical/mediation_static/regenerate.py --reference-only --jobs $J --reference-jobs $W --output <new dir> --cache <dir>` | 7 to 27 local CPU-h (estimate; the smoke measures); stop above 60 | `rows/X135/mediation-static-design-review.md` (review 1: 2 blockers, 2 majors, fixed; re-review: run, R2 and R4 fixed) | queued 2026-12-03 behind items 68 and 69; pending (not blocking). The X135 thread reads and registers |

Statuses were checked on the local machine on 2026-11-28 (read only). Every other local run since
2026-11-10 is already committed and pushed. Items 54 (band wave 2, installed #629) and 61
(`learned-rule-ep-declared`, registered #753) are done.

## IDs

Next free: **X144**, **F44**, **Fix-21**, queue **69**, row order **125**. Take the next one and bump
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
- 2026-11-29 23:4x: X130 (learner-assessment tools) opened as row 111 from the X129 decision; scope is X129's assessment, section 4.
- 2026-11-29 23:5x: X130 claimed by thread "Build learner-assessment tools for users"; plan rev 1 written (four parts; subsampling replaces the refit bootstrap for the SE check).
- 2026-11-30 00:2x: X130 plan rev 2 remediates Opus plan review 1.
- 2026-11-30 00:3x: X130 plan rev 3 remediates Opus plan review 2.
- 2026-11-30 00:5x: X130 plan rev 4 remediates Opus plan review 3.
- 2026-11-30 01:0x: X130 plan rev 5 remediates Opus plan review 4.
- 2026-11-30 01:3x: X131, X132 and X133 opened as rows 112 to 114 from the X130 survey (`rows/X130/survey.md`), at Eric's ask for rows of nuisance-validation tools.
- 2026-11-30 01:3x: X130 plan rev 6 remediates Opus plan review 5.
- 2026-11-30 01:5x: X130 plan rev 7 remediates Opus plan review 6; X131 to X133 scopes remediate split review 3.
- 2026-11-30 01:2x: X6 plan rev 8 (nuisance rule); #897 merged.
- 2026-11-30 03:2x: X11 row 63 split: (b2)(1) stays row 63 (declared run of `learned-regimen-ltmle-three-node` since 00:55Z after plan rev 9 and two study design reviews, plans #1098); (b2)(2) becomes row 63b, blocked on a source audit.
- 2026-11-30 12:xx: X99 implementation review 2 (0 blockers, 4 majors) remediated @ df989d8a; plan rev 6.3 records the PR 2 test layout, the shipped Markov window's M16 numbers and the fold-own scaling range. Main's cache-budget census failure (learners/library.py, from #935) reported to the coordinator for X94.
- 2026-11-30 19:3x: X11 (b2)(1) done: cleverly-tmle #947 merged (main d298e201) with `learned-regimen-ltmle-three-node` and its adaptive arm `learned-regimen-ltmle-three-node-adaptive` registered on G66. Row 63 archived on its own; `rows/X11/` stays for row 63b.
- 2026-12-01 02:4x: X130 Part A registered (cleverly-tmle #964, evidence page learner-assessment-point); toctree fix #965.
- 2026-12-01 13:5x: X6 item 63 registered (cleverly-tmle #966); PR F (item 64) open as #967.
- 2026-12-01 15:5x: X6 PR F merged as cleverly-tmle #967 (item 64 registered); X6 left with (a2) only.
- 2026-12-02 01:1x: Eric approved the X131 to X133 split; rows 112 to 114 claimed (progress files made) and queued at features rank 19d behind the open rows.
- 2026-12-02 10:4x: X6 (a2) picked up by cloud thread "Continue X6 part (a2)" (h3vi15); candidate found on committed fits, plan `rows/X6/plan-a2.md` rev 1 written; plan review next.
- 2026-12-02 13:0x: X131 picked up by thread "Add survival nuisance calibration (X131)" (p97afc); Part A plan rev 1 written; plan review next.
- 2026-12-03 01:xx: X135 opened (thread "Prepare pending R comparator runs", coordinator brief after Eric's 2026-12-02 21:58Z ask to keep the local queue moving) for the pending R comparator runs of registered records; `adaptive-iptw`'s `drtmle` already ran in `adaptive-iptw-pairing`, nothing to queue.
- 2026-12-03 04:2x: X132 picked up by thread "Deliver roadmap row X132" (nzzhpp); Part A plan rev 1 in progress.
- 2026-12-03 08:5x: X136 to X143 claimed (rows 117 to 124) by cloud thread "Review scalability to a million rows" for Eric's wide-feature (1M rows x hundreds of features) scaling review; Eric calls them priority. Detail follows in the next plans PR.
- 2026-12-03 09:xx: scaling review delivered (thread "Review scalability to a million rows"): findings, clean passes and area reports in `external-review/scaling-review-2026-12-03/`; X136 to X143 scoped (`rows/<ID>/scope.md`) and ranked S1 to S8 in the new priority section "Scaling at wide p"; unowned, ready for threads.
- 2026-12-03 13:xx: X132 Part A plan closed (rev 8), code and implementation reviews done; P0 pilot brief sent to a cloud runner.
