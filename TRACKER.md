# Tracker

Open work only: what is in flight, the priority order, the open rows, the local study queue, the
next free IDs and recent log lines. Read [README.md](README.md) first. A finished row leaves this
file in the PR that closes it ([guide/process.md](guide/process.md#closing-a-row)); its history is
in [archive/](archive/INDEX.md).

Edit only your own row's lines and add log lines at the end of the log. Row order numbers and IDs
never change.

## Priority

### External follow-up audit (priority, 2026-12-19)

The [reviewed report](https://github.com/esbraun/cleverly-beta-plans/blob/023255edcaa11f8acd65132bd2d1354fea97a3d9/external-review/external-follow-up-audit-findings.md)
has 126 confirmed findings. Each has one [open row](#open-rows) with its original EFA ID, evidence,
first step and acceptance criteria. Claim unowned rows in this order, ahead of feature work.
Independent rows can proceed in parallel. Keep X151's existing assignment and study decisions.

All rows in this table are priority audit work. Each open row lists severity, finding ID, action and status.

| priority | rows in order |
| --- | --- |
| S1 critical | X199, X207, X216–X221, X224, X231, X237–X240, X264, X271, X273–X274, X276, X286–X288, X290 |
| S2 major | X187–X190, X202–X203, X296, X299 |
| S3 moderate, S4 minor | X228 with X229, X200, X301, X210, then the batches of [handoffs/batches.md](handoffs/batches.md) in order |

Confirm each finding against current main before changing anything. Follow the
[row process](guide/process.md) and [study rules](guide/studies.md). Close each row with its
verification evidence and merged change, or document the existing fix and its regression check.
The original audit remains read-only on the library. Additional confirmed findings from
[the ongoing review](https://github.com/esbraun/cleverly-beta-plans/pull/1731) take new rows
after checking for duplicate causes. Keep existing row numbers and EFA IDs stable.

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
| 3 | X151 sampling designs, X152 estimand extensions, X153 C-TMLE and DR-TMLE, X154 adaptive TMLE, X157 incremental, X160 targeting curves and ranking |
| 4 | X162 mediation, X164 SDR, X170 continuous-time survival, X173 generated refutations, X179 nuisance validation tools, X183 datasets |
| 5 | X167 Deep LTMLE, X171 continuous-time longitudinal, X174 structural refutations |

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
| S1.4 | X199 | EFA-016 · Preserve blip identification checks under recoding | [acceptance checks](rows/X199/scope.md#acceptance-criteria) and merge | audit/x199 |
| S1.5 | X207 | EFA-024 · Check percentile interval support against usable refits | [acceptance checks](rows/X207/scope.md#acceptance-criteria) and merge | audit/x207 |
| S2.1 | X187 | EFA-003 · Make clustered point inference invariant to arm labels | [acceptance checks](rows/X187/scope.md#acceptance-criteria) and merge | none |
| S2.2 | X188 | EFA-004 · Correct the E-value decision rule | [acceptance checks](rows/X188/scope.md#acceptance-criteria) and merge | none |
| S2.3 | X189 | EFA-005 · Correct the omitted-variable benchmark denominator | [acceptance checks](rows/X189/scope.md#acceptance-criteria) and merge | none |
| S2.4 | X190 | EFA-006 · Expose and bound first-assessment redraw costs | [acceptance checks](rows/X190/scope.md#acceptance-criteria) and merge | none |
| S2.5 | X202 | EFA-019 · Route weights through nested treatment pipelines | [acceptance checks](rows/X202/scope.md#acceptance-criteria) and merge | none |
| S2.6 | X203 | EFA-020 · Bound continuous survival tie replay | [acceptance checks](rows/X203/scope.md#acceptance-criteria) and merge | none |
| 1 | X147-F1 | blocker: `treatment_adjustment` naming a column dropped as a duplicate empties the treatment model; biased estimate reads `supported` (`findings/X147-F1.md`) | fix merged with a regression witness | none |
| 1b | X151-F1, F5, F6 | blockers: short `supported` CIs (`findings/X151-F*`), X151; F2 fixed (#1012) | merged | none |
| 4 | X147-F2 | major: C-TMLE listed for RR, OR and EY crashes at its default `selection_estimand` (`findings/X147-F2.md`) | fix merged (same thread as X147-F1) | none |
| 5 | X151-F11 | major: `keep_learners` crashes designs, X151; fixed (#1024) | tests, merged | none |
| 9f | X163-F10 | major: LTMLE with its default learners does not finish in 5 h at 100k x 100, and nothing states the cost before the fit ([finding](external-review/library-audit-2026-12-06/findings/X163-F10.md)). Owner: X138 | cost statement before the fit naming a cheaper option (or a cheaper validated default), longitudinal guide cost note, merged | none |
| 9h | X157-F7 | major: guard refuses parallel IPSI. Owner: X157 | IPSI and SDR shares refit with a fixed fold term; audit cell 3.4x to 1.80-1.97x; fixed (cleverly-tmle #1149; X157 archived, `archive/INDEX.md`) | none |
| 1j | X167-F1 | blocker: a Deep LTMLE fit (`LTMLE(joint_learner=TDTransformer())`) pads every token to the baseline width in float64 and copies the panel whole several times: about 120 designs above the input, 0.39 GB per 1,000 units (about 39 GB at R0), about 540 designs at `n_jobs=4`; the memory guard has no joint term ([finding](external-review/library-audit-2026-12-06/findings/X167-F1.md)). Owner: X167 thread | compact token storage with padded batches built on demand (inputs bit-identical), guard joint term within 1-2x of measured, R0/R1/`n_jobs=4` under 8 designs and 3 GB, fixed (cleverly-tmle #1141; plan archived with X167, `archive/INDEX.md`) | none |
| 1l | X153-F1 | blocker: default greedy C-TMLE caches every candidate's propensity; 12.2 GB at R0 at 2.4% of its fits ([finding](external-review/library-audit-2026-12-06/findings/X153-F1.md)). Owner: X153 | cache eviction and lazy fold scoring, fixed (cleverly-tmle #1165; R0 greedy 1.35 GB flat at 30 min) | none |
| 9x | X153-F2, F8 | major: default greedy C-TMLE about 20 h at R0 with no cost statement; a selector path keeps every candidate's arrays, 3.1 GB at R0 ([F2](external-review/library-audit-2026-12-06/findings/X153-F2.md), [F8](external-review/library-audit-2026-12-06/findings/X153-F8.md)). Owner: X153 | count-based CostWarning before the search (fires at R0 with 1,579,750 fits) and slim path with rebuilt selection (R0 ordered 11.43 to 2.65 GB, same estimate), fixed (cleverly-tmle #1171; minors F3-F7 #1170) | X153-F1 |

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
| S3 | X138 Built-in learner kernels and default-stack cost | GLM Gram-Schmidt and alias checks, screener, L1 path, candidate-major SuperLearner gathers, no cost gate; default forests about 900-1,700 CPU-h | the learners every route calls |
| S4 | X137 Longitudinal history designs and pooled stacks | R+2 live history designs and per-(fold, regimen, node) rebuilds, sequential baselines, g-formula projections, pooled stacks, panel ingestion loop, Deep LTMLE padding | blocker on 16 GB for every longitudinal route |
| S7 | X140 Collaborative covariate searches | greedy C-TMLE p(p+1)/2 fits per branch and unbounded cache; SurvivalCTMLE 2p^2 solves | mostly guards and memory; the search is the analysis |

### Features after the fixes (Eric, 2026-11-05, updated 2026-11-11)

Rows are scored for routine use by four audiences: marketing, clinical trials, policy and
performance evaluation, and applied economics. Reach (0 to 4, counts twice), default path (0 to
2), unlocks (0 to 2), readiness (0 to 2) and cost (0 to 1). A dependency goes first; a wrong
published number jumps the queue; a missing comparator never lowers a score; readiness and cost
order rows within a tier only.

| rank | tier | item | note |
| ---: | ---: | --- | --- |
| 14 | 3 | X11 remaining parts | |
| 19d | 5 | then X132 inverse-weight calibration and tested balance, then X133 rate double-robustness falsification test | Eric approved the split 2026-12-02; rows 112 to 114. Order follows the survey's priority (X131 high, X132 and X133 medium); none depends on an open row except X132 Part C's `mediation` (after X5) |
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
| 109 | X54 Few-cluster intervals: part (l), cells for the other estimates below the default floors | claimed 2026-11-29 after parts (j) and (k) closed (cleverly-tmle #921, plans #1077); roadmap X54 part (l): ATT, ATC, `rr`/`or`, a second `LTMLE` contrast, dynamic regime mean, survival and competing-risk curves, working-model coefficients, other panel designs. Plan `rows/X54/plan.md` (studies S-l1 `few-cluster-point-estimands`, S-l2 `few-cluster-longitudinal-designs`, S-l3 `few-cluster-longitudinal-msm`; three PRs). Progress `rows/X54/progress.md` | cloud thread "Redesign X54 S-l2 and S-l3 studies" | PR 0, PR 1 (#949) and S-l1 (#1001) merged. S-l2/S-l3: plan rev 7.6; step 6 on cleverly-tmle `claude/x54-l23-code`, design review and re-review remediated; pilots running; property runs after X187, X151 F5 0.2.12 and X238. State in progress.md "Current state". |
| 114 | X133 Falsification test of rate double robustness (Liu, Mukherjee and Robins HOIF test) for cross-fitted point TMLE fits (TMLE estimators only, Eric 2026-11-30); pilot and derivation gates; scope `rows/X133/scope.md` | split approved by Eric 2026-12-02; claimed and queued (features rank 19d, after X132); split reviewed; progress `rows/X133/progress.md` | none (queued) | when a thread is free: read Liu, Mukherjee and Robins (arXiv 1904.04276) first-hand via the local research thread, then run gate 1 (the pilot) |
| 118 | X137 Longitudinal history designs and pooled stacks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X137/scope.md`. Audit parts done and merged: X168-F5 (#1026, #1097, #1130), X163-F9 serial (#1097), X165-F11 (#1140), X157-F6 and X164-F6 (#1143); handoff `rows/X137/progress.md` | none | paused until 0.2.11 ships (Eric 12-10): sequential baselines, g-formula, panel ingestion, hazard walk time; Deep LTMLE moved to X167-F1 |
| 119 | X138 Built-in learner kernels and default-stack cost at wide p (scaling review 2026-12-03) | in progress (thread "Audit LTMLE regimes, MSMs and panels", after X163 closed, claimed 2026-12-07); part A plan `rows/X138/plan.md` (cost of the default library stated before the fit, from `planned_fits`; closes X163-F10 and its witnesses); part B (kernels) after | none | PAUSED after 0.2.11: cleverly-tmle #1098 merged (cost machinery, COSTS empty, warning inert); laptop calibration (Eric OK), then the COSTS PR; handoff `rows/X138/progress.md` |
| 121 | X140 Collaborative covariate searches (C-TMLE, survival C-TMLE) at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X140/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X153, X169) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 125 | X144 Opt-in double cross-fitting for point TMLE: each nuisance on its own split, targeting on a third, roles rotated; other routes refuse; scope `rows/X144/scope.md` | queued: Eric approved 2026-12-04 (decision card in thread "Assess paper for nuisance handling") to start after the no-new-rows pause lifts | none | when rows reopen: read McClean et al. (arXiv 2403.15175) and Newey and Robins (arXiv 1801.09138) first-hand via the local research thread, then the plan |
| 132 | X151 Point sampling designs (wave 3) | #1152 and #1154 merged, v0.2.11 published, row open | X151 | The twelve post-release reruns and D13/T13 support are merged. F5 and F18 for 0.2.12: registered run (step 7) running at `0d99f070` since 12-21; library PR from cleverly-tmle `claude/x151-f18-pr` follows. RELEASE-0.2.12 waits on it. See `rows/X151/progress.md`. |
| 170 | X187 [Make clustered point inference invariant to arm labels](rows/X187/scope.md) | S2 EFA-003 fix queued | none | Replay text ATE and numeric ATT and ATC relabelling. |
| 171 | X188 [Correct the E-value decision rule](rows/X188/scope.md) | S2 EFA-004 fix queued | none | Check the asymmetric pair against the quickstart curve. |
| 172 | X189 [Correct the omitted-variable benchmark denominator](rows/X189/scope.md) | S2 EFA-005 docs queued | none | Recompute both fractions from the guide’s residual variances. |
| 173 | X190 [Expose and bound first-assessment redraw costs](rows/X190/scope.md) | S2 EFA-006 fix queued | none | Separate calibration redraw time from cache reads and refits. |
| 174 | X191 [Report degenerate negative controls accurately](rows/X191/scope.md) | S3 EFA-012 fix queued | none | Compare the adjustment-only and treatment-linked controls. |
| 175 | X192 [Describe adaptive trial models without a pass verdict](rows/X192/scope.md) | S3 EFA-008 fix queued | none | Inspect the model inventory status and rendered assessment. |
| 176 | X193 [Reconcile external-control trial evidence](rows/X193/scope.md) | S3 EFA-015 docs queued | none | Read the 16 gated scenarios and the selective-enrollment exception. |
| 177 | X194 [Explain the final Riesz ATE support label](rows/X194/scope.md) | S3 EFA-007 docs queued | none | Compare RZ01 with the unmodified runtime leverage check. |
| 178 | X195 [Offer valid risk pairs for survival E-values](rows/X195/scope.md) | S3 EFA-009 fix queued | none | Contrast a difference-only fit with a two-mean fit. |
| 179 | X196 [Give actionable continuous-dose mediation refusals](rows/X196/scope.md) | S3 EFA-010 fix queued | none | Follow the proposed keyword on MediatedTreatment. |
| 180 | X197 [Validate unused non-string column names](rows/X197/scope.md) | S3 EFA-011 fix queued | none | Add an unused integer label while keeping all role names fixed. |
| 181 | X198 [Align quickstart confidence limit rounding](rows/X198/scope.md) | S4 EFA-013 docs queued | none | Compare the README and reading guide with the seeded summary. |
| 182 | X199 [Refuse unidentified blips under equivalent binary coding](rows/X199/scope.md) | S1 EFA-016 PR #1239 34c16f2e5e6 | audit/x199 | Check full CI. |
| 183 | X200 [Stabilize mutual adjustment in exposure ranking](rows/X200/scope.md) | S3 EFA-017 in progress (thread "Fix column-order effect in exposure ranking (X200)", claimed 2026-12-22); cleverly-tmle branch `claude/project-thread-c1zoai` | none | Review [plan](rows/X200/plan.md) rev 1, then implement; no study run expected. |
| 184 | X201 [Correct the selective trial outcome solver record](rows/X201/scope.md) | S3 EFA-018 docs queued | none | Resolve the automatic regression combiner at the S6 rerun commit. |
| 185 | X202 [Route treatment weights through screened and nested pipelines](rows/X202/scope.md) | S2 EFA-019 fix queued | none | Compare a flat pipeline with the same pipeline behind the screener. |
| 186 | X203 [Bound latent tie sampling in continuous survival sensitivity](rows/X203/scope.md) | S2 EFA-020 fix queued | none | Separate positive jumps at each recorded time from globally observed causes. |
| 187 | X204 [Report dose band status in plot notes](rows/X204/scope.md) | S3 EFA-021 fix queued | none | Compare supported points with an experimental simultaneous band. |
| 188 | X205 [Keep dose band support with exported bounds](rows/X205/scope.md) | S3 EFA-022 fix queued | none | Round-trip a mixed-support dose table without the fit object. |
| 189 | X206 [Attribute dose band evidence to the joint calibration cell](rows/X206/scope.md) | S3 EFA-023 fix queued | none | Trace the joint coverage property to its declared law and sample size. |
| 190 | X207 [Condition percentile bootstrap support on usable refits](rows/X207/scope.md) | S1 EFA-024 654fd89979e | audit/x207 | Verify local fast suite. |
| 191 | X208 [Show effect size and absolute tolerance beside the survival verdict](rows/X208/scope.md) | S3 EFA-025 docs queued | none | Trace the held survival relapse contrast at visit four through both gates. |
| 192 | X209 [Correct unused calibration claims on four survival pages](rows/X209/scope.md) | S3 EFA-026 docs queued | none | Compare the measured-value notes with the active rule on the weighted time-five row. |
| 193 | X210 [Check that the joint band control can distinguish zero gain](rows/X210/scope.md) | S3 EFA-027 fix queued | none | Substitute the band coverage record for its pointwise control. |
| 194 | X211 [Attach the weighted survival caveat to the fixed-weight row](rows/X211/scope.md) | S3 EFA-028 fix queued | none | Compare the X13 fixed-weight disposition with G14.survival and G15. |
| 195 | X212 [Attach the three-arm efficiency caveat to the correct cross-fitted row](rows/X212/scope.md) | S3 EFA-029 fix queued | none | Compare binary five-visit and three-arm three-visit survival evidence. |
| 196 | X213 [Correct the account of clustered ATT evidence](rows/X213/scope.md) | S3 EFA-030 docs queued | none | Check the primary unequal-share ATT measurement and the sparse-arm study against the inference pages. |
| 197 | X214 [Distinguish historical and current dose coverage](rows/X214/scope.md) | S3 EFA-031 docs queued | none | Compare the stratified and tail cells with both versions of pair-support.csv. |
| 198 | X215 [Correct the reason shown below the dose support floor](rows/X215/scope.md) | S3 EFA-032 fix queued | none | Trace low-dose support. |
| 199 | X216 [Shift and cap](rows/X216/scope.md) | S1 EFA-033 behind X207 | audit/x216 | Monitor. |
| 200 | X217 [Check relative effects with per-arm outcome models](rows/X217/scope.md) | S1 EFA-034 fast queued | audit/x217 | Monitor local suite. |
| 201 | X218 [Check density grid resolution on T21](rows/X218/scope.md) | S1 EFA-035 reproduced b933d94135b base | audit/x218 | Review grid evidence. |
| 202 | X219 [Check relative effects with restricted treatment adjustment](rows/X219/scope.md) | S1 EFA-036 fix queued | none | Compare T54 ratios and ATE. |
| 203 | X220 [Match restricted mean support to the requested horizon](rows/X220/scope.md) | S1 EFA-037 fix queued | none | Compare visits 5 and 4. |
| 204 | X221 [Distinguish weighted arm risk from a weighted contrast](rows/X221/scope.md) | S1 EFA-038 fix queued | none | Compare G15 risk and difference. |
| 205 | X222 [Require positive evidence for G46 learned treatment rows](rows/X222/scope.md) | S3 EFA-039 fix queued | none | Trace the third-arm control. |
| 206 | X223 [Resolve the remaining G30 iterative hazard citation](rows/X223/scope.md) | S3 EFA-040 fix queued | none | Check unweighted curves. |
| 207 | X224 [Match interventional mediation ratios to the confounder design](rows/X224/scope.md) | S1 EFA-041 fix queued | none | Compare S and S0 ratios. |
| 208 | X225 [Preserve mediation support through contrast helpers](rows/X225/scope.md) | S3 EFA-042 fix queued | none | Check both contrast helpers. |
| 209 | X226 [Correct the switched-variance contrast references](rows/X226/scope.md) | S3 EFA-043 docs queued | none | Verify guide imports. |
| 210 | X227 [Distinguish adjacent dose support thresholds in reasons](rows/X227/scope.md) | S4 EFA-044 fix queued | none | Compare below 60 with 60. |
| 211 | X228 [Standardize repeated multiplier draws consistently](rows/X228/scope.md) | S3 EFA-045 fixed as X151's I11 | X228 thread | Close when X151's PR merges. |
| 212 | X229 [Check the reference distribution on repeated bands](rows/X229/scope.md) | S3 EFA-046 PR #1240 | X228 thread | Merge once CI is green, then close. |
| 213 | X230 [Correct categorical width in C-TMLE cost guidance](rows/X230/scope.md) | S3 EFA-047 docs queued | none | Compare guide and encoder widths. |
| 214 | X231 [Qualify SNMM intervals near the information floor](rows/X231/scope.md) | S1 EFA-048 fix queued | none | Trace sparsity to both blips. |
| 215 | X232 [Match CV-TMLE citations to the targeting scheme](rows/X232/scope.md) | S3 EFA-049 fix queued | none | Separate pooled and fold-specific targeting. |
| 216 | X233 [Give structural model users accurate learner guidance](rows/X233/scope.md) | S3 EFA-050 fix queued | none | Compare SNMM caveats and diagnostics. |
| 217 | X234 [Separate bias controls from passing DR-TMLE evidence](rows/X234/scope.md) | S3 EFA-051 fix queued | none | Distinguish auxiliary evidence on D08. |
| 218 | X235 [Attach the failed high-arm limit to its three-arm fit](rows/X235/scope.md) | S3 EFA-052 fix queued | none | Trace the composite arm warning. |
| 219 | X236 [Reconcile DR-TMLE result tables with the registered values](rows/X236/scope.md) | S3 EFA-053 fix queued | none | Reconcile the overview with committed cells. |
| 220 | X237 [Protect in-sample ATE inference with many covariates](rows/X237/scope.md) | S1 EFA-054 fix queued | none | Check n=500, p=250 and export. |
| 221 | X238 [Protect population ATE inference when few sites respond](rows/X238/scope.md) | S1 EFA-055 fix queued | none | Compare site response rates. |
| 222 | X239 [Limit composite TMLE support to measured targets](rows/X239/scope.md) | S1 EFA-056 fix queued | none | Separate ordinary and guarded fits. |
| 223 | X240 [Restrict case-control ratio support by reported target](rows/X240/scope.md) | S1 EFA-057 fix queued | none | Compare RR and OR evidence. |
| 224 | X241 [Update case-control results from current evidence](rows/X241/scope.md) | S3 EFA-058 fix queued | none | Reconcile both studies. |
| 225 | X242 [State case and control weights on one scale](rows/X242/scope.md) | S3 EFA-059 fix queued | none | Check weight normalization. |
| 226 | X243 [Attach the six-level efficiency caveat to categorical policies](rows/X243/scope.md) | S3 EFA-060 fix queued | none | Check G10 limits. |
| 227 | X244 [Describe the fitted six-level policy nuisance models accurately](rows/X244/scope.md) | S3 EFA-061 fix queued | none | Check both learners. |
| 228 | X245 [Preserve longitudinal estimator names in forest plots](rows/X245/scope.md) | S3 EFA-062 fix queued | none | Trace plot refs. |
| 229 | X246 [Describe the initial propensity in the one-step IPTW adjustment report](rows/X246/scope.md) | S3 EFA-063 fix queued | none | Trace adjustments. |
| 230 | X247 [State the outcome-bound requirement in cross-fitting advice](rows/X247/scope.md) | S3 EFA-064 fix queued | none | Check scale. |
| 231 | X248 [Include the deferred learner check in the assessment walkthrough](rows/X248/scope.md) | S4 EFA-065 docs queued | none | Check learners. |
| 232 | X249 [Place the settings indicator in the correct methods table](rows/X249/scope.md) | S4 EFA-066 docs queued | none | Locate the fits column. |
| 233 | X250 [Qualify the method default for trials with external data](rows/X250/scope.md) | S4 EFA-067 docs queued | none | Check trial default. |
| 234 | X251 [Give workable advice for a missing adjustment](rows/X251/scope.md) | S3 EFA-068 fix queued | none | Trace missingness. |
| 235 | X252 [Name the invalid mapped assignment probability](rows/X252/scope.md) | S4 EFA-069 fix queued | none | Check level. |
| 236 | X253 [Name both columns in a duplicate panel key](rows/X253/scope.md) | S4 EFA-070 fix queued | none | Locate site-specific repeats. |
| 237 | X254 [Describe what a changed split-plan fingerprint establishes](rows/X254/scope.md) | S4 EFA-071 fix queued | none | Qualify row correspondence. |
| 238 | X255 [Reject an incompatible Riesz targeting group by name](rows/X255/scope.md) | S3 EFA-072 fix queued | none | Trace both paths. |
| 239 | X256 [Include exact-time results in the identified-effect return type](rows/X256/scope.md) | S4 EFA-073 fix queued | none | Check annotations. |
| 240 | X257 [Reconcile the quickstart symmetric coverage count](rows/X257/scope.md) | S4 EFA-074 docs queued | none | Check the interval and draws. |
| 241 | X258 [Refresh measurements for still-failing DR-TMLE properties](rows/X258/scope.md) | S3 EFA-075 fix queued | none | Check D01–D03 decisions. |
| 242 | X259 [Remove obsolete current limits after study decisions retire](rows/X259/scope.md) | S3 EFA-076 fix queued | none | Check D03, D09, C02.greedy and C10.in_sample. |
| 243 | X260 [Align five method narratives with current tables](rows/X260/scope.md) | S3 EFA-077 docs queued | none | Check manual prose. |
| 244 | X261 [Correct the foldwise pilot citation](rows/X261/scope.md) | S4 EFA-078 docs queued | none | Separate pilot and ladder. |
| 245 | X262 [Reconcile the longitudinal placebo rejection count](rows/X262/scope.md) | S3 EFA-079 docs queued | none | Check LJ1 size. |
| 246 | X263 [Explain when a different classifier can receive a placebo verdict](rows/X263/scope.md) | S3 EFA-080 docs queued | none | Trace eligibility. |
| 247 | X264 [Withhold uncalibrated density placebo verdicts](rows/X264/scope.md) | S1 EFA-081 fix queued | none | Trace both band rows. |
| 248 | X265 [Describe dependence in banded placebo reports](rows/X265/scope.md) | S3 EFA-082 fix queued | none | Trace dose labels. |
| 249 | X266 [Identify the learners in the cumulative-bound study](rows/X266/scope.md) | S3 EFA-083 docs queued | none | Check all four learners. |
| 250 | X267 [Label custom contrasts accurately on forests](rows/X267/scope.md) | S3 EFA-084 fix queued | none | Compare three contrasts. |
| 251 | X268 [Specify the common null for log-contrast tests](rows/X268/scope.md) | S4 EFA-085 docs queued | none | Check both defaults. |
| 252 | X269 [Describe the target of transformed trial intervals](rows/X269/scope.md) | S3 EFA-086 fix queued | none | Trace the doubled effect. |
| 253 | X270 [Export longitudinal simultaneous limits](rows/X270/scope.md) | S3 EFA-087 fix queued | none | Compare table exports. |
| 254 | X271 [Limit point contrast support to measured questions](rows/X271/scope.md) | S1 EFA-088 fix queued | none | Trace derived support. |
| 255 | X272 [Keep point band status beside exported bounds](rows/X272/scope.md) | S3 EFA-089 fix queued | none | Compare support fields. |
| 256 | X273 [Match derivative C-TMLE support to each target](rows/X273/scope.md) | S1 EFA-090 fix queued | none | Trace C10 selection. |
| 257 | X274 [Check arm evidence for fold-targeted CV-TMLE](rows/X274/scope.md) | S1 EFA-091 fix queued | none | Compare T04 targets. |
| 258 | X275 [Identify the arm-mean evidence for few clusters](rows/X275/scope.md) | S3 EFA-092 fix queued | none | Verify T11 citations. |
| 259 | X276 [Match survival guard evidence to the fitted engine](rows/X276/scope.md) | S1 EFA-093 fix queued | none | Check hazard guards. |
| 260 | X277 [Exclude incompatible designs in available_methods](rows/X277/scope.md) | S3 EFA-094 fix queued | none | Trace fixed doses. |
| 261 | X278 [List required settings for feasible methods](rows/X278/scope.md) | S3 EFA-095 fix queued | none | Compare only with default plans. |
| 262 | X279 [Qualify the clustered C-TMLE refusal](rows/X279/scope.md) | S3 EFA-096 fix queued | none | Trace the strategy guard. |
| 263 | X280 [Use the identified effect in the refusal guide](rows/X280/scope.md) | S4 EFA-097 docs queued | none | Locate the public receiver. |
| 264 | X281 [Correct missingness tilt interval guidance](rows/X281/scope.md) | S3 EFA-098 docs queued | none | Compare the API text with the targeted path. |
| 265 | X282 [Carry tilt interval status into exports](rows/X282/scope.md) | S3 EFA-099 fix queued | none | Trace the reading into each exported row. |
| 266 | X283 [Describe noise added at each visit](rows/X283/scope.md) | S4 EFA-100 fix queued | none | Check both longitudinal noise settings. |
| 267 | X284 [Explain clustered survival evidence and degrees of freedom](rows/X284/scope.md) | S3 EFA-101 fix queued | none | Compare the X54 reason with the measured arm. |
| 268 | X285 [Correct the two clustered evidence captions](rows/X285/scope.md) | S3 EFA-102 docs queued | none | Trace the shared template. |
| 269 | X286 [Limit missingness tilt validation to measured shifts](rows/X286/scope.md) | S1 EFA-103 fix queued | none | Inspect signed gamma and level. |
| 270 | X287 [Check the target of percentile bootstrap support](rows/X287/scope.md) | S1 EFA-104 fix queued | none | Audit T01.binary at 200 draws. |
| 271 | X288 [Bind simultaneous support to the scored target set](rows/X288/scope.md) | S1 EFA-105 fix queued | none | Compare the seven and ten members. |
| 272 | X289 [Identify the variance behind the historical clustered SE range](rows/X289/scope.md) | S3 EFA-106 docs queued | none | Check the X151-F6 variance. |
| 273 | X290 [Address supported dose interval undercoverage](rows/X290/scope.md) | S1 EFA-107 fix queued | none | Reconcile the near-floor points. |
| 274 | X291 [Summarize warnings from learner-check refits](rows/X291/scope.md) | S3 EFA-108 fix queued | none | Trace the shared refitter. |
| 275 | X292 [Describe trial penalty path lengths](rows/X292/scope.md) | S3 EFA-109 fix queued | none | Trace the final grid. |
| 276 | X293 [Scope ranking memory notes](rows/X293/scope.md) | S4 EFA-110 fix queued | none | Trace inherited notes. |
| 277 | X294 [Match dose memory advice to the failing phase](rows/X294/scope.md) | S3 EFA-111 fix queued | none | Trace the density term. |
| 278 | X295 [Include fixed fold-worker memory in both formulas](rows/X295/scope.md) | S3 EFA-112 docs queued | none | Check the IPSI intercept. |
| 279 | X296 [Avoid unused Riesz fold histories](rows/X296/scope.md) | S2 EFA-113 fix queued | none | Trace knot ownership. |
| 280 | X297 [Qualify exact Riesz solve counts](rows/X297/scope.md) | S3 EFA-114 fix queued | none | Trace skipped penalties. |
| 281 | X298 [Budget for projection width](rows/X298/scope.md) | S3 EFA-115 fix queued | none | Trace term counts. |
| 282 | X299 [Scan intercepts once per Wald test](rows/X299/scope.md) | S2 EFA-116 fix queued | none | Trace tuple reads. |
| 283 | X300 [Explain a Fay pattern mismatch](rows/X300/scope.md) | S3 EFA-117 fix queued | none | Trace the refusal. |
| 284 | X301 [Verify Riesz sieve growth](rows/X301/scope.md) | S3 EFA-118 fix queued | none | Compare schedules. |
| 285 | X302 [Explain missing Riesz arm counts](rows/X302/scope.md) | S3 EFA-119 fix queued | none | Trace the reason. |
| 286 | X303 [Name invalid survival baselines](rows/X303/scope.md) | S3 EFA-120 fix queued | none | Trace direct input. |
| 287 | X304 [Distinguish gamma values in summaries](rows/X304/scope.md) | S3 EFA-121 fix queued | none | Compare boundary rows. |
| 288 | X305 [Show distinct support bounds](rows/X305/scope.md) | S4 EFA-122 fix queued | none | Check rounding. |
| 289 | X306 [Correct the LTMLE cost promise](rows/X306/scope.md) | S3 EFA-123 docs queued | none | Check pricing. |
| 290 | X307 [Qualify survival walk growth](rows/X307/scope.md) | S3 EFA-124 fix queued | none | Check tied times. |
| 291 | X308 [Explain CatBoost prediction threads](rows/X308/scope.md) | S3 EFA-125 docs queued | none | Trace prediction. |
| 292 | RELEASE-0.2.12 PyPI release | holds for X151 | release thread | see progress.md |
| 293 | X309 [Explain the BRR fold cap](rows/X309/scope.md) | S3 EFA-126 fix queued | none | Trace the cap. |
| 294 | X310 [Audit two-fold single-split coverage](rows/X310/scope.md) | X165-F10b D7 audit; plan rev 5 reviewed clean; pilot complete and read, `rows/X310/pilot/results/`; plan rev 8 reviewed | thread "Pilot two-fold coverage check" | Implementation: study declaration, design test and fold-count key axis on `claude/x310-two-fold`. |
| 296 | X311 [Label the band of a targeting curve](rows/X311/scope.md) | S3, found by X270 plan review; free | none | Decide the rule for the band's label. |
| 296 | X311 [Name text time, event and score columns](rows/X311/scope.md) | S4 fix queued, found in batch D | none | Read `column_array` and what each cast accepts. |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 82 | X2 R `survey` 4.5 comparator of the replicate variance arithmetic, `replicate-weight-tmle` (S1) and `replicate-weight-ltmle` (S2) | driver not written | X2 plan rev 6.1, S1 and S2 "Comparator" | small (variance arithmetic only) | next free thread | needs driver, checked 2026-12-22 |
| 83 | X5 R `medshift` comparator for `mediation-incremental` | driver not written (placeholder reference on main) | X5 plan rev 9.0 | to size | next free thread | needs driver, checked 2026-12-22 |

Items 82 and 83 are R comparator runs left by rows X2 and X5, which closed on Python evidence
(2026-12-09); each needs its driver written first (plans at the archived row files, `archive/INDEX.md`).

## IDs

Next free: **X312**, **F44**, **Fix-22**, queue **84**, row order **297**. Take the next one and bump
this line in the same plans PR.

## Log

Newest last. One dated line per claim, decision, merge or close of an open row; lines of closed rows move to the archive, and open rows' lines older than five days move there when TRACKER nears its byte budget.


- 2026-12-19: Queued X187–X247 (170–230) for EFA-003–013 and EFA-015–064. No study launched. X193 retained trial figures and attribution. X221 extended to both weighted hazard routes. X237 gained independently recounted 25-variable confirmation.
- 2026-12-19: Added independently verified sparse SNMM evidence with correctly specified nuisance means to X231. No change in priority or row count.
- 2026-12-20: Queued X248–X280 (231–263) for EFA-065–097. X221 now includes G32.
- 2026-12-20: Queued X281–X308 (264–291) for EFA-098–125 (lines merged for the byte budget). X221 covers four survival rows; X216 covers learned density (EFA-033).
- 2026-12-20: Queued X309 (293) for EFA-126.
- 2026-12-21: X199 2066 complete, review clear.
- 2026-12-21: X199 suite queued.
- 2026-12-21: X207 claimed.
- 2026-12-21: X207 Reproduced both labels.
- 2026-12-21: X207 Plan review requires revision.
- 2026-12-21: X207 Revised plan.
- 2026-12-21: X207 Plan review clean.
- 2026-12-21: X207 Pinned failures.
- 2026-12-21: X207 Core checks passed.
- 2026-12-21: X207 Evidence review clean.
- 2026-12-21: X207 Implementation review clean.
- 2026-12-21: X207 Queued behind X199.
- 2026-12-21: X310 opened from X165-F10b D7.
- 2026-12-21: X199 Fast suite started.
- 2026-12-21: X216 claimed.
- 2026-12-21: X216 Plan.
- 2026-12-21: X216 B1.
- 2026-12-21: X216 Plan rev 2 adopts B1.
- 2026-12-21: X216 Rev 2 cleared.
- 2026-12-21: X216 17 red.
- 2026-12-21: X216 151 passed.
- 2026-12-21: X216 Review fixed, fast suite queued.
- 2026-12-21: X216 Integration green.
- 2026-12-21: X207 Fast suite started.
- 2026-12-21: X199 Windows source readers fixed.
- 2026-12-22: X216 isolated the queued suite temporary path.
- 2026-12-21: X199 PR #1239.
- 2026-12-22: X228 and X229 claimed by one thread.
- 2026-12-22: X200 claimed.
- 2026-12-22: X217 claimed.
- 2026-12-22: X217 Rev 2 cleared.
- 2026-12-22: X217 Reviews clear. Local tests queued.
- 2026-12-22: X218 claimed.
- 2026-12-22: Batch D (X196, X197, X247, X251, X252, X253, X300, X303) implemented; PR #1241 open. X311 filed for the sibling casts.
