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
| 1b | Fix-9 MTP density-ratio tail weighting | the binned density route of the MTP shift ratio. On a Gaussian dose law (A ~ N(c(W), 1.5²), shift A + 1) the upper quantile bins are wider than the shift, so the ratio reads about 1 where the truth is 5 to 8; the influence curve misses the exact EIF by 0.17 to 0.71 efficiency SDs at n = 2,000 and 0.11 to 0.29 at n = 20,000 (classifier route 0.02), and the two routes' estimates differ by 0.3 to 0.7 SE on the same draws. Shared by the iterated-mean MTP path | a corrected density ratio whose IC gap to the exact EIF falls at the root-n rate on unbounded and truncated dose laws, with its own registered study; X70's untruncated reported row turns gated or is re-read | none; coordinate with X70, which gates its density cells on a truncated dose law meanwhile |
| 1c | Fix-15 assessment rows and bounds that disagree with the fit | `marginal_sensitivity_bounds` builds its limits on a normal quantile and ignores the fit's t reference, so on a 12-cluster fit (t, 10 df) the Γ = 1 limits are ±1.24 beside the fit's ±1.41; with no estimand it bounds the ATE of an ATT, ATC or risk-ratio fit, past the deferral gate of the other operations; the `truncation_curve` rows of `SurvivalDRTMLE` and `SurvivalCTMLE` read available and the call refuses. The capability sweep lacks many fit kinds | each call agrees with its row, the fit's reference distribution and its estimand, with witnesses, and the sweep covers the kinds Fix-14's `UNSWEPT` names | none; X54 lowers the cluster floors this reads |
| 3 | Fix-3 Wald intervals in small strata and sparse arms | `strata-boundary-mean`, `X8-logit-small-stratum`, `X8-identity-small-stratum`, `X8-drtmle-small-stratum`, `composite-high-arm`, `F4-calibration-draws`. Each reads a shortfall in a stratum of about 400 rows or an arm with a small mechanism, shared with the R comparator where one ran | one small-sample interval correction, read first-hand (local research thread), with its own registered study over these cells | Fix-2 for the stratified band cells |
| 1d | Fix-16 weighted TMLE with a known treatment mechanism | a known `treatment_probabilities=` beside observation weights that depend on treatment or outcome: the clever covariate is built from the design mechanism, not the weighted target's, so double robustness is lost (bias +0.006 at n = 20,000, SE 0.0053, X11 PR 2 review) | the clever covariate targets the weighted estimand's mechanism, or the composition is refused with its reason; exact-law witness and a registered study if the fix moves results; the same audit over LTMLE, SDR and DR-TMLE | none; X11 docs point at the fix |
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
| 6 | 2 | X70 hazard targeting beyond a held baseline treatment | next feature row; published support |
| 7 | 2 | X6 continuous-time survival and competing risks | row 58, what X91 part G (merged #636) left open: the early-time SE finding, one-cause and >2-cause studies, result methods (curve, ratio, RMST), bootstrap, time-varying treatment, `concrete` comparator |
| 8 | 3 | X54 few-cluster intervals | parts (d), (f), (g) delivered by Fix-4 (#632) |
| 9 | 3 | X77 censoring for continuous-treatment policies | |
| 10 | 3 | X35 efficient known-score ATT and ATC | |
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
| 54 | X70 Hazard targeting beyond a held baseline treatment | part (d) MSM on the hazard walk merged (cleverly-tmle #638, main cad94194; study `hazard-msm`, rows G60). Part (c) baseline MTP declared, run queued locally (`claude/x70-part-c`); part (a) several treatment nodes implemented and reviewed, study `hazard-multinode` in design-review fixes (`claude/x70-part-a`); part (b1) covariates after baseline on held designs implemented and re-reviewed merge-ready, study being declared (`claude/x70-part-b1`); (b2) after (b1) and (a). Plan rev 3.3 `rows/X70/plan.md` | cloud thread "Add hazard targeting beyond held baseline" | implementation and studies
| 55 | Fix-9 MTP density-ratio tail weighting: the binned density route of the shift ratio (`HazardMTP` and the iterated-mean MTP path) mis-weights an unbounded dose's upper tail | plan rev 3.4 (`rows/Fix-9/plan.md`, six reviews, sources #589). Corrected grid and segmented log-polygon reading (stage PR 1, reviewed: merge-ready after studies); classifier policy steps per row (PR 4) and default `ratio=None` resolving to the classifier with an isolated-cluster warning (PR 5, Eric 2026-11-14 04:08); MTP plot/refute coverage (W15) and the `ratio_trim` no-op on continuous nodes fixed in PR 5. One cleverly-tmle PR after `mtp-density-tails` (about 1,090 CPU-h), RM18 and all moved-study regenerations (about 527 CPU-h) pass on one commit | cloud thread "Fix MTP density-ratio tail weighting" | PR 4 and PR 5 implementation, then implementation review and the study declaration |
| 58 | X6 Continuous-time survival and competing risks: what X91 part G left open (roadmap X6 (a) to (f)) | plan rev 5 (`rows/X6/plan.md`; four reviews). PR C (curve, contrast, ratio, restricted means targeted through `restricted_horizons=`, E-value) implemented and reviewed on cleverly-tmle `claude/project-thread-jceyf4` @ bd03c0eb; study `continuous-survival-functionals` declared and design-reviewed, pilot runner started. Part (a) default (S or IC) is Eric's call on a decision card | cloud thread "Add continuous-time survival and competing risks" | PR C pilot, set replicates, full run; then PR A on Eric's answer |
| 60 | X54 Few-cluster intervals for TMLE and LTMLE: remaining parts (a), (b), (c), (e), (h), (i) (Fix-4 delivered (d), (f), (g)) | plan rev 3 final (`rows/X54/plan.md`; reviews `plan-review.md`, `plan-review-2.md` incl. review 3: implement; sources `sources.md`). PRs: A (two few-cluster defects: DR-TMLE one-class leave-two-out, study GLM separation), B (i) boundary-node variance, C (e) fold-variance calibration, E (h) default library at 10/20/40 clusters, D (a)+(b)+(c) per-family floors and cluster jackknife; about 583 CPU-h | cloud thread "Add few-cluster intervals for TMLE" | PR A implementation |
| 61 | P1 EP learner compositions: the compositions the shipped refusals name, and the EP rule interval with a declared sieve or learner | plan rev 2.1 final (`rows/P1/plan.md`; reviews `plan-review.md`, `-2`, `-3`, implement). PR 1: projection with a missing treatment (in sample), `strata=`, `repeats`, the full-refit bootstrap; EP rule interval with a declared sieve or learner. Studies `projection-compositions` and `learned-rule-ep-declared` (local queue, 580 to 850 CPU-h; the EP study after Fix-3 PR 2). PR 2 to PR 4 outlined. F42 reserved for EP learner theory | cloud thread "Extend EP learner compositions" | PR 1 implemented and reviewed on cleverly-tmle `claude/project-thread-p7j75p` @ d2684149 (impl reviews merge-ready; design review 2: queue after pilots). Budgets now 83 and 260 CPU-h incl. pilots | projection-compositions pilot (queue 59); EP study waits for Fix-3 PR 2 |
| 62 | X35 Efficient known-score ATT and ATC: the g-weighted plug-in at a declared mechanism, as an option on the known-mechanism ATT and ATC | claimed; Hahn (1998) Theorem 2 reading requested from the local research thread | cloud thread "Add efficient ATT with known propensity" | plan |
| 63 | X11 parts (j3), (k2), (f3): learned-rule TMLE value compositions (study estimand at an intermediate level; estimated observation weights; optimal-rule value with weights, strata, known regimes, in sample, intermediate). (b2) stays blocked | claimed (Eric 2026-11-14 04:14Z) | cloud thread "Add learned-rule TMLE value compositions" | (j3), (k2) merged (#654); (f3) PR 2 reviewed, study declaration next |
| 64 | X77 Censored data for continuous-treatment modified policies | plan rev 3 (`rows/X77/plan.md`); design review `rows/X77/design-review.md` (queue after fixes; all fixed); declared at cleverly-tmle f860021c | cloud thread "Add censoring to continuous-treatment policy fits" | declared run on a cloud runner (`rows/X77/runner-brief.md`), then read and register |
| 66 | X100 Plots for survival, adaptive and longitudinal fits: `curve` for a continuous-time survival fit (after X6 PR C), `overlap` for a treatment given at baseline and per time point (X92's open request), `learners`/`calibration` per node and the survival CTMLE selection path, continuous-survival `weights`, longitudinal `balance` (source read first) | plan rev 2 (`rows/X100/plan.md`, review `plan-review.md`: amend then implement, all findings adopted); balance over time split to X103 | cloud thread "Review plots for new estimators" | PR 1 merged (cleverly-tmle #655); PR 2 (continuous-time survival overlap, weights, learners) reviewed, in remediation; PR 3 (`curve` and the `plots.ipynb` figures) after X6 PR C |
| 68 | Fix-15 Assessment rows and bounds that disagree with the fit: marginal sensitivity limits on a normal quantile beside a t-reference fit; `marginal_bounds()` defaulting to the ATE of an ATT, ATC or ratio fit; `truncation_curve` rows of `SurvivalDRTMLE` and `SurvivalCTMLE` reading available where the call refuses; and the fit kinds the capability sweep lacks (the `UNSWEPT` map of Fix-14) | claimed; evidence `rows/Fix-15/coverage-review.md` | cloud thread "Review refutation and sensitivity coverage" | plan |
| 69 | X101 Assessment of continuous-time survival fits: diagnostics, refutation and sensitivity facades for the X91 part G result, which has none (the free functions raise `AttributeError`) | plan rev 2 (`rows/X101/plan.md`, review `plan-review.md`) | cloud thread "Review refutation and sensitivity coverage" | PR 1 implementation |
| 70 | Fix-16 Weighted TMLE with a known treatment mechanism: with `treatment_probabilities=` and observation weights that depend on treatment or outcome, the clever covariate uses the design g0 instead of the weighted target's mechanism g_w = g0·E[w|A,W]/E[w|W], so a misspecified outcome model leaves bias that does not shrink with n (X11 PR 2 review probe: +0.006 at n = 20,000, SE 0.0053). Covariate-only weights are unaffected. Audit LTMLE, SDR and DR-TMLE with known mechanisms and weights | claimed | cloud thread "Fix weighted TMLE with known propensity" | exact-law witness, plan |
| 71 | X104 Assessment facades for fit results that have none: diagnostics, refutation and sensitivity rows for effect curves (CATE by EP and TMLE), the structural nested mean model, dose response and variable importance | claimed; found by Fix-15 PR 2 (the remaining `UNSWEPT` exemptions now owned here) | cloud thread "Review refutation and sensitivity coverage" | plan, after X101 |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 54 | band-finite-sample wave 2 / share L | `band-wave2/run-commit` (91a56e7b) | `band-finite-sample-wave2-runner-brief.md` on plans branch `claude/project-thread-obrtl5` | in the brief | `band-finite-sample-wave2-declaration.md` | running on the local thread |
| 59 | P1 / projection-compositions pilot, then declared run | `claude/project-thread-p7j75p` (d2684149) | moved to a cloud runner thread (`rows/P1/runner-brief-pilot.md`): it fits in under 24 h on 4 cores and the local queue is busy with the Fix-3 audit | 25 + 58 | `rows/P1/plan.md` Rev 2.2 and section 5; design review: `rows/P1/design-review.md`, `design-review-2.md` | cloud runner |

## IDs

Next free: **X106**, **F43**, **Fix-17**, queue **60**, row order **72**. Take the next one and bump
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
- 2026-11-14 01:xx: X6 plan rev 5 after four reviews (sources plans #600); PR C implemented, reviewed and its study declared at cleverly-tmle bd03c0eb; pilot runner requested.
- 2026-11-14 04:3x: X54 claimed by cloud thread "Add few-cluster intervals for TMLE" (49byk0), Eric's OK 04:14Z via the coordinator; remaining parts (a), (b), (c), (e), (h), (i); reading of Fang et al. (arXiv:2510.08438) requested.
- 2026-11-14 04:2x: P1 compositions opened (Eric's OK 04:14Z, via the coordinator) and claimed by cloud thread "Extend EP learner compositions" (p7j75p); first PR scoped to the natural-extension compositions.
- 2026-11-14 04:3x: X35 claimed by cloud thread "Add efficient ATT with known propensity" (hutgbn), opened by Eric 04:14Z via the coordinator; Hahn (1998) first-hand reading requested.
- 2026-11-14 04:2x: X11 (j3), (k2), (f3) opened (Eric 04:14Z, via the coordinator) and claimed by cloud thread "Add learned-rule TMLE value compositions" (n5dquw) as row 63; (b2) stays blocked.
- 2026-11-14 07:0x: X77 declared at cleverly-tmle f860021c (n = 2,400, calibration R = 10,800); runner brief filed; row renamed to continuous-treatment policies (Eric 05:17Z).
- 2026-11-14 04:3x: X77 claimed by cloud thread "Add censoring to price-policy fits" (hkp7cr), Eric's OK 04:14Z via the coordinator. Díaz et al. (2023) read first-hand on arXiv v4 (reachable from the cloud); JASA locators requested from the local research thread.
- 2026-11-14 04:3x: Eric removed the roadmap items that only extend non-TMLE estimators: X71, X72, X73, X74, F35, F36 (thread "Pick next roadmap rows to open"; cleverly-tmle roadmap PR). Their refusals redirect to LTMLE, SDR or IPSI.
- 2026-11-14 05:2x: X99 reserved (Eric): history-dependent treatment effects by targeted estimation, the TMLE counterpart of what `StructuralNestedMean` reports; roadmap item in cleverly-tmle #647; source audit first.
- 2026-11-14 06:xx: P1 plan rev 2.1 final after three reviews; F42 reserved (cloud p7j75p): "EP learner theory", the theory-blocked EP claims (EP curve interval, CV sieve size, greedy final learner) and the repeated-row reporting owner, moved there in P1 PR 4.
- 2026-11-14 05:2x: X54 plan rev 3 final after three review rounds (study design included); implementation of PR A starts.
- 2026-11-14 05:5x: Fix-13 (plot crashes and misleading refusals) and X100 (plots for survival, adaptive and longitudinal fits) opened and claimed by cloud thread "Review plots for new estimators" (oeq4qj) from Eric's 05:22Z ask to review plots against merged and in-flight rows; ranked list posted in the thread.
- 2026-11-14 06:2x: refutation and sensitivity coverage review (cloud thread "Review refutation and sensitivity coverage", abqnh4, Eric 05:22Z via the coordinator): Fix-15 (confirmed assessment defects and the missing sweep kinds, rank 1c) and X101 (assessment of continuous-time survival fits) opened and claimed; X102 reserved for refutation and sensitivity of the adaptive TMLE of a trial with external data (roadmap only, on demand). Evidence `rows/Fix-15/coverage-review.md`.
- 2026-11-14 06:0x: Fix-16 opened by the coordinator from the X11 PR 2 review finding (known treatment mechanism beside treatment- or outcome-dependent weights) and claimed by cloud thread "Fix weighted TMLE with known propensity" (jl10mo); rank 1d, a confirmed defect.
- 2026-11-14 06:5x: Fix-9 plan rev 3.4 after six reviews; stage PR 1 (density grid and reading) implemented and reviewed on cleverly-tmle branch `claude/project-thread-3rxpsh`; Eric flipped the MTP default ratio route to the classifier (04:08Z).
- 2026-11-14 06:3x: X103 reserved (cloud oeq4qj): covariate balance over time for longitudinal and continuous-time fits, split from X100 at its plan review; roadmap item in X100 PR 1; Jackson (2016) first-hand read first. Fix-13 merged as cleverly-tmle #649 (80895cf8, merged by Eric); follow-up #650.
- 2026-11-14 08:1x: X11 PR 1 (j3, k2) merged as cleverly-tmle #654 (main cfe5678c); PR 2 (f3) implementation reviewed (no blockers), fixes applied; the known-g weighting defect went to Fix-16.
- 2026-11-14 10:3x: P1 PR 1 implemented and reviewed (impl review merge after fixes, re-review merge; design review queue after fixes, review 2 queue after pilots); projection-compositions pilot queued locally (queue 59); F42 re-applied to the IDs line after a concurrent merge reset it.
- 2026-11-14 09:0x: X104 opened (cloud abqnh4): assessment facades for effect curves, the structural nested mean model, dose response and variable importance, which Fix-15 PR 2's sweep cannot ask; their `UNSWEPT` exemptions now name X104. Fix-15 PR 1 is cleverly-tmle #656 (CI); PR 2 adds 26 sweep kinds and fixes two row/call mismatches (projection E-value with an explicit estimand, learned-regimen truncation and refute rows).
- 2026-11-14 12:xx: X101 plan rev 2 after review 1 (amend then implement, all findings adopted); X105 claimed (roadmap only): negative-control, generated-outcome and resampling refits of continuous-time survival fits. Fix-15 PR 2 is cleverly-tmle #666 (CI), PR 3 (refutation p-values read the control fit's Wald test) reviewed.
