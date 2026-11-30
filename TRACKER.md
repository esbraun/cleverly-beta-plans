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

### Scaling work first after 0.2.6 (Eric, 2026-11-14)

Once 0.2.6 is on PyPI, X106 (row 73), the scaling and efficiency work from the
[2026-11-14 assessment](external-review/scaling-assessment-2026-11-14.md) under its
[review procedure](external-review/scaling-assessment-2026-11-14/review-procedure.md), is the top
priority. Work already in flight on 2026-11-14 carries on: the open rows below that have a thread
and the queued study runs. No other row, fix or feature, starts ahead of X106. When X106 splits into
independent parts, each part takes a thread before any new row does.

X106 closed on 2026-11-28 (its last part, the D allowance, merged as cleverly-tmle #887), so this
priority is met and the fix-first order below applies.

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
| 14 | 3 | X11 remaining parts | |
| 15 | 3 | X81, X80, X75 | all three delivered; X81 closed 2026-11-30 |
| 16 | 4 | R1 nested Riesz engine | R2 targets follow one by one |
| 17 | 5 | X5 mediation | on R1 where it helps |
| 18 | 5 | X2 replicate-weight designs | |
| 19 | 5 | X7 two-phase sampling | studies pass and registered; cleverly-tmle PR #952 open, merge on green CI; S3 txshift pending (local) |
| 19b | 5 | X99 history-dependent treatment effects by targeted estimation | Eric 2026-11-14; a first-hand source read (local research thread) comes first |
| 19c | 5 | X94 PyTorch nuisance learners (`cleverly[torch]`) | Eric 2026-11-23 asked for a roadmap tier; roadmap item X94 added at tier 5, after X99 |
| 20 | 6 | on demand: X10, X28, X36, X50 to X53, X55, X57, X60 to X66, X78, X82 remaining parts, X85, X87, X92 remaining requests, X95, X98, X105 | start when a user or a higher row needs one |

Ranks 1 to 4c (P1, X90, X92, X93) and 11 (X76, now Fix-8) are done or moved, and ranks 12 and 13
(X71, X73) were removed with the other non-TMLE items (Eric, 2026-11-14); the numbers stay so older
references still resolve.

### Proposed, waiting for new rows to reopen

- Harness: offer R1's control-variate SE-ratio leg (`rows/R1/plan.md` rev 8, 5.1) in `guide/studies.md` "Sizing" and method-benchmarking for any study with an exact efficient influence curve. Open question: opt in per study, or replace the empirical leg where available. Existing verdicts are not moved. Origin: R1 rev 8, adopted for R1 by Eric 2026-11-30; the coordinator raises it with Eric.

## In flight

None outside the open rows below. Band-finite-sample wave 2 closed on 2026-11-28: it read flip
under the paired rule and was installed with cleverly-tmle #629 (see `archive/INDEX.md`).

## Open rows

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 40 | X91 survival targets on as many shipped estimators as possible | parts A (#580), B (#597), C (#586), D (#585, stall fix #626), F (#618) and G (#636, plans #586) merged; E refused (no EIF in any source); AdaptiveIPTW survival and SNFTM dropped (Eric 2026-11-07). Plan rev 2.3: `X91-plan.md`. Delivered: Eric 2026-11-18 moved X91 to roadmap-delivered (cleverly-tmle #696) | local queue | the R `lmtp` comparator runs of the part A eliminated-competing-events study; then `close-row X91` |
| 43 | X94 PyTorch training core in the optional extra `cleverly[torch]` and the Deep LTMLE joint learner; no nuisance learner (Eric 11-30) | claimed 2026-11-29. Plan rev 3.7 `rows/X94/plan.md`. (a) core delivered (#927; #934 dropped the MLPs). (b) dropped. K1 merged (#943), K2 merged (#953). C (`LTMLE(joint_learner=TDTransformer())`, hooks, joint-site keeping) built and reviewed (newest on cleverly-tmle `claude/project-thread-uaoq5d`; pilot code on `claude/x94-c`); pilot running since 17:54 UTC 11-30; S-c `deep-ltmle-crossfit` re-costed to about 344 CPU-h (`design-review-sc.md`), Eric sizes the run after the pilot. Roadmap X94, tier 5, rank 19c | cloud thread "Deliver X94 PyTorch learners" | read the S-c pilot report; Eric sizes the extension and primary; register S-c; PR C. Handoff state in `rows/X94/progress.md` |
| 58 | X6 Continuous-time survival and competing risks: what X91 part G left open (roadmap X6 (a) to (f)) | plan `rows/X6/plan.md`; progress `rows/X6/progress.md` (copied 2026-11-28 from plans branch `claude/project-thread-jceyf4`). Merged: C (#664), assessment (#657), A (#723), B (#725), D (#730, bootstrap, every kind experimental), jump bound (#732), bootstrap declaration (#744), band-less bootstrap speedup (#746), in-sample supported from 1,000 units (#751), bootstrap registration (#891, in-sample record 12/12 gated rows pass; harness `account_failures` fix and recount), bootstrap lesson (#897), E1 and E2 continuous-time longitudinal TMLE with its study (#863, #871, #872; the one lost E2 fit accepted by exception, Eric 11-26). Open: `continuous-survival-bootstrap-cross-fitted` registration when item 63 lands; F `concrete` R comparator (item 64, not blocking; code on `claude/x6-part-f` b2ff4a57); (a2) corrected first-quartile interval | cloud thread "Add continuous-time survival and competing risks"; bootstrap registration: cloud thread "Register X6 bootstrap results" | register the cross-fitted record when item 63 lands; then PR F; then (a2) |
| 61 | P1 EP learner compositions: the compositions the shipped refusals name, and the EP rule interval with a declared sieve or learner | PR 1 (#701), PR 2 (#738), PR 3 (#757) and PR 4a (#773: refusals recoded, F42, P1 leaves the roadmap) merged; `learned-rule-ep-declared` registered (#753). Open: PR 4b, the `ep-hte3` comparison artifact, declared on cleverly-tmle `claude/p1-pr4b` (2d5b4b49; R = 100 per cell, 20 for M1 and M2) | cloud thread "Extend EP learner compositions" | stage 2 run of `rows/P1/runner-brief-hte3.md` (queue item 65), then PR 4b and close-row |
| 63b | X11 (b2)(2), the other compositions of roadmap part (b2): survival or repeated outcomes, non-binary nodes, msm=, SDR/IPSI, another regimen beside it, repeats, n_folds=1, weights, id=, Markov order, one-step, a selector as node-1 regression, the optimal-rule value at more than two nodes | blocked on a source audit; split from row 63 on 2026-11-30 | none | the source audit |
| 75 | Fix-18 Scale-policy standard error on the classifier ratio route: on longitudinal MTP fits (LTMLE and SDR) the SE of scale policies runs about 5% low against the density route on the same draws, while shift policies read 1.02 to 1.03 (found by Fix-9's pilot reading) | plan rev 3 (`rows/Fix-18/plan.md`, review `plan-review.md`); Stages 1a, 1b and 2 done. Stage 3 (n = 8,000, R = 400) read (plans #870 merged): the fitted curve stays at 0.80 / 0.81 of the EIF variance at n = 2,000 / 8,000 while the estimate is unbiased (SE ratio 0.894, coverage 0.928 at 8,000), so the shortfall does not shrink with n; remedy branch, Stage 4 plan (`rows/Fix-18/progress.md`, 2026-11-28) | cloud thread for the Stage 3 reading | Stage 4 remedy arms per `rows/Fix-18/progress.md`, then the fix PR |
| 96 | X126 Informative visit processes (self-censoring) and pooled longitudinal curves: parked, not scheduled and not a roadmap item (Eric, 2026-11-25) | parked; pick-up notes `rows/X126/scope.md`, full detail in `rows/X126/sources.md` and `sources-2.md` | none | do not claim without a new decision from Eric |
| 103 | R1 Nested Riesz engine and initial catalog | claimed 2026-11-29. Sources `rows/R1/sources.md`. Plan rev 9 `rows/R1/plan.md` (reviews 1-5 and study design review adopted): `method="riesz_tmle"` with analytic, direct and provided representers; studies `riesz-point`, `riesz-direct`, `riesz-regimen`, `riesz-weak-overlap` (about 107 CPU-h budgeted plus 21 contingency, cloud). Progress `rows/R1/progress.md` | cloud thread "Deliver R1 roadmap row" | C1-C6 implemented and reviewed; all four studies design-reviewed (queue); weak-overlap, point and regimen green and registered; riesz-direct running (due ~05:00 UTC 12-01), then its registration and the PR; steps in progress.md |
| 104 | X2 Replicate-weight designs | claimed 2026-11-29; roadmap X2. Sources `rows/X2/sources.md`, `sources-local.md` (plans #979). Plan rev 6.1 `rows/X2/plan.md` (reviews `plan-review*.md`, loop ended; X129 learner policy applied): `ReplicateDesign` (BRR, Fay, JK1, JKn, bootstrap, other), linearized replicate variance by default, opt-in GLM refit (`replicate_refit_plugin`); two PRs. PR 1 code on cleverly-tmle `claude/project-thread-xe2yph` (implementation reviews `impl-review*.md`, loop ended). S1 `replicate-weight-tmle` declared (`rows/X2/s1-declaration.md`; 2 shards, about 111 CPU-h with margin; design reviews `design-review*.md`, review 6 queue as is); pilot read clean (`rows/X2/s1-pilot-reading.md`); S1 run, read and registered (`rows/X2/s1-reading.md`: 54/54 gated green, floor stays 15, 12 rows `T59`; post-run review `post-run-review.md` remediated). Progress `rows/X2/progress.md` | cloud thread "Deliver X2 roadmap row" | cleverly-tmle PR 1 #951: admin merge on green CI; then PR 2 |
| 105 | X5 Natural and interventional mediation effects | claimed 2026-11-29; roadmap X5 (Díaz et al. 2021, `medoutcon`; Hejazi et al. 2023 IPSI, `medshift`). Plan rev 8.9 `rows/X5/plan.md`; PR 1 cleverly-tmle #948 open (head 4f2402375), study passed. Progress `rows/X5/progress.md` (handoff state at its end) | cloud thread "Deliver X5 roadmap row" | merge #948 after green CI, then PR 2 (IPSI) |
| 106 | X7 Two-phase and outcome-dependent sampling | claimed 2026-11-29; roadmap X7 (two-phase correction of Hejazi et al. 2021 and `txshift`; case-control weighting under known prevalence, van der Laan 2008); progress `rows/X7/progress.md`; cleverly-tmle branch `claude/project-thread-w0dhq8`; plan rev 6.3 `rows/X7/plan.md`, plan done (reviews `plan-review.md`: 3 blockers, 8 majors; `plan-review-2.md`: 2 blockers, 2 majors; `plan-review-3.md`: 2 majors; `plan-review-4.md`: 2 majors; `plan-review-5.md`: minors only, implement; all adopted); sources `rows/X7/sources.md` (plans #976) (Part A two-phase augmented TMLE, Part B case-control with known prevalence; studies `two-phase-tmle`, `case-control-known-prevalence`, `txshift` comparator later) | cloud thread "Deliver X7 roadmap row" | declared runs on one cloud runner (`rows/X7/runner-brief-runs.md`, study commit cf4e6f22) |
| 108 | X99 History-dependent treatment effects by targeted estimation: (a) a targeted estimator of the blip at node $t$ as a projection on declared history features, (b) its interval and registered study | claimed 2026-11-29; roadmap X99, tier 5, rank 19b. Sources `rows/X99/sources.md` (cloud: Vansteelandt and Joffe 2014, Lewis and Syrgkanis 2021) and `rows/X99/sources-local.md` (plans #1055: the reduction of van der Laan, Petersen and Joffe 2005 and the TMLE of Petersen et al. 2014; the join is the row's own derivation). Plan rev 6.6 `rows/X99/plan.md` (rev 6.6: one size rule moves Q-cf and V-cf to n = 16,000, about 206 CPU-h to run; rev 6.5 folds in the declared study: N-sl on the study Super Learner with CatBoost at 5 folds, P-is reporting, V-cf at n = 16,000, about 198 CPU-h to run; rev 6.4 records PR 3's laws, horizons and the stage-B zero rule; rev 6.3 records PR 2's test layout and window numbers; rev 6.2, 2026-11-30: learned cell N-dl on the default library, no learner-keyed row, per X129), plan done (reviews `plan-review.md` 5 majors, `plan-review-2.md` 4, `plan-review-3.md` 4, `plan-review-4.md` 1, `plan-review-5.md` 1, no blockers, all adopted; `plan-review-6.md` minors only, implement): `BlipProjection`, the shipped pooled MSM pass on a node-$t$ sub-panel per declared node, identity link with the same basis and weight in both cells, plus a pre-node targeting stage for censoring before $t$; four PRs; study `blip-projection` (R = 4,400 per calibration cell with a fixed extended-pilot path and a delta-method stop; about 228 CPU-h, budget 285, cloud). Progress `rows/X99/progress.md` | cloud thread "Deliver X99 history-dependent effects" | Handoff state in `rows/X99/handoff.md`. Estimator PRs 1-3 done on cleverly-tmle `claude/project-thread-dg0dco` @ 0956b2b2; study on `claude/x99-study-wt` @ e4f05a65, re-review 2 remediated; N-sl cloud pilots on three runners per `rows/X99/runner-brief-nsl-pilot.md`, then read steps 3-4 and declare |
| 109 | X54 Few-cluster intervals: part (l), cells for the other estimates below the default floors | claimed 2026-11-29 after parts (j) and (k) closed (cleverly-tmle #921, plans #1077); roadmap X54 part (l): ATT, ATC, `rr`/`or`, a second `LTMLE` contrast, dynamic regime mean, survival and competing-risk curves, working-model coefficients, other panel designs. Plan `rows/X54/plan.md` (studies S-l1 `few-cluster-point-estimands`, S-l2 `few-cluster-longitudinal-designs`, S-l3 `few-cluster-longitudinal-msm`; three PRs). Progress `rows/X54/progress.md` | cloud thread "Measure few-cluster floors for other estimates" | PR 0 merged (#942); confirmation not confirmed (`diag/l-confirm/`). PR 1 is cleverly-tmle #949 (CI running, merge when green). Next: step 5, S-l1. Hand-off notes are in progress.md, 2026-11-30 20:2x |
| 110 | X129 Nuisance-learner policy: labels and studies stop certifying nuisance learners; users judge theirs with library tools (Eric 11-29) | assessment and Opus review (`rows/X129/assessment.md`, `review.md`). Eric chose Path B with B2 (11-29), then no learner tracking at all (11-30, `guide/decisions.md`). Plan rev 8 `rows/X129/plan.md`, reviews 1 to 4 adopted. PR 1 merged (cleverly-tmle #933, #938), PR 2 merged (#941). PR 3 (guard, label text, docs) open as #954 on `claude/project-thread-fkq1le`, Opus-reviewed, fixes applied. Eric chose (11-30, card) a PR 4: validation verdicts stop pinning their studies' learners (`CalibrationScope.learners` in `validation/_interpretation.py`); not yet planned. Status `rows/X129/plan.md` section "Status and handoff" | thread "Assess dropping nuisance-learner support studies" | merge #954 on green CI (merge commit), tell thread "Rewrite docs for nuisance policy" it landed; then plan PR 4 |
| 111 | X130 Learner-assessment tools: let users judge their chosen nuisance learners on their own data or a semi-synthetic copy (faithful plasmode, a subsampling SE check against the influence-curve SE, prediction drift across subsample sizes (no fitted rate), overfit gap, outcome, density and ratio calibration, learner sensitivity, one summary call); scope in `rows/X129/assessment.md` section 4 | plan rev 7.1 (`rows/X130/plan.md`: Part A point, Part B continuous dose, observation processes and clusters, Part C longitudinal, Part D the remaining result families and `mediation`; one PR each); sources read first-hand (`sources.md`), local reads in `sources-local.md`; review 7 says implement, its minor and nits remediated (`plan-review*.md`) | thread "Plan and build nuisance validation tools" | Part A: merge cleverly-tmle #950 on green CI (now also ships drift as a reading, since P-slow's tuning missed its target, and the unregistered study code); then the study's design review, smoke, brief and run (cells 2 and 3, about 16 CPU-h). Plan rev 31; handoff notes in `rows/X130/progress.md` |
| 112 | X131 Survival nuisance calibration: censored PIT (D-calibration) of the fitted survival and censoring curves, global then local, then longitudinal and continuous-longitudinal forms; TMLE estimators only (Eric 2026-11-30); scope `rows/X131/scope.md` | proposed 2026-11-30 from the X130 survey; split reviewed (`rows/X130/split-review*.md`) | none | Eric looks at the proposed split; then claim and plan Part A |
| 113 | X132 Inverse-weight calibration and tested balance: binned inverse-weight identity and intervals on the balance tables, per mechanism and node; TMLE estimators only (Eric 2026-11-30); scope `rows/X132/scope.md` | proposed 2026-11-30 from the X130 survey; split reviewed | none | Eric looks at the proposed split; then claim and plan Part A |
| 114 | X133 Falsification test of rate double robustness (Liu, Mukherjee and Robins HOIF test) for cross-fitted point TMLE fits (TMLE estimators only, Eric 2026-11-30); pilot and derivation gates; scope `rows/X133/scope.md` | proposed 2026-11-30 from the X130 survey; split reviewed | none | Eric looks at the proposed split; then claim and run the pilot |
| 115 | X134 Docs for the nuisance-learner policy (Eric 2026-11-30) | claimed; docs-only, `rows/X134/scope.md`; draft reviewed (no blockers or majors) on cleverly-tmle `claude/project-thread-z1htvx`; state in `rows/X134/progress.md` | thread "Rewrite docs for nuisance policy" | after X129 PR 3 merges: merge main, drop the verdict-exception sentence, open PR |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 63 | X6 / `continuous-survival-bootstrap-cross-fitted` (reported, R = 1,000) | `claude/x6-bootstrap-runs` @ f43bf6af | `rows/X6/runner-brief-bootstrap-full-v2.md` | about 446 CPU-h | reported only | running since 2026-11-28 18:54Z (local check 2026-11-29 05:45Z): 150 of 1,000 replicates, all 16 CPUs busy. About 17 an hour until about 04:00Z, much slower after; the laptop entered Modern Standby at 04:29Z (likely cause). Done about 2026-12-01 08:00Z at the earlier rate, later otherwise. Output `x6boot\cf-out2`, checkpoints `C:\Users\erics\AppData\Local\cleverly\runs\continuous-survival-bootstrap-cross-fitted\8d08794a8f11`; `run.sh.fixed` commits and pushes on finish. Suspended 2026-11-29 06:25:35Z to 06:35:55Z for item 67 (Eric's OK), then resumed (all 20 processes using CPU again) |
| 64 | X6 PR F / `concrete` comparator phase of `continuous-time-survival` (R) | `claude/x6-part-f` @ b2ff4a57; fast-forward to 9e9f99b9d (main merged 11-30, on `claude/project-thread-jw42il`) first | `rows/X6/runner-brief-f.md` | about 40 to 90 CPU-h (hold and report past 60) | `rows/X6/design-review-f.md` | not started (checked 2026-11-28); pending (not blocking) |
| 65 | P1 PR 4b / `ep-hte3` comparison | `claude/p1-pr4b` @ 2d5b4b49 | `rows/P1/runner-brief-hte3.md` stage 2 | about 40 CPU-h uncontended (smoke projected 73 when oversubscribed) | `rows/P1/design-review-hte3.md` | stage 1 done (smoke 0112674c, image `cleverly-hte3:eac64673` in WSL); stage 2 not started (checked 2026-11-28); the WSL checkout is 2 commits behind 2d5b4b49 |
| 66 | X91 part A / `lmtp` comparator of the eliminated-competing-events study (R) | per `X91-plan.md` | per `X91-plan.md` | in the plan | `X91-plan.md` | not started, nothing local (checked 2026-11-28); pending (not blocking) |

Statuses were checked on the local machine on 2026-11-28 (read only). Every other local run since
2026-11-10 is already committed and pushed. Items 54 (band wave 2, installed #629) and 61
(`learned-rule-ep-declared`, registered #753) are done.

## IDs

Next free: **X135**, **F43**, **Fix-21**, queue **67**, row order **116**. Take the next one and bump
this line in the same plans PR.

## Log

Newest last. One dated line per event of an open row; lines of closed rows move to the archive.

- 2026-11-14 04:2x: X11 (j3), (k2), (f3) opened (Eric 04:14Z, via the coordinator) and claimed by cloud thread "Add learned-rule TMLE value compositions" (n5dquw) as row 63; (b2) stays blocked.
- 2026-11-14 04:3x: Eric removed the roadmap items that only extend non-TMLE estimators: X71, X72, X73, X74, F35, F36 (thread "Pick next roadmap rows to open"; cleverly-tmle roadmap PR). Their refusals redirect to LTMLE, SDR or IPSI.
- 2026-11-14 05:2x: X99 reserved (Eric): history-dependent treatment effects by targeted estimation, the TMLE counterpart of what `StructuralNestedMean` reports; roadmap item in cleverly-tmle #647; source audit first.
- 2026-11-14 06:xx: P1 plan rev 2.1 final after three reviews; F42 reserved (cloud p7j75p): "EP learner theory", the theory-blocked EP claims (EP curve interval, CV sieve size, greedy final learner) and the repeated-row reporting owner, moved there in P1 PR 4.
- 2026-11-14 08:1x: X11 PR 1 (j3, k2) merged as cleverly-tmle #654 (main cfe5678c); PR 2 (f3) implementation reviewed (no blockers), fixes applied; the known-g weighting defect went to Fix-16.
- 2026-11-14 10:3x: P1 PR 1 implemented and reviewed (impl review merge after fixes, re-review merge; design review queue after fixes, review 2 queue after pilots); projection-compositions pilot queued locally (queue 59); F42 re-applied to the IDs line after a concurrent merge reset it.
- 2026-11-14 15:1x: X11 (j3), (k2), (f3) done: #654 and #665 merged (main fe2f8a59); study learned-rule-optimal-compositions passed and registered as rows T57. Row 63 stays open, unclaimed, as the home of rows/X11/ for the remaining parts.
- 2026-11-14 16:xx: P1 projection-compositions pilot done (cloud runner, cf8219fc): computed R 20,400; diagnosis found no defect (finite-sample, shared composite construction); declared at R 20,400 (07943c57) and queued locally (queue 60, about 170 CPU-h).
- 2026-11-18 00:2x: Fix-18 opened from Fix-9's pilot reading (coordinator, after Eric lifted the usage pause): the classifier-route SE for scale policies runs about 5% low on longitudinal MTP fits; pre-existing, low priority.
- 2026-11-18 00:2x: X91 delivered (Eric 00:15Z): it and X58 move to roadmap-delivered in a cleverly-tmle PR; row 40 stays open for the R `lmtp` comparator run, queued behind the fix and X106 studies. X70 closed with the close-row citation fix (weekly hygiene thread).

- 2026-11-18 11:5x: P1 PR 1 merged as cleverly-tmle #701 (main a8a1162b) after implementation review of the registration and three main merges (each result-neutral at seed 0 across all 13 groups); `projection-compositions` registered (queue items 59, 60 done and archived); `learned-rule-ep-declared` declared, waits for Fix-3's interval-default PR.
- 2026-11-18 21:xx: P1 learned-rule-ep-declared unblocked (Fix-3 PR 3 on main); design review 3 fixes applied (fe674c96); pilot queued as item 61.
- 2026-11-23 19:xx: Eric (weekly hygiene thread): X94 gets a roadmap item at tier 5, rank 19c after X99 (cleverly-tmle roadmap PR); end-to-end release permission is now standing (`guide/decisions.md`).
- 2026-11-25 18:2x: X126 (readings of Díaz arXiv:2610.09234 and Susmann et al. arXiv:2509.26554) parked at Eric's request: not a roadmap item, not in the priority tiers; pick-up notes `rows/X126/scope.md`.
- 2026-11-26 05:xx: stale-branch cleanup (thread "Clean up stale branches", Eric 04:19Z, "regular, not ad hoc"): weekly `branch-hygiene` workflow and `tools/branches.py`; rules in `guide/process.md` "Branches".
- 2026-11-26 20:3x: Fix-18 claimed by cloud thread "Review over-time example notebooks" (after X118 and X119 closed; first unblocked, unclaimed row past the docs tier); planning.
- 2026-11-28 02:xx: tracker brought up to date after a branch sweep of both repos (thread "Review status and pick up work"): X54, P1 (but 4b), X106 (but the D follow-up), X121 (but b2) and X122 (but a) state from merged PRs; X6 and X54 progress copied from their plans branches; band wave 2 line closed (#629); queue items 54 and 61 done, items 62 to 66 added from the rows' progress files.
- 2026-11-28 06:1x: branch cleanup, part 2 (local thread "Clean up stale git branches", Eric 05:27Z, "a process other agents can pick up"): `tools/branches.py` also deletes branches whose changed files all read the same on main and honors cleverly-tmle `.github/branch-keep.txt`; cleverly-tmle `docs/development/pull-requests.md` gets a "Branches" section; `TMLE_BRANCH_TOKEN` is still unset, so the weekly job only lists cleverly-tmle. One-time sweep (Eric 06:10Z): 68 finished or stale cleverly-tmle branches deleted, each archived at `refs/archive/branches/<branch>/20261128`; 46 kept.
- 2026-11-28 06:2x: X11 (f4), (j4), (n2) claimed by cloud thread "Deliver X11 learned-rule extensions" (Eric 06:15Z, via the coordinator); planning.
- 2026-11-29 04:1x: R1 claimed by cloud thread "Deliver R1 roadmap row" as row 103; source audit first.
- 2026-11-29 04:3x: R1 source audit (`rows/R1/sources.md`): arXiv:2604.21721 has a v2 (2026-11-18) that the plan follows; 11 paper/code discrepancies recorded; Econometrica locator check sent to the local research thread.
- 2026-11-29 04:1x: X2 claimed (row 104) by cloud thread "Deliver X2 roadmap row"; source audit next.
- 2026-11-29 04:1x: X7 claimed by cloud thread "Deliver X7 roadmap row" (row 106); source audit next.
- 2026-11-29 04:1x: X94 claimed by cloud thread "Deliver X94 PyTorch learners"; source audit and plan next.
- 2026-11-29 04:3x: X94 plan rev 1 (three PRs, three cloud studies); plan review next.
- 2026-11-29 05:xx: X94 plan review 1 (amend then implement: control laws could not fail, S-c positivity); plan rev 2 adopts every finding; repeat review next.
- 2026-11-29 05:3x: X94 plan reviews 2 (0 blockers, 2 majors) and 3 (implement); plan rev 2.2; PR A code and docs written, implementation review next.
- 2026-11-29 04:5x: X7 plan rev 1 written; published sources requested from the local research thread; plan review waits for them.
- 2026-11-29 05:0x: X7 sources read locally (plans #976); plan rev 2 folds them in; plan review next.
- 2026-11-29 04:2x: X2 cloud source audit written; blocked sources sent to the local research thread; plan rev 1 next.
- 2026-11-29 05:2x: X2 local sources merged (plans #979); plan rev 1 written (replicated influence-curve variance, full refit refused); plan review next.
- 2026-11-29 05:4x: X7 plan review 1 (3 blockers, 8 majors) adopted as plan rev 3; repeat review next.
- 2026-11-29 05:xx: R1 plan rev 1 (`rows/R1/plan.md`); plan review next.
- 2026-11-29 06:0x: X7 plan review 2 (2 blockers, 2 majors) adopted as plan rev 4; repeat review next.
- 2026-11-29 05:3x: R1 plan review 1 (amend then implement: 1 blocker, the default dictionary did not span the outcome class; 4 majors) remediated as plan rev 2; repeat review next.
- 2026-11-29 05:4x: X2 plan review 1: amend then implement (2 blockers: df rule under recalibrated replicates, PSU groups from zero patterns; 6 majors incl. ship the GLM full-refit route per the X54 jackknife precedent); remediation next.
- 2026-11-29 06:xx: X2 plan rev 2 adopts all 17 review-1 findings (full GLM refit now ships opt-in; new S1 and S2 laws); repeat review next.
- 2026-11-29 07:0x: X6 item 62 passed (12/12 gated rows); its red accounting row was a harness defect. Registration in review.
- 2026-11-29 09:2x: X6 bootstrap registration merged as cleverly-tmle #891 (main 8e7ce69d): `continuous-survival-bootstrap` registered, queue item 62 done; X116 W1 delivered.
- 2026-11-29 06:xx: X2 repeat review 2: amend then implement (1 blocker: df under PSU-level calibration; 3 majors); plan rev 3 adopts all; repeat review 3 next.
- 2026-11-29 05:0x: X7 plan review 3 (2 majors, 5 minors) adopted as plan rev 5; narrow repeat review next.
- 2026-11-29 05:1x: X7 plan review 4 (2 majors: case-control score kept, case-control retarget) adopted as plan rev 6; narrow repeat review next.
- 2026-11-29 06:3x: R1 plan review 2 (amend: 2 blockers, the rate gate could not separate its control and the flexible outcome learner was not consistent; 2 majors) remediated as plan rev 3; repeat review next.
- 2026-11-29 17:3x: X7 plan review 5 (minors only, implement) adopted as plan rev 6.1; implementation next.
- 2026-11-29 17:5x: X2 repeat review 3: amend then implement (1 blocker: refit route must keep the measured small-J jackknife refusal; 1 major: refusal gate); plan rev 4 adopts all; narrow review 4 next.
- 2026-11-29 18:1x: X2 review 4: amend then implement (1 major: refit floor must read each estimate's df); plan rev 5 adopts all; narrow review 5 next.
- 2026-11-29 18:xx: R1 plan review 3 (amend: 0 blockers, 1 major, 3 minor) remediated as plan rev 4; repeat review next.
- 2026-11-29 18:4x: R1 plan review 4 (amend: 0 blockers, 1 major, 2 minor) remediated as plan rev 5; verification says implement. Implementation starts.
- 2026-11-29 18:3x: X2 review 5: minors only; plan rev 6 folds them in; plan review done, implementation of PR 1 next.
- 2026-11-29 18:4x: X11 (n2) done: PR 2 limits and `learned-rule-ovb-limits` registration merged as cleverly-tmle #894, PR 3 benchmarks as #904 (which also fixed two failures red on main: the X75 tilt table and the #905 tier list). Row 63 holds only the blocked (b2).
- 2026-11-29 18:5x: X11 (b2)(1) (learned rules at more than two nodes) claimed by thread "Extend learned rules past two nodes"; row 63 now separates (b2)(1) from (b2)(2), which stays blocked on a source audit.
- 2026-11-29 18:5x: X99 claimed by cloud thread "Deliver X99 history-dependent effects" (row 108); source audit first.
- 2026-11-29 19:4x: X99 local readings merged (plans #1055); plan rev 1 written; plan review next.
- 2026-11-29 20:xx: X99 plan review 1 (amend: 0 blockers, 5 majors) remediated as plan rev 2; narrow review 2 next.
- 2026-11-29 20:3x: X99 plan review 2 (amend: 0 blockers, 4 majors on study controls and laws) remediated as plan rev 3; narrow review 3 next.
- 2026-11-29 21:xx: X99 plan review 3 (amend: 0 blockers, 4 majors on sizing, the red-cell reading and a clip) remediated as plan rev 4; narrow review 4 next.
- 2026-11-29 21:xx: X2 PR 1 code pushed to cleverly-tmle `claude/project-thread-xe2yph` @ 65fd7a8dc; implementation review next.
- 2026-11-29 21:xx: X99 plan review 4 (amend: 0 blockers, 1 major, the pilot path's dispersion stop) remediated as plan rev 5; narrow review 5 next.
- 2026-11-29 22:xx: X99 plan review 5 (amend: 0 blockers, 1 major, the pilot stop's bound) remediated as plan rev 6 (R fixed at 4,400, delta-method stop simulated end to end); narrow review 6 next.
- 2026-11-29 21:2x: X99 plan review 6 (minors only, implement) folded in as plan rev 6.1; plan done, implementation of PR 1 next.
- 2026-11-29 22:xx: X2 implementation review 1 (2 blockers, 4 majors) remediated @ 30e6cdeca; repeat review next.
- 2026-11-29 22:0x: X7 implemented on cleverly-tmle `claude/project-thread-w0dhq8` (implementation reviews 1-3, majors fixed, review 3 accept); S1 and S2 declared; study design review next.
- 2026-11-29 22:4x: X99 PR 1 code (BlipProjection core) pushed to cleverly-tmle `claude/project-thread-dg0dco` @ 59028907; implementation review next.
- 2026-11-29 23:0x: X54 reopened as row 109 for part (l) (parts (j), (k) closed: cleverly-tmle #921, plans #1077); plan next.
- 2026-11-29 23:1x: X7 study design reviews 1 (1 blocker) and 2 (run pilots) done; S1 and S2 pilots briefed for four cloud runners.
- 2026-11-29 23:4x: X99 PR 1 implementation review 1 (1 blocker, 1 major, both doc wording) remediated on cleverly-tmle `claude/project-thread-dg0dco` @ c33825b5; narrow re-review next.
- 2026-11-29 23:4x: X129 (nuisance-learner support policy) opened as row 110 for Eric's assessment request; assessment `rows/X129/assessment.md` awaits his decision.
- 2026-11-29 23:3x: X129: Eric chose Path B with B2 (no learner certificates; Donsker gate on every in-sample fit; tools row next). X94's S-a and S-b runs stop.
- 2026-11-29 23:4x: X130 (learner-assessment tools) opened as row 111 from the X129 decision; scope is X129's assessment, section 4.
- 2026-11-29 23:5x: X130 claimed by thread "Build learner-assessment tools for users"; plan rev 1 written (four parts; subsampling replaces the refit bootstrap for the SE check).
- 2026-11-30 00:2x: X130 plan rev 2 remediates Opus plan review 1.
- 2026-11-30 00:3x: X130 plan rev 3 remediates Opus plan review 2.
- 2026-11-30 00:5x: X130 plan rev 4 remediates Opus plan review 3.
- 2026-11-30 01:0x: X130 plan rev 5 remediates Opus plan review 4.
- 2026-11-30 01:3x: X131, X132 and X133 opened as rows 112 to 114 from the X130 survey (`rows/X130/survey.md`), at Eric's ask for rows of nuisance-validation tools.
- 2026-11-30 01:3x: X130 plan rev 6 remediates Opus plan review 5.
- 2026-11-30 01:5x: X130 plan rev 7 remediates Opus plan review 6; X131 to X133 scopes remediate split review 3.
- 2026-11-29 23:5x: X99 re-review 1b (1 major, doc wording) remediated @ 38180c13; PR 1 review closed; PR 2 (pre-node stage) started.
- 2026-11-30 01:1x: X99 plan rev 6.2 for the X129 nuisance policy: learned cell N-sl (bespoke Super Learner, spline member, computed bound) becomes N-dl (default library); `G66.learned` dropped; in-sample rows read the shared Donsker gate; N-dl and ladder repriced by the PR 4 smoke.
- 2026-11-30 00:xx: X129 plan rev 5 after four Opus reviews; PR 1 implementation next.
- 2026-11-30 01:2x: X6 plan rev 8 (nuisance rule); #897 merged.
- 2026-11-30 01:4x: R1 plan rev 6 (X129 learner policy on support text; budget unchanged); C1, C2 implemented, C3 running.
- 2026-11-30 01:4x: X7 pilots read (R = 3,600); tilt step-cap bug fixed, support rows unpinned per the nuisance policy; design reviews 3 and 4 done; case-cohort re-pilot briefed.
- 2026-11-30 02:0x: X7 case-cohort re-pilot done (R stays 3,600); design review 5: run; declared runs briefed for one cloud runner.
- 2026-11-30 03:2x: X11 row 63 split: (b2)(1) stays row 63 (declared run of `learned-regimen-ltmle-three-node` since 00:55Z after plan rev 9 and two study design reviews, plans #1098); (b2)(2) becomes row 63b, blocked on a source audit.
- 2026-11-30 06:xx: R1 C1-C5 implemented; implementation reviews 1-4 (1 blocker, 4 majors, all fixed); freeze-1 study drafts written, pilots running in the cloud session.
- 2026-11-30 06:xx: X99 PR 2 (pre-node targeting) code pushed; main merged (blip verdict renumbered to part (aw), since main took (av)); implementation review 2 next.
- 2026-11-30 11:xx: R1 C6 done; freeze-1 pilots found no defect; plan rev 8 (control-variate SE-ratio leg, R1-only, awaiting Eric); study design review running.
- 2026-11-30 12:xx: X99 implementation review 2 (0 blockers, 4 majors) remediated @ df989d8a; plan rev 6.3 records the PR 2 test layout, the shipped Markov window's M16 numbers and the fold-own scaling range. Main's cache-budget census failure (learners/library.py, from #935) reported to the coordinator for X94.
- 2026-11-30 12:3x: X99 re-review 2b: merge (3 nits); PR 2 review closed; PR 3 started.
- 2026-11-30 1x:xx: X99 PR 3 (survival, competing, repeated, eliminate=, horizons) built; review 3 found a stage-B bug on survival outcomes at t ≥ 3 (fixed @ f103e0ec with law El3); plan rev 6.4; PR 4a started in parallel.
- 2026-11-30 15:xx: X99 study declared (PR 4a/4b on `claude/x99-study-wt`); default library priced at about 2,450 CPU-h, so Eric chose the study Super Learner at 5 folds (about 284 CPU-h); study design review: fix first.
- 2026-11-30 19:3x: X11 (b2)(1) done: cleverly-tmle #947 merged (main d298e201) with `learned-regimen-ltmle-three-node` and its adaptive arm `learned-regimen-ltmle-three-node-adaptive` registered on G66. Row 63 archived on its own; `rows/X11/` stays for row 63b.
