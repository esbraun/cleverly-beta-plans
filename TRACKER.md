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
| 1 | X147 study API and data, X148 results and saved artifacts, X149 inference, X150 point TMLE, X163 LTMLE, X168 discrete survival, X172 refutation (row-set and noise), X182 catalog and label cross-check |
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
| 1b | X151-F1, F5, F6 | blockers: short `supported` CIs (`findings/X151-F*`), X151; F2 fixed (#1012) | merged | none |
| 1c | X182-F5 | blocker: a fixed `g_bounds` narrower than the studied bound and `"auto"` (e.g. 0.3) reads `supported`; the truncation remainder is outside the interval ([finding](external-review/library-audit-2026-12-06/findings/X182-F5.md)). Owner: X182 thread, cleverly-tmle #1010 | merged with label witnesses and a mutation control | none |
| 9b | X182-F7 | major: a `nuisance_bound` above the studied 0.01 reads `supported` on missing-outcome, missing-treatment and intermediate fits ([finding](external-review/library-audit-2026-12-06/findings/X182-F7.md)). Owner: X182 | merged, tests | X182-F5 |
| 2 | X163-F4 | LTMLE: a structural positivity violation (non-followers with g near 0) gives a `supported` estimate and no warning; point warns ([finding](external-review/library-audit-2026-12-06/findings/X163-F4.md)). Owner: X163 thread | a node-level check over every at-risk unit warns and reports, with a regression test and a deliberate-mutation witness, merged | none |
| 3 | X163-F1 | Longitudinal containers crash on string and categorical covariates (integer-category `Categorical` silently read as codes); point one-hot encodes ([finding](external-review/library-audit-2026-12-06/findings/X163-F1.md)). Owner: X163 thread | encoded as the point family does, wide and long panel, with tests, merged | none |
| 3b | X168-F4 | hazard survival fits: X163-F4's follower-only positivity reading ([finding](external-review/library-audit-2026-12-06/findings/X168-F4.md)). Owner: X168 | hazard check over at-risk units, witness, merged | X163-F4 |
| 3c | X151-F12 | blocker: weighted two-phase reads `supported`, no evidence; X182, #1023 | merged | none |
| 1d | X158-F1 | blocker: a stratified in-sample continuous-dose identity MSM reads `supported` (row `T16.dose_identity`) while its registered slope cells cover 0.83 to 0.86 with SE ratio 0.69 to 0.75 ([finding](external-review/library-audit-2026-12-06/findings/X158-F1.md)). Owner: X158 thread (hot file `_support_rows.py`: X182) | label fix merged with a witness; no `supported` interval until X158-F2 and a calibration cell | none |
| 9c | X158-F2 | major: the continuous-dose MSM plug-in is a trapezoid sum while its clever covariate targets the integral; estimates spread about twice the reported SE and are not doubly robust ([finding](external-review/library-audit-2026-12-06/findings/X158-F2.md)). Owner: X158 | plan, review, fix with a calibration study, merged | X158-F1 |
| 1e | X156-F8 | blocker: `Scale`, `Piecewise` and declared `ModifiedPolicy` read `supported` on T-point-shift-learned-density (and T21), whose evidence covers only additive shifts ([finding](external-review/library-audit-2026-12-06/findings/X156-F8.md)). Owner: X182 | per-row policy-form record and a group-A condition merged, with a witness | none |
| 2b | X156-F6 | major: a classifier outcome learner on a few-valued continuous outcome is read through `predict()` (class labels); with a wrong ratio the estimate is about 9 SE off and reads experimental ([finding](external-review/library-audit-2026-12-06/findings/X156-F6.md)). Owner: X150 (branch `claude/x150-classifier-outcome`) | refusal before any learner, merged with tests | none |
| 4b | X156-F1 | major: a one-policy `ModifiedTreatmentPolicyEffect` (and X157-F1's one-tilt `IncrementalEffect`) runs every fit and returns no estimate, then `summary()` raises ([finding](external-review/library-audit-2026-12-06/findings/X156-F1.md)). Owner: X156 | cleverly-tmle #1034 merged | none |
| 1h | X159-F1 | blocker: the EP learner's `supported` label ignores the outcome type its studies measured ([finding](external-review/library-audit-2026-12-06/findings/X159-F1.md)). Owner: X159 thread, cleverly-tmle #1027 | merged with label witnesses; the outcome types return to `supported` only through the `ep-outcome-types` study (thread "Build EP outcome-type study (X159)") | X182-F5 (#1010) |
| 1f | X159-F3 | blocker: any declared EP schedule reads `supported`, a constant or zero one included ([finding](external-review/library-audit-2026-12-06/findings/X159-F3.md)). Owner: X159 thread | size below 1 refused, only the measured schedule reads `supported`, witnesses, merged | X159-F1 |
| 1g | X159-F4 | blocker: a modifier named like a generated term (`a:b`) silently drops a projection coefficient, and on a binary outcome the survivor reads `supported` ([finding](external-review/library-audit-2026-12-06/findings/X159-F4.md)). Owner: X159, minors PR #1036 | duplicate term names refused before any learner, merged | none |
| 9e | X159-F5 | major: a projection on `interactions(..., order=2)` of 30 modifiers peaks at 4.47 GB at R0 (about 9 copies of its 466-term basis); 70 modifiers passes 14 GB and is killed ([finding](external-review/library-audit-2026-12-06/findings/X159-F5.md)). Owner: X141 (wide dictionaries) | R0 peak under 3 GB, or under 8 basis copies, at 30 and 70 modifiers, merged | none |
| 9f | X159-F6 | major: a repeated projection whose SE is withheld (DR-TMLE, estimated mechanism, `repeats=2`) raises on `to_frame()` and `summary()` ([finding](external-review/library-audit-2026-12-06/findings/X159-F6.md)). Owner: X159, minors PR #1036 | the frame and summary report the fit, merged | none |
| 4 | X147-F2 | major: C-TMLE listed for RR, OR and EY crashes at its default `selection_estimand` (`findings/X147-F2.md`) | fix merged (same thread as X147-F1) | none |
| 5 | X151-F11 | major: `keep_learners` crashes designs, X151; fixed (#1024) | tests, merged | none |
| 6 | X146-F9 | major, X166 (X146-F1-3, F8 merged) | merged, tests | none |
| 7 | X172-F2 | major: case-control placebo keeps the A-Y link ([finding](external-review/library-audit-2026-12-06/findings/X172-F2.md)). Owner: X172 thread | fix with exact-law witness merged | none |
| 8 | X172-F1 | major: continuous NCO crashes a classifier fit (`findings/X172-F1.md`). Owner: X172 | refusal and control learner merged | none |
| 9b | X150-F8 | major: `n_jobs=4` peaks at 10.5 designs above input at R1 (`findings/X150-F8.md`). Owner: X136 | X136 fix merged | none |
| 9d | X168-F5 | major: survival fits hold 13-15 designs, pooled 7-10 GB at R0 (`findings/X168-F5.md`). Owner: X137 | X137 part 1 merged with residuals (a), (b), (c) recorded in X168-F5's disposition; F5 closes when part 2 settles (a) and (c) and the cross-fitted pooled 1M cell meets the amended line (b) | none |
| 9e | X163-F9 | major: LTMLE at R1 with CatBoost holds 8.3 designs above the input (5.8 the library's history copies); `n_jobs=4` holds 21.8 ([finding](external-review/library-audit-2026-12-06/findings/X163-F9.md)). Owner: X137 (serial), X136 (`n_jobs`, with X150-F8) | X137 history fix and X136 `n_jobs` fix merged; R1 and R1 jobs4 rerun under the lines | X150-F8 |
| 9f | X163-F10 | major: LTMLE with its default learners does not finish in 5 h at 100k x 100, and nothing states the cost before the fit ([finding](external-review/library-audit-2026-12-06/findings/X163-F10.md)). Owner: X138 | cost statement before the fit naming a cheaper option (or a cheaper validated default), longitudinal guide cost note, merged | none |
| 10 | X172-F10 | major: NCO in the adjustment set prints a rounding-error z (`findings/X172-F10.md`). Owner: X172 | refusal merged | none |
| 10b | X172-F11 | major: a refute checkpoint keys a frame or series argument by its repr, so a resume can load another request's draws (`findings/X172-F11.md`). Owner: X172 | value-digest key merged with a regression test | none |
| 11 | X148-F7 | major: clustered fold-evaluated `covariance()`/`contrast()` disagree with the reported variance (`findings/X148-F7.md`). Owner: X148 | #1025 merged | none |
| 11b | X181-F4 | major: `balance()` on a fit over time takes 162 s and +3.4 GB at R0, all in `covariate_balance` over time (`findings/X181-F4.md`). Owner: X143 (scope chokepoint); X177 owns the module | X143's exact balance-over-time fix merged, R0 cell under 30 s and 1 GB | none |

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
| 43 | X94 part D: opt-in improved Deep LTMLE joint fit (full-path targets, seed ensemble, stacked initial) and study S-d `deep-ltmle-stack` | Resumed 2026-12-06. S-d primary DONE and read: registers with a conservative SE (risk_always) and a 0.22 SD learner-remainder bias limit on ate_t5 (`rows/X94/sd-primary-reading.md`); artifacts on cleverly-tmle `claude/project-thread-icanou` 04b9844fd6 | cloud thread "Fix joint learner interval width" | registration built on `claude/project-thread-icanou` (owners, page, G68), under review; then the cleverly-tmle PR. Handoff `rows/X94/progress.md` |
| 58 | X6 Continuous-time survival and competing risks: what X91 part G left open (roadmap X6 (a) to (f)) | plan `rows/X6/plan.md`; progress `rows/X6/progress.md` (copied 2026-11-28 from plans branch `claude/project-thread-jceyf4`). Merged: C (#664), assessment (#657), A (#723), B (#725), D (#730, bootstrap, every kind experimental), jump bound (#732), bootstrap declaration (#744), band-less bootstrap speedup (#746), in-sample supported from 1,000 units (#751), bootstrap registration (#891, in-sample record 12/12 gated rows pass; harness `account_failures` fix and recount), bootstrap lesson (#897), cross-fitted bootstrap record (#966, reported), E1 and E2 continuous-time longitudinal TMLE with its study (#863, #871, #872; the one lost E2 fit accepted by exception, Eric 11-26). F `concrete` phase (#967; item 64 record, all three gated readings pass). Open: (a2) corrected first-quartile interval, plan `rows/X6/plan-a2.md` rev 7; declared run done 12-03 (f3b7e3cd): no-ship (no first-quartile gain over shipped), all gates pass; no-ship applied and record registered, PR A2 #987 merged 12-03 | cloud thread "Continue X6 part (a2)" (h3vi15); earlier "Add continuous-time survival and competing risks"; bootstrap registration: cloud thread "Register X6 bootstrap results" | none for (a2) until a derived candidate exists; idle branches claude/x6-a2-run, -pilot, -shard-1..4 go to hygiene |
| 63b | X11 (b2)(2), the other compositions of roadmap part (b2): survival or repeated outcomes, non-binary nodes, msm=, SDR/IPSI, another regimen beside it, repeats, n_folds=1, weights, id=, Markov order, one-step, a selector as node-1 regression, the optimal-rule value at more than two nodes | blocked on a source audit; split from row 63 on 2026-11-30 | none | the source audit |
| 96 | X126 Informative visit processes (self-censoring) and pooled longitudinal curves: parked, not scheduled and not a roadmap item (Eric, 2026-11-25) | parked; pick-up notes `rows/X126/scope.md`, full detail in `rows/X126/sources.md` and `sources-2.md` | none | do not claim without a new decision from Eric |
| 104 | X2 Replicate-weight designs | claimed 2026-11-29; roadmap X2. Sources `rows/X2/sources.md`, `sources-local.md` (plans #979). Plan rev 6.1 `rows/X2/plan.md` (reviews `plan-review*.md`, loop ended; X129 learner policy applied): `ReplicateDesign` (BRR, Fay, JK1, JKn, bootstrap, other), linearized replicate variance by default, opt-in GLM refit (`replicate_refit_plugin`); two PRs. PR 1 code on cleverly-tmle `claude/project-thread-xe2yph` (implementation reviews `impl-review*.md`, loop ended). S1 `replicate-weight-tmle` declared (`rows/X2/s1-declaration.md`; 2 shards, about 111 CPU-h with margin; design reviews `design-review*.md`, review 6 queue as is); pilot read clean (`rows/X2/s1-pilot-reading.md`); S1 run, read and registered (`rows/X2/s1-reading.md`: 54/54 gated green, floor stays 15, 12 rows `T59`; post-run review `post-run-review.md` remediated). Progress `rows/X2/progress.md` | cloud thread "Deliver X2 roadmap row" | PR 1 merged (cleverly-tmle #951, 11-30); PR 2 merged (cleverly-tmle #979, 12-02: LTMLE, SDR, IPSI and binned-survival replicate variances; S2 `replicate-weight-ltmle` registered, rows `G67`). Python studies done; open only for the R comparators (non-blocking, local queue). Idle branches to prune: tmle `claude/project-thread-fx9gox-s2-run`, `-s2-run-ckpt`, `-s2-pilot` |
| 105 | X5 Natural and interventional mediation effects | claimed 2026-11-29; roadmap X5 (Díaz et al. 2021, `medoutcon`; Hejazi et al. 2023 IPSI, `medshift`). Plan rev 9.0 `rows/X5/plan.md`; PR 1 cleverly-tmle #948 merged 2026-11-30; PR 2 (IPSI) #983 merged 2026-12-03 (475340fe), studies `mediation-incremental` and `mediation-incremental-slow-g` registered (all gated rows pass). Progress `rows/X5/progress.md` | idle; open: the R `medoutcon` and `medshift` comparator runs (local, non-blocking) and the remaining compositions in roadmap X5 | queue the comparator runs on the local RC queue when capacity is free; X132 Part C's `mediation` is unblocked |
| 109 | X54 Few-cluster intervals: part (l), cells for the other estimates below the default floors | claimed 2026-11-29 after parts (j) and (k) closed (cleverly-tmle #921, plans #1077); roadmap X54 part (l): ATT, ATC, `rr`/`or`, a second `LTMLE` contrast, dynamic regime mean, survival and competing-risk curves, working-model coefficients, other panel designs. Plan `rows/X54/plan.md` (studies S-l1 `few-cluster-point-estimands`, S-l2 `few-cluster-longitudinal-designs`, S-l3 `few-cluster-longitudinal-msm`; three PRs). Progress `rows/X54/progress.md` | cloud thread "Measure few-cluster floors for other estimates" | PR 0 merged (#942); confirmation not confirmed (`diag/l-confirm/`). PR 1 merged (cleverly-tmle #949). S-l1 merged (cleverly-tmle #1001, 2026-12-05): ATE floors 9/9/8/9, arm mean 15, `POINT_ESTIMAND_FLOORS` for 121 keys. Next: S-l2 and S-l3 (about 5,000 CPU-h together); PAUSED 2026-12-05 (usage). Eric asked for a shorter redesign first: notes in `rows/X54/study-shortening-l2-l3.md`. Hand-off notes are in progress.md, 2026-12-05 03:4x |
| 112 | X131 Survival nuisance calibration: censored PIT (D-calibration) of the fitted survival and censoring curves, global then local, then longitudinal and continuous-longitudinal forms; TMLE estimators only (Eric 2026-11-30); scope `rows/X131/scope.md` | in progress (thread "Resume X131 Parts B and C"); Part A done: censored PIT merged 2026-12-04 (cleverly-tmle #991, ee5d248d; study `survival-calibration-continuous`, all gates pass), engine underflow fixes #986 and #989, bootstrap underflow screen and rerun of the 52 flagged bootstrap fits #1000 (db62f9e7; no verdict moved); plan `rows/X131/plan.md`, rerun plan `rows/X131/plan-bootstrap-rerun.md`; progress `rows/X131/progress.md` | #981, #986, #989, #991, #1000 | Parts B and C resumed 2026-12-06 (thread "Resume X131 Parts B and C"); Part B plan `rows/X131/plan-B.md` rev 1, plan review next; then Part C plan |
| 113 | X132 Inverse-weight calibration and tested balance: binned inverse-weight identity and intervals on the balance tables, per mechanism and node; TMLE estimators only (Eric 2026-11-30); scope `rows/X132/scope.md` | Part A (`point`) merged 2026-12-04 (cleverly-tmle #998, 73047960; study `inverse-weight-calibration`, 19 gated cells pass). Parts B (`plan-B.md` rev B4, longitudinal and blip) and C (`plan-C.md` rev C4, remaining families and designs) planned and reviewed, final for implementation (Eric chose to plan them, 2026-12-04); progress and handoff `rows/X132/progress.md` | none (Eric chose separate families, 2026-12-04) | Part B merged 2026-12-05 (cleverly-tmle #1003, 7fec4e78; study `inverse-weight-calibration-longitudinal`, 106 gated cells pass); Part C families code in progress on the row branch (2.1 to 2.5, 2.7), paused at Eric's usage pause 2026-12-05; next: targeted tests, docs, review, P0-C
| 114 | X133 Falsification test of rate double robustness (Liu, Mukherjee and Robins HOIF test) for cross-fitted point TMLE fits (TMLE estimators only, Eric 2026-11-30); pilot and derivation gates; scope `rows/X133/scope.md` | split approved by Eric 2026-12-02; claimed and queued (features rank 19d, after X132); split reviewed; progress `rows/X133/progress.md` | none (queued) | when a thread is free: read Liu, Mukherjee and Robins (arXiv 1904.04276) first-hand via the local research thread, then run gate 1 (the pilot) |
| 117 | X136 Covariate-matrix copies, memory preflight and saved size on point-treatment routes at 1M rows x hundreds of features (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); planning (thread "Cut memory of parallel nuisance fits (X136)"); Part A (X150-F8) plan rev 1 | none | plan review; Part A PR; then Parts B (copies) and C (saved size, Eric's call) |
| 118 | X137 Longitudinal history designs and pooled stacks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X137/scope.md`. Part 1 (X168-F5, survival fit memory) claimed 2026-12-07 by thread "Cut survival fit memory (X137)": plan `rows/X137/plan-survival-memory.md` rev 3 (review 2 remediated; audit README pooled 1M line amended); code on cleverly-tmle `claude/project-thread-4ejr6p` @ 85d53b9a (bit-identical; R0 pooled peak 7.11 to 1.79 GB and 9.82 to 1.61 GB); shadow run and implementation review done (`implementation-review-1.md`, remediated) | none | before/after ladders, then the PR; guard term with X168-F6 (`claude/project-thread-xf4rn5`). Later parts: part 2, per-node result records and the walk's flat n x T set (the whole node-wise peak after part 1: about 11 designs at R0), and row-blocked single-fold pooled prediction (F5 residuals (a) and (c)); LTMLE histories at R = 8, sequential baselines, g-formula, panel ingestion, Deep LTMLE |
| 119 | X138 Built-in learner kernels and default-stack cost at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X138/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X146) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 121 | X140 Collaborative covariate searches (C-TMLE, survival C-TMLE) at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X140/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X153, X169) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 122 | X141 Wide dictionaries: adaptive TMLE, Riesz representer, blip projection (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X141/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X154, X155, X159, X165) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 123 | X142 Continuous-treatment densities and density checks at wide p (scaling review 2026-12-03) | priority (Eric 2026-12-03; rank in "Scaling at wide p"); scope `rows/X142/scope.md` from the 2026-12-03 scaling review; assessment and comparison plan not started | none | take the audit's 100k x 100 evidence (`audit-evidence-<ID>.md` from X156, X158, X166, X179) per chokepoint, or start at once with the X145 harness; then confirm at 1M x 500 and write the comparison plan (audit plan section 7) |
| 124 | X143 Sensitivity, balance and refutation at wide p (scaling review 2026-12-03) | in progress (thread "Cut sensitivity analysis memory (X143)", claimed 2026-12-07); first part: audit fixes X175-F2 (blocker: benchmark-covariate separation LP, 14 GB at 100k x 100) and X176-F2 (major: continuous `marginal_bounds` quantile LP n^1.9); plan `rows/X143/plan.md` next; other chokepoints from the scope and audit evidence follow | thread "Cut sensitivity analysis memory (X143)" | write the part-1 comparison plan (exact fixes: row-generation separation LP, covariate-independent calibration hoisted, dual-form quantile LP), plan review, implement |
| 125 | X144 Opt-in double cross-fitting for point TMLE: each nuisance on its own split, targeting on a third, roles rotated; other routes refuse; scope `rows/X144/scope.md` | queued: Eric approved 2026-12-04 (decision card in thread "Assess paper for nuisance handling") to start after the no-new-rows pause lifts | none | when rows reopen: read McClean et al. (arXiv 2403.15175) and Newey and Robins (arXiv 1801.09138) first-hand via the local research thread, then the plan |
| 128 | X147 Study API and data ingestion (adversarial audit, wave 1) | fixing (thread "Audit Study API and data ingestion"); C1-C3, C6, C7 done; F1-F3 fixed (#1007, #1004); minors F4-F12 merged (#1013); F13 open | none | F13 PR; read C4/C5 when the X145 fuzzer lands |
| 129 | X148 Result surfaces, summaries and saved artifacts (adversarial audit, wave 1) | fixing; F1-F11 in `rows/X148/progress.md`; minors merged (#1015); F7 PR #1025 | none | merge #1025; X148-F11; C5 |
| 130 | X149 Inference plumbing (adversarial audit, wave 1) | fixes merged (thread "Audit inference plumbing"): F1 (cleverly-tmle #1005); F2-F4, X163-F3, X159-F2 (#1017); C6 scale passed | X145 fuzzer, cross-check | C4 fuzzer and C5 cross-check readings |
| 131 | X150 Point TMLE: core targets and targeting options (adversarial audit, wave 1) | fixing ("Audit point TMLE core targets"); F1-F7 minor/nit, F8 major (fix table); C6 done | X182 (F6) | minors PR (F1-F4, F7) |
| 132 | X151 Point sampling designs (wave 3) | fixing | X151 | F1 D2 ran; selection waits on Eric |
| 133 | X152 Point estimand extensions (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X152/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 134 | X153 Collaborative TMLE and DR-TMLE (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X153/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 135 | X154 Adaptive TMLE with external data, and adaptive IPTW (adversarial audit, wave 3) | audit (thread "Audit adaptive TMLE (X154)"), claimed 2026-12-07; scope `rows/X154/scope.md`; first: X176-reported atmle on incremental_mean runs instead of refusing (bug) | none | file and fix the atmle refusal bug; promises.md (C1), then probes at the pinned main commit |
| 136 | X155 Riesz-representer TMLE, point and longitudinal (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X155/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 137 | X156 Continuous modified treatment policies and densities (adversarial audit, wave 2) | audit done (thread "Audit learners, then shift policies (X156)"): C1-C7 at 4e57880a, findings review 1; F1 major (fixed in cleverly-tmle #1034 with F2-F4 and X157-F1), F6 major (X150), F8 blocker (X182), F7 minor (X182, X147), F5 nit; scale evidence to X142 | none | merge #1034; close the row when it merges |
| 138 | X157 Incremental and known stochastic interventions (adversarial audit, wave 3) | audit (thread "Audit incremental interventions (X157)"), claimed 2026-12-07; scope `rows/X157/scope.md`; findings F1-F5 filed (F1-F3 major) | none | promises.md (C1), then probes at main 4e57880a |
| 139 | X158 Dose-response curve and MSM projections (adversarial audit, wave 2) | audit (thread "Audit dose-response curves (X158)"): C1 promises, probes p01-p10 at 4e57880a; F1 blocker and F2 major filed (fix table) | none | fix F1 (label); scale cells; coverage.md; findings review |
| 140 | X159 Conditional effects and the EP learner (adversarial audit, wave 2) | audit (thread "Audit conditional effects and EP learner (X159)"): coverage C1-C7 with verdicts after two findings reviews; F1 blocker fixed in cleverly-tmle #1027 (merged); F2 minor in X149's #1017; F3 blocker fixed in #1040 (merged); F4 blocker, F6 major and minors fixed in #1036 (merged); F5 major (interactions memory) routed to X141; EP outcome-types study piloting (thread "Build EP outcome-type study (X159)") | none | CatBoost scale cells; EP outcome-types (A)+(B) runners (running), then registration and label flip |
| 141 | X160 Targeting curves, external scores and exposure ranking (adversarial audit, wave 3) | approved 2026-12-06; scope `rows/X160/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 142 | X161 Learned and optimal treatment rules (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X161/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 143 | X162 Mediation (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X162/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 144 | X163 LTMLE: end of study, regimes, MSMs and panel ingestion (adversarial audit, wave 1) | fixing (thread "Audit LTMLE regimes, MSMs and panels"); findings X163-F1 to F10; F1 (cleverly-tmle #1014), F4 with F6 and F7 (#1009), F2 and F5 (#1020) merged; F3 to X149; F8 fix on code branch claude/x163-f8 (reviewed; PR after X150's #1042); scale C6 read ([evidence](rows/X137/audit-evidence-X163.md)): L0 and CatBoost time pass, F9 (memory, X137/X136) and F10 (default unusable, X138) filed | none | open and merge the F8 PR, then close the row (F9, F10 stay with their scaling owners) |
| 145 | X164 SDR and repeated outcomes (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X164/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 146 | X165 Learned regimens, separable effects, blip projections and the SNMM (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X165/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 147 | X166 Non-TMLE auxiliaries (adversarial audit, wave 5) | approved 2026-12-06; scope `rows/X166/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 148 | X167 Deep LTMLE and the torch layer (adversarial audit, wave 5) | approved 2026-12-06; scope `rows/X167/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 149 | X168 Discrete-time survival and competing risks (adversarial audit, wave 1) | audit (thread "Audit discrete-time survival and competing risks"): C1-C5, C7, T9 done at 7fec4e78; C6 L0 done; F6 fixed (#1021); F4, F5 major (fix table), F1, F2 minor, F3 nit | none | CatBoost cells with a runner; F4 after X163-F4; minors PR |
| 150 | X169 Survival C-TMLE, the risk-curve C-TMLE and SurvivalDRTMLE (adversarial audit, wave 5) | approved 2026-12-06; scope `rows/X169/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 151 | X170 Continuous-time survival and competing risks (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X170/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 152 | X171 Continuous-time longitudinal TMLE (adversarial audit, wave 5) | approved 2026-12-06; scope `rows/X171/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 153 | X172 Refutation: row-set and noise tests (adversarial audit, wave 1) | audit non-scale done, review 1 clean; F1, F2 major, F3-F9 minor | X145 (scale only) | fix F2, F1; scale cells after X145; minors PR |
| 154 | X173 Refutation: generated-outcome tests (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X173/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 155 | X174 Refutation: longitudinal and survival structural tests (adversarial audit, wave 5) | approved 2026-12-06; scope `rows/X174/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 156 | X175 Omitted-variable sensitivity and simulated confounding (adversarial audit, wave 2) | auditing (thread "Audit omitted-variable sensitivity (X175)"); scope `rows/X175/scope.md` | none | promises.md (C1), then probes and findings |
| 157 | X176 Sensitivity bounds (adversarial audit, wave 2) | auditing (thread "Audit sensitivity bounds (X176)", claimed 2026-12-07); scope `rows/X176/scope.md` | X176 thread | promises.md (C1), then probes |
| 158 | X177 Positivity, truncation and balance (adversarial audit, wave 2) | auditing (thread "Audit positivity, truncation and balance (X177)"); scope `rows/X177/scope.md` | none | promises.md, then probes |
| 159 | X178 Diagnostics core (adversarial audit, wave 2) | approved 2026-12-06; scope `rows/X178/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 160 | X179 Nuisance validation tools (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X179/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 162 | X181 Plots: diagnostic displays (adversarial audit, wave 2) | fixing (thread "Audit diagnostic plots (X181)"); audit filed, findings review clean: F1-F3, F5 minor (minors PR cleverly-tmle #1033), F4 major to X143 | none | merge #1033 on green CI, then close-row |
| 163 | X182 Catalog, support-label and docs cross-check (adversarial audit, wave 1) | approved 2026-12-06; scope `rows/X182/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 164 | X183 Shipped datasets and their truths (adversarial audit, wave 4) | approved 2026-12-06; scope `rows/X183/scope.md` | none | claim in wave order; read the plan, then promises.md |
| 165 | RELEASE-0.2.11 PyPI release once all audit work is finished (Eric, 2026-12-07) | planned, gate not met; `rows/RELEASE-0.2.11/plan.md` | cloud thread "Plan release after audit work" | keep the gate status current; cut when it holds |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |

Statuses were checked on the local machine on 2026-11-28 (read only). Every other local run since
2026-11-10 is already committed and pushed. Items 54 (band wave 2, installed #629) and 61
(`learned-rule-ep-declared`, registered #753) are done.

## IDs

Next free: **X184**, **F44**, **Fix-21**, queue **69**, row order **166**. Take the next one and bump
this line in the same plans PR.

## Log

Newest last. One dated line per event of an open row; lines of closed rows move to the archive, and open rows' lines older than five days move there when TRACKER nears its byte budget.


- 2026-12-03 04:2x: X132 picked up by thread "Deliver roadmap row X132" (nzzhpp); Part A plan rev 1 in progress.
- 2026-12-03 08:5x: X136 to X143 claimed (rows 117 to 124) by cloud thread "Review scalability to a million rows" for Eric's wide-feature (1M rows x hundreds of features) scaling review; Eric calls them priority. Detail follows in the next plans PR.
- 2026-12-03 09:xx: scaling review delivered (thread "Review scalability to a million rows"): findings, clean passes and area reports in `external-review/scaling-review-2026-12-03/`; X136 to X143 scoped (`rows/<ID>/scope.md`) and ranked S1 to S8 in the new priority section "Scaling at wide p"; unowned, ready for threads.
- 2026-12-03 13:xx: X132 Part A plan closed (rev 8), code and implementation reviews done; P0 pilot brief sent to a cloud runner.
- 2026-12-04 02:1x: X144 (opt-in double cross-fitting for point TMLE) opened as row 125 from the assessment of McGrath and Mukherjee (arXiv 2212.14857v4); Eric chose to queue it until the no-new-rows pause lifts.
- 2026-12-06 20:2x: X131 Parts B and C resumed after the pause lifted (thread "Resume X131 Parts B and C"); Part B plan rev 1.
- 2026-12-06 20:xx: adversarial library audit planned (thread "Plan adversarial library audit rows", Eric 19:59Z): IDs X145 to X183 and row order 126 to 164 reserved (plan rev 8 after reviews 1 to 8); plan in `external-review/library-audit-2026-12-06/`; rows join Open rows after Eric approves the roster.
- 2026-12-06 21:5x: Eric approved the audit roster ("Approve, audits first"); X145 to X183 open as rows 126 to 164 with `rows/<ID>/scope.md`; X136 to X143 next steps point at the audit's evidence.
- 2026-12-07 03:xx: X136 claimed; Part A (X150-F8) plan rev 1.
- 2026-12-07 04:4x: RELEASE-0.2.11 opened as row 165 (Eric 04:19Z); plan rev 2.
- 2026-12-07 09:3x: X159 claimed (thread "Audit conditional effects and EP learner (X159)").
- 2026-12-07 09:3x: X177 claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07 09:3x: X175 claimed by thread "Audit omitted-variable sensitivity (X175)"; audit started.
- 2026-12-07 09:3x: X158 claimed (thread "Audit dose-response curves (X158)").
- 2026-12-07 09:3x: X176 claimed (thread "Audit sensitivity bounds (X176)").
- 2026-12-07 10:4x: X158-F1 (blocker, T16.dose_identity label) and X158-F2 (major, continuous-dose MSM estimand) filed.
- 2026-12-07 10:1x: X143 claimed (thread "Cut sensitivity analysis memory (X143)"); first part fixes X175-F2 and X176-F2.
- 2026-12-07 10:5x: X159-F1 (blocker, EP label ignores outcome type) filed; fix cleverly-tmle #1027.
