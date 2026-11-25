# Tracker

Open work only: what is in flight, the priority order, the open rows, the local study queue, the
next free IDs and recent log lines. Read [README.md](README.md) first. A finished row leaves this
file in the PR that closes it ([guide/process.md](guide/process.md#closing-a-row)); its history is
in [archive/](archive/INDEX.md).

Edit only your own row's lines and add log lines at the end of the log. Row order numbers and IDs
never change.

## Priority

### Documentation review rows first (Eric, 2026-11-25)

Eric asked on 2026-11-25 for the outstanding documentation issues to go at the top of the roadmap.
A review of the published docs against main `d30703e` (35 review threads: getting started, workflow,
four user-guide groups, six technical-reference groups, each of the 22 example notebooks, and a
coverage map) found 579 findings, grouped into rows X107 to X125. Each row's `rows/<ID>/scope.md`
names its parts and findings; the review files are in its `reviews/` folder. These rows come before
every other row that has no thread yet; work already in flight carries on. Most rows are docs-only
and touch different pages, so they run in parallel; within a row, one PR per part (one thread per
notebook for the example rows). Ranks order the starts when threads are scarce.

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D1 | X124 Messages, docstrings and records that misstate the code | code, small | land the separable item before X120 (c) |
| D2 | X107 Front door pages: getting started and workflow | docs | part (a) first |
| D3 | X123 Public API gaps the documentation needs | code | X109 (c), X112 (b) and X121 (b) build on it |
| D4 | X108 Example notebooks: shared upkeep, word budget and freshness guards | docs and test | (a), (b) and (e) before any X118 to X121 part adds main-path text |
| D5 | X109 User guide: capability map and configuration reference | docs | |
| D6 | X110 User guide: intervals, assessment, sensitivity and refutation | docs | |
| D7 | X111 User guide: designs and estimands | docs | (c) after X110 |
| D8 | X112 User guide: analyses over time and survival | docs | (c) after the Fix-9 PR; (f) re-reads X54 floors |
| D9 | X113 User guide: conditional effects and trials with external data | docs | |
| D10 | X115 Technical reference: shared inference, validation and scope pages | docs and test | shares `scope-and-refusals.md` with X116 (d) |
| D11 | X116 Technical reference: method pages | docs | (c) bootstrap sentences move with X6 part D |
| D12 | X117 Technical reference: evidence pages, navigation and a nuisance-learner page | docs and test | |
| D13 | X114 New user-guide pages: variable importance, run time and memory, plots | docs | |
| D14 | X118 Point-treatment example notebooks | docs | 8 parts, one thread each |
| D15 | X119 Over-time example notebooks | docs | 5 parts; (c) after the Fix-9 PR |
| D16 | X120 Survival example notebooks | docs | 3 parts |
| D17 | X121 Policy, rule and effect-curve example notebooks | docs | 6 parts; (a) raise section after the Fix-9 PR |
| D18 | X122 New tutorials for shipped methods that no example fits | docs | 6 parts, one thread per tutorial; (a) after X6 part D |
| D19 | X125 Registered study of variable importance | study | source read first |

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
| 5 | 2 | X91 survival targets across the estimators | delivered (Eric 2026-11-18: moves to roadmap-delivered); only the R `lmtp` comparator run is pending (row 40), queued behind the fix and X106 studies |
| 7 | 2 | X6 continuous-time survival and competing risks | row 58, what X91 part G (merged #636) left open: the early-time SE finding, one-cause and >2-cause studies, result methods (curve, ratio, RMST), bootstrap, time-varying treatment, `concrete` comparator |
| 8 | 3 | X54 few-cluster intervals | parts (d), (f), (g) delivered by Fix-4 (#632) |
| 14 | 3 | X11 remaining parts | |
| 15 | 3 | X81, X80, X75 | |
| 16 | 4 | R1 nested Riesz engine | R2 targets follow one by one |
| 17 | 5 | X5 mediation | on R1 where it helps |
| 18 | 5 | X2 replicate-weight designs | |
| 19 | 5 | X7 two-phase sampling | |
| 19b | 5 | X99 history-dependent treatment effects by targeted estimation | Eric 2026-11-14; a first-hand source read (local research thread) comes first |
| 19c | 5 | X94 PyTorch nuisance learners (`cleverly[torch]`) | Eric 2026-11-23 asked for a roadmap tier; roadmap item X94 added at tier 5, after X99 |
| 20 | 6 | on demand: X10, X28, X36, X50 to X53, X55, X57, X60 to X66, X78, X82 remaining parts, X85, X87, X92 remaining requests, X95, X98, X105 | start when a user or a higher row needs one |

Ranks 1 to 4c (P1, X90, X92, X93) and 11 (X76, now Fix-8) are done or moved, and ranks 12 and 13
(X71, X73) were removed with the other non-TMLE items (Eric, 2026-11-14); the numbers stay so older
references still resolve.

## In flight

| work | thread | state |
| --- | --- | --- |
| band-finite-sample: six-regimen band wave 2 (PR 1 #617 and the default band flip PR 2 #629 merged; Fix-2 archived) | "Fix six-regimen simultaneous band coverage" | wave 2 reruns (queue 54); then decide and install the wave in its own PR, or close this line if no PR follows |

## Open rows

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 40 | X91 survival targets on as many shipped estimators as possible | parts A (#580), B (#597), C (#586), D (#585, stall fix #626), F (#618) and G (#636, plans #586) merged; E refused (no EIF in any source); AdaptiveIPTW survival and SNFTM dropped (Eric 2026-11-07). Plan rev 2.3: `X91-plan.md`. Delivered: Eric 2026-11-18 moved X91 to roadmap-delivered | local queue | the R `lmtp` comparator runs of the part A eliminated-competing-events study; then `close-row X91` |
| 43 | X94 PyTorch learners in the optional extra `cleverly[torch]`: MLP for any nuisance, a discrete-time cause-specific hazard network, the Deep LTMLE joint learner | reserved; Shirakawa et al. read (`X91-sources.md` 8.1); roadmap item X94, tier 5, rank 19c (Eric 2026-11-23) | none | plan |
| 51 | Fix-7 study-design faults | waiting on each study's next regeneration; no standalone run | none | fold into the next regeneration of each study |
| 55 | Fix-9 MTP density-ratio tail weighting: the binned density route of the shift ratio (`HazardMTP` and the iterated-mean MTP path) mis-weights an unbounded dose's upper tail | plan rev 3.4 (`rows/Fix-9/plan.md`, six reviews, sources #589). Corrected grid and segmented log-polygon reading (stage PR 1, reviewed: merge-ready after studies); classifier policy steps per row (PR 4) and default `ratio=None` resolving to the classifier with an isolated-cluster warning (PR 5, Eric 2026-11-14 04:08); MTP plot/refute coverage (W15) and the `ratio_trim` no-op on continuous nodes fixed in PR 5. One cleverly-tmle PR after `mtp-density-tails` (about 1,090 CPU-h), RM18 and all moved-study regenerations (about 527 CPU-h) pass on one commit | cloud thread "Fix MTP density-ratio tail weighting" | DECLARED at cleverly-tmle 58538bfa (11-19; whole-study predictive pass 0.926, gate reads the shipped interval). Running P1 to P11 (`runner-brief-declared.md`, 486 CPU-h), regenerations (`runner-brief-regenerations.md`: cloud G1 to G4, local Q1 to Q9), then the assembly; one PR |
| 58 | X6 Continuous-time survival and competing risks: what X91 part G left open (roadmap X6 (a) to (f)) | plan rev 5 (`rows/X6/plan.md`). PR C merged (#664): curve, contrast, ratio, restricted means, E-value. Assessment merged (#657). PR A merged (#723, 2026-11-19): switched variance S is the default, stable conditional risk, data-dependent refusals raise DataError, size floor 500 (1,000 with restricted horizons), relative-SD floor 0.246; new study `continuous-survival-variance` passed; `continuous-time-survival` and `continuous-survival-functionals` regenerated under S and pass; ported onto X106 C2/#713 with bounded memory. PR B merged (#725, 2026-11-19): one- and three-cause fits read supported from 1,000 units (no restricted horizon); new study `continuous-survival-causes` passed (coverage 0.930-0.958, every control detected); four or more causes stay experimental. PR D merged (#730, 2026-11-20): full-refit bootstrap (`n_bootstrap`, percentile/BCa, studentized band), copies share every fold, every kind experimental; studies `continuous-survival-bootstrap` (12 gated rows, R=3,200) and `continuous-survival-bootstrap-cross-fitted` (reported, R=1,000) declared and piloted, full runs at idle local priority after the 400/50-draw pilot extensions | cloud thread "Add continuous-time survival and competing risks" | owner call on bounding the combined hazard jump (blocks the bootstrap runs); F's local R run queued; E after X70 (b2); (a2) corrected first-quartile interval; follow-up question: in-sample fits supported? |
| 60 | X54 Few-cluster intervals for TMLE and LTMLE: remaining parts (a), (b), (c), (e), (h), (i) (Fix-4 delivered (d), (f), (g)) | plan rev 3 final (`rows/X54/plan.md`; reviews `plan-review.md`, `plan-review-2.md` incl. review 3: implement; sources `sources.md`). PRs: A (two few-cluster defects: DR-TMLE one-class leave-two-out, study GLM separation), B (i) boundary-node variance, C (e) fold-variance calibration, E (h) default library at 10/20/40 clusters, D (a)+(b)+(c) per-family floors and cluster jackknife; about 583 CPU-h. Merged: A (#658), B (#670, #675), C (e) (#680, #690) | cloud thread "Add few-cluster intervals for TMLE" | PR D and PR E |
| 61 | P1 EP learner compositions: the compositions the shipped refusals name, and the EP rule interval with a declared sieve or learner | plan rev 2.1 final (`rows/P1/plan.md`; reviews `plan-review.md`, `-2`, `-3`, implement). PR 1: projection with a missing treatment (in sample), `strata=`, `repeats`, the full-refit bootstrap; EP rule interval with a declared sieve or learner. Studies `projection-compositions` and `learned-rule-ep-declared` (local queue, 580 to 850 CPU-h; the EP study after Fix-3 PR 2). PR 2 to PR 4 outlined. F42 reserved for EP learner theory | cloud thread "Extend EP learner compositions" | PR 1 merged (cleverly-tmle #701). `learned-rule-ep-declared`: two pooled pilots gave the sizing rule no budget; declared at R = 12,000 per cell (Eric 11-20, point reading) at 9bd7aa90, run (326 CPU-h) briefed. PR 2 plan `rows/P1/plan-pr2.md` rev 3 (review: approve with changes, applied); fallback target waits on Eric. PR 3, PR 4 after |
| 63 | X11 parts (j3), (k2), (f3): learned-rule TMLE value compositions (study estimand at an intermediate level; estimated observation weights; optimal-rule value with weights, strata, known regimes, in sample, intermediate). (b2) stays blocked | (j3), (k2), (f3) done: #654, #665 (rows T57); open only as the home of rows/X11/ for the remaining parts ((b2) blocked, (f4), (j4), (n2)) | unclaimed | claim a remaining X11 part, or close the row when X11 leaves the roadmap |
| 73 | X106 Scaling and efficiency work from the 2026-11-14 assessment: carry out the recommendations of `external-review/scaling-assessment-2026-11-14.md` (plans #645) under its review procedure (#646) | plan rev 3 final (`rows/X106/plan.md`; reviews `plan-review.md`, `plan-review-2.md`). Wave 1: A (this thread), B, C1, E, F, I (own threads). Part A DONE: cleverly-tmle #684 (A1 constant-cell exit 14.5x at 100k, A2 Breslow counts, A3a AUC 4.3x, all bitwise; X106 roadmap item, scale tier) and #685 (A4 duplicate-covariate digests, 145 MiB less at 1m), both merged 11-14 21:46Z by Eric before CI finished; post-merge check on main 9ed408a2+ bitwise (A1 100k estimate 3.24 s to 0.26 s, A3a 1m nuisance_models 2.76 s to 1.61 s). Acceptance `rows/X106/A/acceptance.md`. Wave 2 (11-14 23:58Z): C2, J1, K1, K4/K7/K8, L in own threads; K6 here: default Mammen band fill 1.75x, 100k conditional fit 1.84x, bitwise (`rows/X106/K6/acceptance.md`), merged #692, post-merge check 1.96x on main. Part J1 DONE: cleverly-tmle #703 merged 11-18 (SurvivalCTMLE retention: 100k peak RSS 3.6x lower, 1m completes in 3.5 GB, memory flat in p, time 1.05-1.07x, all bitwise; acceptance `rows/X106/J1/acceptance.md`). Part F merged as #686 (plot display limits, overlap/influence/balance speedups, defaults byte-identical); follow-up #689 (influence 1m peak memory, finite Kish guard), merged 23:55Z; post-merge check on main byte-identical. Part F DONE; acceptance `rows/X106/F/acceptance.md`. Part J3 DONE: cleverly-tmle #715, #716, #717 merged 11-18 (SurvivalDRTMLE 1.12x at 300k, weights plot 2.6x and 12x smaller peak, learned-regimen peak RSS 1.32x lower, all bitwise; MSM assessed below threshold; acceptance `rows/X106/J3/acceptance.md`). Part K2 (K2a, K2b) DONE: cleverly-tmle #718, #719 merged 11-18 (C-TMLE candidate search 1.24x at 100k to 1m via a one-pass arm lookup, plus per-branch search work counts, all bitwise; acceptance `rows/X106/K2/acceptance.md`); Part K2c DONE: cleverly-tmle #726 merged 11-20 (opt-in `l1_solver="glmstar"`, extra `cleverly[glmstar]`: lasso 100k 1.32x, path call 4.4x, three-arm 2.25x; replay of 14,861 study replicates with no decision flip; acceptance `rows/X106/K2/K2c-acceptance.md`); K2c-1 withdrawn under its gate; Part K2d DONE: cleverly-tmle #737 merged 11-20 (built-in L1 solver rewritten as proximal Newton: lasso 100k 1.32x, p=20 1.64x, derivative 2.7x with its 3.6x claim REVISE; replay of 22,022 study keys with no decision flip; glmstar no longer faster and dropped by Eric, removed in cleverly-tmle #739 (merged 11-20, default path bitwise); acceptance `rows/X106/K2/K2d-acceptance.md`) | cloud thread "Implement plans PR 646 next" (part A, roadmap); part threads requested | wave 3 J2 thread (J3, K2a/b, K3, K5 done 11-18; K2c, K2d done 11-20); C2c decision; G after X101 (b), (d) (X104 done 11-20, cleverly-tmle #733); H: cleverly-tmle #743 open (study passed, merge on green); D after Fix-9 |
| 75 | Fix-18 Scale-policy standard error on the classifier ratio route: on longitudinal MTP fits (LTMLE and SDR) the SE of scale policies runs about 5% low against the density route on the same draws, while shift policies read 1.02 to 1.03 (found by Fix-9's pilot reading) | open, low priority; evidence in `rows/Fix-9/probes/pilot-read/` (`scale_se.py`, `reread_summary.txt`) | unclaimed | a paired 400-draw run, classifier against density route, same draws |
| 77 | X107 Front door pages: getting started and workflow | plan rev 2 reviewed (`rows/X107/plan.md`); part (a) accuracy implemented on cleverly-tmle `claude/project-thread-55nl39`, in implementation review | cloud thread "Refresh getting started and workflow pages" | part (a) PR and merge, then parts (b) and (c) |
| 78 | X108 Example notebooks: shared upkeep, word budget and freshness guards | planning; plan `rows/X108/plan.md` (6 PRs) | cloud thread "Add shared notebook upkeep and freshness checks" | plan review, then PR 1 (re-execute all 22, interval sentences, install line) |
| 79 | X109 User guide: capability map and configuration reference | open; scope `rows/X109/scope.md` | unclaimed | plan the first part |
| 80 | X110 User guide: intervals, assessment, sensitivity and refutation | open; scope `rows/X110/scope.md` | unclaimed | plan the first part |
| 81 | X111 User guide: designs and estimands | open; scope `rows/X111/scope.md` | unclaimed | plan the first part |
| 82 | X112 User guide: analyses over time and survival | open; scope `rows/X112/scope.md` | unclaimed | plan the first part |
| 83 | X113 User guide: conditional effects and trials with external data | open; scope `rows/X113/scope.md` | unclaimed | plan the first part |
| 84 | X114 New user-guide pages: variable importance, run time and memory, plots | open; scope `rows/X114/scope.md` | unclaimed | plan the first part |
| 85 | X115 Technical reference: shared inference, validation and scope pages | open; scope `rows/X115/scope.md` | unclaimed | plan the first part |
| 86 | X116 Technical reference: method pages | open; scope `rows/X116/scope.md` | unclaimed | plan the first part |
| 87 | X117 Technical reference: evidence pages, navigation and a nuisance-learner page | open; scope `rows/X117/scope.md` | unclaimed | plan the first part |
| 88 | X118 Point-treatment example notebooks, one notebook per part | open; scope `rows/X118/scope.md` | unclaimed | plan the first part |
| 89 | X119 Over-time example notebooks, one notebook per part | open; scope `rows/X119/scope.md` | unclaimed | plan the first part |
| 90 | X120 Survival example notebooks, one notebook per part | open; scope `rows/X120/scope.md` | unclaimed | plan the first part |
| 91 | X121 Policy, rule and effect-curve example notebooks, one notebook per part | open; scope `rows/X121/scope.md` | unclaimed | plan the first part |
| 92 | X122 New tutorials for shipped methods that no example fits | open; scope `rows/X122/scope.md` | unclaimed | plan the first part |
| 93 | X123 Public API gaps the documentation needs | planning; scope `rows/X123/scope.md` | cloud thread "Close public API gaps the docs need" | per-part plans (a), (b), (d), (e), (f); (c) waits on Eric (non-TMLE extension, decision 2026-11-14) |
| 94 | X124 Messages, docstrings and records that misstate the code | implementing plan rev 2 (`rows/X124/plan.md`): PR A cleverly-tmle #755 (impl review: merge), PR B and PR C in review | thread "Fix messages that misstate the code" | merge #755, then PRs B and C |
| 95 | X125 Registered study of variable importance | open; scope `rows/X125/scope.md` | unclaimed | plan the first part |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 54 | band-finite-sample wave 2 / share L | `band-wave2/run-commit` (91a56e7b) | `band-finite-sample-wave2-runner-brief.md` on plans branch `claude/project-thread-obrtl5` | in the brief | `band-finite-sample-wave2-declaration.md` | running (local thread) |
| 61 | P1 / learned-rule-ep-declared declared run (pilots done) | `claude/project-thread-p7j75p` @ 9bd7aa90 | `rows/P1/runner-brief-ep-pilot.md` stage 2 (R = 12,000 per cell) | run 326 | red-cell readings in `tests/canonical/learned_rule_ep_declared/regenerate.py`; `rows/P1/design-review-3.md` | stage 2 briefed 11-20 (cloud runner or local queue, coordinator's call) |

## IDs

Next free: **X126**, **F43**, **Fix-20**, queue **62**, row order **96**. Take the next one and bump
this line in the same plans PR.

## Log

Newest last. One dated line per event of an open row; lines of closed rows move to the archive.

- 2026-11-07 04:30: X91 claimed by cloud 9h4v0k; plan rev 2.1 merged via plans PR (two Opus medium reviews, all findings adopted). Sources `X91-sources.md` (#493).
- 2026-11-07 05:0x: ID reservation (cloud 9h4v0k): X94 (PyTorch learners, optional extra `cleverly[torch]`). X91 plan rev 2.2 adds part G (continuous-time survival and competing-risks TMLE).
- 2026-11-11 12:36: X91 part F merged as cleverly-tmle #618 (main f22208d8).
- 2026-11-11: plans repo reorganized (thread "Reorganize plans repo and roadmap"): `README.md` and `guide/` replace HANDOFF, AGENT-BRIEF, STEP-PROMPTS and PRIORITIES; finished rows moved to `archive/`.
- 2026-11-12 16:0x: X91 part D stall fix merged as cleverly-tmle #626 (main 621294cf): iterative TMLE and full-Jacobian fallbacks, `cell_separated`; declared `separable-effects` rerun at 31f57eb (99.28% of cross-fitted fits converge); three near-tol `newton_stalled` fits investigated and recorded (Eric). Plans `X91-D-stall-*.md` (#543, #545, #552, #553).
- 2026-11-12 17:2x: X98 reserved (cloud guuuq5): roadmap item "Score assessment compositions" in cleverly-tmle #628, the roadmap id the X97 score-assessment refusals name (main CI fix after #627). Roadmap only, no row.
- 2026-11-13 15:0x: Fix-9 opened (Eric's OK 14:54Z, via the coordinator) and claimed by cloud thread "Fix MTP density-ratio tail weighting" (3rxpsh): MTP density-ratio tail weighting found by X70 design review (c), finding 1. Ranked 1b, a confirmed defect ahead of the interval rows.
- 2026-11-13 18:04: X91 part G merged as cleverly-tmle #636 (d4da13c0; main CI green at d25c4631). Row 40 stays open for the R `lmtp` comparator runs of part A.
- 2026-11-13 20:2x: X6 claimed by cloud thread "Add continuous-time survival and competing risks" (jceyf4) after X91 part G (#636); roadmap X6 parts (a) to (f) remain; planning.
- 2026-11-14 01:xx: X6 plan rev 5 after four reviews (sources plans #600); PR C implemented, reviewed and its study declared at cleverly-tmle bd03c0eb; pilot runner requested.
- 2026-11-19 07:4x: X6 PR A merged (cleverly-tmle #723): switched variance default, three continuous-time studies pass; next PRs B, D, F.
- 2026-11-14 04:2x: P1 compositions opened (Eric's OK 04:14Z, via the coordinator) and claimed by cloud thread "Extend EP learner compositions" (p7j75p); first PR scoped to the natural-extension compositions.
- 2026-11-14 04:2x: X11 (j3), (k2), (f3) opened (Eric 04:14Z, via the coordinator) and claimed by cloud thread "Add learned-rule TMLE value compositions" (n5dquw) as row 63; (b2) stays blocked.
- 2026-11-14 04:3x: X54 claimed by cloud thread "Add few-cluster intervals for TMLE" (49byk0), Eric's OK 04:14Z via the coordinator; remaining parts (a), (b), (c), (e), (h), (i); reading of Fang et al. (arXiv:2510.08438) requested.
- 2026-11-14 04:3x: Eric removed the roadmap items that only extend non-TMLE estimators: X71, X72, X73, X74, F35, F36 (thread "Pick next roadmap rows to open"; cleverly-tmle roadmap PR). Their refusals redirect to LTMLE, SDR or IPSI.
- 2026-11-14 05:2x: X99 reserved (Eric): history-dependent treatment effects by targeted estimation, the TMLE counterpart of what `StructuralNestedMean` reports; roadmap item in cleverly-tmle #647; source audit first.
- 2026-11-14 05:2x: X54 plan rev 3 final after three review rounds (study design included); implementation of PR A starts.
- 2026-11-14 06:0x: Fix-16 opened by the coordinator from the X11 PR 2 review finding (known treatment mechanism beside treatment- or outcome-dependent weights) and claimed by cloud thread "Fix weighted TMLE with known propensity" (jl10mo); rank 1d, a confirmed defect.
- 2026-11-14 06:5x: Fix-9 plan rev 3.4 after six reviews; stage PR 1 (density grid and reading) implemented and reviewed on cleverly-tmle branch `claude/project-thread-3rxpsh`; Eric flipped the MTP default ratio route to the classifier (04:08Z).
- 2026-11-14 06:xx: P1 plan rev 2.1 final after three reviews; F42 reserved (cloud p7j75p): "EP learner theory", the theory-blocked EP claims (EP curve interval, CV sieve size, greedy final learner) and the repeated-row reporting owner, moved there in P1 PR 4.
- 2026-11-14 08:1x: X11 PR 1 (j3, k2) merged as cleverly-tmle #654 (main cfe5678c); PR 2 (f3) implementation reviewed (no blockers), fixes applied; the known-g weighting defect went to Fix-16.
- 2026-11-14 10:3x: P1 PR 1 implemented and reviewed (impl review merge after fixes, re-review merge; design review queue after fixes, review 2 queue after pilots); projection-compositions pilot queued locally (queue 59); F42 re-applied to the IDs line after a concurrent merge reset it.
- 2026-11-14 15:1x: X11 (j3), (k2), (f3) done: #654 and #665 merged (main fe2f8a59); study learned-rule-optimal-compositions passed and registered as rows T57. Row 63 stays open, unclaimed, as the home of rows/X11/ for the remaining parts.
- 2026-11-14 16:xx: P1 projection-compositions pilot done (cloud runner, cf8219fc): computed R 20,400; diagnosis found no defect (finite-sample, shared composite construction); declared at R 20,400 (07943c57) and queued locally (queue 60, about 170 CPU-h).
- 2026-11-14 19:1x: X106 opened and claimed by cloud thread "Implement plans PR 646 next" (s366xu): Eric 18:58Z made the plans #646 scaling work the top priority after the 0.2.6 release, ahead of every row not already in flight.
- 2026-11-14 20:xx: X106 plan rev 3 final after two Opus medium reviews (all findings adopted); 12 parts in three waves; roadmap item (scale tier) committed on cleverly-tmle branch, PR after the 0.2.6 release.
- 2026-11-14 21:47Z: X106 part A merged (cleverly-tmle #684, #685, by Eric ahead of CI to free runners); post-merge timing check on main passed, bitwise.
- 2026-11-14 21:xx: X106 part A accepted under the review procedure (two design reviews, implementation review, acceptance review): A1, A2, A3a in one PR; A4 re-measured on its declared cell and split to its own PR. Plan 2.1 adds one shared facade-level memory override after the guards exist (C1 design review).
- 2026-11-18 00:2x: Fix-18 opened from Fix-9's pilot reading (coordinator, after Eric lifted the usage pause): the classifier-route SE for scale policies runs about 5% low on longitudinal MTP fits; pre-existing, low priority.
- 2026-11-18 00:2x: X91 delivered (Eric 00:15Z): it and X58 move to roadmap-delivered in a cleverly-tmle PR; row 40 stays open for the R `lmtp` comparator run, queued behind the fix and X106 studies. X70 closed with the close-row citation fix (weekly hygiene thread).

- 2026-11-18 11:5x: P1 PR 1 merged as cleverly-tmle #701 (main a8a1162b) after implementation review of the registration and three main merges (each result-neutral at seed 0 across all 13 groups); `projection-compositions` registered (queue items 59, 60 done and archived); `learned-rule-ep-declared` declared, waits for Fix-3's interval-default PR.
- 2026-11-18 21:xx: P1 learned-rule-ep-declared unblocked (Fix-3 PR 3 on main); design review 3 fixes applied (fe674c96); pilot queued as item 61.
- 2026-11-20 03:1x: X104 claimed by cloud thread "Deliver roadmap row X104" (X101 closed, plans #736); planning. X106 part G waits on it.
- 2026-11-20 04:3x: Fix-19 opened by the coordinator from P1's report (calibration sizing silently returns R = 400 when the pooled pass probability is NaN at large tau); claimed by cloud thread "Fix silent undersizing in study calibration".
- 2026-11-20 07:0x: Fix-19 closed: cleverly-tmle #731 merged (zero pass probability at SE ratio <= 0, non-finite guards on every sizing rule, grid integral for the pooled reading); audit of all 143 study and design test files found no study sized by a NaN, so no rerun.
- 2026-11-23 19:xx: Eric (weekly hygiene thread): X94 gets a roadmap item at tier 5, rank 19c after X99 (cleverly-tmle roadmap PR); end-to-end release permission is now standing (`guide/decisions.md`).
- 2026-11-25 06:1x: docs review (thread "Audit docs and add priority roadmap rows", Eric 05:36Z): 35 review threads, 579 findings; rows X107 to X125 opened at the top of the priority order; Eric chose to keep the notebook word limit (`guide/decisions.md`).
- 2026-11-25 06:3x: X123 claimed by cloud thread "Close public API gaps the docs need"; planning per part.
- 2026-11-25 06:5x: X107 claimed by cloud thread "Refresh getting started and workflow pages"; plan rev 2 after review; part (a) in implementation review.
- 2026-11-25 07:1x: X108 claimed by cloud thread "Add shared notebook upkeep and freshness checks"; plan rev 2 after review 1 (implement after fixes, applied).
