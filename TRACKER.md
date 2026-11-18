# Tracker

Open work only: what is in flight, the priority order, the open rows, the local study queue, the
next free IDs and recent log lines. Read [README.md](README.md) first. A finished row leaves this
file in the PR that closes it ([guide/process.md](guide/process.md#closing-a-row)); its history is
in [archive/](archive/INDEX.md).

Edit only your own row's lines and add log lines at the end of the log. Row order numbers and IDs
never change.

## Priority

### Scaling work first after 0.2.6 (Eric, 2026-11-14)

Once 0.2.6 is on PyPI, X106 (row 73), the scaling and efficiency work from the
[2026-11-14 assessment](external-review/scaling-assessment-2026-11-14.md) under its
[review procedure](external-review/scaling-assessment-2026-11-14/review-procedure.md), is the top
priority. Work already in flight on 2026-11-14 carries on: the open rows below that have a thread
and the queued study runs. No other row, fix or feature, starts ahead of X106. When X106 splits into
independent parts, each part takes a thread before any new row does.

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
| 1b | Fix-9 MTP density-ratio tail weighting | the binned density route of the MTP shift ratio. On a Gaussian dose law (A ~ N(c(W), 1.5²), shift A + 1) the upper quantile bins are wider than the shift, so the ratio reads about 1 where the truth is 5 to 8; the influence curve misses the exact EIF by 0.17 to 0.71 efficiency SDs at n = 2,000 and 0.11 to 0.29 at n = 20,000 (classifier route 0.02), and the two routes' estimates differ by 0.3 to 0.7 SE on the same draws. Shared by the iterated-mean MTP path | a corrected density ratio whose IC gap to the exact EIF falls at the root-n rate on unbounded and truncated dose laws, with its own registered study; X70's untruncated reported row turns gated or is re-read | none; coordinate with X70, which gates its density cells on a truncated dose law meanwhile |
| 3 | Fix-3 Wald intervals in small strata and sparse arms | `strata-boundary-mean`, `X8-logit-small-stratum`, `X8-identity-small-stratum`, `X8-drtmle-small-stratum`, `composite-high-arm`, `F4-calibration-draws`. Each reads a shortfall in a stratum of about 400 rows or an arm with a small mechanism, shared with the R comparator where one ran | one small-sample interval correction, read first-hand (local research thread), with its own registered study over these cells | Fix-2 for the stratified band cells |
| 7 | Fix-7 study-design faults | `F1-power-design` (power cell declared at n = 4,000; exact power 0.80 needs 7,460), the `RM18-ordinary-weighted` control law, the `RM18-boundary` `lmtp` SE convention, `X82-short-study-sanity` (200-replication sanity phases), `adaptive-iptw-composite-l3` | each is re-declared in the study's next regeneration. No standalone run | the next regeneration of each study |

Not scheduled as fix work: owners whose reading finds no defect and whose interval errs wide or
already reads experimental or refused. They close only when their study regenerates for another
reason: `X19-competing-calibration`, `X13-finite-sample`, the three `X26-` owners,
`mtp-point-calibration`, `mtp-pricing-learned-density`, `mtp-longitudinal-limits`,
`X92-paired-conservative`, `X45-finite-sample`, `X39-below-tail-size`, `X16-plugin-variance`,
`RM18-fixed-weights`, `RM18-comparator-density`, `X41-negative-control` (a declared negative
control), `adaptive-iptw-flexible-learner`, `adaptive-iptw-finite-sample` and `X20-bootstrap`.
`F18`, `F19` and `F27` need new theory and stay future investigations.

### Features after the fixes (Eric, 2026-11-05, updated 2026-11-11)

Rows are scored for routine use by four audiences: marketing, clinical trials, policy and
performance evaluation, and applied economics. Reach (0 to 4, counts twice), default path (0 to
2), unlocks (0 to 2), readiness (0 to 2) and cost (0 to 1). A dependency goes first; a wrong
published number jumps the queue; a missing comparator never lowers a score; readiness and cost
order rows within a tier only.

| rank | tier | item | note |
| ---: | ---: | --- | --- |
| 5 | 2 | X91 survival targets across the estimators | parts A to G merged; only the R `lmtp` comparator runs are pending (row 40) |
| 6 | 2 | X70 hazard targeting beyond a held baseline treatment | DELIVERED 2026-11-15 (all parts merged, last #694); row stays open only until the rows citing its files close (see row 54) |
| 7 | 2 | X6 continuous-time survival and competing risks | row 58, what X91 part G (merged #636) left open: the early-time SE finding, one-cause and >2-cause studies, result methods (curve, ratio, RMST), bootstrap, time-varying treatment, `concrete` comparator |
| 8 | 3 | X54 few-cluster intervals | parts (d), (f), (g) delivered by Fix-4 (#632) |
| 14 | 3 | X11 remaining parts | |
| 15 | 3 | X81, X80, X75 | |
| 16 | 4 | R1 nested Riesz engine | R2 targets follow one by one |
| 17 | 5 | X5 mediation | on R1 where it helps |
| 18 | 5 | X2 replicate-weight designs | |
| 19 | 5 | X7 two-phase sampling | |
| 19b | 5 | X99 history-dependent treatment effects by targeted estimation | Eric 2026-11-14; a first-hand source read (local research thread) comes first |
| 20 | 6 | on demand: X10, X50 to X53, X55, X57, X60 to X66, X78, X82 remaining parts, X85, X87, X95 | start when a user or a higher row needs one |

Ranks 1 to 4c (P1, X90, X92, X93) and 11 (X76, now Fix-8) are done or moved, and ranks 12 and 13
(X71, X73) were removed with the other non-TMLE items (Eric, 2026-11-14); the numbers stay so older
references still resolve.

## In flight

| work | thread | state |
| --- | --- | --- |
| band-finite-sample: six-regimen band (PR 1 merged #617) and the library default band flip (PR 2) | "Fix six-regimen simultaneous band coverage" | wave 2 reruns on cloud runners and the local queue; then decide and install the wave, then PR 2 |

## Open rows

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 40 | X91 survival targets on as many shipped estimators as possible | parts A (#580), B (#597), C (#586), D (#585, stall fix #626), F (#618) and G (#636, plans #586) merged; E refused (no EIF in any source); AdaptiveIPTW survival and SNFTM dropped (Eric 2026-11-07). Plan rev 2.3: `X91-plan.md` | local queue | the R `lmtp` comparator runs of the part A eliminated-competing-events study; then `close-row X91` |
| 43 | X94 PyTorch learners in the optional extra `cleverly[torch]`: MLP for any nuisance, a discrete-time cause-specific hazard network, the Deep LTMLE joint learner | reserved; Shirakawa et al. read (`X91-sources.md` 8.1) | none | plan |
| 47 | Fix-3 Wald intervals in small strata and sparse arms | plan rev 4 final (`rows/Fix-3/plan.md`; reviews `plan-review.md`, `-2`, `-3`, implement and run confirmed). Range-logit Wald for bounded binary means and differences, t at max(nu, 5) for unclustered continuous-outcome targets, two withheld statuses; study `small-sample-wald` with three held-out laws. PR 1 (functions, study modules, declaration, run), PR 2 (default flip, audit, regeneration). Decision E1 (library-wide logit default) with Eric | cloud thread "Fix small-strata Wald intervals" | PR 1 implementation |
| 51 | Fix-7 study-design faults | waiting on each study's next regeneration; no standalone run | none | fold into the next regeneration of each study |
| 54 | X70 Hazard targeting beyond a held baseline treatment | DELIVERED 2026-11-15: parts (d) (#638, G60), (c) (#646, G61), (b1) (#659, G63.held, study `hazard-time-varying`), (a) (#669, G62, study `hazard-multinode`) and (b2) several treatment nodes with covariates after baseline (#694, G63.multinode, study `hazard-time-varying-multinode`, plan rev 3.8) merged, with #652, #661, #677 and #683; X70 is in roadmap-delivered. `close-row X70` waits until the live rows that cite `rows/X70/` files (X106, X54, Fix-9, X6, P1, Fix-3, X101 and others) close, so their citations stay readable | cloud thread "Add hazard targeting beyond held baseline" | none (close-row when the citing rows close)
| 55 | Fix-9 MTP density-ratio tail weighting: the binned density route of the shift ratio (`HazardMTP` and the iterated-mean MTP path) mis-weights an unbounded dose's upper tail | plan rev 3.4 (`rows/Fix-9/plan.md`, six reviews, sources #589). Corrected grid and segmented log-polygon reading (stage PR 1, reviewed: merge-ready after studies); classifier policy steps per row (PR 4) and default `ratio=None` resolving to the classifier with an isolated-cluster warning (PR 5, Eric 2026-11-14 04:08); MTP plot/refute coverage (W15) and the `ratio_trim` no-op on continuous nodes fixed in PR 5. One cleverly-tmle PR after `mtp-density-tails` (about 1,090 CPU-h), RM18 and all moved-study regenerations (about 527 CPU-h) pass on one commit | cloud thread "Fix MTP density-ratio tail weighting" | PR 4 and PR 5 implementation, then implementation review and the study declaration |
| 58 | X6 Continuous-time survival and competing risks: what X91 part G left open (roadmap X6 (a) to (f)) | plan rev 5 (`rows/X6/plan.md`). PR C merged (#664): curve, contrast, ratio, restricted means through `restricted_horizons=`, E-value; study `continuous-survival-functionals` passes. Assessment for continuous fits merged (#657). PR A (switched variance S, Eric's default 11-14) on `claude/x6-part-a`: study `continuous-survival-variance` split by Eric (V1, V4, V7 gated at 6,000; V2, V3 reported, owned by (a2)); the survival-floor refusal was a rounding defect, fixed (stable conditional risk), so the pilot reruns at 47a19d04 | cloud thread "Add continuous-time survival and competing risks" | pilot rerun, pilot-diagnosis.md for the four first-quartile departures, declared run (~75 CPU-h cloud), regenerate both continuous-time studies under S; then B, D, F; E after X70 (b2) |
| 60 | X54 Few-cluster intervals for TMLE and LTMLE: remaining parts (a), (b), (c), (e), (h), (i) (Fix-4 delivered (d), (f), (g)) | plan rev 3 final (`rows/X54/plan.md`; reviews `plan-review.md`, `plan-review-2.md` incl. review 3: implement; sources `sources.md`). PRs: A (two few-cluster defects: DR-TMLE one-class leave-two-out, study GLM separation), B (i) boundary-node variance, C (e) fold-variance calibration, E (h) default library at 10/20/40 clusters, D (a)+(b)+(c) per-family floors and cluster jackknife; about 583 CPU-h | cloud thread "Add few-cluster intervals for TMLE" | PR A implementation |
| 61 | P1 EP learner compositions: the compositions the shipped refusals name, and the EP rule interval with a declared sieve or learner | plan rev 2.1 final (`rows/P1/plan.md`; reviews `plan-review.md`, `-2`, `-3`, implement). PR 1: projection with a missing treatment (in sample), `strata=`, `repeats`, the full-refit bootstrap; EP rule interval with a declared sieve or learner. Studies `projection-compositions` and `learned-rule-ep-declared` (local queue, 580 to 850 CPU-h; the EP study after Fix-3 PR 2). PR 2 to PR 4 outlined. F42 reserved for EP learner theory | cloud thread "Extend EP learner compositions" | PR 1 implemented and reviewed on cleverly-tmle `claude/project-thread-p7j75p` @ d2684149 (impl reviews merge-ready; design review 2: queue after pilots). Budgets now 83 and 260 CPU-h incl. pilots | projection-compositions declared run (queue 60, local); EP study waits for Fix-3 PR 2 |
| 63 | X11 parts (j3), (k2), (f3): learned-rule TMLE value compositions (study estimand at an intermediate level; estimated observation weights; optimal-rule value with weights, strata, known regimes, in sample, intermediate). (b2) stays blocked | (j3), (k2), (f3) done: #654, #665 (rows T57); open only as the home of rows/X11/ for the remaining parts ((b2) blocked, (f4), (j4), (n2)) | unclaimed | claim a remaining X11 part, or close the row when X11 leaves the roadmap |
| 69 | X101 Assessment of continuous-time survival fits: diagnostics, refutation and sensitivity facades for the X91 part G result, which has none (the free functions raise `AttributeError`) | plan rev 2 (`rows/X101/plan.md`, review `plan-review.md`) | cloud thread "Review refutation and sensitivity coverage" | PR 1 implementation |
| 71 | X104 Assessment facades for fit results that have none: diagnostics, refutation and sensitivity rows for effect curves (CATE by EP and TMLE), the structural nested mean model, dose response and variable importance | claimed; found by Fix-15 PR 2 (the remaining `UNSWEPT` exemptions now owned here) | cloud thread "Review refutation and sensitivity coverage" | plan, after X101 |
| 73 | X106 Scaling and efficiency work from the 2026-11-14 assessment: carry out the recommendations of `external-review/scaling-assessment-2026-11-14.md` (plans #645) under its review procedure (#646) | plan rev 3 final (`rows/X106/plan.md`; reviews `plan-review.md`, `plan-review-2.md`). Wave 1: A (this thread), B, C1, E, F, I (own threads). Part A DONE: cleverly-tmle #684 (A1 constant-cell exit 14.5x at 100k, A2 Breslow counts, A3a AUC 4.3x, all bitwise; X106 roadmap item, scale tier) and #685 (A4 duplicate-covariate digests, 145 MiB less at 1m), both merged 11-14 21:46Z by Eric before CI finished; post-merge check on main 9ed408a2+ bitwise (A1 100k estimate 3.24 s to 0.26 s, A3a 1m nuisance_models 2.76 s to 1.61 s). Acceptance `rows/X106/A/acceptance.md`. Wave 2 (11-14 23:58Z): C2, J1, K1, K4/K7/K8, L in own threads; K6 here: default Mammen band fill 1.75x, 100k conditional fit 1.84x, bitwise (`rows/X106/K6/acceptance.md`), merged #692, post-merge check 1.96x on main. Part F merged as #686 (plot display limits, overlap/influence/balance speedups, defaults byte-identical); follow-up #689 (influence 1m peak memory, finite Kish guard), merged 23:55Z; post-merge check on main byte-identical. Part F DONE; acceptance `rows/X106/F/acceptance.md` | cloud thread "Implement plans PR 646 next" (part A, roadmap); part threads requested | wave 2 owners resumed 11-18 (C2 implementation, J1, K1, K4/K7/K8, L, I); G after Fix-15, X101, X104; wave 3 after Fix-9, X54, P1 |
| 74 | Fix-17 Cox hazard fit on separated data: `CoxHazard`'s step-halving accepts a non-finite trial log-likelihood, so a separated fit ends with coefficients of about 160 to 240 instead of a reported, bounded fit (found by X106 K4/K7/K8) | claimed; defect reproduced, paused 11-15 00:50Z for usage (state and next steps in `rows/Fix-17/progress.md`) | cloud thread "Fix Cox fit on separated data" | plan, building on X106 K8 |
| 75 | Fix-18 Scale-policy standard error on the classifier ratio route: on longitudinal MTP fits (LTMLE and SDR) the SE of scale policies runs about 5% low against the density route on the same draws, while shift policies read 1.02 to 1.03 (found by Fix-9's pilot reading) | open, low priority; evidence in `rows/Fix-9/probes/pilot-read/` (`scale_se.py`, `reread_summary.txt`) | unclaimed | a paired 400-draw run, classifier against density route, same draws |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 54 | band-finite-sample wave 2 / share L | `band-wave2/run-commit` (91a56e7b) | `band-finite-sample-wave2-runner-brief.md` on plans branch `claude/project-thread-obrtl5` | in the brief | `band-finite-sample-wave2-declaration.md` | running on the local thread |
| 59 | P1 / projection-compositions pilot | `claude/project-thread-p7j75p` (d2684149) | ran on a cloud runner (`rows/P1/runner-brief-pilot.md`); pilot CSVs at cf8219fc | 25 | computed R 20,400; diagnosis `rows/P1/pilot-diagnosis.md` (no defect) | ran; registers with item 60 |
| 60 | P1 / projection-compositions declared run | `claude/project-thread-p7j75p` @ 07943c57 | `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python -m tests.canonical.projection_compositions.regenerate --output <new empty dir outside repo> --jobs 16`. Checkpoints per replicate under `~/.cache/cleverly/runs/<resume key>/checkpoints`; resume with the same command and a new empty `--output` (move untracked files the run wrote in `tests/canonical/projection_compositions/` out first; never `--fresh`). On success commit `replicates.parquet`, `summary.csv`, `equivalence.csv`, `performance-tests.csv`, `property-replicates.parquet`, `properties.csv`, `manifest.json`, `run.log` (and the three `property-failure*` files if present) from `tests/canonical/projection_compositions/`, push to the branch, tell the P1 thread. On failure stop, record the error and log path here, edit nothing by hand | 170 (single-thread measure; about 11 h on 16 cores) | red-cell reading declared in the study module at 07943c57 and `rows/P1/pilot-diagnosis.md`; design review: `rows/P1/design-review.md`, `design-review-2.md` | queued |

## IDs

Next free: **X107**, **F43**, **Fix-19**, queue **61**, row order **76**. Take the next one and bump
this line in the same plans PR.

## Log

Newest last. One dated line per event of an open row; lines of closed rows move to the archive.

- 2026-11-07 04:30: X91 claimed by cloud 9h4v0k; plan rev 2.1 merged via plans PR (two Opus medium reviews, all findings adopted). Sources `X91-sources.md` (#493).
- 2026-11-07 05:0x: ID reservation (cloud 9h4v0k): X94 (PyTorch learners, optional extra `cleverly[torch]`). X91 plan rev 2.2 adds part G (continuous-time survival and competing-risks TMLE).
- 2026-11-11 12:36: X91 part F merged as cleverly-tmle #618 (main f22208d8).
- 2026-11-13 18:04: X91 part G merged as cleverly-tmle #636 (d4da13c0; main CI green at d25c4631). Row 40 stays open for the R `lmtp` comparator runs of part A.
- 2026-11-11: plans repo reorganized (thread "Reorganize plans repo and roadmap"): `README.md` and `guide/` replace HANDOFF, AGENT-BRIEF, STEP-PROMPTS and PRIORITIES; finished rows moved to `archive/`.
- 2026-11-12 16:0x: X91 part D stall fix merged as cleverly-tmle #626 (main 621294cf): iterative TMLE and full-Jacobian fallbacks, `cell_separated`; declared `separable-effects` rerun at 31f57eb (99.28% of cross-fitted fits converge); three near-tol `newton_stalled` fits investigated and recorded (Eric). Plans `X91-D-stall-*.md` (#543, #545, #552, #553).
- 2026-11-12 17:2x: X98 reserved (cloud guuuq5): roadmap item "Score assessment compositions" in cleverly-tmle #628, the roadmap id the X97 score-assessment refusals name (main CI fix after #627). Roadmap only, no row.
- 2026-11-12 20:10: Fix-3 claimed by cloud thread "Fix small-strata Wald intervals"; one joint reading request (Fix-2 and Fix-3) sent to the local research thread; `strata__simultaneous_band` stays with the band thread (Fix-2).
- 2026-11-12 23:30: Fix-3 plan rev 4 final after three review rounds (study design review included); F41 reserved for intervals for a constant arm cell or an estimate on its bound (Fix-3 plan 8.1).
- 2026-11-13 05:4x: X70 claimed by cloud thread "Add hazard targeting beyond held baseline" (tkiwcw); planning; first-hand reading of Stitelman et al. (2012) and Rytgaard et al. (2022) requested from the local research thread.
- 2026-11-13 15:0x: Fix-9 opened (Eric's OK 14:54Z, via the coordinator) and claimed by cloud thread "Fix MTP density-ratio tail weighting" (3rxpsh): MTP density-ratio tail weighting found by X70 design review (c), finding 1. Ranked 1b, a confirmed defect ahead of the interval rows.
- 2026-11-13 20:2x: X6 claimed by cloud thread "Add continuous-time survival and competing risks" (jceyf4) after X91 part G (#636); roadmap X6 parts (a) to (f) remain; planning.
- 2026-11-13 20:5x: X70 part (d) merged (cleverly-tmle #638, main cad94194). Parts (c), (a), (b1) on their own branches; (b) split into (b1)/(b2) after plan review 3 (Eric chose to build (b)).
- 2026-11-14 14:5x: X70 parts (c) (#646), (b1) (#659) and (a) (#669) merged, with sweep and plot coverage (#652) and a hazard-mtp study cleanup (#661). Only (b2) remains.
- 2026-11-14 01:xx: X6 plan rev 5 after four reviews (sources plans #600); PR C implemented, reviewed and its study declared at cleverly-tmle bd03c0eb; pilot runner requested.
- 2026-11-14 04:3x: X54 claimed by cloud thread "Add few-cluster intervals for TMLE" (49byk0), Eric's OK 04:14Z via the coordinator; remaining parts (a), (b), (c), (e), (h), (i); reading of Fang et al. (arXiv:2510.08438) requested.
- 2026-11-14 04:2x: P1 compositions opened (Eric's OK 04:14Z, via the coordinator) and claimed by cloud thread "Extend EP learner compositions" (p7j75p); first PR scoped to the natural-extension compositions.
- 2026-11-14 04:2x: X11 (j3), (k2), (f3) opened (Eric 04:14Z, via the coordinator) and claimed by cloud thread "Add learned-rule TMLE value compositions" (n5dquw) as row 63; (b2) stays blocked.
- 2026-11-14 04:3x: Eric removed the roadmap items that only extend non-TMLE estimators: X71, X72, X73, X74, F35, F36 (thread "Pick next roadmap rows to open"; cleverly-tmle roadmap PR). Their refusals redirect to LTMLE, SDR or IPSI.
- 2026-11-14 05:2x: X99 reserved (Eric): history-dependent treatment effects by targeted estimation, the TMLE counterpart of what `StructuralNestedMean` reports; roadmap item in cleverly-tmle #647; source audit first.
- 2026-11-14 06:xx: P1 plan rev 2.1 final after three reviews; F42 reserved (cloud p7j75p): "EP learner theory", the theory-blocked EP claims (EP curve interval, CV sieve size, greedy final learner) and the repeated-row reporting owner, moved there in P1 PR 4.
- 2026-11-14 05:2x: X54 plan rev 3 final after three review rounds (study design included); implementation of PR A starts.
- 2026-11-14 06:2x: refutation and sensitivity coverage review (cloud thread "Review refutation and sensitivity coverage", abqnh4, Eric 05:22Z via the coordinator): Fix-15 (confirmed assessment defects and the missing sweep kinds, rank 1c) and X101 (assessment of continuous-time survival fits) opened and claimed; X102 reserved for refutation and sensitivity of the adaptive TMLE of a trial with external data (roadmap only, on demand). Evidence `rows/X101/coverage-review.md`.
- 2026-11-14 06:0x: Fix-16 opened by the coordinator from the X11 PR 2 review finding (known treatment mechanism beside treatment- or outcome-dependent weights) and claimed by cloud thread "Fix weighted TMLE with known propensity" (jl10mo); rank 1d, a confirmed defect.
- 2026-11-14 06:5x: Fix-9 plan rev 3.4 after six reviews; stage PR 1 (density grid and reading) implemented and reviewed on cleverly-tmle branch `claude/project-thread-3rxpsh`; Eric flipped the MTP default ratio route to the classifier (04:08Z).
- 2026-11-14 08:1x: X11 PR 1 (j3, k2) merged as cleverly-tmle #654 (main cfe5678c); PR 2 (f3) implementation reviewed (no blockers), fixes applied; the known-g weighting defect went to Fix-16.
- 2026-11-14 10:3x: P1 PR 1 implemented and reviewed (impl review merge after fixes, re-review merge; design review queue after fixes, review 2 queue after pilots); projection-compositions pilot queued locally (queue 59); F42 re-applied to the IDs line after a concurrent merge reset it.
- 2026-11-14 09:0x: X104 opened (cloud abqnh4): assessment facades for effect curves, the structural nested mean model, dose response and variable importance, which Fix-15 PR 2's sweep cannot ask; their `UNSWEPT` exemptions now name X104. Fix-15 PR 1 is cleverly-tmle #656 (CI); PR 2 adds 26 sweep kinds and fixes two row/call mismatches (projection E-value with an explicit estimand, learned-regimen truncation and refute rows).
- 2026-11-14 12:xx: X101 plan rev 2 after review 1 (amend then implement, all findings adopted); X105 claimed (roadmap only): negative-control, generated-outcome and resampling refits of continuous-time survival fits. Fix-15 PR 2 is cleverly-tmle #666 (CI), PR 3 (refutation p-values read the control fit's Wald test) reviewed.
- 2026-11-14 15:1x: X11 (j3), (k2), (f3) done: #654 and #665 merged (main fe2f8a59); study learned-rule-optimal-compositions passed and registered as rows T57. Row 63 stays open, unclaimed, as the home of rows/X11/ for the remaining parts.
- 2026-11-14 16:xx: P1 projection-compositions pilot done (cloud runner, cf8219fc): computed R 20,400; diagnosis found no defect (finite-sample, shared composite construction); declared at R 20,400 (07943c57) and queued locally (queue 60, about 170 CPU-h).
- 2026-11-14 19:1x: X106 opened and claimed by cloud thread "Implement plans PR 646 next" (s366xu): Eric 18:58Z made the plans #646 scaling work the top priority after the 0.2.6 release, ahead of every row not already in flight.
- 2026-11-14 20:xx: X106 plan rev 3 final after two Opus medium reviews (all findings adopted); 12 parts in three waves; roadmap item (scale tier) committed on cleverly-tmle branch, PR after the 0.2.6 release.
- 2026-11-14 21:47Z: X106 part A merged (cleverly-tmle #684, #685, by Eric ahead of CI to free runners); post-merge timing check on main passed, bitwise.
- 2026-11-14 21:xx: X106 part A accepted under the review procedure (two design reviews, implementation review, acceptance review): A1, A2, A3a in one PR; A4 re-measured on its declared cell and split to its own PR. Plan 2.1 adds one shared facade-level memory override after the guards exist (C1 design review).
- 2026-11-15 00:5x: Fix-17 opened and claimed by cloud thread "Fix Cox fit on separated data" (hpktcg), coordinator 00:41Z: `CoxHazard` step-halving accepts a +inf trial log-likelihood on separated data (found by X106 K4/K7/K8). A confirmed defect, ranked with the fix rows.
- 2026-11-15 07:0xZ: X70 part (b2) merged (cleverly-tmle #694, main 5d34744c): declared run passed (21/21 performance, 55/55 property), support rows G63.multinode.*. X70 delivered; its files stay until the rows that cite them close (coordinator 07:10Z).
- 2026-11-18 00:2x: Fix-18 opened from Fix-9's pilot reading (coordinator, after Eric lifted the usage pause): the classifier-route SE for scale policies runs about 5% low on longitudinal MTP fits; pre-existing, low priority.
