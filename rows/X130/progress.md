# X130 progress

## Current state

Part A is done and registered (2026-12-01; see the last handoff entry). The history below is kept for Parts A3 to D.

Plan rev 8 (`plan.md`) folds three implementation amendments into sections 3 and 6 (the ladder
refused on the Part C and D families until those parts; the names exported from
`cleverly.validation` only; the ladder's checkpoint deferred to roadmap X130 (A2)) and redesigns the
Part A study from the tuning runs: law L1 with a propensity a pairwise logistic model represents,
P-ok's margin on its true readings, cell 1's P-ok rule on per-reading fidelity and confident false
fails, and a smoother P-slow propensity. Plan review 8 (amend then implement, 4 majors) is remediated in rev 9: P-ok's entry and cell 1's
fidelity rule rebuilt around the reading noise, a nominal-tool witness and mutation controls, cell 2
centred at P-ok's own SE ratio, L2's search stated. Plan reviews 9 and 10 are remediated in revs 10 and 11. Rev 11 decides from review 9's data that the subsample ladder gives no verdict (a reading), turns cell 2 into a readings cell, and fixes the L2 screen. Plan review 11 is clean (implement; 4 minors, 3 nits), remediated in rev 12. Rev 12 also records a pilot (project files `x130/scalar-subset-pilot.md`): the scalar point `subset` verdict rejects a valid in-scope GLM pipeline on L1 in 0.14 of data sets, so it becomes a reading (recommended to Eric, decision open). Implementation review 8 (1 major, 4 minors) is fixed in cleverly-tmle `7e76d221`. Rev 13 records the longitudinal pilot (SDR rejected 0.127 against 0.045), so the longitudinal subset rows are withdrawn too; the continuous-survival pilot is running. Rev 14 records the Part A study pilot (`x130/study-pilot/`): the plasmode understates P-mis's bias (0.24 to 0.58 SD read against 1.66 SD true) while still failing it, so cell 1 prints P-mis's and P-ins's mean readings beside their true values and the docs state the limit; the pilot's P-slow was misconfigured (k fixed at 5, small-k propensity). Plan review 12 (amend then implement: 3 majors) is remediated in rev 15: the agreement floor is stated as 30 of 30 and what a red P-mis cell means is fixed in advance, the scope sentence separates a confident fail from a reading not shown inside, and P-slow is corrected before tuning. A claim-level P-mis statement is put to Eric. Plan review 13 (amend then implement: 5 majors, with measurements of the corrected P-slow and the drift flag) is remediated in rev 16 and cleverly-tmle `337b2d89` (three-place band readings): a red P-mis cell follows the red-cell procedure, P-slow tunes on the flag count, cell 3 keeps P-ok and P-mis if P-slow does not qualify, and Eric is asked whether Part A merges with a published red cell and which SE condition P-slow meets. Plan review 14 (amend then implement: 2 majors) is remediated in rev 17 and cleverly-tmle `b876ece8`: the merge question becomes a claim rule (P-mis agreement's pooled lower bound at least 0.8; its stated source, a docs claim, did not exist, review 15), P-slow's entry has stated levels and its expected failure to qualify is recorded, the SE question is withdrawn as moot, and the drift check's flag-or-reading question goes to Eric now. Plan review 15 (amend then implement: 2 majors on the claim rule) is remediated in rev 18 and cleverly-tmle `274c4436` (licence-sentence witnesses): the claim rule becomes a separation rule on confident fails (P-mis above P-ok, pooled lower bound at least a level Eric sets, recommended 0.5) with a widened-interval mutation, and its provenance is stated plainly. Plan review 16 (amend then implement: 2 majors) is remediated in rev 19: control (c) replaces each interval with one containing its band so it fails with certainty, control (b) is printed only against separation, rev 18's undisclosed lowering of the level to 0.5 is stated and the declaration carries 0.8 with both power curves in the plan for Eric, and the tool-versus-study `Delta` comparison becomes a cell 3 rule. Plan review 17 (amend then implement: 1 major) is remediated in rev 20: that rule becomes one pooled slope test with a negated-tool mutation, the study's share scheme is pinned to `_TrainingShare`'s, and its refits join the budget. Review 17 judged the plan otherwise ready to implement. Plan review 18 is clean (implement; 1 minor, 1 nit), remediated in rev 21. Rev 22 records the continuous-survival subset pilot: 22 of 200 rejected (0.11, interval 0.070 to 0.162), consistent with the row's 0.080 to 0.095, so that verdict is kept. cleverly-tmle PR #950 (Part A tools) is open; phase 0 (direct simulations and the L2 screen) is briefed to two cloud runners (`x130/phase0/brief.md`).
cleverly-tmle branch `claude/project-thread-2q1eja`: Part A implemented through `0fc0cfe6` (ladder is a reading), study code (`tests/studies/_learner_assessment_laws.py`) uncommitted while tuning. Sources:
`sources.md` and `sources-local.md` (plans #1089).

## For the Part B, C and D plan revisions

From the survey (`survey.md` sec. 3 and 4.1) and its review (`split-review.md`), to be planned in
those revisions, not in the rev 5 body:

- **Local density check.** Part B replaces the global PIT uniformity test of sec. 2.5.2 by the local
  and global coverage tests of Zhao et al. (arXiv 2102.10473v6, Alg. 1 and 3; Thm. 1 shows a global
  PIT test passes a model equal to the true law given a covariate reduction). Part C carries it to
  continuous longitudinal nodes, and Part D to `dose_response` once that result keeps its data.
- **Part D gaps, plan or refuse with the reason:** ATMLE refit semantics (a refit selects its own
  working model, `adaptive-tmle.md:433`); `dose_response` storage (the result keeps no data,
  `dose-response.md:327`, and reports only the outcome regression, `:313`); `continuous_longitudinal`
  refit tools wait on X105 part (d). `structural` (SNMM) is refused: Eric chose TMLE estimators only
  for the validation tools (2026-11-30).
- **Part D citation:** the R `Plasmode` package's `PlasmodeSur` (survey P13) as prior art for the
  survival law.
- **Docs sentence:** a user who wants to know whether calibrating their weights would move the
  estimate can wrap a calibrated learner and run the swaps; the library ships no recalibrator.

## Log

One dated entry per step, newest last.

- 2026-11-29: row opened as row 111 (plans #1084) from Eric's X129 decision.
- 2026-11-29: claimed by thread "Build learner-assessment tools for users"; sources read; plan rev 1 written.
- 2026-11-29: local reads landed (plans #1089); plan rev 1 updated to them before review (no rate estimate; smoothing reason stated as the plan's own and tested by the study).
- 2026-11-30: Opus plan review 1 (`plan-review.md`: 3 blocking, 7 major); plan rev 2 adopts every finding.
- 2026-11-30: rev 2 merged (#1094); Opus plan review 2 (`plan-review-2.md`: 1 blocking, 3 major); plan rev 3 adopts every finding.
- 2026-11-30: rev 3 merged (#1096); Opus plan review 3 (`plan-review-3.md`: 0 blocking, 4 major); plan rev 4 adopts every finding.
- 2026-11-30: rev 4 merged (#1100); Opus plan review 4 (`plan-review-4.md`: 0 blocking, 2 major); plan rev 5 adopts every finding.
- 2026-11-30: survey of further nuisance-validation tools (`survey.md`) and its Opus review (`split-review.md`); rows X131 to X133 proposed.
- 2026-11-30: rev 5 merged (#1102); Opus plan review 5 (`plan-review-5.md`: 0 blocking, 1 major); plan rev 6 adopts every finding.
- 2026-11-30: Eric chose TMLE estimators only for the validation tools; rev 6 refuses `AdaptiveIPTW`, the SNMM and the non-TMLE longitudinal methods.
- 2026-11-30: rev 6 merged (#1111); Opus plan review 6 (`plan-review-6.md`: 0 blocking, 1 major); plan rev 7 adopts every finding.
- 2026-11-30: Eric adopted the P-mis separation rule with `L = 0.8` (at least 105 of 120 confident fails pooled); plan rev 23 records it. The drift flag-or-reading question is still open.
- 2026-11-30: Eric chose that drift ships as a reading, no flag, if P-slow cannot reach its flag target (the expected outcome); plan rev 24 records it.
- 2026-11-30: phase 0 done on both laws (no failed draws). L2 takes slope 0.5. P-ok holds its bands everywhere; its nominal-tool witness holds on L2 at `n = 1000` (1.077) and falls short on L1 (1.044). Retuning P-ok's folds was piloted and gives no P-ok that does both; rev 25 reads control (a) against P-ok's fidelity on L2 only and keeps it against the agreement and separation rules everywhere.
- 2026-11-30: Opus plan review 19 (rev 25: 0 blocking, 3 major) is remediated in rev 26: the nominal-tool control is computed exactly and read on every cell, P-mem's smoothing control is read on L1 only, and an L2 pilot predicts that the P-mis separation rule fails (1 of 8 and 1 of 4 confident fails), which goes to Eric before the declaration.
- 2026-11-30: Opus plan review 20 (rev 26: 0 blocking, 1 major): the L2 pilot shows the plasmode reads P-mis as adequate. Eric withdrew the learned plasmode from Part A; rev 27 records it, keeps section 2.1 and cell 1 as Part A3's record (the redesign), and narrows Part A's study to cells 2 and 3 (about 25 CPU-h). The plasmode code is removed from cleverly-tmle #950 (commit 4959e7ad).
- 2026-11-30: Opus plan review 21 (rev 27: 0 blocking, 1 major: P-slow's direct simulation had not run and needs `n = 4000`) is remediated in rev 28, which also refuses a continuous dose in Part A (until Part B) after CI on #950 found a vector fit and its scalar reading drawing different share subsamples.
- 2026-11-30: Opus plan review 22 (rev 28: 0 blocking, 0 major, 2 minor) is remediated in rev 29.
- 2026-11-30: Opus plan review 23 (rev 29: 1 minor) is remediated in rev 30; the review says no further review is needed. Plan clean for Part A.
- 2026-11-30: Part A pilot (one data set per pipeline) timed the tools; study about 16 CPU-h. P-slow's tuning grid flagged 121 to 150 of 200 at every `b` (target 174), so drift ships as a reading (Eric's fallback). cleverly-tmle #950 gains the reading change (8a471a4d) and the unregistered study code (466c61ba). Plan rev 31 records it.

## Handoff (2026-11-30, for a successor)

- Branch `claude/project-thread-2q1eja` in cleverly-tmle holds PR #950 (Part A tools, drift as a reading, study code). Merge it as a merge commit once CI is green on its head.
- Then: Opus design review of the study code against plan rev 31 (`guide/studies.md` step 2), a property smoke, `tests/canonical/learner_assessment_point/regenerate.py`, the runner brief (cloud, Sonnet 5.5 medium, about 16 CPU-h), registration and the evidence page.
- Data: `/mnt/project-files/x130/partA-pilot/` and `/mnt/project-files/x130/partA-tuning/` (script `tune_slow.py`, rows `slow_grid.jsonl`; the five largest `b` were run after the library stopped flagging, so their flags are recomputed from `delta` and `halfwidth` in `slow_grid_table.md`).
- 2026-11-30: Opus design review of the study code (`study-review.md`): fix first (B1 no `PROPERTY_RULES`; B2 primary phase 200 is too small for its truth row; M1 the blind-spot rule cannot fail; M2 the pooled slope reads between-pipeline means, use a within-pipeline slope with a permutation control; M3 the smoke needs a stream label and survives a set-aside family; M4 registration files). Remediation in progress on cleverly-tmle `claude/project-thread-2q1eja`.
- 2026-11-30: review findings B2, M1, M2, M3 fixed in cleverly-tmle a3d0fe32 (pushed to #950's branch). Open before a declared run: B1 (`PROPERTY_RULES`), M4 (regenerate.py, registration files), the minors; then a re-review, the smoke and the brief. Remediation table in `study-review.md`.
- 2026-11-30: study review findings B1 to M4 and re-review 2's fixed (cleverly-tmle 58f833ad, 5a646ef0); smoke at scale 0.01 passed end to end (`/mnt/project-files/x130/partA-smoke/`). Plan rev 32; runner brief `runner-brief-partA.md` (cloud, about 21.5 CPU-h, commit 5a646ef0). Next: the cloud run via the coordinator, then registration; PR #950 merges on green CI.
- 2026-11-30 21:35 UTC: PR #950 cannot go green before registration. `test_every_verdict_writer_is_read_by_a_property_module` fails because `learner_assessment_point_properties` writes `passed` and the study isn't registered yet. `UNCOMMITTED_MODULES` doesn't fit this study: it requires synthetic differential rows in estimate/SE shape, and this study's rows are tool readings. So #950 stays open, and the registration commit, made after the run's artifacts land, turns it green (PR comment 7292536216). The run uses branch commit 5a646ef0 and does not need #950 merged. Do not skip or exempt that test.
- 2026-11-30 22:00 UTC: PR #950 merged main twice (head ae618163). The conflicts were in the validation-methods table (added a mediation column; `learners` is unavailable there), methods-learners (main's ownership section leads, followed by "Run the learner checks") and the vocabulary. Fixed a real CI failure: `LearnerAssessment.to_frame` now returns the fit's backend, so a polars fit gets polars. One red test is still expected until registration. Runner (thread session_01Ln1E4anf6FhDF5WTbF249a): the primary phase finished at 20:49Z and the property phase is running. Checkpoints go to cleverly-tmle branch `claude/project-thread-y517ny-run-ckpt` (first one at d720d001). The run branch is `claude/project-thread-y517ny-run` at 5a646ef0. On completion, register from those artifacts.
- 2026-11-30 22:20 UTC: Eric merged cleverly-tmle PR #950 at e22fb0c0, so main has Part A's tools and study code. On main, `test_every_verdict_writer_is_read_by_a_property_module` fails until registration. The registration PR comes after the run, on the branch restarted from main. Separately, main's `test_plotting_result_matrix[learners-point_tmle_two_phase]` is red from X7 #956 and was routed to the coordinator.
- 2026-12-01 02:45 UTC: Part A registered. The declared run finished with 0 lost keys and every gated rule passing (P-ins ladder rejection 1 against P-ok 0.40 at the 0.7 rung; drift beyond 0.1 SE in 0.645 of P-slow data sets, 0.19 P-ok, 0 P-mis; primary worst standardized bias 0.0249, lowest coverage 0.955). cleverly-tmle #963 (draw split from fit) and #964 (registration, evidence page `learner-assessment-point.md`, grid row) merged; #964 merged without its toctree line, so #965 adds it and merges on green CI. Checkpoints reused across the `property_n` rename are declared in `tests/canonical/provenance-revisions.md`. Next, paused by Eric (11-30) until he resumes non-release work: user docs quoting the measured rates, then Parts A3, B, C and D.

## Handoff (2026-12-02, thread "Continue X130 after part A")

- Pause lifted (Eric 12-02). Old run branches `claude/project-thread-y517ny-*` are finished.
- User docs: cleverly-tmle #972 (branch `claude/project-thread-vt4nh2`) quotes the study's measured rates in `methods-learners.md` "Run the learner checks"; `refutation.md`, `nuisance-learners.md` and `learner-choice.ipynb` already carried what the plan's section 7 asks of Part A. Merges on green CI.
- Part A3 (learned-plasmode redesign) and Part B plan revisions are being drafted in parallel as `rows/X130/plan-A3.md` and `rows/X130/plan-B.md`, each to get its own Opus plan review. Part B drops every learned-law piece (rev 27), so it does not wait for A3.

- 2026-12-02: Part B plan revs B1 to B3 (`plan-B.md`) with reviews B1 to B3 (`plan-review-B*.md`); review B3 says implement. Pilots in `b-pilot/` (balance level, dose ladder, 3.6 CPU-h pre-study of the declared Super Learner). Zhao et al. read first-hand (sources [L11] entry). Czado et al. read locally (sources-local sec. 7). Next: Part B implementation on cleverly-tmle branch `claude/project-thread-vt4nh2-b`.
- 2026-12-02: Part A3 plan revs 1 and 2 (`plan-A3.md`, the reassignment plasmode) with review A3-1, on plans branch `claude/project-thread-vt4nh2-a3`. Eric chose readings only for binary outcomes (card, 02:45Z) and then asked for research into better binary detection (03:02Z); that research is running. The A3 re-review waits for it.

- 2026-12-02 16:00 UTC: A3 separating pilot done (cell C on `claude/project-thread-vt4nh2-a3-run` 190ee0d; cell B restart on `claude/project-thread-vt4nh2-a3-run-b` 53fa4f7; combined by `run.py combine` into `rows/X130/a3-pilot/results-combined/`). Every gate passed: G1/G4 30 of 30 (mean 1.46 SD), G2 0/30, G3 0/60, B1/B4 28 of 30 (mean 0.98 SD), B2 P-ok3 and P-ok4 0/30 each, B3 0/60, B5 0/30, S6 passed. Both types ship confident-fail verdicts. Controls c1 detect nothing as declared. Printed: binary detection 5 of 30 at n = 1000, 28 of 30 at n = 4000; the leak arms' declared prediction did not hold (printed only). Next: A3 implementation, implementation review, study (about 85 CPU-h), registration, PR.
- 2026-12-03: Part C plan rev C1 (`plan-C.md`) on plans branch `claude/project-thread-vt4nh2-c`: longitudinal scope and refusals, unit thinning across nodes, tested sequential-regression slopes, a history calibration test of node mechanisms (probe in `c-probe/`: the shipped slope flagged a propensity without `L2` in 0 of 200, the full-history residual test in 200 of 200), Part B's density and balance checks per continuous node, study `learner-assessment-longitudinal` (about 47 CPU-h plus a 7 CPU-h pilot), four questions for Eric. Next: Opus plan review C1.
- 2026-12-03: Part C plan rev C2 (`plan-C.md`) remediates review C1 (M1-M3, S1-S5, m1-m11, nits; remediation table at the end) and folds in `sources-C.md` (#1278): remainders cite Luedtke Lemma 1 and Díaz Lemma 1/3/Thm 4 (SDR), Bang & Robins only for parametric DR, IPSI rewritten from Kennedy Thm 3 assumption 4 and Lemmas 5-6 with refusal R-C11 at delta = 1 (EIF equals Y), IPSI truth from a declared Monte Carlo, distinct LTMLE/SDR outcome-error labels, Petersen and Jackson as context only. Eric-route decisions taken: Q2 longitudinal plasmode is a later part C2 after A3 registers; Q3 ladder against adaptive P-ok-SL ("with a GLM mechanism"); Q4 drift, gap and swaps in plug-in SE units with the plug-in clause. Q1 (history test ships in Part C) proceeds pending Eric; the X132 note is in `rows/X132/scope.md`. Budget about 50 CPU-h plus an 8 CPU-h pilot (cloud, four shards). Next: Opus re-review C2.
- 2026-12-03: Opus re-review C2 (`plan-review-C2.md`, ad0aa683: amend then implement; 2 major, 4 minor, 3 nits) is remediated in plan rev C3. R-C11 is narrowed to IPSI fits with no censored unit and coded as `status="refused"` checks; censored fits at delta = 1, with estimated or known censoring, run every check. Known censoring is not exempt, which departs from the review's wording because `known_censoring_nodes` still censor units. The ladder runs on every IPSI fit. Level gates are no longer demoted on a pilot reading: G8 runs 4,000 oracle data sets with cap 243 (power 0.86 at 0.065), and G4s runs 1,000 P-ok-SDR data sets with cap 71 (power 0.20 at 0.065). P-ok-SDR-SL is added, and only G10 can be demoted. The history test gets a sequential stop (h = 20), cited to Besag 2004 and Fischer and Ramdas from `sources-C.md` sec. 8 (#1279), with the same flags as fixed M, and a redraw-time warning. Following the reader's caveat, the redraw null is called a parametric bootstrap on fitted mechanisms, exact only for the oracle; its level rests on the study's measured rates. The X132 note now records the sandwich reference inside the shared family. Budget about 50.7 CPU-h plus an 8 CPU-h pilot. Next: a short check of the touched sections, then implementation.
- 2026-12-03: Short check C3 (`plan-review-C3.md`, 57e758e6: 0 major, 2 minor, 2 nits; "amend, then implement") is applied in plan rev C4, so **the plan is final and implementation comes next**. Changes:
  - G4s reads 4,000 data sets with cap 243 (power 0.86 at 0.065), and its pass probability comes from the pilot posterior if the declared rule switches it to P-ok-SDR-SL.
  - The sequential stop counts 20 strict exceedances and reports `(20 + E_L)/L`; T5(i) adds a tie case and a `>=` mutation.
  - The redraw null is named a plug-in redraw from the fitted mechanism, with no refit.
  - R-C11 is restricted to end-of-study IPSI fits until the code step's uncensored survival case confirms the survival identity.

  Budget: about 51 CPU-h (about 53 if G4s switches) plus an 8 CPU-h pilot, run in the cloud on four shards. Q1 is still pending Eric, and work proceeds on Part C shipping the history test (the X132 note in `rows/X132/scope.md`). Next: Part C implementation on a cleverly-tmle branch.
- 2026-12-03: Part D plan rev D1 (`plan-D.md`) on plans branch `claude/project-thread-vt4nh2-d`: mediation (full tool set, a stored estimator and refit adapter), continuous survival (propensity calibration and history test, X131's hazard readings, refit tools with unit thinning through the hazard selections, ladder as a reading), blip (Part C's checks per node panel, refits on a coefficient), effect modification (routes to the producing fit; EP refused), ATMLE (single-fit checks only), dose response (storage, then checks; D2), sampling designs (design-unit thinning, ladder refused), `continuous_longitudinal` refused until X105 (d). A4 placed in the A-series, not D. Finding F-D1: replicate-weight point fits run the learner tools unrefused on main. Probes in `d-probe/` (law S: `h` without `M1` flagged by the history test 40/40, by the shipped slope 0/40; continuous-survival propensity without `X3` 30/30). Study `learner-assessment-families` about 17 CPU-h plus a 3 CPU-h pilot; nine questions for Eric (Q0 to Q8). Next: Opus plan review D1.
- 2026-12-03: Part D plan rev D2 (`plan-D.md`) remediates review D1 (`plan-review-D1.md`, d3196a30: 8 major, 11 minor, 5 nits; remediation table at the end). Coordinator decisions taken: Q0 two PRs (disjointness claim corrected); Q1 an EP curve routes to `EPFit.nuisance_fit` with every check there; Q2 dose response gets storage plus checks, ladder at a declared bandwidth pair; Q3 `continuous_longitudinal` gets treatment-mechanism calibration and a per-visit history test now (intensities wait for X131 Part C, refits for X105 (d)); Q4 a continuous-survival ladder cell (C-S3) and an adaptive cross-fitted outcome regression P-bSL replaces the P-hSL ladder line, blip ladder stays a reading; Q5 stratified design-unit thinning with the two-phase roles, linearized unit, ladder on two-phase and design I (F-D1 fixed in a separate main PR, which carries the `SAMPLING_DESIGN_CONDITION` nit); Q6 ATMLE refits with working models frozen; Q7 A4 stays in the A-series; Q8 history test on point fits now, CTMLE's selected propensity numbers-only (m11). Q1 and Q8 await Eric's confirmation. The X132 note moved to `rows/X132/scope.md`. Statements resting on sources requested locally are marked pending `sources-D.md`. Budget about 105 CPU-h plus a 9 CPU-h pilot (cloud, five shards); timings in `d-probe/timing_d2.py`. Next: a short check of rev D2.
  Rev D2 also folds in `sources-D.md` (#1306): continuous-survival remainder cited to Rytgaard, Eriksson and van der Laan (Biometrics 79(4); supplement IV p. 14, V p. 21, Lemma 1 p. 3045, bound VI.16 p. 31; the printed stopping rule's `n^-1/2` not copied); mediation cited to Díaz et al. Biometrika 108(3) with the 2024 correction (asae009; adds `||g-g0|| ||q-q0||`); Hejazi et al. 2023's amended C2/C4 and Lemma S2 typos, and the two-phase and case-control thinning rules (cohort members including C = 0; design I within outcome stratum with a per-stratum reference, prevalence variance term left out; design II whole matched sets), tagged as derivations for the plan review; docs follow-ups for `docs/references.md` and `mediation.md` added to 6.3.
- 2026-12-03: Part D plan rev D3 remediates review D2 (`plan-review-D2.md`, 4ef78338: 2 major, 7 minor). Changes:
  - **M1:** level gates G1, G5 and G8 widened to [31, 71] of 1,000, and guards set to 0.999. The family product is now about 0.966. The G10 figure is backed by the new probe `d-probe/l1_history.py`: P-gdrop-L1 40/40, K5 0/40, P-ok-L1 0/40.
  - **M2:** two-phase thinning stays stratified, and its ladder now uses a per-stratum reference at the counts actually kept, with a T9 witness and a mutation that uses the pooled reference.
  - **Minor fixes:**
    - pilot cost corrected to about 20.5 CPU-h;
    - the design II ladder runs as a clustered reading over matched sets, and R-D9 now refuses only replicate weights;
    - n−1 denominators pinned, and design I has its own T9 witness;
    - K5's response to a pilot failure is declared;
    - G9 gates only if the R = 1000 entry confirms the SE-short pick;
    - C4's replacement is called "sufficient";
    - the max(1, ·) floor is removed: a stratum left empty is a failed refit.

  Main run still about 105 CPU-h. Next: a check of the touched lines, then a plans PR.
- 2026-12-03: Check of rev D3 (`plan-review-D2.md`, f6399f0a): ready for a plans PR after one edit, now applied in the plan. The edit:
  - Thinning declares floor rounding.
  - A preflight omits, before any refit, a share that leaves a non-empty stratum empty or short for positivity, and names it.
  - T3's 2-PSU BRR witness now expects share 1/4 omitted and named, and share 1/2 run.
  - The two-phase reference carries an O(1/m) rounding shift; design I's is exact.

  Next: the coordinator opens the plans PR.

## 12-03: Part C declared run restarted (bounds fix)

Shard 1 of the first declared run (code 1fa0486e3) stopped at 2,666 of 13,560 keys when an LM draw
hit the outcome-bound guard ("LM seed 1574336392 drew an outcome outside q_bounds (-15.0, 15.0)").
That is a law defect. LM's Y has SD 2.94, so +/-15 sits about 5 SD out, and a 4,000-row data set
reaches it with probability about 1/700. LC's +/-12 was also thin, at about 2e-9 per row. Commit
b31ed819 widens LM to +/-25 and LC to +/-20, both below 1e-15 per row. It changes nothing else
except T4a's witness threshold, a scaled-unit gap that went from 1e-3 to 1e-4. The targeted
longitudinal unit and design tests pass (151).

The change moves every fit, so all four shards restart from scratch under runner-brief-C revision
2: branches -c-run2-base and -c-run2-1..4, output /tmp/lal2-shard-K. The old -c-run-1 checkpoints
(0e860c6f) are kept as the record of the stopped run and are not merged. The pilot's declared
values stay as they are. The wider bound only rescales Y before the logistic fluctuation, the
slope readings are scale-free, and no gate reads Y on its own scale.

## 12-03: Part D implementation, reviews and screen brief

- Code is on cleverly-tmle `claude/project-thread-vt4nh2-d` at 42ffad197c. It holds the PR D1
  library code, the review fixes and the `learner-assessment-families` study harness.
- Reviews: implementation reviews D1 and D2 (plans branches -d-impl1 and -d-impl2) and study
  review D (rows/X130/study-review-D.md on -d-impl2). Every finding is fixed.
- Correction to plan-D 2.7, found while fixing D2-m5: on a `replicate_variance="refit"` fit,
  `plugin_std_error` is the refitted replicate SE, not the linearized SE. Drift, the gap and the
  swaps now read the linearized SE of the fit's own curve (`_unit_se`), and
  `LearnerAssessment.std_error` still reports the fit's own SE.
- Measured cost: about 55 CPU-h for the declared run with a candidate, 10 for the pilot and 0.4 for
  the screen. The plan budgeted 105 and 20.5 because it charged full-size ladder refits and the
  80-refit drift cap. Restate the cost from `pilot_verdicts()["declared_cpu_hours"]` after the
  screen.
- Next: the screen runner (runner-brief-D-screen.md, branches -d-screen-base and -d-screen-run).
  Then fill `SCREEN_RECORD`, write the pilot brief (5 shards of about 2 CPU-h each), run the
  pilot, fill `PILOT_RECORD`, and run the declared run.
- Still open:
  - about 29 docs_impact pages, including mediation, blip, the continuous-time pages and the
    refutation ladder section;
  - unjudged prose findings at nuisance-learners.md:345 and refutation.md:72;
  - the Q8 release-note text, which goes in the PR body.

## 12-03: Eric's decision on Q1, Part D screen result and pilot brief

- Eric (card, 12-03 16:19Z): ship the over-time history check in Part C. Plan-C Q1 is settled,
  and the history test stays in the Part C registration. Q8 (the history test on point fits in
  Part D) has been reposted after a misclick and is still open. Part D proceeds on the
  recommended option. Eric then chose "Yes, add it in Part D" on Q8 (card, 16:19Z), so the
  point-fit history test (with CTMLE as numbers only) and cell C-P1 stay in Part D.
- The screen (code 42ffad19) finished with SE ratios i 1.0448, ii 10.876, iii 5.847. No
  candidate is below 0.90, so SCREEN_RECORD has chosen=None. No P-se-CS joins C-S3, and G9 has
  no pipeline. The screen files are committed in cleverly-tmle at 1f2cac59.
- Pilot brief: rows/X130/runner-brief-D-pilot.md, 2 shards (branches -d-pilot-base and
  -d-pilot-1/2), 1,560 keys and about 4.3 CPU-h per shard.

## 12-03: Part D pilot merged; declared run brief

- The pilot ran as 2 shards: ec63df81 on -d-pilot-1 and 9b2a2704 on -d-pilot-2, both at code
  1f2cac59. The shards were merged with the pinned stack.
  - Results: stops [], lost keys 0, family product 0.986. P-hSL is not "valid adaptive" (its h
    error is 0.046 against 2 × 0.0129), so its rules are printed. P-bSL, P-gSL-CS and P-gSL-L1
    are valid. The separations G2, G6 and G10 are all 40/40 against 0/40.
  - PILOT_RECORD is filled and the pilot files are committed at f203d7a3.
- Declared run cost, measured: about 38 CPU-h.
- Brief: rows/X130/runner-brief-D.md. It splits the run into 4 shards on branches -d-run-base and
  -d-run-1..4.

## 12-04: Part C in CI, Part D ready behind it

- Part C (cleverly-tmle PR #997, branch `claude/project-thread-vt4nh2-c`): the declared run merged
  at `b31ed819` and every gated rule passed (G1 to G10', K1 to K6; primary coverage 0.932, SE
  ratio 0.950). Registered with its evidence page, clause bindings, truth binding and interval
  screen row. The first CI run after the main merge failed on three things, fixed in `4b1a7b1f`:
  the RM15 nuisance test now expects the fold-intercept slope on cross-fitted conditional-mean
  rows; a summary fixture runs the history test; and four shared modules the run imported
  (unchanged since `b31ed819`) are declared as manifest gaps in `provenance-revisions.md`, with the
  record's `modules` list completed.
- Part D (branch `claude/project-thread-vt4nh2-d`, worktree `tmle-d`): merged with C and main;
  the reassignment check is refused on D's families (A3's law covers point binary treatments);
  a summary fixture fires the route note. PR body draft in the thread's container
  (`x130-d-pr-body.md`); after #997 merges: merge main, rerun docs_impact, targeted tests, open
  the PR, merge on green.
- Next step for a fresh agent: watch #997, admin-merge on green, then the Part D steps above.
  Eric 12-03: no new rows after D; close the row.
