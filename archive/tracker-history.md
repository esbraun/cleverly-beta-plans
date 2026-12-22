# TRACKER history

The tracker as it stood on plans `329f5d8` (2026-11-11), before the reorganization of
2026-11-12, then later archived rows. Rows and queue items are verbatim; the two log blocks are
merged and sorted by date (lines without a date sort first). Use [INDEX.md](INDEX.md) to find a
row, and its commit to read the files the text names.

## Rows (as of 2026-11-11)

| order | priority | row | status | owner | worktree/branch | PR |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | 0.1 | RM37 refusal texts | MERGED | - | removed / agent/beta-rm37 | #256 |
| 2 | 0.2 | RM36 inference outputs without registered study | implemented+studies run (9 red cells routed finite-sample); MERGED | - | removed / agent/beta-rm36 | #257 |
| 3 | 1.1 | X20 contrast and test conveniences | MERGED | - | removed / agent/beta-x20 | #258 |
| 4 | 1.2 | X18 natural-extension reviews | MERGED | - | removed / agent/beta-x18 | #259 |
| 4a | new | F4 multi-arm missing-outcome DR-TMLE (from X18 d) | MERGED | - | removed / agent/beta-f4 | #260 |
| 4b | new | X23 DR-TMLE observational missing outcome + missing treatment (X18 a,b) | MERGED | - | removed / agent/beta-x23 | #261 |
| 4c | new | F20 missing-outcome PAR/PAF (X18 e) | MERGED | - | removed / agent/beta-f20 | #262 |
| 4d | new | X8 stratified incremental + MSM targeting (X18 i, pulled into beta) | MERGED | - | removed / agent/beta-x8 | #263 |
| 4e | new | X24 clustered intervals unequal sizes/few clusters (X18 g) | MERGED | - | removed / agent/beta-x24 | #264 |
| 4f | new | X25 cross-fitted clustered longitudinal TMLE (X18 f) | MERGED | - | removed / agent/beta-x25 | #265 |
| 4f2 | new | X27 cross-fitted longitudinal MSM (added by X25 roadmap edit) | MERGED | - | removed / agent/beta-x27 | #266 |
| 4g | new | F1 stochastic categorical longitudinal policies (X18 c) | MERGED | - | removed / agent/beta-f1 | #268 |
| 5 | 1.8 | X12 MTPs beyond additive shift | MERGED #269; follow-up X12-s2 PR #275 MERGED 934fe866 (CI 9/9) | - | removed / agent/beta-x12 | #269 |
| 6 | 1.9 | X13 point-treatment survival | MERGED #270; follow-ups #271 (rootpin) and #274 (constant_node_plugin, per-parameter status, F31) MERGED 6996568a | - | removed / agent/beta-x13 | #270 |
| 0 | TOP | RM39 R-runner resilience (per-replicate isolation, resumable R phase, declared failure accounting; user request 10-07) | MERGED. RM39a1 #277, RM39a2 #281, RM39b1 #285, RM39b2 #304 (37873ba5, 2026-10-15; CI 10/10 at 0093e285). Property and primary phases now record failures against FAILURE_BOUND 0.01 (owner confirmed both). Roadmap row removed | - | cleverly-tmle claude/rm39b-2cuzj7 (merged) | #272, #277, #281, #285, #304 |
| 0b | TOP | RM40 DRTMLE doubly robust inference claim correction (claims wrong when one nuisance wrong; witness study) | RM40a MERGED #278 287a1fb5. RM40b MERGED #282 8e90718c (2026-10-14): witness study 32/32 pass (run 760aa955), evidence page, case table, tutorial; HGB bias filed as roadmap RM41 (row 0c) | - | RM40a: claude/project-thread-b90xjy (agent/beta-rm40a superseded); RM40b: cleverly-tmle claude/project-thread-u5pipl | #278, #282
| 0c | new | RM41: DR-TMLE bias with a gradient-boosting g and a wrong Q (found by RM40b step 0b) | MERGED #291 9057a513 (2026-10-14). Diagnosis: a property of the method, not a code defect (independent solver agrees to 0.07 SD). Cross-fitted: population limit at the fitted index (R_3 + first-order R_4), +1.53/+2.01/+1.51 SD. In sample: own-row empirical-process term, -1.22/-2.28/-2.50 SD. No fix ships (remedies table in the PR body); theorem page 'A data-adaptive mechanism', case-table row 'not established'. Plan RM41-plan.md, review RM41-plan-review.md; probe reviews/rm41/ | - | cleverly-tmle claude/rm41-drtmle-boosted-g-zu34px | #291 |
| 0d | new | RM44 truncation curve replays bounds the fit refuses on a declared known mechanism (X42 plan review finding 3): longitudinal `truncation_curve` truncated declared cumulative products that `preflight_known_mechanisms` refuses; point-treatment curve swept bounds `_refuse_moved_known_values` refuses | MERGED #311 (2026-10-15, head 564eeda; merged by Eric). Fix: the curve refuses (invalid_declaration) every pair the fit refuses, with the fit's own predicate; the point default grid omits such canned pairs. No study (diagnostic contract, exact checks). Opus review: 0 blocker, 0 major; minors fixed | - | cleverly-tmle claude/project-thread-wrq3m7 | #311 |
| 0e | new | RM45 three library defects found by X42a (support frame on baselines, replace on declared designs, empty baseline) | MERGED #318 aadd5d4e (2026-10-15; Eric merged). Support frame omits epsilon/converged for untargeted baselines; `replace` round-trips PointTreatment, TimeToEvent, LongitudinalTreatment and LongPanel (repeated or unhashable keys refused); empty baseline kept as a named implementation_gap under X63 (c). Plan RM45-plan.md, review RM45-impl-review.md | - | claude/project-thread-eimhlw (merged) | #318 |
| 0f | new | RM46 DR-TMLE known-mechanism support report: score-load shape mismatch omits the group diagnostic (found by the DR-TMLE tutorial review) | MERGED #322 (2026-10-15; Eric merged). The joint-solve split now cuts absolute_score_weights, score_initial and epsilon_std_error to each block; estimates unchanged | - | claude/project-thread-02m1a0 (merged) | #322 |
| 0g | new | RM47 omitted-variable benchmark hand-off: the bound refuses cf_y = 1 (finite in the paper), BenchmarkResult hides its unclipped gains, and the bound takes no BenchmarkResult (PTX-1 / PT-04 of the point-treatment tutorial review) | MERGED #337 633e6571 (2026-10-15; Eric merged). Bound accepts cf_y = 1; BenchmarkResult.gain_y/gain_d; omitted_variable_bounds(benchmark=) hands the gains over unchanged (Remark 8). No study moves | - | claude/project-thread-9e845o (merged) | #337 |
| 7 | 1.10 | X15 known treatment mechanism | MERGED #276 60048e47 (review fixes 27fe58d2; known-g bootstrap refusal on DRTMLE delta= restored; caches deleted) | - | removed / agent/beta-x15 | #276 |
| 8 | — | X17 OAT C-TMLE per-arm intervals (+weights, repeats) | MERGED #279 d6ac5984 (points only: intervals withheld, 43 red rows -> F19) and follow-up #280 a6e9b7bc (impl-review-2 fixes, seed-repair count; CI 9/9) | - | claude/project-thread-8bsah9 | #279, #280 |
| 8b | new | X29 OAT C-TMLE strata + missing outcomes (added by X17 roadmap edit) | DONE. Impl MERGED #283 63c09c79 (points only). Study ctmle-oat-per-arm-strata-missing MERGED #294 43be4d5a (2026-10-14): ladder re-declared at n = 2,000/4,000/8,000 after the n_500 heavy tail; defect_suspects() empty; 42 truth rows and 3 rungs owned by F19; pre-queue design-review risks fixed without refits (rr/or SE scale, paired-gap check, SE-ratio floor 0.70, condition (t) as minority-class count) | cloud:wgkluv | claude/project-thread-wgkluv | #283, #294 |
| 8c | new | Plan screen: linear-remainder screen of X16, X30, X4, X14, X19, X22/X33, X26, X29 (writes PLAN-SCREEN-LINEAR-REMAINDER.md) | DONE 2026-10-12 (screen finished; see the log). Screened rows have since merged | - | plans repo only | |
| 9 | — | X16 C-TMLE candidate sequences | MERGED #308 5a8b31c7 (Python evidence) and #376 ffb72da3 (R ctmle comparison registered, 2026-10-21; Eric merged). Replay gates pass; paired rows descriptive; the only red truth row is the declared lasso coverage cell (owner X16-plugin-variance; R covers 0.929). DONE | cloud:lw2yu2 | cleverly-tmle claude/project-thread-lw2yu2 | #308 |
| 9b | new | X30 C-TMLE0 (ctmleGlmnet type 3; added by X16 roadmap edit) | DONE. MERGED #312 241a851e (2026-10-15; Eric merged) on the Python evidence: 3/3 truth tests, 21/21 property rows, 19/19 clauses bound. R ctmle type-3 comparator REGISTERED in #378 (merged 2026-10-21): 3/3 paired rows equivalent, 6/6 truth tests, parity witness passes. Strata and a declared missing treatment refuse under roadmap X62 part (e) | - | - | #312, #378 |
| 10 | — | X4 sequential doubly robust longitudinal | MERGED #284 (code) and #293 dc2061de (2026-10-14; study `longitudinal-sdr` 180/180 gates, 60/60 truth, 30/30 paired, 54/56 cells; red cells owned by X4-finite-sample and band-finite-sample; #293 superseded #292 and carried fixes for two main tests broken by #286 and the single_robustness check) | - | claude/project-thread-mn6xf7 | #293 |
| 11 | — | X14 hazard-based/monotone survival | MERGED as cleverly-tmle #310 (Python evidence). R comparator runs REGISTERED: cleverly-tmle #541 merged 2026-11-01 (24fb4731). Study H vs survtmle 42/42 truth, 21/21 paired; study C vs tmle3 30/30 truth, 15/15 paired (3 superior rows = declared censoring convention). Both pages comparator-backed | cloud:hv26xf | cleverly-tmle claude/project-thread-hv26xf (runs land on claude/project-thread-njvfas) | |
| 12 | — | X19 incremental interventions over time (part a; b shipped in X12) | MERGED 2026-10-16 as cleverly-tmle #342 (merge cc34e6b7, merged by Eric). Python property evidence: S1 primary 10/10 at 1,000 x n = 96,000, properties 36/36, npcausal comparator pending (pending_reference, per #302); S2 primary 40/40, properties 24/25, reporting, red cell owned by X19-competing-calibration. Follow-up #345 restores the baseline manifest hashes, adds targeted-refit.json, and binds vector-mtp on its committed rows (main's property-differential was red). Remaining: Study queue item 9a's R phase, then a PR that moves npcausal to reference. Follow-up #345 MERGED 2026-10-16 01:38Z (12 IPSI support rows G33/G34, targeted-refit.json, vector-mtp bound 18/18) | cloud:790g2z | cleverly-tmle claude/project-thread-790g2z | |
| 12b | new | X32 repeated-outcome curves (Kim et al. 2021; added by X19 roadmap edit) | MERGED 2026-10-15 as cleverly-tmle #305 (merge 92671c64; CI green on 76c6b87f). Python property evidence passes: primary 13/13 cells at 2,400 x n = 3,000, property phase 107/107. The R ltmle comparator is declared pending (pending_reference="ltmle", per #302); Study queue item 14(c) ran it; cleverly-tmle #538 (merged 2026-11-01, 5ddd57b4) moved ltmle to reference and armed the parity gate: 13/13 paired equivalence, largest RMS gap 1.4e-4 of R's targeting move. X32a DONE. Earlier history: plan rev 2, fourth declaration, pre-queue design review (reviews/x32/) | cloud:hk5ncx | cleverly-tmle claude/project-thread-hk5ncx | |
| 12c | new | X32b repeated-outcome curves for SDR and IPSI (split from X32) | PLAN READY rev 2.1 (X32b-plan.md; reviews in reviews/x32/). PR 0 MERGED 2026-10-15 as cleverly-tmle #306 (8041f324). PR A (IPSI) MERGED 2026-10-16 as cleverly-tmle #354 (7473aad8): study longitudinal-repeated-ipsi registered, all 96 property cells pass, no comparator; support rows G37.*. PR B (SDR, Python, lmtp pending) MERGED 2026-10-17 as cleverly-tmle #370 (88a94e4c): study longitudinal-repeated-sdr registered, all 123 property cells pass, lmtp comparator pending; support rows G38.*. PR C MERGED 2026-10-21 as cleverly-tmle #382: lmtp 1.5.4 cf_sdr comparator registered (G1r 520/520, parity 26/26, independent 52/52, paired 26/26). X32b DONE | cloud:hk5ncx | cleverly-tmle #306, #354, #370, #382 | |
| 13 | — | X22 targeting and fitting options (a-c, f-h) | MERGED #353 59481bd5 (2026-10-16; Eric merged). Six options (a-c, f-h); defaults bit-identical (pins + A/B replay of 71 studies at rtol 0); declared options labelled experimental, studies under X76. Four R parity fixtures (queue row 39) registered by follow-up PR #361, MERGED 4e32dd28 (tmle3, drtmle at R parity; ctmle at option-level parity via a ctmleDiscrete transcription; tmle3 warning benign). Last sync fixed X58b1's fold record under outcome_by_arm=True | cloud:l5rmbi | cleverly-tmle claude/project-thread-l5rmbi (merged) | #353 |
| 13b | new | X33 fitting options d,e,i,j + survival-node-bounds study (split from X22) | MERGED 2026-10-21 as cleverly-tmle #380 (merge 01d85381, head 6fa273bd; CI 10/10). `ratio_trim=`, `markov_order=`, `hazard_pooling="pooled"`, `node_bounds=` (iterated mean and every cause hazard), targeting rules on the hazard walk (R-abc4 lifted). Study survival-node-bounds: 7,200 reps at n = 2,000, every gated cell passes; support rows G45.mean_model, G45.hazard_model; ratio_trim and markov_order fits report experimental. A/B replay of 89 studies bit-identical. Refusal R-d1 (ratio_trim on the hazard path) tracked by X80. Remaining, non-blocking: survtmle comparator (queue row 45) and three R parity fixtures (row 46). Handoff: handoffs/X33.md | cloud:7ib1e3 | merged | #380 |
| 14 | — | X21 adaptive-propensity IPTW (+weights, clusters, strata, + X34 regimes/natural course) | MERGED #395 4e3040a7 (2026-10-22, Eric merged). AdaptiveIPTW with fold-wise (leave-two-out) reduced regression; Python study adaptive-iptw registered (run 2 at da527b4f, 7 reds dispositioned); 21 AI.* support rows; support key reads learner family (boosted/default fits experimental). drtmle pairing study pending (non-blocking, X81 follow-ups). Plan rev 4.0 | cloud:alognj | cleverly-tmle claude/project-thread-alognj | |
| 14b | new | X34 adaptive IPTW regimes + natural course | FOLDED INTO X21 (roadmap consolidation 10-07; plan-only; covered by X21-plan rev3.6) | - | - | |
| 14c | new | X31 continuous vector components at a node (MTP; added by X12; moved into beta) | MERGED #335 39c10386 (2026-10-15, Eric merged). Python property evidence: primary 20/20, property 36/36. lmtp comparator: queue items 30 (parity, exact) and 31 (declared run) done; registered by #536 (merged d2a7fe72; comparator-backed, 20/20 paired rows). Follow-up #346 MERGED 2026-10-16 01:42Z (vector-mtp support rows T33-T34, G35-G36; point vector fits keyed) | cloud:11hqi6 | cleverly-tmle claude/project-thread-11hqi6 | #335, #346 |
| 15 | last | X26 plug-in OVB limits w/ declared parametric mechanism (X18 h) | MERGED #368 (2026-10-17 04:45Z, Eric merged): second-order point correction of plug-in nu^2 (variance correction dropped, Eric 2026-10-16 13:56); study omitted-variable-bound-plugin-se 78/80 (ATE red conservative-contracting, ATT refusal-limited; n=4000 rerun contracts) | cloud:c3ei6p | cleverly-tmle claude/project-thread-c3ei6p | #368 |
| 16 | B0 | Beta roadmap update: sequential-decision beta, milestones B0-B5 and BP, acceptance routes, comparator standard (Eric's BETA_ROADMAP_UPDATE_PLAN.md, 2026-10-14) | MERGED #296 bb7a0ce5 (2026-10-14; Eric merged, defaults to Q1-Q5 stand: plan rebased on main, in-flight rows stay in the first beta as BP (X16, X14, X26, X21, X32) or under B1/B2 (X22, X31), bounded-extension intervals need a registered study, hard-stop re-review is RM43, experimental status and reason codes are RM42). Q6: a comparator is acceptance evidence for the claims it covers, labelled comparator-backed; never replaces theory | - | cleverly-tmle claude/project-thread-e5sley | #296 |
| 17 | B0 | RM42a refusal reason codes, refusal round trips, comparator-backed label and grid rule (split 2026-10-14: parts b, e and the refusal part of d) | PLAN READY rev 2.1 (RM42-plan.md; reviews RM42-plan-review.md, RM42-plan-review-rev2.md; appendices RM42-refusal-codes.md, RM42-comparison-kinds.md). Implemented; review remediated (RM42a-impl-review.md, RM42-progress.md). Unplanned gaps grouped into X60-X67 (Eric chose "Open grouped items"), research parts F32-F34. MERGED #303 a80087b5 (2026-10-15) | cloud:3qebl2 | claude/project-thread-3qebl2 (both repos) | #303 |
| 17b | B0 | RM42b support label (supported or experimental, no opt-in), support rows, the refusal shift, their persistence (RM42b-plan.md rev 2.1) | MERGED 2026-10-16 as cleverly-tmle #344 (head 5e68ab52), cloud session 3qebl2. Eric's decisions: no opt-in, every estimate labelled in metadata and printed output (14:07); four undercovering statuses stay withheld (17:55); five known-misleading sites stay refusals, measured-shortfall cells labelled with the number (17:57). 21 group-A refusal sites now return labelled results; B4 table in tests/studies/evidence/support_dispositions.py (119 rows). Notebook content moved to the tutorial threads. Follow-up #347 MERGED 2026-10-16 01:39Z (two test_support_label tests; derived kind on Wald point rows). Notebooks re-executed with the labels in #350 MERGED 01:40Z. |
| 18 | B0 | RM43 review of the inherited hard stops under the acceptance routes (incl. F13/F16) | MERGED #298 300df99b (2026-10-14; Eric merged). Verdict page docs/technical-reference/hard-stop-review.md; moved claims are roadmap rows X47-X57 (after beta, X48 in B5) plus X5/X11/X26 additions; the grid is a research queue with a kind column. Point-treatment bootstrap interval now licensed only for in-sample ordinary TMLE (DRTMLE, CTMLE and cross-fitted fits print a diagnostic). Plan RM43-plan.md, verdicts RM43-verdicts.md, dossiers and reviews reviews/rm43/ | - | cleverly-tmle claude/project-thread-tfriq0 | #298 |
| 19 | B1 | X38 long-panel adapter and policy history | MERGED #297 709e5d98 (2026-10-14; Eric merged). `from_long_panel`/`to_long_panel`, `LongPanel`, `each_node`, by-value persistence (cloudpickle core dependency). Plan rev 2 and implementation review fixed. No registered study (no estimator change; wide-path refusal checked study-neutral) | - | removed after merge | #297 |
| 20 | B1 | X39 longitudinal evidence over three to five decisions (LTMLE and SDR; censoring, support loss; lmtp 9996b04 audit) | DONE 2026-10-24: #475 merged (Eric). S1, S2, S3 registered on Python property evidence (declaration 7c656fc1; primary R 3,000 / 2,000 / 1,200; calibration 6,000 / 14,000 / 8,000). Support rows G46.tmle.* and G46.sdr.*; BCa supported only where gated (static plans at K 3 and 4). S3 reporting row sdr_categorical_k5_switch ey[switch] Wald 0.913 under limit X39-below-tail-size. Code: #358. R comparator phases DEFERRED to X59 | cloud:qy2g99 | claude/project-thread-qy2g99 | |
| 21 | B2 | X40 continuous-policy validation: declared-support pre-fit check, mixed-law contract, classifier controls, erratum assumptions, data-tuned maps | DONE. MERGED cleverly-tmle #359 (2026-10-16 15:09Z, Eric merged; head 391c85c7). Studies: mtp-boundaries 24/24 truth, 28/29 properties (p4_sdr reports; owner X40-sdr-heavy-ratios); mtp-pricing 26/30, 39/42 (four tau5 price_down rows labelled experimental by Eric: coverage 0.916-0.923, SE ratio 0.931-0.952); mtp-tuning 2/2, 24/24. Support rows G39-G41. F37 folded in. lmtp 1.5.4 comparator runs pending (Python-studies gate, non-blocking). Unblocks X42 pricing. Earlier history: CLAIMED 2026-10-14. PLAN READY rev 3.1 (Opus high reviews X40-plan-review.md: 1 BLOCKER, 8 MAJOR; rev2: 0/3; rev3: implement, minors folded into 3.1; linear-remainder screen: not exposed). Implementation stacked on X31's branch (X31 merges first). Studies S1 mtp-boundaries (~42 CPU-h Python + 3.5 h R) and S2 mtp-pricing (~429 CPU-h Python + 9.5 h R), each with a calibration pilot. IMPLEMENTING. Main (X31 #335) merged in at c94ca140, result-neutral for S1 (X40-progress-studies.md). S1 running in the cloud (queue row 36); S2 declared at 88b1bc1e and queued (row 38); both gate the merge | cloud:r322db | claude/project-thread-r322db | |
| 22 | B3 | X41 sequential g-computation and IPW baselines (stremr after X38) | MERGED #309 1dd77126 (2026-10-15). `SequentialGComputation` and `SequentialIPW` (GLM influence-curve intervals; data-adaptive point fits under `adaptive_baseline_plugin`, F35). Python property study `sequential-baselines` (reporting): 176/176 gated cells pass; 3 K1 misspecification controls red as declared. R parity is fixture-level (W9 ltmle 04562fdc, stremr 354f5a9a). Roadmap ids claimed: F35, X71 (repeated outcomes for the baselines, after beta) | - | removed / claude/x41-sequential-baselines-8n6r2e | #309 |
| 23 | B3 | X42 applied tutorials: sequential offers and sequential pricing | X42a MERGED #315 4e0f34ef (2026-10-15; Eric merged): offers tutorial `docs/examples/sequential-offers.ipynb`, `cleverly.datasets.offers`, declared-factor IPW/gcomp tests; plan X42-plan.md rev 2 (review X42-plan-review.md), impl review X42a-impl-review.md (remediated). No applied data access, so the applied pilot is a synthetic deployment check. X42b (pricing) WAITS on X40's merge; then its own plan review | cloud:eimhlw | claude/project-thread-eimhlw (both repos) | #315 |
| 24 | B4 | X43 categorical incremental policies (natural-extension candidate) | MERGED 2026-10-16 23:20Z as cleverly-tmle #367 (merge ff381b06, head 6907d73b; Eric merged). `Incremental({level: factor})` on point treatments (softmax mechanism targeting) and IPSI nodes with K>2 levels; scalar delta on K>2 refused (INVALID_DECLARATION). Python-only study `categorical-incremental`: primary 20/20, properties 28/28 (mechanism_targeting, calibration, type I 0.0515, power 0.8725, necessity controls). Support rows T35 (point) and G43 (longitudinal; G39-G42 taken by X40 and X44); other K>2 compositions labelled experimental. No comparator exists for K>2. Reviews in reviews/x43/ (plan, impl, study design, post-run) | cloud:k08mub | cleverly-tmle #367 | |
| 25 | B4 | X46 repeated cross-fitting for longitudinal fits | MERGED 2026-10-18 as cleverly-tmle #372 (main d063842c, merged by Eric). Study longitudinal-repeated-crossfit ran at e1b27e0f on the local queue (key 7584057cd89c, artifacts 07092dd4): 26/26 performance tests, 80/80 properties. Support rows G44. SequentialGComputation/SequentialIPW refuse repeats > 1 (IMPLEMENTATION_GAP, F35). Main CI fix #374 merged 2026-10-19 (main 2977fab8): band and increment redrawn on their own samples (band_* 2,400, increment_s 2,800), rerun at 38ad7d05 (artifacts 8da46231) 26/26 + 80/80 | - | cleverly-tmle claude/project-thread-hmaaex | #372, #374 |
| 25a | B4 | Owner `survival-ltmle-h3-finite-sample`: survival LTMLE horizon-3 single-draw conservativeness (found by the X46 pilots) | DONE 2026-10-16 (cloud khst95; finding `25a-finding.md`, probe `reviews/25a/`): not a defect. From n = 8,000 the estimator's Monte Carlo SD equals the efficient SE; the reported SE runs above it by 18.7%, 3.5%, 0.67%, 0.16% at n = 2,000 to 128,000 (consistent with order 1/n), about four fifths from the estimated saturated mechanism (known-factor control 0.6% at 8,000). No limitation line on the registered survival rows (two horizons). X46's page reports the reading; it states the cause only with a committed artifact. Original text: reporting only, not a defect suspect. Law S (the `LAW_D` survival oracle of `tests/discrete_law_longitudinal_incremental.py`), cross-fitted `LTMLE`, static arms always and never, `CellMeans`, five folds, `g_bounds` (0.01, 1): the horizon-3 risk difference has single-draw SE ratio 1.039 (Monte Carlo SE 0.016) and coverage 0.959 at n = 8,000 (2,000 samples), and about 1.04 at n = 2,000 (1,000 samples). Conservative, not anti-conservative. Evidence: plans `_x46/review2/s_h3.log`, `_x46/rem/pilot3_g01{,b}_S_8000.csv.gz`, X46-plan.md sections 5.2 and 9. Next step, outside X46: compare the last-horizon influence-curve variance with the Monte Carlo SD of the single-draw estimator, and decide whether the registered survival rows need a limitation line. X46 gates only the repeat increment there (`repeat_increment`, ceiling 0.03) and reports both readings on its page | - | cleverly-tmle claude/project-thread-khst95 | |
| 25b | B4 | X79 repeat_stability control that can fail on its own | DONE 2026-10-22: cleverly-tmle #387 merged (main 01a399ce). Both repeat_stability families (repeated-crossfit-tmle, longitudinal-repeated-crossfit) now have three arms per label: three_repeats and one_repeat (positive, the pair verdict) and second_draw_control (control, SD(draw 1)/SD(draw 0), passes at U >= 1). Reruns at b545a579 (cloud runner thread): every row passes; controls 0.991 to 1.036; all other rows unchanged (inherit --check matches fb4461a8; point drift 3.2e-15). Python only, nothing pending | - | - | |
| 26 | B5 | X44 structural dynamic treatment effects (DynamicDML assessment) | DONE 2026-10-16: cleverly-tmle #363 merged (31c0627d). Eric chose "ship, restricted" (static sequences only). StructuralNestedMean / snmm(); study `structural-nested-mean` registered, 237 of 237 gated cells pass; support rows G42 (GLM only, no regression learner). The EconML DynamicDML comparator is pending on its Study queue row. Follow-ups X72, X74 and F36 are on the roadmap. Design reviews: X44-study-design-review.md (3 rounds) | cloud:g6jdeq | merged | |
| 27 | B5 | X45 parametric forward-simulation g-formula (NICE) | CLAIMED 2026-10-15 by cloud session 0ivfrf (coordinator assigned; X41 merged #309). PLAN READY rev 2 (X45-plan.md; Opus medium review X45-plan-review.md: 3 blockers, 12 majors, all adopted). Native `ParametricGFormula` with a stacked interval carrying the Monte Carlo error; Python study `parametric-gformula` runs in the cloud; pygformula comparator pending, not blocking. MERGED cleverly-tmle #352 (2026-10-16 03:33Z). Follow-up: pygformula comparator run (R/Docker, local queue) via a follow-up PR. Mixed treatment nodes refused, tracked as X73 (b) | cloud:0ivfrf | claude/project-thread-0ivfrf (both repos) | |
| 28 | BP | X58 per-arm outcome-adaptive C-TMLE intervals with a parametric outcome (Eric's PER_ARM_OAT_BETA_ROADMAP_PLAN.md; tractable part of F19, takes X52 part (b)'s plain per-arm cells) | DONE 2026-10-16: X58b2 MERGED as cleverly-tmle #364 (K>=3 arms, ey_obs/par/paf, simultaneous band, fixed and estimated weights; study ctmle-oat-per-arm-parametric-extensions 73/73 rows pass). All X58 parts merged (#314, #357, #364). CLAIMED 2026-10-14 by cloud session qm2csl (coordinator assigned). X58b1 MERGED (2026-10-16) as cleverly-tmle #357 (974a2d16): cross-fitted (V=5) and repeated (repeats 1, 3) per-arm parametric fits report stacked intervals; study ctmle-oat-per-arm-parametric-crossfit passed all 32 cells; other fold and repeat counts labelled experimental. X58b2 (K>=3 arms, par/paf/ey_obs, band, weights): code reviewed and fixed, study ctmle-oat-per-arm-parametric-extensions piloted at declared size (every gated cell passes); budgets being raised to the per-unit target, then the declared run and the PR. X58a MERGED (2026-10-15) as cleverly-tmle #314 (5bd51b1e): per-arm parametric OAT fits report influence_curve intervals; others keep generated_design_plugin. Next: X58b (parts b-d; support row waits on RM42b). STUDY PASSED (2026-10-15): X58a implemented and reviewed (implementation review: 2 blocking fixed; design review: study resized study-wise to 0.95, read at declared size); ctmle-oat-per-arm-parametric ran clean, every gated row green, both negative controls red as declared (X58-plan.md section 12). Next: evidence page and docs, then the X58a PR. GROUNDWORK DONE (2026-10-14): learners, stack, quadrature and witnesses W0-W5, W7 pushed on the cleverly-tmle branch; 5,000-draw pilot of 13 cells clean, budgets proposed (X58-plan.md section 11, rev 2.1). Next: status and curve wiring on RM42a's StatusRecord.code. PLAN READY rev 2 (X58-plan.md; Opus high review X58-plan-review.md: 0 BLOCKER, 8 MAJOR, 15 MINOR, 6 NIT, all adopted; probes reviews/x58/). Linear-remainder: exposed by construction, corrected by the stack. Groundwork (learners, stack, quadrature, witnesses W0-W8, pilot) next; predicate/status after RM42a; support row after RM42b: stacked Z-estimator curve chosen over the full-mechanism route; probe SE ratio 1.01 (shipped curve 0.86). Two PRs: X58a (part a) and X58b (parts b-d). Earlier text: Plan and derivation (roadmap X58 sequence steps 1-5: full expansion, oracle replacements, full-mechanism vs joint-equation routes) can start now. Implementation of the support predicate and status depends on RM42a and RM42b (support rows and the gate). Needs a registered Python calibration study, which gates the merge; any R comparison is registered as it arrives and does not block (Eric's rule 2026-10-14 20:16) | cloud:qm2csl | claude/project-thread-qm2csl (both repos) | |
| 29 | BD | X68 worked examples for the shipped methods (Eric, 2026-10-15: review every worked example, update it, and add examples for methods without one) | CLAIMED 2026-10-25 00:30Z by cloud thread tlozpn ("Deliver next roadmap row X68"). Start condition holds on main fa202b44: every B0-B4 and BP row merged (X82 SH registered in #468, so row 31 is stale). PLAN rev 2.1 X68-plan.md (Opus medium review reviews/x68/X68-plan-review.md: REVISE, then APPROVE WITH CHANGES, all applied): inventory of 32 families (16 covered), seven new pages N1-N7 (one thread and PR each), item U after X89 T6, item P0 refit-pin prep PR (needs Eric OK), item Z index. No registered study. PROGRESS 2026-10-30: P0 #507, N1-N7 (#499, #502, #505, #509, #511, #512 and weekly-outcomes), Z #515 all MERGED; item U PR cleverly-tmle #516 open (reviews/x68/index/review-u-1.md, persona-u per page, open flags in reviews/x68/index/persona-u-followups.md for X69) | cloud:tlozpn | plans claude/project-thread-tlozpn; one cleverly-tmle branch per page | |
| 30 | BD | X69 documentation review for new and changed methods (Eric, 2026-10-15: cover new and changed methods; clear, technically correct, succinct, no generated filler) | X69 DONE 2026-10-30 15:26Z. All item PRs merged in cleverly-tmle: U1 #520, U2 #522, T1 #519, T2 #526, T3a #524, T3b #525, T4 #523, A #521, D #518; code findings from the reviews in #527 and #528 (point and longitudinal tuned-cap support labels, bootstrap below-floor note per fit kind, dead StatusRecord.summary_label removed, subset-under-split-plan texts, docstrings; done roadmap rows RM42, X68, X86, X88 retired and X32b, X58, X82 moved to after beta). Each PR body lists the reviewer findings and what was not checked. Coverage gaps (reviews/x69/coverage.md) closed by the items, except three missing evidence rows, which are roadmap candidates and not doc fixes: X22's seven targeting options have no registered study; X33's ratio_trim= and markov_order= have none; X14 has no study where the isotonic projection binds. Was: CLAIMED 2026-10-30 07:40Z by cloud thread tlozpn (after X68 merged: #515, #516). PLAN rev 2 X69-plan.md (Opus medium review reviews/x69/plan-review-1.md: APPROVE WITH CHANGES, applied); scope card to Eric (recommended: prioritized review). Items: C coverage first, then U1, U2, T1, T2, T3a, T3b, T4, A, D, one thread and PR each. Was: NOT STARTED; LAST ROW (Eric, 2026-10-15 05:12: done last). Starts only after every other B0-B4 and BP row in this table has merged, and after X68 (the review includes X68's new pages). Dependency: all of those rows and X68. No new theory; no registered study | cloud:tlozpn | plans claude/project-thread-tlozpn; one cleverly-tmle branch per item | |
| 31 | B0 (beta-blocking, prioritized; Eric 2026-10-21 23:42Z) | X82 refutation and sensitivity checks for every estimator, with evidence-gated interpretation (Eric, 2026-10-21 23:24Z) | PARTS A, C-G, I, J, SL, SP, SG, H1 and H2 MERGED (code). E2b moved to the roadmap by #434 (merged 2026-10-22). Part H study SH (branch claude/sh-run @ 80e281bd) finished 2026-10-23 17:09Z with every row passing; registration and the docs page are in progress in the part H thread. Remaining: part H registration and docs. X68/X69 wait for all parts A-I | cloud:wcd6aj | claude/project-thread-wcd6aj (plans only) | |
| 32 | B0 (correctness of a shipped method) | X83 DR-TMLE reduced-regression fold leak: the cross-fitted qr/gr1/gr2 fits (pooled, and nested through the tilt covariates) let fold k data reach fold k reduced predictions; X21-red-cell-diagnosis.md measured 0.2-0.4 SD bias in the same construction in AdaptiveIPTW | DONE 2026-10-25: cleverly-tmle #492 (foldwise reduced regressions by default; pooled stays as R drtmle cvFolds parity) and follow-up #495 merged. New study drtmle-foldwise: 9/9 primary and 13/13 property rows pass; leak control at n = 1,000 reads +0.400 SD pooled vs +0.156 SD foldwise. The first run's red spline cell was a gr2 routing defect, fixed in-row with DRTMLE(reduced_mechanism_residual_learner=); F38 RELEASED (no row). Reruns committed: clustered-unequal-cvtmle, drtmle-one-wrong. clustered-few-cluster-tmle rerun needs the R ltmle image: backlog (R hosts or local queue) | - | claude/project-thread-aatzp5 (both repos) | |
| 33 | B0 (correctness of shipped methods) | X84 fold-leak audit of every other cross-fitted estimator (C-TMLE, LTMLE/SDR sequential regressions, IPSI, HAL/undersmoothing, survival, stacked/meta-learners, and any other second-stage fit on pooled out-of-fold predictions); remediate each affected one on X21's shared fold-wise helpers. AdaptiveIPTW (X21) and DR-TMLE (X83) excluded | DONE 2026-10-22: audit X84-audit.md rev 2 (Opus medium review X84-audit-review.md: no blocker or major, six minors fixed). No estimator outside AdaptiveIPTW (X21) and DR-TMLE (X83) fits a second-stage regression on pooled out-of-fold arrays; the longitudinal family uses training-fold recursions and C-TMLE OAT is fold-local. No code change, no study rerun | - | plans only | |
| 34 | BD (before X68/X69) | X86 tutorial notebooks show the X82 refutation and sensitivity checks, one thread and PR per notebook (Eric, 2026-10-22 19:13Z); (j) also switches the twins estimand to smoking's effect on birth weight (Eric 19:15Z) | MERGED except (a2). Prep (0), items a to j are merged (j is #457, 2026-10-23 15:50Z). (a2) point-treatment Gamma bounds is unblocked now that part H's study SH is done, and it runs in the point-treatment thread. Sonnet medium implemented the rest; Opus medium reviewed each | - | one branch per item | |
| 35 | BD (after X86 per notebook, before X68/X69) | X88 plain-language rewrite of the ten example notebooks for a data scientist new to causal inference: limit jargon (esp. cleverly's own), landmark headings, reader-persona validation, one thread per notebook; CLAUDE.md docs-writing guidance updated; reusable for the other docs later (Eric, 2026-10-23 00:15Z to 00:17Z) | X88 DONE 2026-10-24 01:14Z. ALL TEN NOTEBOOKS MERGED. (0a) and (0b) DONE. Merged rewrites: pilot point-treatment #455 (fix #458; X86 (a2) #469), survey #459, sequential-offers #460, sequential-pricing #461, collaborative #462, cross-fitting #463, msm-projections #464, longitudinal-survival #466, interventions #467, twins #470 (2026-10-23 22:29Z; reviews `reviews/x88/twins/`). (z) examples index MERGED 2026-10-23 23:15Z as cleverly-tmle #471 (5 persona rounds, 4 accuracy rounds, cross-page check; records reviews/x88/examples-index/). (L) library wording MERGED 2026-10-24 01:14Z as cleverly-tmle #472: library-output.md row 1 was already on main (f2ee156); rows 2 to 5 done (standardized bias labelled and defined, the generated-law caveat printed once, roadmap ids and em dashes removed from user strings); interventions death strategy fixed (hypothetical strategy, bound by a semantic test); row 6 no longer reproduces. Declined: relabelling bias prints on four pages (their prose explains it), the mixed se_ratio label. (z) and (L) owner: cloud thread 2awiof ("Examples index and library wording"), started 2026-10-23 22:31Z, cleverly-tmle branch claude/project-thread-2awiof; reviews in reviews/x88/examples-index/. Owners: per notebook, recorded here when started. (0a) owner: cloud thread zcyx82 ("Writing guide and CLAUDE.md rules (X88 0a)"), started 2026-10-23 00:40Z, cleverly-tmle branch claude/project-thread-zcyx82. (0b) owner: cloud thread oh69tv ("Baseline reader reviews of examples"), started 2026-10-23 04:31Z; plans branch claude/project-thread-oh69tv, results in reviews/x88/baseline/ and reviews/x88/library-output.md. (0b) DONE 2026-10-23: eight baselines in reviews/x88/baseline/ (every page fails all three gated measures; no page has At a glance; Q5 unanswerable on all); recommends (L) with a narrow scope (library-output.md rows 1 to 6: the wrong-row "Covered:" sentence, the unlabelled standardized bias, the "X40 part (e)" id in user strings, " -- " in output, two repeated caveats/warnings), everything else page-side under R12. Covers the eight notebooks with no open X86 branch on main b20827c6 (point-treatment, cross-fitting, collaborative, interventions, msm, longitudinal, offers, pricing); survey and twins get theirs from their X88 threads after X86 (f) and (j) merge. Sequential-pricing owner: cloud thread 8nrdmq ("Pricing notebook placebo and rewrite"), started 2026-10-23 01:16Z; it lands X86 (i2) first on cleverly-tmle branch claude/project-thread-8nrdmq (descriptive until SJ), then the wave-B rewrite after (0a) and the pilot merge. Point-treatment owner (pilot P, plus X86 (a2)): cloud thread dzkeym ("Point-treatment notebook rewrite pilot"), started 2026-10-23 04:31Z, cleverly-tmle branch claude/project-thread-dzkeym; (a2) Gamma bounds after X82 part H and study SH merge. Cross-fitting owner (wave B): cloud thread ejbx32 ("Cross-fitting example rewrite"), started 2026-10-23 13:29Z, cleverly-tmle branch claude/project-thread-ejbx32; reviews in reviews/x88/cross-fitting/. Cross-fitting MERGED 2026-10-23 as cleverly-tmle #463 (main c457c277): 4 persona rounds (blocking 25, 1, 1, 0), 4 accuracy rounds ending APPROVE; fixed the old team-count rule (3 to 9 teams: experimental t interval; below 3: point estimate only). MSM-projections owner (wave B): cloud thread me576q ("MSM projections example rewrite"), started 2026-10-23 13:29Z, cleverly-tmle branch claude/project-thread-me576q; reviews in reviews/x88/msm-projections/. MSM-projections MERGED 2026-10-23 as cleverly-tmle #464 (main 2d0d1a98): 3 persona and 3 accuracy rounds (accuracy round 3 APPROVE WITH CHANGES, applied); robustness value read as a sufficient condition (0.394 point, 0.367 lower limit), benchmarks at worst-case and own rho, estimated gains per contact printed. Sequential-offers owner (wave B): cloud thread 6y4xsw ("Sequential-offers example rewrite"), started 2026-10-23 13:29Z, cleverly-tmle branch claude/project-thread-6y4xsw; reviews in reviews/x88/sequential-offers/. Twins owner (wave B): cloud thread 9wogav ("TWINS smoking and birth weight"), assigned 2026-10-23 13:33Z; starts after X86 (j) #457 merges, cleverly-tmle branch claude/project-thread-9wogav; reviews in reviews/x88/twins/ Longitudinal-survival owner (wave B): cloud thread rhauxq ("Longitudinal-survival example rewrite"), started 2026-10-23 13:30Z, cleverly-tmle branch claude/project-thread-rhauxq; reviews in reviews/x88/longitudinal-survival/. Collaborative-TMLE owner (wave B): cloud thread 06dmg9 ("Collaborative-TMLE example rewrite"), started 2026-10-23 13:30Z, cleverly-tmle branch claude/project-thread-06dmg9; three persona and accuracy rounds in reviews/x88/collaborative-tmle/ (accuracy 3 clean); DONE: cleverly-tmle PR #462 merged 2026-10-23 19:43Z Survey-nonresponse owner (wave B): cloud thread qoefkt ("Survey-nonresponse example rewrite"), started 2026-10-23 13:30Z, cleverly-tmle branch claude/project-thread-qoefkt; reviews in reviews/x88/survey-nonresponse/. Interventions owner (wave B): cloud thread 42ot6c ("Interventions example rewrite"), started 2026-10-23 13:29Z, cleverly-tmle branch claude/project-thread-42ot6c; reviews in reviews/x88/interventions/ (3 rounds; accuracy pass; open persona flags listed in the PR body, Eric's card); DONE, cleverly-tmle PR #467 merged 2026-10-23 18:35Z. | - | one branch per item | |
| 36 | BD (Eric, 2026-10-23 23:44Z) | X89 readable result summaries: statsmodels-style printed output (title, header block, estimates table, numbered plain-language notes; HTML in notebooks) for every seam that returns results, through one shared layer `cleverly._summary`; one thread per seam group | PLAN rev 2.2 (X89-plan.md; Eric 00:17Z: no library internals such as hashes in summaries; reviews in X89-plan-review.md: REVISE, then APPROVE WITH CHANGES, all applied) on plans branch claude/project-thread-pxm3c4; Eric decided D1 to D3 as recommended (2026-10-24 00:17Z); implementation T0 (foundation + TMLEResult pilot) starts after X88 (L) merges, then T1 to T5 in parallel, then T6 docs and notebooks. Owner: cloud thread pxm3c4 ("Readable result summaries"). | - | one branch per thread | |
| 37 | B5 (Eric chose 2026-10-30 14:08Z on the X90 thread card; X90 is not a row) | X11 learned-policy follow-ups, parts (a) to (n) | CLAIMED 2026-10-30 14:10Z by cloud thread 6siw1b ("Deliver learned-policy follow-ups (X11)"). Plan X11-plan.md next; source reads for (a), (b), (c), (d), (e), (f), (j) go to the research session via the coordinator | cloud:6siw1b | claude/project-thread-6siw1b (both repos) | |
| 38 | tier 1, rank 1 to 3 (PRIORITIES.md) | P1 EP learner: part A CATE contract, part B EP learner (arXiv:2402.01972v2), part C EP curve as declared rule learner | CLAIMED 2026-11-05 03:10Z by cloud thread r45xys ("Propose roadmap prioritization criteria"). PLAN rev 2.2 (P1-plan.md; reviews P1-plan-review.md, -2.md, -3.md: amend, amend, implement). Sources P1-sources.md with addendum. hapc dropped (Eric 05:18Z); shared SuperLearner library with X90. PR-a (CATE contract, cleverly.bases, projection TMLE) next | cloud:r45xys | claude/project-thread-r45xys (both repos) | |
| 39 | tier 1, rank 4 (PRIORITIES.md) | X90 adaptive TMLE for the ATE from an RCT augmented with real-world data (arXiv:2405.07186) | DONE (cloud if3miw, 2026-11-10): merged cleverly-tmle #604 (main 967ea3ca). Adaptive TMLE for a trial augmented with external data: design `TrialWithExternalData`, estimand `TrialATE` (pooled, trial), method `AdaptiveTMLEMethod` (App C CV form default, pooled Algorithm 1 form). Gated studies adaptive-tmle-trial (R=2,800, 17/17) and adaptive-tmle-selective (R=2,400; s6_cv bias leg accepted by named exception, Eric 2026-11-10), off-grid until the R atmle comparator pairing (local, non-blocking). Roadmap F40 (oracle condition, more than two levels, ratio scale). Plan X90-plan.md, progress X90-progress.md, canonical diff X90-canonical-diff.md | cloud:if3miw | claude/project-thread-if3miw (both repos) | |
| 40 | tier 2, rank 5 (PRIORITIES.md) | X91 survival targets on as many shipped estimators as possible, taking in X56 | CLAIMED 2026-11-07 by cloud thread 9h4v0k ("Plan survival estimands row"). PLAN rev 2.3 (X91-plan.md; reviews X91-plan-review.md, -2.md; sources X91-sources.md, plans #493). Parts: A eliminated competing events on every longitudinal engine (PR-A, can start now, parallel with tier 1); B survival C-TMLE (Stitelman 2010 read, plans #496; section 5 revised); C simulated-confounding replay on censored/survival fits (design note first); D separable effects, baseline covariates (hazard LTMLE, chain-rule TMLE); E separable effects with time-varying covariates refused (no EIF in any source); F Díaz 2019 drift-corrected survival TMLE after a linear-remainder audit; G continuous-time survival and competing-risks TMLE (pytmle / R concrete estimand; Rytgaard and van der Laan, Biometrika 2024, read in X91-sources.md section 8, plans #498; rev 2.3 section 8a: binary A, one-step universal update, selected-Cox-library default with the sources' interval claim, cross-fitted mode experimental until its study cells pass). AdaptiveIPTW survival and SNFTM DROPPED (Eric 11-07 04:16Z). PR-A merged (#580, G48). Part D merged path: cleverly-tmle #585 (separable effects, study separable-effects 82/82 + 10/10, G49; ~2% cross-fitted fits unconverged, kept and recorded; design X91-D-design.md). PyTorch learners moved to X94. External code review X91-external-code-review.md (dltmle, pytmle) | cloud:9h4v0k | cleverly-tmle claude/project-thread-9h4v0k | |
| 41 | between tier 1 and tier 2 (PRIORITIES.md rank 4b; Eric 2026-11-07 02:23Z) | X92 plots and visualizations: a `cleverly.plotting` layer of 19 plots chosen for unique insight, plus TOC and Qini targeting curves with intervals | DONE 2026-11-08 (build). Plan rev 3 (plans #487), sources #489, PR-5 amendment rev 2 (#495). MERGED: PR-1 forest/sensitivity/overlap (#563), PR-2 curves (#564), PR-3a diagnostics (#566), PR-3b weights/balance/zipper (#567), PR-4 confounding (#568), example-driven fixes #570, #572, #575, #578, PR-5 targeting curves with registered study (#576; 47/48 cells pass, red cell X92-paired-conservative is the pre-declared conservative reporting row; grf comparator pending), PR-6 'Plot results' tutorial notebook (#579, Opus reader/accuracy/visual review, 24 findings fixed). Deviations from plan section 8: PR-3 split into 3a and 3b; per-part branches claude/x92-part-N (Eric 11-07 14:46Z); shared registry rows for new objects (Eric 14:46Z). Remaining under the row: plots in the existing example notebooks, owned by the examples thread (X92-examples-plan.md; #569, #571, #574 merged, #577 open) | cloud:4dm34x (build) | - | |
| 42 | after X92 (PRIORITIES.md rank 4c; Eric 2026-11-07 03:06Z) | X93 smooth dose-response curve for a continuous treatment (Kennedy, Ma, McHugh and Small, JRSS-B 2017, arXiv:1507.00747; npcausal `ctseff` comparator; also a TMLE-style candidate, van der Laan, Bibaut and Luedtke 2018, CV-TMLE for a non-pathwise-differentiable kernel-smoothed curve, to be read first-hand) | DONE (cloud 7an8lw, 2026-11-09): merged cleverly-tmle #587 (main 85039c81). `DoseResponseTMLE` (CV-TMLE of the kernel-smoothed curve, per-pair Wald intervals, multiplier band, Kish support report with status `low_dose_support_plugin`), gated study `dose-response` 27/27 rows and 7/7 property cells (declared run 7f9d5172, results 165298cb), no comparator in the record. S2 DONE 2026-11-11: merged cleverly-tmle #608, reporting study `dose-response-npcausal` against npcausal `ctseff` (4,800 x n=4,000, bandwidths 2.0/2.5 from a local R pilot); truth rows 12/12, paired rows 3/6 equivalent or superior, 3 red with owners X93-upper-dose-calibration (pre-registered) and X93-failure-worst-case (worst-case accounting of 6 ctseff failures). Follow-ups: X95 (support diagnostic, clusters, known mechanism and dose atoms), F39. Earlier: PLANNING (cloud 7an8lw, 2026-11-08): X93-plan.md rev 1 (smoothed curve at declared bandwidths via CV-TMLE, band over the declared dose-by-bandwidth set; unsmoothed-curve inference to new F39); X93-sources.md requested from the local research thread. DECIDED (Eric 2026-11-07 03:34Z): the estimator is the TMLE approach to the smooth dose-response curve (the CV-TMLE line, Bibaut and van der Laan arXiv:1706.07408), not Kennedy's; Kennedy's pseudo-outcome estimator (npcausal `ctseff`) enters only as an auxiliary method or comparator where useful (TMLE-first rule, AGENT-BRIEF.md). The plan must settle the open theory the source read flagged (one fixed dose, two conjectured assumptions); sources read in X92-sources.md section 4 (plans #489): Kennedy's Wald interval covers the smoothed curve without undersmoothing; the CV-TMLE chapter is paywalled, its open companion Bibaut and van der Laan arXiv:1706.07408 covers one fixed dose and rests on two conjectured assumptions | - | - | |
| 43 | with X91 part G (Eric 2026-11-07 04:44Z) | X94 PyTorch learners in an optional extra `cleverly[torch]`: an MLP for any nuisance, a discrete-time cause-specific hazard network (X91 part G library), and the Deep LTMLE joint sequential learner (Shirakawa et al., ICML 2024; dltmle reviewed in X91-external-code-review.md) plugged into the iterated-mean LTMLE, cross-fitted, targeted by cleverly's own step. torch only (no lightning/pycox) | RESERVED; Shirakawa et al. read (X91-sources.md 8.1); X91 plan 8b states what X91 needs; X94-plan.md next | cloud:9h4v0k (reserving) | - | |
| 44 | docs, Eric 2026-11-09 22:31Z | X96 trim and differentiate the example notebooks (no notebook fully repeats another; cross-fitting becomes point-treatment's sequel; repeated checks cut from six pages; example-notebooks.md checks rule) | DONE 2026-11-10: cleverly-tmle #590 merged (e0bfc40c); plan rev 2 X96-plan.md, reviews/x96/ (plan review, impl review, claim ledger) | cloud:8jjtkz | - | |
| 45 | fix tier, rank 1 (PRIORITIES.md, Eric 2026-11-11) | Fix-1 Codex leftovers: CDR-008 support record on transformed repeated contrasts; Q2 replication-monotonicity wording | DONE 2026-11-11: cleverly-tmle #611 merged (also fixed the support record of a restamped parameter status, found in review); no study | - | - | |
| 46 | fix tier, rank 2 | Fix-2 the other five `band-finite-sample` cells | QUEUED after the six-regimen thread reports | - | - | |
| 47 | fix tier, rank 3 | Fix-3 Wald intervals in small strata and sparse arms (`strata-boundary-mean`, `X8-*-small-stratum`, `composite-high-arm`, `F4-calibration-draws`) | QUEUED; source read first | - | - | |
| 48 | fix tier, rank 4 | Fix-4 X54 parts (d), (f), (g), owner `F28` | QUEUED | - | - | |
| 49 | fix tier, rank 5 | Fix-5 heavy inverse weights (`X40-sdr-heavy-ratios`, `mtp-pricing-calibration`) | QUEUED after the SDR n=2000 thread reports | - | - | |
| 50 | fix tier, rank 6 | Fix-6 DR-TMLE one-correct bias on the pooled construction (`RM18-one-sided-bias`, `X8-drtmle-one-sided-bias`) | QUEUED; planning call first | - | - | |
| 51 | fix tier, rank 7 | Fix-7 study-design faults, re-declared at each study's next regeneration | WAITING on regenerations; no standalone run | - | - | |
| 52 | fix tier, rank 8 | Fix-8 X76 parts (a) to (g), studies of shipped options | QUEUED | - | - | |

## Study queue (as of 2026-11-11)


**Local run order (2026-10-16, Eric):** gating Python items already running first (row 38 X40 S2, then row 35 X46 resume); then the X39 Python study work (about 1,290 CPU-h at B = 199, pilots first, the SDR bootstrap pilot as a stop gate; items and commits come from the X39 thread); then every R or Docker comparator phase (items 9, 18, 14(c), 20, 21, 39, 40 and the rest).

**Local queue state (2026-10-17 18:10Z, for a successor thread):** row 35 (X46) running, then row 41 (X39, auto-started by the armed chain). After those, the R and Docker phases in this order: 9 (X16 at 4c26dd05), 18 (X30 at 74562fae), 14(c) (X32 at 26942a6e), 20 and 21 (X14 at 56c2d18b), 42 (X40 at 815b44b8, smoked exact), 44 (X32b at 9285c0f9), then the X44 EconML row; one docker build at a time. Paused, not needed: X19 S1 R checkpoints in the `cleverly-cache` volume (`longitudinal-incremental/e7c492891fd7`; X19 moved S1's regenerate to the cloud). Machine notes: Docker Desktop must be started after a reboot; `~/.wslconfig` sets the Docker VM to 24 GB; Windows AC standby is set to never; R containers cap their own threads and CPUs from cleverly-tmle main 6235b741 (#373: OMP/OPENBLAS/MKL/BLIS/VECLIB threads = 1 and `docker run --cpus CLEVERLY_R_CORES`), so `docker update --cpus` is no longer needed for runs started from a checkout with main merged in (runs pinned to an older commit still need it); harness background tasks die at 2 h, so long runs launch detached from `local-queue-scripts/`. Worktrees: `cleverly-tmle-beta-x39`, `-x40`, `-x41`, `-x45`, `-x22`, `-x19`, `-x32`, `_x31_run`, `_x40_r_run`, `_x19_refit_run`, `C:/x46/repo`.

The local thread runs these rows, so the `C:/Users/...` paths in the commands are local-only. It pulls the plans repo before each queue action.

Order (Eric, 2026-10-14): Python phases that gate a merge run before R comparator phases. An R comparator item never blocks its row's merge; mark it `pending (not blocking)` until it runs.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | X17 / drtmle_oat_per_arm | agent/beta-x17 @ acfaceb2 (corrected declaration) | `python -m tests.canonical.drtmle_oat_per_arm.regenerate --jobs 12 --reference-jobs 3 --cache C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x17_cache` | about 2.2 CPU-h (property phase; primary and R phases from cache) | `EXPECTED_RED` corrected to 30 truth rows plus 13 property rows (X17-progress.md) | done 2b5627f9 (red set = corrected EXPECTED_RED, 43 rows; _x17_rerun2_check.log) |
| 2 | RM39a2 / R harness failure recording (PR #281) | claude/project-thread-39zuwu @ da65f10e (or later head) | (a) `python -m tests.canonical.harness_fixture.smoke`; (b) `python -m tests.canonical.harness_fixture.determinism stage --work C:/Users/erics/Documents/Projects/cleverly-beta-plans/_rm39a2_det --jobs 4`; (c) the same with `stage-probe`. Commit `tests/canonical/harness_fixture/fixture-manifest.json`, `smoke/` and `determinism.csv` to the branch and push | Docker images for every R study; a few CPU-h | smoke: every a2 case passes; determinism: every `a2` row reads `identical` (the fast-tier witness gate fails otherwise). A `DIFFERS` row means a stage edit changed a result: stop and report it here, do not edit the ledger | done 363eb114, with a finding (run at 213fc8d6). Smoke exit 0. `stage`: 123 `a2` rows, all `identical`. `stage-probe`: 156 `a2-probe` rows, 74 `recorded`, 37 `fatal`, 45 `DIFFERS: stop`. The 45 are all three probes of 15 runners: drtmle_composite, drtmle_mar, drtmle_mar_multi_arm, drtmle_oat_per_arm, known_mechanism, known_mechanism_drtmle, multi_arm_drtmle, tmle_cde, tmle_learned_weighted, tmle_mar, tmle_mar_arm_indexed_cvtmle, tmle_mar_attributable, tmle_mar_natural_course, tmle_mar_natural_course_cvtmle, tmle_weighted. Entry and glm.fit traces: the log prints `recorded fitting_failure for group g000000001`, then `study_collect` stops with `1 of N workers returned no result at all (groups 1); they were killed rather than erroring`. Truth cut: mclapply warns `scheduled core 1 encountered error in user code`, then the same `study_collect` stop, with no truth-join message. Not a memory kill (4 GB limit, about 210 MB used). Rows committed as written; per-run logs are in `_rm39a2_det/<slug>/stage_probe_*.log` on the local machine. Note: `stage` needs `determinism inputs --work DIR` first; the queued command omitted it |
| 3 | X16 / ctmle_sequence_witness (R exactness fixture, not a registered study) | cleverly-tmle claude/project-thread-lw2yu2 @ 14c32fb (or later head) | Build `cleverly-ctmle-reference:18de559` from `tests/canonical/ctmle_selector/Dockerfile` if absent; then `python -m tests.canonical.ctmle_sequence_witness.regenerate`. Then `pytest -q tests/unit/test_ctmle_sequence_witness.py`. Commit every file the run writes in `tests/canonical/ctmle_sequence_witness/` (LF) and push, whatever the test result | minutes (one R run per screened seed, about 30 s each) | the seed search stops at the first seed that passes; `manifest.json` records rejected seeds. If no seed passes, or witness.R errors, or a comparison test fails, paste the error, the `search` list and the failing assertion here; do not edit the code | done 9c733724, tests 15 pass / 2 fail (run at 28a31165, image sha256:cea70143...). regenerate exit 0; the search stops at seed 20261763 after 163 rejections, all in `manifest.json` `search` (96 `the path accepts 1 candidate(s); W1 needs two`, 53 `the initial Q leaves (0.02, 0.98)`, 9 R `length of 'dimnames' [1] not equal to array extent`, 3 R `the final step picks index 19, an end of the remaining penal...`, 2 `a deciding score gap ... is not above 1e-06`). Failing assertions, both exact float compares that differ in the last printed digit: (1) `TestTheFixture::test_the_seed_redraws_the_inputs`, line 85, `np.testing.assert_array_equal(drawn, grid)`: 20 of 20 mismatch, for example 0.22190051230617733 (drawn) against 0.2219005123061773 (grid.csv), max relative difference 1.68e-13; (2) `TestCtmleGlmnet::test_the_accepted_penalties_are_exact`, line 204: 0.1166467860184777 (grid) against 0.116646786018478 (glmnet_path.csv `lambda`). The CSV files hold 15 to 16 significant digits. No code edited |
| 4 | RM40b / drtmle_one_wrong (witness study, reporting policy, no R reference) | claude/project-thread-u5pipl @ d2cedb3a or later head (later commits leave the study modules unchanged; run from the branch tip so HEAD equals its upstream) | set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1, then `python -m tests.canonical.drtmle_one_wrong.regenerate --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_rm40b_run --jobs 12` (declared run form: clean tree, HEAD equal to upstream, empty --output). Commit the copied artifacts in tests/canonical/drtmle_one_wrong/ (summary.csv, replicates.csv.gz, performance-tests.csv, equivalence.csv, properties.csv, property-replicates.csv.gz, manifest.json, run.log) to the branch and push | about 22,000 fits (4,000 primary + 18,000 property), about 4.2 CPU-h by the R = 200 pilot on a loaded 4-vCPU VM; memory under 200 MB per worker | the cloud session reads the cells per RM40-plan.md 5.9 (red C row: finite-sample only under its three conditions, owner RM40-conservative-resolution; any other red row is a defect suspect). Do not edit artifacts or add replications | done 760aa955 (run at 455f71d3, exit 0, declared form, about 16 minutes of wall time on 12 cores; 8 files committed as written, LF checked; cells not read by the local thread). Run folder `_rm40b_run` and host scratch `%LOCALAPPDATA%/cleverly/runs/drtmle-one-wrong/a3075d78333c` kept on the local machine |
| 5 | X30 / C-TMLE0 R witness fixture (not a registered study) | cleverly-tmle claude/project-thread-c0f706 @ a8ae0808 (or later head) | `python -m tests.canonical.ctmle_derivative_witness.regenerate` (needs the `cleverly-ctmle-reference:18de559` image from `tests/canonical/ctmle_selector`). Commit `inputs.csv`, `penalties.csv`, `summary.csv`, `lasso.csv`, `versions.csv`, `rows-*.csv` and `manifest.json` in that directory, LF, and push | seconds (n = 1,000, one glmnet fit and eight glm fits) | regenerate.py stops on any failed check (zero finite difference, shrink bound reached, near-singular design, too few crossing rows); witness.R stops unless its type-3 copy equals ctmleGlmnet, ctmleGeneral and fluctuation="linear" bit for bit. On a stop, record the message here and do not edit the scripts. Then run `pytest tests/unit/test_ctmle_derivative_witness.py` and record the result | done b82adebc, tests 4 pass / 5 fail (run at bdfcaac5 and again at 48f7b5ed, same bytes). regenerate exit 0, no stop. Read by c0f706: test-side scale error and a wrong bound_source expectation, both fixed; 9 of 9 pass at 5117362b, no re-run needed. Original failures: (1) `test_the_manifest_records_the_committed_bytes`, line 92: `manifest["versions"]["bound_source"]` is `ctmle`, the test expects `tmle`; (2) `test_the_seam_reproduces_r_type_3` for A-binary, A-continuous, B and C: `result.epsilon` against summary `H0W, H1W, ddH0W, ddH1W` at rtol 1e-06, 4 of 4 mismatch in each block. A-binary: seam [1.770666, 0.417542, 25.366352, -10.03322] against R [0.05176, -0.038274, 2.226806, -0.541129]. A-continuous: [2.178096, 1.41593, 18.073065, -1.191043] against [0.012318, -0.020122, 0.762199, -1.057935]. B: [2.04144, 0.58965, -2.168463, 0.06822] against [0.055887, -0.015176, -0.145939, -0.040881]. No script edited |
| 6 | X4 / longitudinal_sdr (registered study, lmtp 1.5.4 reference) | cleverly-tmle main @ the commit named in this row's status (HEAD equal to upstream) | Build `cleverly-lmtp-crossfit:1.5.4` from `tests/canonical/lmtp_crossfit` if absent. (a) `python -m tests.canonical.longitudinal_sdr.gates --replicates 3 --n 2000`; commit `gates.csv` and `timing.csv` and push. If any G1 row exceeds 1e-6 or G2 fails, stop and record the rows here. (b) Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1, then `python tests/canonical/longitudinal_sdr/regenerate.py` (clean tree, HEAD equal to upstream). Commit every file it writes in `tests/canonical/longitudinal_sdr/` (LF) and push | about 9.5 CPU-h (properties about 9 CPU-h; primary and R phases small); memory under 1 GB per worker | the cloud session reads the verdicts per X4-plan.md 6.8 to 6.11. Do not edit artifacts or add replications | done: (a) 8e0b21b1, (b) 9da84016, both on cleverly-tmle `claude/project-thread-y47s40`, in PR #292 to main (opened by the local thread, assigned to Eric; the X4 session reads the verdicts and finishes the docs there). (b) ran at c77fe1fd (main 2a8ad955 with the gate commit merged), 2026-10-14T03:34Z to 04:47Z, exit 0, 7 files committed as written, LF checked. The log's reporting-policy table lists `sequential_double_robustness both_correct__n_2000` and `simultaneous_coverage six_regimens__simultaneous_band` as published scientific failures. Cells not read by the local thread |
| 6 | X30 / ctmle-derivative (registered study, reporting policy, R reference) | cleverly-tmle claude/project-thread-c0f706 @ 4ba150cb (or later head; carries X16's `_mle` fix 94930c07) | (a) R smoke now: build `cleverly-ctmle-reference:18de559` from `tests/canonical/ctmle_selector/Dockerfile` if absent, then `python -m tests.canonical.ctmle_derivative.regenerate --replicates 20 --skip-properties --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x30_smoke --jobs 4`; record R's seconds per fit, Python's seconds per fit and the paired-difference SD of both scenarios from the output summary here; commit nothing. (b) Full run, only after this row's status says the X16 `_mle` fix is merged into the branch: set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1, then `python -m tests.canonical.ctmle_derivative.regenerate --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x30_run --jobs 12` from the branch tip (clean tree, HEAD equal to upstream, empty --output). Commit the copied artifacts in `tests/canonical/ctmle_derivative/` (LF) and push | (a) minutes; (b) 1,600 primary fits on each side plus about 22,000 property fits, about 20-25 CPU-h at 3.8 s per fit | the cloud session reads the cells per the declared red-cell reading in `tests/studies/ctmle_derivative_properties.py` (owner X30-derivative-reading). If a fit fails with a non-converged `_l1_logistic` fit, stop and paste the error here. Do not edit artifacts or add replications | (a) done at 5117362b, exit 0, nothing committed (outputs in `_x30_smoke`). The run records no fit times, so these are wall-clock bounds from a timed repeat with a kept cache (same `summary.csv` bytes), 40 fits on 4 cores: Python phase 9.3 s of wall time including process start, so at most 0.93 core-seconds per fit; R phase 7.1 s of wall time including container start and the 2.7 s calibration, so about 0.45 to 0.7 core-seconds per fit. Both are far below the 3.8 s per fit in the budget. Paired-difference SD against the plain TMLE (`paired-tmle.csv` `sd_difference`): binary_declared_pair 0.001265, binary_pipeline 0.001814. Paired-difference SD against r-ctmle (`equivalence.csv` `paired_se` times sqrt(20)): binary_declared_pair 7.26e-07, binary_pipeline 2.44e-04; both rows read `equivalent`, 0 dropped. No `_l1_logistic` failure. R worker 214 MB. (b) done dad9b581 (run at 4ba150cb, exit 0, 2 h 36 min of wall time on 12 cores for the property phase; the Python and R phases came from the cache of the stopped first run of the same key, 5 minutes). This study's `regenerate.py` calls the plain `main`, not `declared_run.declared`, so nothing was copied and no `run.log` exists: the local thread copied the nine output files byte for byte from `_x30_run` and checked each against its manifest sha256. Cells not read by the local thread. The log's failure table lists one property row, `double_robustness both_wrong control` |
| 7 | RM39a2 / probe re-run after the fitter fix (PR #281) | claude/project-thread-39zuwu @ 0e69fc98 (or later head) | (a) `python -m tests.canonical.harness_fixture.determinism inputs --work C:/Users/erics/Documents/Projects/cleverly-beta-plans/_rm39a2_det`; (b) `python -m tests.canonical.harness_fixture.determinism stage --work C:/Users/erics/Documents/Projects/cleverly-beta-plans/_rm39a2_det --jobs 4 --runners drtmle_composite/run_study.R,drtmle_mar/run_study.R,drtmle_mar_multi_arm/run_study.R,drtmle_oat_per_arm/run_drtmle_oat_per_arm.R,known_mechanism/run_study.R,known_mechanism_drtmle/run_study.R,multi_arm_drtmle/run_multi_arm_drtmle.R,tmle_cde/run_study.R,tmle_learned_weighted/run_study.R,tmle_mar/run_study.R,tmle_mar_arm_indexed_cvtmle/run_study.R,tmle_mar_attributable/run_study.R,tmle_mar_natural_course/run_study.R,tmle_mar_natural_course_cvtmle/run_study.R,tmle_weighted/run_study.R`; (c) the same with `stage-probe`. Commit `determinism.csv` to the branch and push | the 15 Docker images; under 1 CPU-h | cause of item 2's finding: `mclapply` with `mc.preschedule = TRUE` forced an inline `study_fitter(...)` in each child, so the parent never registered the groups and `study_collect` could not retry or assemble. 67b14ea9 builds the fitter in the parent in 17 files. Expected: every new `a2` row (the 15 new runner hashes) reads `identical`; each entry-trace probe reads `recorded`; glm.fit reads `recorded` or `absorbed`; the truth cut reads `fatal` with the truth-join message. Any `DIFFERS` row: stop and report it here | done 2453bd37 (run at 0e69fc98, all three steps exit 0). The run added 75 rows and every one meets the expected reading: 30 `a2` rows `identical`; 15 entry-trace probes and 15 glm.fit probes `recorded`; 15 truth cuts `fatal` with the truth-join message (for example `no truth for binary_mar_outcome_and_treatment replicate 0`). Open point for the #281 session: `record()` appends, so the 45 `DIFFERS: stop` rows written at 213fc8d6 (CSV data rows 230-241, 245-250, 299-301, 341-364 by 1-based data index) are still in `determinism.csv`. The local thread did not remove them; decide there how the ledger supersedes them |
| 8 | RM39a2 / harness smoke re-run (PR #281) | claude/project-thread-39zuwu @ c10ec20f (or later head) | `python -m tests.canonical.harness_fixture.smoke`. Commit `tests/canonical/harness_fixture/fixture-manifest.json` and `smoke/` to the branch and push | the fixture image; minutes | CI at 2453bd37 failed only `test_a_resume_reuses_a_failure_checkpoint`: the smoke at 213fc8d6 wrote `attempts_r2: 0` while it recorded r000000002's failure. The fixture fit log lost that line; c10ec20f gives each process its own log file. Expected: exit 0 and `stage_stream_resume.attempts_r2` = 1 in `smoke/results.json` | done 3c63bc9a (run at c10ec20f): exit 0, `attempts_r2` = 1, `reused` true, `stopped_exit` 137; `pytest tests/unit/test_harness_fixture.py` passes locally (29 tests) |
| 8 | X14 / A2 R smokes for studies H and C (not the declared runs) | cleverly-tmle claude/project-thread-njvfas @ 7c25b9ae or later for (a); (b) is done at df4aec8d | (a) `python -m tests.canonical.point_survival_hazard.regenerate --replicates 20 --primary-only --jobs 4 --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x14_smoke_h`; (b) `python -m tests.canonical.point_survival_curve.regenerate --replicates 20 --primary-only --jobs 4 --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x14_smoke_c` (builds `cleverly-tmle3-survival:ed72f8a-glmnet5.0` from `tests/canonical/tmle3_survival/Dockerfile` if absent). Copy each run.log and the two output directories into the plans repo as `_x14_smoke_h/` and `_x14_smoke_c/` and push. Commit nothing to cleverly-tmle | minutes: 20 replicates x 2 scenarios (H) and 20 replicates x 2 arms (C), plus the image build (glmnet compiles from source) | H: the `survtmle-hazard` lines of run.log (failures, max_abs_meanIC against tol, converged). C: the `tmle3-survival` lines (nonzero_steps, solved, maxit_bound, printed_errors, travel, max_se_gap). On any R error, an image build failure or a `stop()` from the runner, paste the message here and do not edit the code. The cloud session reads the numbers against plan 3.4 and fixes the runner before the declared runs | done 2026-10-14 for (a) at 7c25b9ae (local thread): H passes. Exit 0. 105 `survtmle-hazard` lines: failures 0 and initial_failures 0 in all 105; converged TRUE in 101; FALSE in 4 (survival rep 11 t0=5 max_abs_meanIC 0.00150; competing rep 4 t0=2 0.00061, rep 9 t0=4 0.00065, rep 14 t0=4 0.00058; tol 0.0005); other_warnings 0 to 3. equivalence.csv: 20 of 21 rows pass; `competing cif_regimen[arm0, death @ t=4]` reads inconclusive at 20 replicates. run.log and the H outputs are in `_x14_smoke_h/`. Nothing committed to cleverly-tmle; no code edited. Previous: requeued for (a) only: the runner now reads `D.j<j>.z<z>`, the hazard method's influence column, and checks its sign. Previous: second run at df4aec8d: (b) C passes, (a) H fails again the same way. H: exit 1 in the R calibration run. One line printed, `survtmle-hazard scenario=competing replicate=0 t0=2 failures=0 other_warnings=0 initial_failures=0 max_abs_meanIC=0.00020013349278041274 tol=0.00050000000000000001 converged=TRUE`, then `Error in ic_column(fitted, code, arms[[arm]]) : no influence column IC1star.Z0; survtmle returned D.j1.z0, D.j2.z0, D.j1.z1, D.j2.z1`. Output folder empty. C: exit 0, 42 `tmle3-survival` lines (20 replicates x 2 arms, plus calibration): solved TRUE in all 42, maxit_bound FALSE in all 42, printed_errors 0, nonzero_steps 3 to 29, travel 0.0032 to 0.0485, max_se_gap 4.05e-06 to 4.43e-06. Logs and the C outputs (summary.csv, equivalence.csv, performance-tests.csv, replicates.csv.gz) are in `_x14_smoke_h/` and `_x14_smoke_c/`. No code edited. First run at baaa2d36 failed both (H the same error; C a data.table join) |
| 9 | X16 / canonical-ctmle-sequences (R ctmle comparison phase; Python property evidence merged in #308) | cleverly-tmle claude/project-thread-lw2yu2 @ 4c26dd05 (or later head; main 5a8b31c7 plus the comparator registration) | Build `cleverly-ctmle-reference:18de559` from `tests/canonical/ctmle_selector/Dockerfile` if absent. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1, then from the branch tip (clean tree, HEAD equal to upstream, empty --output): `uv run --extra dev python -m tests.canonical.ctmle_sequences.regenerate --skip-properties --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x16_r --jobs 12`. Copy the outputs into `tests/canonical/ctmle_sequences/` (LF) if the run does not, check each against its manifest sha256, commit and push | a few CPU-h (1,600 R fits plus the Python primary phase at 800 × n=2000 per scenario) | the cloud session reads the replay gates and the selection files (red gate owner X16-sequence-reading). `--skip-properties` reuses the committed property files. Do not edit artifacts or add replications. If an R fit fails, stop and paste the error here | DONE d3622f4e; registered in cleverly-tmle #376 (merged 2026-10-21) |
| 10 | RM39b1 / zEpid runner failure recording (fold-targeted-cvtmle; result-neutral witness) | cleverly-tmle claude/rm39b-2cuzj7 @ 240274c1 (main after #285; #285 merged before the witness, so main is red on the witness test until this runs) | (a) `python -m tests.canonical.harness_fixture.determinism inputs --work C:/Users/erics/Documents/Projects/cleverly-beta-plans/_rm39b_det --studies fold-targeted-cvtmle`; (b) `python -m tests.canonical.harness_fixture.determinism stage --work C:/Users/erics/Documents/Projects/cleverly-beta-plans/_rm39b_det --jobs 4 --runners zepid_cvtmle/run_zepid_cvtmle.py --base 227cf50b --step-name b1`. Commit `tests/canonical/harness_fixture/determinism.csv` to the branch and push | the zEpid image; minutes | every new `b1` row reads `identical` (the fast-tier witness gate `test_every_rm39a2_judgement_has_its_determinism_witness` fails until it does). A `DIFFERS` row: stop and report it here; do not edit the ledger | done 634d4fad on claude/rm39b-2cuzj7 (run at 240274c1): one `b1` row for zepid_cvtmle/run_zepid_cvtmle.py, `identical` (sha_base = sha_head 765f9996...); `test_every_rm39a2_judgement_has_its_determinism_witness` passes locally. Tool defect: `determinism inputs` selects Rscript targets only (`targets(("Rscript", "python")) if step == "stage" else ("Rscript",)`), so step (a) wrote no samples for this Python runner and `stage` then failed on the missing `samples.csv.gz`. The local thread drew the samples by calling the module's own `write_inputs` for the same target and re-ran `stage`; no code edited. The branch is behind main; its session opens the PR |
| 11 | X32a / longitudinal-repeated-outcome (R smoke only, not the declared run) | cleverly-tmle claude/project-thread-hk5ncx @ 9bfa7590 (or later head) | `python -m tests.canonical.ltmle_repeated.regenerate --replicates 8 --n 2000 --skip-properties --allow-failures --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x32_smoke` (uses the `cleverly-ltmle-reference:1.3-0` image; build it with `docker build -t cleverly-ltmle-reference:1.3-0 tests/canonical/ltmle` if absent). Copy run.log and the output's summary.csv and equivalence.csv into the plans repo as `_x32_smoke/` and push. Commit nothing to cleverly-tmle | minutes | the runner and `tests/canonical/ltmle_repeated_adapter.R` have never run (no R in the cloud). Expected: exit 0, every horizon h = 1, 2, 3 fitted by R for each plan, no dropped replicates. On any R error or `stop()`, paste the message here and do not edit the code; the hk5ncx session fixes the runner | done at 9bfa7590 (third try), exit 0, 8 replicates at n = 2,000: R fitted all 13 estimands (horizons 1, 2 and 3 for `always` and `never`, 2 and 3 for the dynamic rule, and the five contrasts), 8 paired replicates each, 0 dropped, no failures file, R worker 101 MB. `run.log`, `summary.csv` and `equivalence.csv` are in `_x32_smoke/`. Earlier runs: d9818119 failed on the PhaseResult contract; 6b0baaf5 stopped on `prediction from rank-deficient fit` at n = 400 |
| 9a | X19 / longitudinal-incremental (S1, npcausal 0.1.0 reference). **TOP PRIORITY**: main's runner-parity test needs this study's `manifest.json`, so every PR is red until it lands | cleverly-tmle claude/project-thread-790g2z @ 201a0d42 (or later head; run from the branch tip so HEAD equals its upstream) | Step (a) is done: the gate outputs of the 96,000 run (every G1 and G2 row passes) are committed on the branch, and no gate input changed since. Do not rerun it. (b) set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1, then `python tests/canonical/npcausal_longitudinal_incremental/regenerate.py` (clean tree, HEAD equal to upstream). Commit every file it writes in that directory (LF) and push | about 110 CPU-h: Python primary about 10 (two scenarios at n = 96,000, 1,000 replicates); R primary about 50 (2,000 npcausal calls at about 85 s each, from `timing.csv`), run 16 replicates per chunk in parallel; calibration about 27 (n = 48,000, 3,000 replicates); root-n ladder about 13 (24,000, 64,000, 96,000); robustness and the rest about 10 (48,000 and 96,000). The Python parent peaks near 9 GB while it writes the sample archive. Worker counts that divide 16 avoid idle workers at chunk barriers. Report peak memory | the cloud session reads the verdicts per X19-plan.md 6 and the declared red-cell route in the study module. Do not edit artifacts or add replications | DONE: the S1 manifest.json is on cleverly-tmle main (X19 PRs #342 and #345 merged); the running line below is stale. Earlier: running 2026-10-14T14:50Z at 201a0d42 (local thread; `--jobs 16 --reference-jobs 8 --cache .../_x19_cache`; log `_x19_s1_log/run.log`). Previous: RE-RELEASED 2026-10-14 at 201a0d42 after the pre-queue design review and a second review of its fixes (cloud:790g2z). Changes since c3468496: the mechanism-term control reads the curve on the outcome's own scale; the robustness and targeting fits use a linear outcome regression at 48,000 and 96,000; calibration runs 3,000 replicates; the R phase runs in parallel; the sample frames use compact types. Gate kill history: the pinned `ipsi` bootstrap matrix (about 19 GB at n = 96,000) was streamed in c3468496 |
| 9b | X19 / longitudinal-incremental-dropout (S2, no reference) | cleverly-tmle claude/project-thread-790g2z @ 340fcd6a (or later head; run from the branch tip so HEAD equals its upstream) | set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1, then `python tests/canonical/longitudinal_incremental_dropout/regenerate.py` (clean tree, HEAD equal to upstream). Commit every file it writes in that directory (LF) and push | about 140 CPU-h, measured single-threaded in the cloud: primary about 22 (four scenarios at n = 80,000, 1,000 replicates); law C calibration about 53 (n = 48,000, 3,000); law D band about 21 (n = 48,000, 3,000); competing-risk cell about 40 (n = 96,000, 3,000); clustered pair about 3 (n = 8,000, 3,000). No sample archive; about 0.65 GB per worker. The property phase has no checkpoints, so a kill loses it: keep the host awake | the cloud session reads the verdicts per X19-plan.md 6 and the declared red-cell route in the study module. Do not edit artifacts or add replications | done dd77aea8 (run at 340fcd6a, local thread, --jobs 16, 2026-10-14T20:21Z to 2026-10-15T07:05Z, about 10.7 h wall; branch tip f2c5eac1 merged by fast-forward before the commit). The driver exited 1 on one property gate but wrote every artifact; all 7 files committed (LF). performance-tests 40 of 40 pass; properties 25 of 26 pass. Failed: `interval_calibration competing_contrast_x2_h3__correctly_specified` (n 96,000, 3,000 replicates, 0 failed fits): bias -1.5e-05 (CI -5.3e-05 to 2.2e-05), se_ratio 1.047 (CI 1.012 to 1.083), coverage 0.9593 (CI 0.9491 to 0.9681), efficiency_reported_ratio 1.00057 (CI 1.00046 to 1.00068); `passed` False. Log `_x19_s2_log/run-final.log`. The cloud session reads the verdict |
| 9c | X19 / three property cells on their own sample streams (Python only, no Docker; gates the X19 merge) | cleverly-tmle claude/project-thread-790g2z @ 2938fb4b (exactly; any clean worktree at that commit) | In a worktree at 2938fb4b with `PYTHONPATH=<worktree>/src;<worktree>` and OMP_NUM_THREADS, OPENBLAS_NUM_THREADS and MKL_NUM_THREADS set to 1, from the worktree: `python C:/Users/erics/Documents/Projects/cleverly-beta-plans/X19-refit.py run tests.studies.longitudinal_incremental_properties 16 C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x19_refit/s1mt mechanism_term_necessity --down-to 0` (resumable: rerun the same command after an interruption). Then, if time remains, the same command with `targeting_necessity` and `_x19_refit/s1tn`. Every few hours and at the end, `git add -f _x19_refit`, commit on branch `queue/x19-refit` (never main), push it, and tell the coordinator the lowest part index in each folder | mechanism_term_necessity: 3,000 fits at n = 48,000 (about 20 CPU-h); targeting_necessity: 1,000 fits at n = 96,000 (about 16 CPU-h). The cloud runs both from the front, so the local share is what remains when they meet | parts only; the cloud session splices and judges | WITHDRAWN 2026-10-15: X19 finished the three shared-fit refits in the cloud (cleverly-tmle PR #342); never run locally |
| 12 | X29 / drtmle_oat_per_arm_strata_missing R smoke (disposable; primary only) | claude/project-thread-wgkluv @ c86827f4 | `python -m tests.canonical.drtmle_oat_per_arm_strata_missing.regenerate --replicates 2 --primary-only --jobs 4 --reference-jobs 2 --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x29_rsmoke --cache C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x29_rsmoke_cache` | minutes | drtmle runs on every primary scenario and the paired rows compute. The runner was written before RM39a2 (#281) landed on main, so a harness error is a runner defect: stop and report it here, do not run item 13 | done at c86827f4, exit 0: drtmle ran on every primary scenario and the paired rows computed, 0 dropped (2 replicates; largest paired mean difference 2.6e-05, `or[1 vs 0]` in three_arm_missing). Outputs in `_x29_rsmoke` on the local machine |
| 13 | X29 / drtmle_oat_per_arm_strata_missing (registered study, reporting policy, R drtmle 1.1.2 reference) | claude/project-thread-wgkluv @ c86827f4 | `python -m tests.canonical.drtmle_oat_per_arm_strata_missing.regenerate --jobs 12 --reference-jobs 3 --cache C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x29_cache`, then commit `tests/canonical/drtmle_oat_per_arm_strata_missing/` to the branch and push | about 0.7 CPU-h Python (measured) plus 0.6 to 1.5 CPU-h R (estimate) | READING_RULE in the properties module: red truth or ladder rows that pass the route go to F19 OWNERS via `routed_rows()`; any `defect_suspects()` entry stops the run for diagnosis. Ladder runs R = 800. Some property fits end with a ConvergenceWarning at the 0.9995 clip (n_500: about 400 of 2,000); expected, not a defect | done ae53bbb4 (run at c86827f4, 2026-10-14T02:41Z to 02:56Z, exit 0, so no `defect_suspects()` stop; 9 artifacts committed as written, LF checked; cells not read by the local thread) |
| 14 | X32a / longitudinal-repeated-outcome, fourth declaration (R ltmle 1.3-0 paired reference). Split: the Python property phase runs in the cloud (hk5ncx, CLAIMED); the local machine runs only the smoke and the primary/R phase | cleverly-tmle claude/project-thread-hk5ncx @ the head named in the status column (run from the branch tip so HEAD equals its upstream) | (a) LOCAL smoke now, at 2fa5a828 or later: `python -m tests.canonical.ltmle_repeated.regenerate --replicates 700 --skip-properties --allow-failures --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x32_smoke4 --jobs 12` (builds `cleverly-ltmle-reference:1.3-0` from `tests/canonical/ltmle` if absent), then `python -m tests.unit.test_ltmle_repeated_method_study C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x32_smoke4/replicates.csv.gz` (the parity check). Copy run.log and the parity output into the plans repo as `_x32_smoke4/` and push; commit nothing to cleverly-tmle. (b) CLOUD (hk5ncx): the property phase at the declared commit; its `properties.csv` and `property-replicates.csv.gz` are committed to the branch. (c) LOCAL, at cleverly-tmle claude/project-thread-x0xkyt @ 3e19f2a6 (ltmle moved to `reference`; run from the branch tip so HEAD equals its upstream; the Docker VM must expose at least 12 CPUs because the runner passes `docker run --cpus 12`): from a clean tree, set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1, then `python -m tests.canonical.ltmle_repeated.regenerate --skip-properties --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x32_run4 --jobs 12 *> _x32_run4.log` (empty --output; `--skip-properties` copies the committed property files into it), then the parity check `python -m tests.unit.test_ltmle_repeated_method_study C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x32_run4/replicates.parquet` (expect `31200 paired rows, 2400 to 2400 in each of 13 cells`, exit 0). Then copy every file of `_x32_run4/` (failures files included if any) into `tests/canonical/ltmle_repeated/` with `Copy-Item ... -Force`, commit them (LF) and push to claude/project-thread-x0xkyt, whatever the verdicts. Do NOT run `tests.studies.evidence.document`; the X32a thread registers the page. If interrupted, rerun the same command at the same commit into a new empty --output (no `--fresh`); it resumes from the cache | (a) minutes: 700 replicates at n = 3,000, plus R with a second gcomp call per fit; (c) 2,400 primary replicates at n = 3,000 on each side, R about twice the third run per replicate | (a) expected: exit 0, no `unexpected ltmle warning`; the smoke includes the seven separated draws (157, 242, 309, 444, 506, 528, 693). Paste any R error or warning and the parity output, and stop. (c) the cloud session reads the verdicts. Do not edit artifacts or add replications | (c) DONE b7ac5f78 on claude/project-thread-x0xkyt (local thread, run at 3e19f2a6, --jobs 12, BLAS 1, attestations off, 2026-11-01): exit 0, no R warnings, 21 declared separated draws; parity 31200 paired rows, 2400 to 2400 in 13 cells; performance-tests 26/26, equivalence 13/13. Sent to the X32a thread. Previous: (c) DONE 2026-11-01: local run at 3e19f2a6, outputs b7ac5f78 (exit 0, 11 min, no R warnings; 26/26 independent, 13/13 equivalence, parity 2,400 to 2,400 in all 13 cells); registered by cleverly-tmle #538 (merge 5ddd57b4). Earlier: QUEUED 2026-10-31 at x0xkyt 3e19f2a6 (design review by Opus medium: ready; current main refits the committed cleverly rows exactly; 21 separated draws in the 2,400, 14 of them new to R, none rank deficient; an R warning stops the run: paste it and stop, do not retry). Report to the X32a thread cmsg_01SGEzGjUnRawkmyRzYxJfL9MV6mvbLjjkEbJbzxGpcczv. Earlier: (b) COMMITTED 26942a6e (cloud, run at 2fa5a828, 10,117 s on 4 cores; 107 of 107 property rows pass). (c) WAITING: X32a merged as #305 with the R comparator pending, and the cloud ran the Python primary (8fb145a2). (c) now runs from a follow-up branch that moves ltmle from pending_reference to reference; hk5ncx names its commit here after #306 merges. Not runnable until then; it blocks nothing. (a) done 2026-10-14 at 2fa5a828 (local thread, --jobs 6 beside 9a): exit 0, 700 of 700 samples, no `unexpected ltmle warning`; 7 `QuasiBinomialSeparationWarning` lines (the seven declared separated draws). Parity check exit 0: `9100 paired rows, 700 to 700 in each of 13 cells`. run.log, parity.txt and the outputs are in `_x32_smoke4/`. Nothing committed to cleverly-tmle. (b) and (c) unchanged. Previous: QUEUED (a) at 2fa5a828. Fourth declaration passed its pre-queue Opus high design review after fixes (calibration 8,000 by the pooled rule; property families sized per family; adapter guard; R-matching probability bound). (b) running in the cloud. Runs 1-3 (5728c3ce, 2745a02d, 52cb8596) are superseded |
| 16 | X29 / drtmle_oat_per_arm_strata_missing full rerun (ladder re-declared at n = 2,000 / 4,000 / 8,000; supersedes item 13's property artifacts) | claude/project-thread-wgkluv @ 9e0426d3 | pull the branch, clean tree, then `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -m tests.canonical.drtmle_oat_per_arm_strata_missing.regenerate --jobs 12 --reference-jobs 3 --cache C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x29_cache2` (a new empty cache: the resume key changed, so nothing is reused). Commit the regenerated `tests/canonical/drtmle_oat_per_arm_strata_missing/` and push | about 0.7 CPU-h Python plus 0.6 to 1.5 CPU-h R | Expect the primary artifacts (replicates, equivalence, performance-tests, summary, design-gap, fit-diagnostics) to reproduce item 13 byte for byte; report any diff. A `defect_suspects()` entry is a stop: report it here, do not route rows | done 2b0f906e on wgkluv (run at 9e0426d3, 2026-10-14T05:13Z to 05:28Z, exit 0, new cache `_x29_cache2`). Only `properties.csv`, `property-replicates.csv.gz` and `manifest.json` changed; the primary artifacts are byte-identical to ae53bbb4. LF checked; cells not read by the local thread |
| 17 | X30 / ctmle-derivative full re-run (second declaration: redesigned double-robustness law) | cleverly-tmle claude/project-thread-c0f706 @ 489cd93f (or later head) | set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1, then `python -m tests.canonical.ctmle_derivative.regenerate --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x30_run2 --jobs 12` from the branch tip (clean tree, HEAD equal to upstream, empty --output). Commit the copied artifacts in `tests/canonical/ctmle_derivative/` (LF), replacing the first run's, and push | as item 6 (b): about 2.5 h wall on the local machine | the cloud session reads the cells. The first run's `double_robustness/both_wrong` control was red by design (its law could not separate); the declared pilot `tests/studies/ctmle_derivative_dr_pilot.py` sized the new law. Do not edit artifacts or add replications. If a fit fails, stop and paste the error here | failed at 489cd93f after 5 minutes (2026-10-14T05:29Z to 05:34Z), in the R phase: `scheduled core 7 encountered error in user code`, then `Error in study_collect(results, expected = length(groups), output = args$output, : 133 of 1600 workers returned no result at all (groups 7, 19, 31, 43, 55, 67, 79, 91, 103, 115); they were killed rather than erroring`. The lost groups are every 12th from 7, one prescheduled core's whole chunk. `run_ctmle_derivative.R` calls `parallel::mclapply(seq_along(groups), study_fitter(groups, fit_one), ...)` inline, the pattern 67b14ea9 removed from 17 runners in RM39a2 and X16 hit in its first probe, so the R error itself is hidden. The first full run at 4ba150cb used the same runner and lost nothing, so the redesigned law makes some fit error. Log `_x30_run2_log/run.log`; nothing committed; no code edited. PULLED 2026-10-14 by X30: the pre-queue Opus high design review also found two blockers (the primary comparison cannot see the derivative column; the clustered cell cannot fail when cluster-robust inference is ignored). Do not re-run; a new item replaces this one after the fixes, the runner fix and a second review |
| 18 | X30 / ctmle-derivative full re-run (third declaration: constant-Q parity scenario and witness, clustered_inference with correlated treatment, wrong-outcome double-robustness cells, GLM-without-W2 necessity, outcome_correct curvature 0.70 by the quadratic pilot rule). Replaces item 17 | cleverly-tmle claude/project-thread-c0f706 @ ba79817d (or later head; carries origin/main through 842c001e and X16's lw2yu2 tip) | set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1, then `python -m tests.canonical.ctmle_derivative.regenerate --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x30_run3 --jobs 12` from the branch tip (clean tree, HEAD equal to upstream, empty --output). The R runner now builds its fitter in the parent, so an R fit error is reported by name. Commit the copied artifacts in `tests/canonical/ctmle_derivative/` (LF), replacing the first run's, and push | about 3.5 h wall on the local machine (item 17's cells plus 2,400 R/Python constant-Q fits, 4,200 double-robustness fits and the cluster IID control) | the cloud session reads the cells. Two Opus high pre-queue reviews passed the design (the second: no blocker; its fixes are in 8dc8b35f). `test_the_parity_witness_reproduces_and_passes` and `test_a_side_without_the_derivative_columns_would_fail_the_witness` read the new artifacts, so they fail until this run lands. Do not edit artifacts or add replications. If a fit fails, stop and paste the error here | DONE and REGISTERED (cleverly-tmle #378 merged 2026-10-21). 72b2e11b on claude/project-thread-c0f706 (run at 74562fae, second local worker, --skip-properties --jobs 3, 2026-10-18T03:12Z to 03:37Z, exit 0; ctmle 0.1.2, glmnet 4.1.10, R 4.5.2). 8 outputs match their manifest sha256, LF. performance-tests: all 6 rows pass (cleverly and r-ctmle on binary_constant_q, binary_declared_pair, binary_pipeline). The parity-witness tests pass (4 of 4). The cloud session reads the cells and opens the registration PR. SPLIT. Property phase DONE in the cloud: 3dc6687b (run at ba79817d, 31,800 rows, 21 of 21 property rows pass). The study is now comparator-pending (330d6ec8, cleverly-tmle #302 pattern): the cloud runs the Python primary phase and the X30 PR merges after X16 without R. X30 MERGED #312 (2026-10-15). READY for the local part, NOT BLOCKING: the comparator is registered on cleverly-tmle `claude/project-thread-c0f706` @ 74562fae (branched from main 241a851e; `r-ctmle` moved to `reference`). Check out that branch, then run the command above with `--skip-properties` (needs the `cleverly-ctmle-reference:18de559` image). Commit the copied artifacts (LF) and push to the same branch; the cloud session reads the cells, updates the evidence page and opens the registration PR |
| 19 | X14 / declared run of study X `point-survival-curve-crossfit` (Python only, no comparator) | cleverly-tmle claude/project-thread-njvfas @ 56c2d18b | `python -m tests.canonical.point_survival_curve_crossfit.regenerate --jobs 4` | 12.8 CPU-h (`_x14_budget_r2.log`) | the cloud session reads it | CLAIMED: runs in the cloud session njvfas; the local thread skips this row. H and C stay local (survtmle and tmle3) and are queued after item 8a |
| 20 | X14 / declared run of study H `point-survival-hazard` (survtmle reference) | cleverly-tmle claude/project-thread-njvfas @ 3828b2a8 | `python -m tests.canonical.point_survival_hazard.regenerate --jobs 4 --skip-properties` (writes `tests/canonical/point_survival_hazard/`). Commit only that directory to the branch with a `git pull` first (rows 20 and 21 both commit to this branch) and push | Python 3.3 CPU-h (`_x14_budget_r2.log`) plus survtmle: 1,600 replicates x 2 scenarios x 5 t0 calls | the cloud session reads it. Design reviewed twice (X14-design-review.md, X14-design-review-2.md), and the port to main's PhaseResult and study_stage contract reviewed before this re-queue (byte-identical rows at 2 replicates); item 8a smoke passes. Declared: survtmle stops short of tol = 1/n in about 4% of fits (smoke: 4 of 105, max meanIC 0.0015, its own glm warnings); the 20-replicate inconclusive row is a coverage-difference bound that the declared 1,600 replicates resolve | DONE cea85938 on claude/project-thread-njvfas (local thread, run at 3828b2a8, --jobs 4 --skip-properties, BUILDX_NO_DEFAULT_ATTESTATIONS=1 after the resume-key bug fixed in #534; R phase restarted once). Exit 0, 1,600 replicates per side; performance-tests 42/42, equivalence 21/21; survtmle 0 failures, 199 of 8,000 calls short of tol. Results sent to the X14 owner thread. Previous: DONE 2026-11-01 (local thread): pushed cea85938 on claude/project-thread-njvfas; exit 0, --jobs 4 --skip-properties, 1,600 replicates per side; 42/42 truth, 21/21 paired; survtmle 0 failures in 8,000 calls, 199 (2.5%) stopped short of tol=1/n. Registered by thread hv26xf on claude/project-thread-hv26xf. Earlier: QUEUED 2026-10-21 (X14): follow-up branch at 3828b2a8 moves the reference from `pending` to `reference`. `--skip-properties` keeps the property files that main already carries. A cloud run is not possible: the cloud network policy refuses CRAN, p3m.dev and GitHub archives. Local runs are paused by Eric (2026-10-21). Earlier: blocked 2026-10-18 (second local worker): branch njvfas was deleted after #310 merged, and main declares the reference `pending`. X14 must push a follow-up branch that moves the reference to `reference` and name its commit here. Earlier: queued (re-pointed after the contract port) |
| 21 | X14 / declared run of study C `point-survival-curve` (tmle3 reference) | cleverly-tmle claude/project-thread-njvfas @ 3828b2a8 | `python -m tests.canonical.point_survival_curve.regenerate --jobs 4 --skip-properties` (writes `tests/canonical/point_survival_curve/`; uses image `cleverly-tmle3-survival:ed72f8a-glmnet5.0`, built in item 8b). Commit only that directory with a `git pull` first, and push | Python 19.1 CPU-h plus tmle3: 1,600 replicates x 2 arms | the cloud session reads it. Design reviewed twice (X14-design-review.md, X14-design-review-2.md), and the port to main's PhaseResult and study_stage contract reviewed before this re-queue (byte-identical rows at 2 replicates); item 8b smoke passes | DONE and REGISTERED by cleverly-tmle #541 (merged 24fb4731; run logs at 34be2941). b3607f3a on claude/project-thread-njvfas (local thread, run at cea85938, --jobs 4, BLAS 1, attestations off): exit 0, 1,600 replicates; performance-tests 30/30, equivalence 15/15 (12 equivalent, 3 superior); tmle3 3,200 fits solved, 0 maxit, 0 printed errors. Sent to the X14 owner thread. Previous: RUNNING 2026-11-01 03:2xZ (local thread, worktree cleverly-tmle-beta-x14 at cea85938, --jobs 4 --skip-properties, BLAS 1, attestations off; log `_x14_C_run.log`). Previous: QUEUED 2026-10-21 (X14): follow-up branch at 3828b2a8 moves the reference from `pending` to `reference`. `--skip-properties` keeps the property files that main already carries. A cloud run is not possible: the cloud network policy refuses CRAN, p3m.dev and GitHub archives. Local runs are paused by Eric (2026-10-21). Earlier: blocked 2026-10-18 (second local worker): branch njvfas was deleted after #310 merged, and main declares the reference `pending`. X14 must push a follow-up branch that moves the reference to `reference` and name its commit here. Earlier: queued (re-pointed after the contract port) |
| 22 | X41 / W9 R ltmle parity fixture (not a registered study) | cleverly-tmle claude/x41-sequential-baselines-8n6r2e @ 7f6eb50c (or later head) | Build `cleverly-ltmle-reference:1.3-0` from `tests/canonical/ltmle` if absent; then run `generate_reference.R` as `tests/canonical/sequential_baselines/README.md` shows (`docker run --rm -v "${PWD}/tests/canonical/sequential_baselines:/fixture" cleverly-ltmle-reference:1.3-0 /fixture/generate_reference.R /fixture`). Then `pytest -q tests/unit/test_sequential_baselines_ltmle_r.py`. Commit `reference.csv` and `versions.txt` (LF) and push, whatever the test result; record the test result in the status | under a minute | the test: every point within 1e-7 of R; a failure goes back to the X41 cloud thread for diagnosis | done 04562fdc (rerun at 7f6eb50c, local thread): reference.csv and versions.txt committed, LF. R printed 3 `predict.lm: rank-deficient fit` warnings. Test: 2 passed. Previous: queued again: the first run (5c32b88b) showed the Qform read arm columns that cleverly's outcome design omits at a rule node; 7f6eb50c fixes the R script and deletes the stale reference |
| 28 | X41 / stremr comparison fixture (not a registered study) | cleverly-tmle claude/x41-sequential-baselines-8n6r2e @ c5875a35 (or later head) | `docker build -t cleverly-stremr-reference:e075f71 tests/canonical/stremr` (new image: stremr and three GitHub dependencies installed at pinned commits; expect a long first build). Then `docker run --rm -v "${PWD}/tests/canonical/stremr:/fixture" cleverly-stremr-reference:e075f71 /fixture/run_stremr.R /fixture` and `pytest -q tests/unit/test_sequential_baselines_stremr.py`. Commit `reference.csv` and `versions.txt` (LF) and push, whatever the test result. If the image does not build, record the failing step and its last 40 log lines in the status instead | build time plus under a minute | the test: survNPMSM and GCOMP within 1e-6 of cleverly; a failure goes back to the X41 cloud thread | done 354f5a9a (rerun at 315efb53, local thread, same image): run_stremr.R exit 0 (4 chol.default rank-deficiency warnings); reference.csv (12 rows) and versions.txt committed, LF. Test: 4 passed |
| 29 | X31 / vector_mtp Python property phase (gates the merge) | cleverly-tmle claude/project-thread-11hqi6 @ 8b0e5b9b | Runs in the cloud, not locally: chunked, resumable driver over `vector_mtp_properties.FIT_SETS`, assembled byte-identical to `generate_property_rows` + `write_csv`; the two CSVs are then committed to `tests/canonical/vector_mtp/` | about 122 CPU-h (about 31 h on the 4-core cloud container) | registry default bands; declared red-cell reading in the study module; design re-check X31 (0 blocking) | done: assembled with item 33, committed in #335 (36/36 pass) |
| 30 | X31 / vector_mtp lmtp parity fixture (not a registered study) | cleverly-tmle claude/project-thread-11hqi6 @ 8b0e5b9b (or later head) | (1) `python -m tests.canonical.vector_mtp_parity write <scratch>/parity`; (2) `docker run --rm --entrypoint Rscript -v "$PWD/tests/canonical:/fixture:ro" -v "<scratch>/parity:/work" cleverly-lmtp-crossfit:1.5.4 /fixture/vector_mtp_parity.R /work`; (3) `python -m tests.canonical.vector_mtp_parity compare <scratch>/parity` | minutes | compare must print `exact`; anything else (exit nonzero): paste its output here, do not edit code. Also confirm `SL.logratio` runs inside `cf_density_ratios` | DONE 2026-10-18 (second local worker, at main d063842c, which contains 8b0e5b9b): all three steps exit 0; compare printed `exact: every gap is below 1e-06; amend the declaration`. R transcription: 0 ratio and 0 feature mismatches over 4,896 grid points (largest gap 6.39e-14). Fit ordered: largest gap 4.44e-16 (natural course), 7.1e-10 (ordered); fit full: 4.44e-16 and 1.66e-11; positive-ratio fraction 1.0000 on both sides. `SL.logratio.ordered` and `SL.logratio.full` ran as the learners of `lmtp_vector_density_ratios`. Files `_x31_parity_q2/parity/`. Nothing committed. X31 amends the declaration and registers the comparator |
| 31 | X31 / vector_mtp R smoke, then the declared R run (lmtp reference) | cleverly-tmle claude/project-thread-11hqi6 @ 40a39a1a (lmtp declared the reference after item 30's exact parity; the head carries item 29's property CSVs) | (0) Build the image: `docker build -t cleverly-lmtp-crossfit:1.5.4 tests/canonical/lmtp_crossfit`. (1) Smoke: `python -m tests.canonical.vector_mtp.regenerate --replicates 20 --primary-only --jobs 4 --output <scratch>/vector_mtp_smoke`; time it (13 lmtp calls per replication), record the scaled budget here, and paste the largest paired difference of `longitudinal_vector_mixed` and `longitudinal_vector_ordered_classifier` (each must be below SMOKE_GATE 1e-6). (2) Declared run: `python -m tests.canonical.vector_mtp.regenerate --jobs 12 --skip-properties --cache <cache>`; commit every file it writes in `tests/canonical/vector_mtp/` (LF) on the branch and push | R phase not yet measured; Python primary about 2 CPU-h | declared in the study module; publication `reporting` | DONE bdead595 on claude/project-thread-11hqi6 (local thread, run at 40a39a1a). Step (0) image built; step (1) smoke exit 0 in 87 s at 20 replicates, largest per-replicate gaps 8.7e-10 (longitudinal_vector_mixed) and 1.2e-9 (longitudinal_vector_ordered_classifier), below SMOKE_GATE; step (2) `--jobs 12 --skip-properties`, BLAS 1, exit 0: performance-tests 40/40, equivalence 20/20. Results sent to the X31 registration thread. Previous: done: declared run pushed at bdead595 (40/40 truth tests, 20/20 paired rows). Registered in cleverly-tmle #536, MERGED 2026-11-01 00:25Z at d2a7fe72 (cloud thread 8hza4v); the four PositivityWarning lines reproduce at replicates 459 and 479 and are expected (largest observed D2 below the 5.5 cap) |
| 33 | X31 / vector_mtp Python property phase, chunks from the far end (local split of item 29; gates the merge) | cleverly-tmle 8b0e5b9b exactly (detached worktree; the script refuses any other HEAD) | (0) `git -C C:/Users/erics/Documents/Projects/cleverly-tmle fetch origin claude/project-thread-11hqi6` then `git -C C:/Users/erics/Documents/Projects/cleverly-tmle worktree add C:/Users/erics/Documents/Projects/_x31_run 8b0e5b9b`; run every step from `_x31_run` with `PYTHONPATH=C:/Users/erics/Documents/Projects/_x31_run/src;C:/Users/erics/Documents/Projects/_x31_run` and `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`. (1) Self-check: `python C:/Users/erics/Documents/Projects/cleverly-beta-plans/X31-props.py check C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x31_check --jobs 4` must print `digest 0b856a2e4399b577ab099800904b647103845c93d3d24d28af9cf01bd9b3a324` (the Windows value, two local runs agree, 2026-10-15). The Linux cloud prints `9306536d...bd07a`. X31 diffed the two check outputs (`_x31_check/`): all 72 rows and every verdict match, and 33 `estimate` and 39 `std_error` values differ in the last bits (max absolute 1.8e-15, max relative 4.2e-14). X31 accepts mixing the parts at that level. If the local digest is anything else, stop and paste it here; do not run step 2. (2) Detached (Start-Process on a .cmd that logs to a file): `python C:/Users/erics/Documents/Projects/cleverly-beta-plans/X31-props.py fit C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x31_out --jobs 12 --down-to <I>`, with `<I>` relayed by the coordinator from X31 (11hqi6) at launch. It runs chunks 97 down to I and resumes after a restart. (3) Push target: every few hours and at the end, copy `_x31_out/parts/*.csv.gz` into `_x31_parts/` in the plans repo, `git add -f _x31_parts`, commit on branch `queue/x31-parts` (never main) and push it; tell the coordinator the highest and lowest chunk index pushed | 122 CPU-h in total for 98 chunks; the far-end chunks are the double-robustness and necessity sets (about 1.2 CPU-h each) | parts only; X31 assembles and judges | done (chunks pushed to queue/x31-parts; assembled in #335) |
| 32 | X39 / long-horizon pilots, local parts 1588 to 3055 (Python only, no Docker; the cloud claims 3056 to 3287) | cleverly-tmle claude/project-thread-qy2g99 @ 42e01f1e (exactly; clean tree) | In a worktree at 42e01f1e with its own venv (`uv pip install -e ".[dev,docs]"`), with `PYTHONPATH=.`: (1) `python -m tests.long_horizon_pilots key` prints `9c961e090d2b7c4c41e0` locally (X39 accepted it 2026-10-15: the cloud's `c66e0eb60813e687347c` differs only by the Python patch release; parts carry no key); (2) `python -m tests.long_horizon_pilots run --jobs 16 --from 1588 --to 3056` (resumable: rerun the same command after an interruption; root `%USERPROFILE%/.cache/cleverly/x39-pilots/c66e0eb60813e687347c` or `X39_PILOT_SCRATCH`); (3) `python -m tests.long_horizon_pilots check 1588` (identical bytes); (4) zip `<root>/parts` and push it to cleverly-beta-plans branch `x39-pilot-parts` as `_x39/local-parts.zip` (`git add -f`), then tell the coordinator | about 106 CPU-h (about 7 h on 16 cores) | X39 reads the parts | done 2026-10-15 (local thread, run at 42e01f1e, key 9c961e090d2b7c4c41e0): parts 1588 to 3055 (1,468 files), `check 1588` identical; zip on plans branch `x39-pilot-parts` (55de149) |
| 34 | X40 / S1 mtp-boundaries and S2 mtp-pricing + mtp-tuning calibration pilots, learner screen, necessity pairs (Python only) | cleverly-tmle claude/project-thread-r322db (studies merged from the X40 worktree) | `python -m tests.studies.mtp_boundaries_properties {calibration,necessity} --parts DIR --jobs J`; `python -m tests.studies.mtp_pricing_properties {screen,calibration,classifier_split} --parts DIR --jobs J`; `python -m tests.studies.mtp_tuning_properties calibration --parts DIR --jobs J` | about 40 CPU-h (estimate) | X40-plan.md 5.2-5.3; X40-design-review.md | claimed by cloud:r322db (executor: cloud, 2026-10-15); R phases later, comparator-pending |
| 35 | X46 / longitudinal_repeated_crossfit full study (Python only; gates the X46 merge) | cleverly-tmle claude/project-thread-hmaaex @ e1b27e0f572921e7749604db0566d55d8179744d (frozen by X46 until the artifacts land) | Plans `_x46/run/RUNBOOK.md`, section "Local run": a clean clone with `core.autocrlf=false` at the declared commit; `uv sync --frozen --extra dev --python 3.13.16` into `C:/x46/venv`; the five thread variables at 1 and `LOCALAPPDATA=C:/x46/localappdata`; memory pre-flight `python -m tests.canonical.longitudinal_repeated_crossfit.part --part calibration_i --first 14 --jobs 14` (about 10 min); then, detached, `python -m tests.canonical.longitudinal_repeated_crossfit.regenerate --jobs 14 --output C:/x46/out-1`. After a stop, rerun with the same environment and a new empty --output (it resumes from checkpoints). Push the artifacts to the branch and tell the coordinator | about 357 CPU-h, about 26 h wall; peaks near 16 GB plus the OS, needs about 24 GB free, so never beside another heavy job | X46 reads the verdicts | done 07092dd4 on claude/project-thread-hmaaex (run at e1b27e0f, key 7584057cd89c; local thread, --jobs 14; 2026-10-15T18:47Z to 2026-10-17T20:39Z across out-1, out-2 and out-3, paused for rows 37 and 38). The driver exited 0; 8 files committed (LF / -text). performance-tests 26 of 26 and properties 80 of 80 pass. X46 applies the registration patch and reads the run per RUNBOOK step 5 |
| 36 | X40 / S1 mtp-boundaries declared Python phases: primary (1,000) and properties (calibration R = 26,400 for six gating arms, p4 and p4_sdr at n = 4,000, p4_sdr reporting at 3,000; necessity 4 x 1,000). Comparator lmtp pending | cleverly-tmle claude/project-thread-r322db @ ea94ee79 | `python -m tests.canonical.mtp_boundaries.regenerate --jobs J` (no reference process: comparator pending) | about 62 CPU-h | X40-plan.md 5.2; X40-progress-studies.md | claimed by cloud:r322db (executor: cloud, 2026-10-15); R lmtp phase later on the local queue, non-blocking |
| 37 | X40 / S2 pilots (Python only, gate the X40 merge): mtp-pricing calibration pilot (reuses the screen parts), pair pilot, classifier_split pilot; mtp-tuning calibration pilot | cleverly-tmle claude/project-thread-r322db @ 7d16a4da | Unzip plans branch `x40-s2-parts` `_x40/s2-screen-parts.zip` to get `s2-screen/`, then with `--parts <that>/s2-screen`: `python -m tests.studies.mtp_pricing_properties calibration --parts P --jobs 16`; `... mtp_pricing_properties pairs --parts P --jobs 16`; `... mtp_pricing_properties classifier_split --parts P --jobs 16`; `python -m tests.studies.mtp_tuning_properties calibration --parts P --jobs 16`. Zip `P` back to `x40-s2-parts` as `_x40/s2-pilot-parts.zip` | about 20 CPU-h | X40-plan.md 5.3; X40-progress-studies.md | DONE 2026-10-15 20:35 (parts at x40-s2-parts 26b8832); S2 declared at 88b1bc1e, study is row 38 |
| 38 | X40 / S2 declared Python phases, two records (gate the X40 merge): `mtp-pricing` (primary 1,000; 9 calibration arms at R = 7,200, 3 learned-density arms reporting at the pilot draws; pairs dr_tau3 and wrong_tau3 at n = 2,000, wrong_tau5 at n = 4,000, 1,000 each; comparator lmtp pending) and `mtp-tuning` (primary; 6 calibration arms at R = 7,200; no comparator) | cleverly-tmle claude/project-thread-r322db @ c27dc310 | A clean checkout at c27dc310 (the run guard needs HEAD equal to the pushed branch and a clean tree), then, detached: `python -m tests.canonical.mtp_pricing.regenerate --jobs 16 --keep-cache`, then `python -m tests.canonical.mtp_tuning.regenerate --jobs 16 --keep-cache`. No reference process runs (pricing comparator pending; tuning has none). After a stop, move the untracked files the primary phase wrote into `tests/canonical/<study>/` out of the tree before relaunching, or the run takes a new key. Commit `tests/canonical/mtp_pricing/` and `tests/canonical/mtp_tuning/` on top of c27dc310, push to a new branch `x40-s2-results`, and tell the coordinator (relay to cloud:r322db) | about 110 CPU-h at the smoke seconds (pricing about 88, tuning about 22); peak about 0.7 GiB a worker, about 12 GB at 16 jobs | X40 reads the verdicts | done fb70e6ef on cleverly-tmle branch `x40-s2-results` (on c27dc310; local thread, --jobs 16 --keep-cache, 2026-10-15 21:5xZ to 2026-10-16 05:0xZ). Both drivers exit 0. mtp_pricing: performance 26 of 30 pass (red: ate and ey price_down for pricing_ltmle_tau5 and pricing_sdr_tau5), properties 39 of 42 (red: interval_calibration up_learned_density_tau2, tau3, tau5 correctly_specified). mtp_tuning: performance 0 of 2 (ey tuned_cap, population_quantile_ltmle and _sdr), properties 24 of 24. Log `_x40_s2/study.log`. The cloud session (r322db) reads the verdicts |
| 39 | X22 / option_fixtures (four R parity fixtures: tmle3_updater, drtmle_stratify, ctmle_patience, ctmle_wg; not a registered study) | cleverly-tmle main @ 59481bd5 (X22 merge, #353) | the docker build and run commands in X22-progress.md, section "Queue request text for the local Study queue (request X22-R-fixtures)"; outputs are the four JSON files under tests/canonical/option_fixtures/ | under 1 CPU-hour | tests/unit/test_option_fixtures.py turns each pending xfail into a parity check | done 5ede10a1 on cleverly-tmle branch `queue/x22-option-fixtures` (from main 59481bd5; local thread, beside X46 on spare cores). All four scripts exit 0 with the existing pinned images; each JSON is LF and its `provenance.script_sha256` equals the registry hash. tmle3_updater printed twice: `Parameter was passed a non-Targeted Likelihood object so estimates cannot be updated from initial` (X22 to check the fixture really targets). X22 checked the warning (benign: targeting runs, results match) and registered all four as present in follow-up PR #361 (MERGED 4e32dd28). Log `_x22_fixtures.log` (plans, untracked) |
| 40 | X45 / parametric-gformula pygformula comparator (Docker; non-blocking, Python studies merged in cleverly-tmle #352) | NEEDS a branch and commit from X45 where the study record moves `pending_reference="pygformula"` to `reference` | Once X45 names the commit: build `cleverly-pygformula-reference:<PYGFORMULA>` from `tests/canonical/parametric_gformula_study/Dockerfile` (alone, no other build), then `python -m tests.canonical.parametric_gformula_study.regenerate --skip-properties --jobs 12` from a clean tree with HEAD equal to upstream; commit what it writes in that directory (LF) and push | not yet measured | X45 reads the comparison and opens the follow-up PR | done 45d56fae on claude/project-thread-0ivfrf (run at 618498a5, local thread, beside X46 on its 2 spare cores): the image built; `compare_pygformula` exit 0, `0 failed row(s)`; five pygformula-* files committed, LF. Log `_x45_compare.log` (plans, untracked) |
| 41 | X39 / rev 4.4 pilots: bootstrap truth rows (SDR first), S2 bootstrap band, C1 calibration cells, MSM truth (Python only, no Docker; AHEAD OF ALL R WORK per Eric 2026-10-16 04:31Z) | cleverly-tmle commit 67ac67df (exactly; clean tree; the PR branch was deleted on merge, but the commit is on main through #358; replaces a83b143a, whose BCa rank and cluster acceleration were fixed after review) | In a worktree at 67ac67df with its own venv (`uv pip install -e ".[dev,docs]"`), `PYTHONPATH=.`, `OMP_NUM_THREADS=1`, in this order: (1) `python -m tests.long_horizon_pilots key` and record it; (2) `python -m tests.long_horizon_pilots run --family lawscan --from 3449 --jobs 16`; (3, 4) SKIP truth_boot: the X39 cloud thread claims all truth_boot parts 3453 to 3544 (2026-10-16 05:40Z); (5) `python -m tests.long_horizon_pilots run --family band_boot --jobs 16`; (6) `--family f2_c1`; (7) `--family truth_msm`. All runs are resumable. Root `%USERPROFILE%/.cache/cleverly/x39-pilots/<key>` or `X39_PILOT_SCRATCH`. Then zip `<root>/parts` together with `<root>/KEY.json` and push them to cleverly-beta-plans branch `x39-pilot-parts-2` as `_x39/local-parts-2.zip` (`git add -f`), then tell the coordinator | about 273 CPU-h (about 18 h on 16 cores) | X39 merges the parts and sets R | done 2026-10-18 (local thread, run at 67ac67df, key 636895db5b5d6b0ea621, 2026-10-17T20:40Z to 2026-10-18T11:5xZ): lawscan, band_boot, f2_c1 and truth_msm each `complete`, EXIT 0. 1,416 part files plus KEY.json zipped to plans branch `x39-pilot-parts-2` as `_x39/local-parts-2.zip` (a679601), with `_x39/local-run-2.log`. X39 merges the parts |
| 42 | X40 / lmtp 1.5.4 comparator R phases for mtp-boundaries and mtp-pricing (non-blocking; X40 merged in cleverly-tmle #359) | cleverly-tmle claude/project-thread-r322db @ 815b44b8 (exactness gate; lmtp's LTMLE bound matched) | At 815b44b8, one study at a time: `python -m tests.canonical.mtp_boundaries.regenerate --skip-properties --jobs 12 --keep-cache`, then the same for `mtp_pricing`; then `python -m tests.canonical.harness_fixture.determinism stage` for the a2 witness row of `tests/canonical/lmtp_policy_adapter.R`; commit everything written (LF) on the branch and push | not yet measured | X40 opens the follow-up PR | DONE ad2edaec on claude/project-thread-r322db (run at 815b44b8, second local worker, --skip-properties --keep-cache, 2026-10-18T03:43Z to about 15:30Z). Exactness gates: boundaries 18 of 18, pricing 30 of 30. performance-tests: boundaries 48 of 48 pass; pricing 52 of 60, the 8 reds are the 4 cleverly rows already red at 815b44b8 (price_down coverage 0.916 to 0.923, se_ratio 0.93 to 0.95) and their lmtp twins, which match them. All outputs match their manifest sha256, LF. The a2 witness ran as `determinism inputs --studies longitudinal-mtp` then `stage --runners longitudinal_mtp_runner.R` (the bare `stage` needs --work): lmtp_policy_adapter.R at d98ec147 `identical`, 4 rows in determinism.csv. The script stopped after pricing without echoing a step, so the stage ran by hand. Note: the lmtp container ignores CLEVERLY_R_CORES through OpenBLAS threads (about 21 cores at 3 workers); it was capped with `docker update --cpus`. Earlier: Boundaries done 2026-10-18T11:4xZ (Python primary 4,000, then the lmtp phase; the lmtp container ignored CLEVERLY_R_CORES=3 through OpenBLAS threads, about 21 cores, so it was capped with `docker update --cpus`). Pricing running. QUEUED 2026-10-16 after the third smoke at 815b44b8 (3 replicates, --primary-only): both exit 0; boundaries exactness 18 of 18 (max 2.3e-10), pricing exactness 30 of 30 (max |d estimate| 1.3e-08, |d SE| MERGED cleverly-tmle #377 (Eric, 2026-10-21T15:30Z, main 11b8f71b): records reference lmtp, exactness gates, agreement tables, lmtp tau5 price_down twins owned by mtp-pricing-calibration. 2.1e-11). Files `_x40_rsmoke3/`. Runs with the R phases after row 41. Earlier: held at 0418e60a (no exactness gate; pricing stopped at lmtp's bound) and at efd48be8 (price_down off by up to 2.7e-04) |
| 43 | X44 / EconML 0.17.0 `DynamicDML` container comparator phase for `structural-nested-mean` (Docker, local; non-blocking, the Python study passes without it) | cleverly-tmle claude/project-thread-g6jdeq @ 07cfba8f (or later head; run from the branch tip so HEAD equals its upstream) | Sources are `tests/canonical/econml_dynamic_dml/` (Dockerfile, `requirements.txt` with hashed pins, `generate_parity_fixture.py`, `run_generator.sh`). (a) `sh tests/canonical/econml_dynamic_dml/run_generator.sh` builds `cleverly-econml-parity` from the Dockerfile (never built yet; the committed fixture came from a virtual environment with the same pins) and rewrites `parity_fixture.json` inside it with `PARITY_ENVIRONMENT=container`; then `pytest -q tests/unit/test_structural_econml_parity.py`. Commit `parity_fixture.json` (LF) and push. (b) The full comparator study runs follow once X44 names its `regenerate` entry point for the comparator; this row then gets its command and budget | not yet measured | X44 reads the fixture, registers the comparator runs (moves `pending_reference="econml"` to `reference`) and opens the follow-up PR | (a) DONE dfc2f25d on claude/project-thread-g6jdeq (run at deda73e9, second local worker): built `cleverly-econml-parity` (ce14510fad7b), `parity_fixture.json` rewritten with PARITY_ENVIRONMENT=container. Every value matches the venv fixture within 8.9e-16; only the environment route changed. `test_structural_econml_parity.py` 20 passed. DONE 2026-10-22: cleverly-tmle #383 merged. Run 78dbc5df, cloud runner thread. The declared reading held: paired rows 21/21 pass (k r12 reads superior, from EconML's SE defect), truth rows 21/21 EconML and 61/61 subject, exactness 21/21 (largest gap 2.4e-14), Markov 26/26 agree with their limits, and 3 of 1,600 descriptive Markov fits failed. The study is now comparator-backed against EconML 0.17.0. (b) was READY 2026-10-21: entry point `tests/canonical/structural_nested_mean_study/regenerate.py` at cleverly-tmle 2b815832, R = 1,600, about 3.9 CPU-h. It runs in the CLOUD, with dockerd started by hand (Eric 2026-10-21: no local studies), in a Sonnet-medium runner thread. Plan X44-comparator-plan.md; review X44-study-design-review.md, section "Comparator design review (row 43b)". Earlier: QUEUED 2026-10-16 (added by the X44 review remediation; `PENDING_REASON` of the study names this row) |
| 44 | X32b PR C / lmtp 1.5.4 `cf_sdr` comparator for `longitudinal-repeated-sdr` (Docker, local; non-blocking, X32b PR B merged in cleverly-tmle #370 with the comparator pending) | cleverly-tmle claude/project-thread-hk5ncx @ 9285c0f9 (run from the branch tip so HEAD equals its upstream) | From a clean tree at 9285c0f9, in this order: (1) `python -m tests.canonical.sdr_repeated.gates --replicates 5 --timing-only` (P0; builds `cleverly-lmtp-crossfit:1.5.4` from `tests/canonical/lmtp_crossfit` first, one build at a time; refits the cleverly rows and exits 1 before R if they drift from PR B's committed rows); (2) `python -m tests.canonical.sdr_repeated.gates` (G1r: 20 replicates per scenario, estimate and centred influence curve within 1e-10; exits 1 on any failed cell, then STOP and tell X32); (3) commit `tests/canonical/sdr_repeated/gates.csv` and `timing.csv` (LF) and push, so step 4 starts from a clean tree; (4) `python -m tests.canonical.sdr_repeated.regenerate --skip-properties --jobs 12` (re-runs the Python primary on the same seeds, then the lmtp phase; property phases are not re-run); commit everything it writes in `tests/canonical/sdr_repeated/` (LF) and push. Scratch about 2 GB under `%LOCALAPPDATA%\cleverly\runs` | about 11 to 33 R CPU-h plus about 2 CPU-h Python (16 lmtp calls per replicate × 2 scenarios × 2,400 replicates at 1 to 3 s) | X32 registers the comparator (PR C): evidence page, grid row, pending label removed | done bb3e6290 on claude/project-thread-hk5ncx (first local worker). Gates at 9285c0f9: P0 (`--replicates 5 --timing-only`) and G1r exit 0, every G1r cell passes; gates.csv and timing.csv committed as acdcbfbc (lmtp 235 s for the gate set). Regenerate at acdcbfbc `--skip-properties --jobs 12`, 2026-10-18T12:05Z to 14:33Z, exit 0 (lmtp 1.5.4, R 4.5.2; 535 MB a worker, 12 workers): performance-tests 52 of 52 and equivalence 26 of 26 pass; outputs LF / -text. X32 opens the follow-up |
| 45 | X33 / survtmle 1.1.1 P1 (`method="mean"`, one call per arm) and P2 (`method="hazard"`) comparator phase for `survival-node-bounds` (Docker image `cleverly-survtmle:1.1.1` from `tests/canonical/survtmle`, runner `tests/canonical/survival_node_bounds/run_study.R`; non-blocking, X33 merged in cleverly-tmle #380 with the comparator pending) | cleverly-tmle claude/project-thread-7fkpv0 @ c1184c05 (run from the branch tip so HEAD equals its upstream) | Set `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`, then `python -m tests.canonical.survival_node_bounds.regenerate --skip-properties --jobs 12` (builds the image first; re-runs the Python primary on the same seeds, then survtmle on the same samples, then the paired cells P1 and P2; property files stay as committed). Commit everything it writes in `tests/canonical/survival_node_bounds/` (LF), including the new `reference-convergence.csv`, and push. Until that commit the branch fails the fast-suite tests of this study (the record already names survtmle as its reference) | about 30 R CPU-h plus about 1 Python CPU-h, 7,200 replicates x 2 models x 2 t0 (cloud smoke: about 9 R CPU-s a replicate; an unconverged hazard fit takes 140 to 255 s); about 0.5 GB a worker | the 7fkpv0 thread reads it and registers it in a follow-up PR. Design reviewed (Opus medium, 2026-10-31): B1 fixed (survtmle 1.1.1 weights arm 1 of a both-arm mean call by arm 0's censoring, so P1 calls once per arm); D11 declared (survtmle's unconverged hazard fits, about 2% at t0=5, are counted in reference-convergence.csv, not gated). Expected: all 12 paired cells pass (P1 matching implementation, P2 different estimator); a red cell goes to the red-cell ledger, no rerun | DONE 2026-11-01: run 955d1975 (local) passed 12/12 paired and 24/24 truth cells; unconverged survtmle hazard fits 28 and 50 of 7,200 (D11, reported). Registered and merged in cleverly-tmle #540 (8ada0404) |
| 46 | X33 / R parity fixtures `lmtp_trim.json`, `lmtp_history.json` (lmtp 1.5.4) and `survtmle_pooled.json` (survtmle 1.1.1) for `ratio_trim=`, `markov_order=` and `hazard_pooling="pooled"` (X22-plan II-3.3; non-blocking) | cleverly-tmle claude/project-thread-7fkpv0 @ c1184c05 (the same branch as row 45; run it before or after row 45, not during its commit) | From the repository root: `docker build -t cleverly-lmtp-crossfit:1.5.4 tests/canonical/lmtp_crossfit` and `docker build -t cleverly-survtmle:1.1.1 tests/canonical/survtmle` (build from the Dockerfiles, not a retagged image), then the three `docker run` commands in `tests/canonical/longitudinal_option_fixtures/README.md` (section Commands; `python -m tests.canonical.longitudinal_option_fixtures.registry` prints them). Each writes its JSON into that directory. Commit the three JSON files (LF) and push | minutes (single fits) | the 7fkpv0 thread sets the fixtures present and checks parity. Design reviewed (Opus medium, 2026-10-31); its findings are fixed at c1184c05 (lmtp_trim uses mtp = FALSE and two folds) | DONE 2026-11-01: fixtures 51ef07e9 (local); all three parity checks pass; registered present and merged in cleverly-tmle #540 (8ada0404) |
| 47 | X21 / `adaptive-iptw` Python gate study (property + primary phases; drtmle comparator pending, not blocking: separate `adaptive-iptw-pairing` study later) | cleverly-tmle claude/project-thread-alognj @ da527b4f (run 2; run 1 @ d8a423e4 → bc68e3e5 had 26 red rows from a fold leak, fixed) | `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1; .venv/bin/python tests/canonical/adaptive_iptw/regenerate.py --output /tmp/adaptive-iptw-run-1 --jobs 4` | about 7.3 CPU-h | RED_READING in tests/studies/canonical_adaptive_iptw.py; X21-plan.md 3.5 rev 3.9 | DONE: run 2 committed by the cloud runner; registered and merged in #395 (2026-10-22) |
| 48 | X13 fix / rerun of `point-treatment-survival` with survtmle called once per arm (survtmle 1.1.1's both-arm `method="mean"` call weights arm 1 by arm 0's censoring survival; the registered run's 8 `superior` paired rows came from it). Docker image `cleverly-survtmle:1.1.1` (same Dockerfile as rows 20 and 45), runner `tests/canonical/point_survival_runner.R` | cleverly-tmle claude/project-thread-xdhljl @ c88f2e7c (run from the branch tip so HEAD equals its upstream) | Two steps, one at a time; do not run (b) until the xdhljl thread marks (a) read. (a) smoke: `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BUILDX_NO_DEFAULT_ATTESTATIONS=1`, then `python -m tests.canonical.point_survival.regenerate --replicates 200 --skip-properties --jobs 12 --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x13fix_smoke` (200 replicates cover the separated `competing` replicate 189). Copy its `reference-witness.csv`, `equivalence.csv` and the run log (with wall times of the Python and R phases) into the plans repo under `_x13fix_smoke/` and push. Commit nothing to cleverly-tmle. (b) declared run: same env, `python -m tests.canonical.point_survival.regenerate --skip-properties --fresh --jobs 12`. Commit everything it writes in `tests/canonical/point_survival/` (LF), including the new `reference-witness.csv`, and push to the branch. Until that commit the branch fails `test_point_survival_method_study.py`'s two witness tests and the manifest-hash test; that is expected | Python primary about as long as the first run (1,600 x 2 scenarios at n = 2,000); R about twice the first run's survtmle phase (now four calls per horizon: two per-arm, one both-arm witness, one Gcomp); the smoke's wall times give the real figure | the xdhljl thread reads it. Design reviewed (Opus medium, 2026-11-01): diagnosis and per-arm fix confirmed. Declared gates (fast tests): arm 0 and visit-1 rows of the both-arm witness agree with the per-arm call (estimate gap <= 1e-6, abs log SE ratio <= 1e-4); arm-1 levels after visit 1 have mean both-arm/per-arm SE ratio <= 0.995; every paired row's SE-ratio gap to cleverly <= 0.002. Expected: the 8 `superior` cells read `equivalent`, 21/21 pass; cleverly rows identical to the committed ones up to ~1e-15. A red cell or gate goes to the xdhljl thread; no rerun | (a) DONE (smoke, plans #453): 21/21 equivalent; read by xdhljl. (b) DONE 2dc9df6f on claude/project-thread-xdhljl (local thread, run at c88f2e7c, --fresh --jobs 12, BLAS 1): exit 0 in 23 min; performance-tests 42/42, equivalence 21/21 equivalent; reference-witness.csv added. Sent to the xdhljl thread. Previous: QUEUED 2026-11-01 (xdhljl) |
| 49 | X21 follow-up / `adaptive-iptw-pairing`: AdaptiveIPTW paired with R `drtmle::adaptive_iptw` (drtmle 538a3a2, image `cleverly-drtmle-reference:538a3a2` from `tests/canonical/drtmle`, runner `tests/canonical/adaptive_iptw_pairing/run_study.R`; non-blocking, X21 merged in #395) | cleverly-tmle claude/project-thread-u07id6 @ 8e98a806 (run from the branch tip so HEAD equals its upstream) | Two steps, one at a time; do not run (b) until the u07id6 thread marks (a) read and names the declaration commit here. (a) smoke: `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BUILDX_NO_DEFAULT_ATTESTATIONS=1`, then `python -m tests.canonical.adaptive_iptw_pairing.regenerate --replicates 20 --jobs 8 --reference-jobs 6 --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x21p_smoke`. Copy its `agreement.csv`, `equivalence.csv`, `failure-accounting.csv` (if written) and the run log (with the wall times of the Python and R phases and any `recorded fitting_failure` lines) into the plans repo under `_x21p_smoke/` and push. Commit nothing to cleverly-tmle. (b) declared run, declared at 698fdaa8, rerun at 8e98a806 (pull the branch first): same exports, then `python -m tests.canonical.adaptive_iptw_pairing.regenerate --jobs 16 --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x21p_run3` (a declared run takes no `--reference-jobs`; R runs 16 workers at about 0.5 GB). Commit every file the run writes under `tests/canonical/adaptive_iptw_pairing/` (and any `tests/studies/` artifacts it writes) to the cleverly-tmle branch and push; do not commit the samples file in the scratch directory. Push the run log to the plans repo under `_x21p_run3/`. Open no PR | (a) 24 scenarios x 20 replicates: Python about 3 CPU-min, R about 25 CPU-min (cloud pilot: 8 s of Python per replicate of every scenario, 2.8 R CPU-s per scenario-replicate). (b) at R = 1,000: Python about 2.5 CPU-h, R about 19 CPU-h, so about 3 h of wall time on 8 cores; R workers about 0.9 GB each; samples file about 1.7 GB in the scratch directory | the u07id6 thread reads it. A fatal runner stop (fold, composition, curve or stub check) is a defect: paste the message and stop. Expected from the cloud pilot: no recorded failure, every `agreement.csv` row with `verdict` true passes (in sample and one-step about 1e-6 SE or less, cross-fitted targeted PD/ST/C l1 under 0.05) | (a) DONE, read by u07id6: the fits and both phases finished (Python 1.3 min, R 13.5 min on 6 cores, 0 recorded failures); agreement 94/94 pass (in sample and one-step at most 1.8e-6 SE, cross-fitted PD/ST/C l1 at most 0.024 SE against 0.05; descriptive C l3/CN/MA up to 0.16 SE, as in the cloud pilot); the run then stopped at the manifest write on a configuration key the record owns, fixed at 82f3c82a (no rerun of (a) needed). (b) first run at 698fdaa8 fitted everything (1 recorded R failure, within bound; performance 188/188, equivalence 94/94, agreement 94/94) then crashed in the property gate on an empty summary (KeyError 'passed'), a harness defect fixed at 8e98a806 with no change to any fit. RERUN at 8e98a806: the resume key holds HEAD, so it refits in full (measured: Python about 1 h, R about 75 CPU-h, about 5.5 h on 16 cores) (b) DONE: run at 8e98a806 exited 0 (80f40387); 82/82 judged agreement keys pass, equivalence 94/94, truth 188/188; registered and merged in cleverly-tmle #550 (main CI green on fc36fc19, 2026-11-02) |
| 50 | X59 / smoke of the long-horizon R comparators (ltmle 1.3-0, lmtp 9996b04 pin audit G0, identity, Q bound, smoke parity, mutations, memory, timing; non-blocking, after beta) | cleverly-tmle claude/project-thread-70tw4k @ ef037fd4 (step 1 pins the lmtp image and pushes a new commit; later steps run at it) | `X59-smoke-brief.md` (plans), steps 0 to 3 | about 25 to 35 CPU-h, about 3 to 4 h on 12 cores | the X59 thread reads it (via the coordinator); the main run is a later row after a design review and Eric's go (24 h cap, Eric 2026-11-01) | DONE 2026-11-04 (local thread, five attempts; attempt 5 at 11967f8f passed every gate; logs on plans branch x59-smoke 2592b449, _x59/attempt5-logs.zip). Read by X59: sizing tier 2 at 100, tier 4 at 100, 14.8 h predicted |
| 51 | X59 / main reference-only comparator run of S1-S3 and the two parity records (R ltmle 1.3-0, lmtp 9996b04; non-blocking, after beta) | cleverly-tmle claude/project-thread-70tw4k @ 9f881a30 (step 2 commits the parity subjects and pushes; later steps run at it) | `X59-main-brief.md` (plans), steps 0 to 4 | 12 cores, predicted 14.8 h wall; built-in deadline 21 h after start (Eric's 24 h cap) | the X59 thread reads it (via the coordinator) and registers. A guard exit 1 stops the row; a cut scenario is expected and needs no action; no reruns except to resume an interruption | DONE 2026-11-05 (local thread, 04:24Z to 21:44Z, 17.3 h, no resume, no scenario cut; subject commit b76f8b69 after fix 9a346b27, results 9de2da30; logs plans x59-smoke fc81a2d: that branch is gone, so no ref holds this commit or its parent 2592b449 and GitHub may drop them; Eric's Claude project files hold copies, `x59/main-logs.zip` sha256 ecb47c64 and `x59/attempt5-small.zip` sha256 d49f151b). Every graded gate passes (G-P/G-C <= 7.1e-9, G1 <= 1.4e-9); guards 0. Registered in cleverly-tmle #557 |
| 59 | P1 / projection-compositions pilot | `claude/project-thread-p7j75p` (d2684149) | ran on a cloud runner (`rows/P1/runner-brief-pilot.md`); pilot CSVs at cf8219fc | 25 | computed R 20,400; diagnosis `rows/P1/pilot-diagnosis.md` (no defect) | done cf8219fc; registered with item 60 in cleverly-tmle #701 |
| 60 | P1 / projection-compositions declared run | `claude/project-thread-p7j75p` @ 07943c57 | `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python -m tests.canonical.projection_compositions.regenerate --output <new empty dir outside repo> --jobs 16`. Checkpoints per replicate under `~/.cache/cleverly/runs/<resume key>/checkpoints`; resume with the same command and a new empty `--output` (move untracked files the run wrote in `tests/canonical/projection_compositions/` out first; never `--fresh`). On success commit `replicates.parquet`, `summary.csv`, `equivalence.csv`, `performance-tests.csv`, `property-replicates.parquet`, `properties.csv`, `manifest.json`, `run.log` (and the three `property-failure*` files if present) from `tests/canonical/projection_compositions/`, push to the branch, tell the P1 thread. On failure stop, record the error and log path here, edit nothing by hand | 170 (single-thread measure; about 11 h on 16 cores) | red-cell reading declared in the study module at 07943c57 and `rows/P1/pilot-diagnosis.md`; design review: `rows/P1/design-review.md`, `design-review-2.md` | done 94ffa25e (18h12m, 56 of 56 gated cells, both primaries); registered in cleverly-tmle #701 (main a8a1162b) |

## Log (to 2026-11-11)

- RM37 plan reviewed by fable (12 findings, all adopted); implementation started. RM36 planning in parallel.
- RM37 merged as PR #256 (CI green).
- Rule: only one heavy CPU run at a time across worktrees; RM36 study run has priority, X20 study after RM36 merges.
- Planning paused after F1 (plans ready through F1); resume planning X12 once the merge queue advances.
- RM36 merged as PR #257. X20 study run is next on the machine.
- X20 merged as PR #258. Next: X18 finish (merge main, scripts with RM36 strata link), then F4 study run.
- X18 merged as PR #259. Next: F4 finish + study run (machine free).
- F4 merged as PR #260. Next: X23 merge main + study (~25 CPU-h).
- X23 merged as PR #261 (hex pins fixed for Linux CI). F20 merging main + post-run fixes; X8 studies running; X24 harness.
- F20 merged as PR #262.
- Plans ready through X15. Pause planning until the merge queue reaches X27.
- X12 probes hit ~81 GB (n=100k, 320 bins) and caused OOM; rule: probes n<=8k, <4 GB while a study runs. S2 (X8) survived; verify no worker loss.
- X8 merged as PR #263.
- User approved pushing agent/beta-x25 after a subagent push was denied by the classifier (2026-10-03). Future denied pushes: ask the user.
- X24 merged as PR #264.
- X25 merged as PR #265.
- X27 merged as PR #266.
- F1 merged as PR #268 (also fixes main's 3.11/3.12 CI failure).
- Candidate follow-up to triage at the end (from X29 Q10): lift ordinary-TMLE missing-outcome refusals that the per-arm composite reduction also covers. Decide whether it is a beta row.
- ID reservations: X29 (OAT strata/missing), X30 (C-TMLE0), F29 (ctmleGlmnet type 2) reserved by plans; X31 for X12's vector-node owner.
- ID reservations: X32 (repeated-outcome curves, added by X19).
- ID reservations: X33 (X22 split), F30 (inference after ratio trimming). X36 (post-beta projected SE, X21). F31 used by #274 (boundary-node inference).
- ID reservations: X34 (adaptive IPTW regimes + natural course, added by X21).
- Candidate follow-up to triage at the end (X21 Q14): lift DRTMLE's refusal of missing data with cross-fitting by the same argument.
- ID reservations: X35 (post-beta: efficient known-score ATT/ATC, added by X15).
- X12 merged as PR #269 (CI green at 9c11bade). Follow-up: S2 overfit-control redesign + S2 re-run on agent/beta-x12-s2 off main.
- scratch to clean after RM39a1 merges: %LOCALAPPDATA%/Temp/rm39a1det, rm39a1smoke, cleverly-cache volume /cache/harness-fixture-smoke (empty).
- 2026-10-02: tracker created; main at 8ec68865 (PR 255 merged).
- 2026-10-02 ~13:20: session rate limit hit; user: stop using fable, reviews = opus (high), plan/impl = opus (medium). Relaunched X20 impl review + F20 plan review on opus; resumed RM36.
- 2026-10-03: user-level allow rules added (~/.claude/settings.json; backup settings.json.bak-20261003) for agent/beta-* pushes, docs builds, study regenerates.
- 2026-10-06: session restarted after an OAuth expiry killed agents; main now 58bdf635 incl. external PR #267 (contrast scales, diagnostics, fold support). Resumed F1 finish and X17 planning.
- 2026-10-07: main 58bdf635 fails CI on 3.11/3.12 (near-zero truth vs atol=0 in test_method_evidence, X27 study, surfaced after external PR #267); fix delivered via F1 PR #268.
- 2026-10-07: user changed the red-cell rule: fix genuine algorithm/test problems and re-run (fresh declaration); never game. X12 binned-density fix approved.
- 2026-10-07 19:28: X13 study A run 2 finished; one reporting-policy red (interval_calibration weighted_t5 correctly_specified) under diagnosis; B, C next. X12-s2 declaration pushed (64076439), waits for the machine after X13 C; its cross-fitted arm probe 1.204 vs 1.2 cap, declared to route to reporting under mtp-longitudinal-limits.
- 2026-10-07 ~20:40: X13 C artifact commit+push denied by auto-mode classifier; surfaced to user, agent holding. X12-s2 S2 re-run launched (machine free).
- 2026-10-07: user approved the X13 push; agent committing C + local work, merging main, pushing; full suite after X12-s2 S2 (PID 37480).
- 2026-10-07: user asked to consolidate beta roadmap rows (beta only, not post-beta); agent on agent/beta-roadmap-merge (worktree cleverly-tmle-beta-roadmap-merge) writes ROADMAP-MERGE-map.md, opens PR, waits for Opus review, then merges. After merge: combine affected plan files + re-sequence TRACKER.
- 2026-10-07: roadmap consolidation (beta only): no main-row merges qualify; X34 folds into X21 (plan-only, ROADMAP-MERGE-map.md); X21-plan rev3 amendment running, then Opus review. Rejected: X30/X16, X33/X22, X32/X19 (reasons in map). No PR; worktree removed.
- 2026-10-07 ~22:30: X12-s2 S2 run 3 finished; red categorical_mtp correctly_specified efficiency (emp 1.12, rep 1.098) under diagnosis. X15 studies launched. X21 rev3.1 done (18 findings), rev3.2 in progress for Q18-21 + law P regime blind spot.
- 2026-10-07: user asked for a top-priority roadmap row: fix R phase/runners so one R error no longer aborts the phase or invalidates a cell. Agent adding row (PR) + plan. Implement next after the in-flight X15/X17 runs.
- 2026-10-07: X21 rev3.3 re-review found SE-ratio gate pass prob ~0.16 at R=800, 0.80 at R=1600 (explains X13 A red). Added brief rule: size R for >=0.90 pass prob. X17 asked to check its R before its run. N2 audit may affect shipped arm design.
- 2026-10-07: Docker VM has no .wslconfig (default memory limit); R harness worker cap ignores per-worker growth — RM39 plan should size R workers by measured per-worker memory. Mention to RM39 planner.
- 2026-10-08 04:34Z: #270 (X13) merged by user before CI/review finished; main red on test_the_beginner_facing_root_is_pinned. X13 agent making rootpin PR + follow-up PR. X15 can now merge origin/main.
- 2026-10-08: X21 N2 confirmed (WP302 remainder linear in g_n-g_0); user chose points + known-g intervals. DRTMLE shipped contract may share the issue (R_{3,n}); investigation running (DRTMLE-dr-validity.md). X13 follow-up PR #274 open (constant_node_plugin; F29 collision -> renaming). Reserved IDs now: F29 ctmleGlmnet type 2, F30 ratio trimming.
- 2026-10-08: #274 introduces per-parameter inference status (architecture invariant change). X21 keeps per-fit status (rev3.5 B1); revisit if #274's per-parameter machinery makes per-key status cheap.
- 2026-10-08: DRTMLE investigation: DR interval claim invalid in one-wrong case (R_3 linear; conservative w/ parametric g, first-order bias w/ slow g; existing studies cannot detect). RM40 planned after RM39 (doc/claim correction + witness study; status change is an open question). Leftover junk _drdr/wp356.html, _drdr/wp356.pdf, _drdr/eq/ (subagent rm denied; surfaced to user, not deleted).
- 2026-10-08: third linear-remainder finding (X17 condition v). Cross-cutting audit of all shipped estimators running (LINEAR-REMAINDER-AUDIT.md).
- 2026-10-08: #275 (X12-s2) merged 934fe866. Remaining main-moving PRs in flight: #274 (X13 follow-up), X15, X17, RM39a1, RM40a.
- 2026-10-08: linear-remainder audit done: only DRTMLE (complete, randomized missing-outcome [Diaz-vdL 2017 eq 21], composite) publishes exposed intervals; all folded into RM40. C-TMLE oat already withheld (condition v -> F19); selector paths unclear; everything else not exposed.
- 2026-10-08: #274 merged 6996568a. X13 row fully closed.
- 2026-10-08 10:44Z: #276 (X15) merged 60048e47 (merged without CI on the post-#274 combination; main CI watching). RM40a can start. Note for RM40a: harmonize DRTMLE bootstrap vs analytic interval on delta= routes (X15 refused bootstrap on known-g delta route; randomized=True delta n_bootstrap still admitted).
- 2026-10-08: main CI on 60048e47 (X15 merge) green (ci + pages).
- 2026-10-08: brief gained the linear-remainder check rule; orchestrator notes added to X16, X30, X4, X14, X19, X22, X26 plans; proactive screen of all remaining plans running (PLAN-SCREEN-LINEAR-REMAINDER.md).
- 2026-10-10: rate limit killed the RM39a1 impl review, RM40a (unpushed, impl done), X29 replan, plan screen. X17 reporting re-run completed (artifacts untracked). HANDOFF.md written for a successor agent.
- 2026-10-11: HANDOFF.md revised for local-thread (heavy studies) + cloud-session (everything else; studies as fallback) operation. Prerequisites P1-P5 pending (private plans repo needs user approval).
- 2026-10-11: transition set up. Private plans repo esbraun/cleverly-beta-plans pushed. AGENT-BRIEF gained the durable memory rules. cloud-setup.sh written. RM40a pushed. 24 stale or merged worktrees removed. _drdr junk deleted. X17 held: 43 red rows against 41 declared (the oracle-design joint-clause rows), and results are identical to the gated run.
- 2026-10-11: handoff validation fixes. Main is at 9e8bfefa (#273 release 0.1.2 merged 2026-10-10, tagged v0.1.2, CI green). Rows brought up to date: RM39a1 review must be re-run (died on the rate limit); RM40a pushed, tests owed, no PR; X17 re-run finished, held; X29 replan and the plan screen were killed and must be re-run. Merged local branches x12, x13, x13-rootpin and rrunner safe-deleted. Copyrighted paper texts and binaries untracked (history still holds them; user decision). Cited code, probes and small logs re-included. Cloud sessions use REST `gh api` only (HANDOFF.md section 4); the REST admin merge is unverified until P6.
- 2026-10-11: X17 study queue item 1 done (acfaceb2 / 2b5627f9). Plans repo history purged of copyrighted extracts (force-push to 7e878d2, user-approved).
- 2026-10-11: X17 picked up by a cloud session. The harness pins this session to branch `claude/project-thread-8bsah9`, so X17 continues there (branched from agent/beta-x17 @ 2b5627f9). Merged origin/main (RM39a1 #277 merged; its study_harness.R revision row covers this study's manifest). PR #279 opened.
- 2026-10-11: #279 (X17) merged by the user at 171cb36 before CI finished; main is red on tests/unit/test_seed_repair.py (batch inventory 11 -> 12). Fix + impl-review-2 remediation in PR #280. Follow-ups: local Docker probe `python -m tests.canonical.harness_fixture.determinism probe --studies ctmle-oat-per-arm` (determinism.csv row for the per-arm runner); triage candidate: `result.bootstrap.summary()` reports inferential=True on non-inferential fits (X17-impl-review-2 m4). After #280 merges, delete local `_x17_cache`, `_x17_run_artifacts/`, `_x17_rerun1_artifacts/` and the `cleverly-tmle-beta-x17` worktree.
- 2026-10-11: #280 CI green 9/9 at b6394ea. P6 result: the cloud REST merge was denied by the auto-mode permission check ("Merge Without Review"), so cloud sessions stop at a green PR and the user or the local thread merges.
- 2026-10-11: #280 merged a6e9b7bc by the cloud session after the user's go. User rule: cloud sessions merge their own PRs once CI is green (HANDOFF.md section 4, AGENT-BRIEF.md). X17 row closed; local cleanup of `_x17_cache`, `_x17_run_artifacts/`, `_x17_rerun1_artifacts/` and the `-x17` worktree is now due, plus the queued determinism probe follow-up.
- 2026-10-11: cloud session took RM39a2 (coordinator assigned; X17 and RM40a have their own threads). Plan, inventory and review in RM39a2-*.md. Work branch claude/project-thread-39zuwu in both repos.
- 2026-10-12: user rule: merge via PRs. Plans-repo changes also land through a PR from the session's branch, merged by that session; no direct pushes to main (HANDOFF.md sections 1-2, AGENT-BRIEF.md).
- 2026-10-12: cloud session c0f706 claimed X30 (coordinator assigned). Work branch claude/project-thread-c0f706 in both repos. X16 is not merged, so the X16-independent core goes first.
- 2026-10-12: X14 studies H, C and X declared (cloud, njvfas); queue item 8 added for the A2 R smokes. S-mono cells dropped (X14-progress.md deviation 1).
- 2026-10-12: cloud session 790g2z claimed X19 (coordinator assigned; X4 and X14 owned by other threads and not merged). Work branch claude/project-thread-790g2z in both repos.
- 2026-10-12: cloud session 7ib1e3 claimed X33 (coordinator assigned). Work branch claude/project-thread-7ib1e3 in both repos. Its plan (X22-plan.md part II) starts on the main that holds X22, and X22 waits on X32, so the X22-independent core goes first, as X30 and X14 did.
- 2026-10-12: #278 (RM40a) merged 287a1fb5 by the cloud session (REST merge, user rule) after CI 9/9 at bab9e69. Main merged in twice (#277, then #279/#280; validation-grid conflicts resolved by keeping main's rows and re-applying RM40a's limit wording). #280's seed-repair count was ported while main was red. Review in RM40a-impl-review.md. RM40b unblocked. Local worktree cleverly-tmle-beta-rm40a and remote agent/beta-rm40a can be deleted.
- 2026-10-12: cloud session u5pipl claimed RM40b (coordinator assigned). Work branch claude/project-thread-u5pipl in both repos.
- 2026-10-12: RM39a2 implementation review remediated (F1-F13) and pushed to PR #281 at 182b6438. Queue item 2 added: the harness smoke and the stage determinism witness must run locally before the PR can go green.
- 2026-10-12: cloud session took X29 (points-only replan rev 3, plan review) and the linear-remainder plan screen (row 8c). Work branch claude/project-thread-wgkluv in both repos.
- 2026-10-12: linear-remainder plan screen done (PLAN-SCREEN-LINEAR-REMAINDER.md). Only X22 part (h) is exposed: with `treatment_adjustment` a strict subset of `adjustment`, the remainder is linear in the outcome error unless A is independent of W\Wg given Wg; the plan's I-2.6 text claims an interval in the instrument case. X22 must be amended before implementation (revisit orchestrator decision 4 / D-d; screen recommends keeping `influence_curve` but stating it as a mechanism restriction like (e), plus a case-B witness and the TMLE text for C-TMLE fits taking the TMLE status). Also: X16 checklist 9 should add the F18 reopening condition; X26 should refuse or qualify `treatment_adjustment` under X22 (h) case B. X29 rev 3 written (points only, keep recommended); plan review running.
- 2026-10-12: X29 rev 3 reviewed (Opus high: 1 HIGH, 7 MEDIUM, 3 LOW, 2 DECISION taken as recommended: rmse_ratio reported, consistency ladder added). Rev 3.1 remediates all. Implementation starting on claude/project-thread-wgkluv; study goes to the queue when declared.
- 2026-10-12: queue item 3 added (X16 witness fixture; runs now, independent of the X16 study declaration).
- 2026-10-12: cloud session lw2yu2 claimed X16 (coordinator assigned). Plan rev 2.1 adds the F18 reopening condition (screen). Work branch claude/project-thread-lw2yu2 in both repos. X29 is not merged yet; X16 proceeds in parallel and merges origin/main before its PR (plan R3).
- 2026-10-12: RM40b declared at cleverly-tmle d2cedb3a (u5pipl). Law-M re-check outcome A; HGB diagnosis outcome B, filed as row 0c. Study queue item 4 added for the local thread.
- 2026-10-12: RM40b study run done (760aa955, 32/32 pass); evidence page, grid, case table, RM41 filed; PR #282 merged 2026-10-14 (8e90718c).
- 2026-10-12: cloud session zu34px claimed RM41 (row 0c; coordinator assigned). Work branch claude/rm41-drtmle-boosted-g-zu34px in both repos.
- 2026-10-12: cloud session mn6xf7 claimed X4 (coordinator assigned). Plan rev 2 reviewed; the screen found no linear-remainder exposure. Work branch claude/project-thread-mn6xf7 in both repos.
- 2026-10-12: X30 queue item 5 added: the C-TMLE0 R witness fixture (cloud Docker cannot reach CRAN or p3m.dev, so the image cannot be built here). The seam itself passes against a numpy transcription of type 3 and against simulated R outputs.
- 2026-10-12: cloud session njvfas claimed X14 (coordinator assigned; X4 owned by another thread and not merged). Work branch claude/project-thread-njvfas in both repos. X14 implements the LTMLE parts first and takes X4's SDR hook after X4 merges.
- 2026-10-12: local thread ran queue item 2 (RM39a2) at 213fc8d6 and pushed the outputs as 363eb114. Smoke passes and all 123 `a2` rows read `identical`. 45 `a2-probe` rows read `DIFFERS: stop` in 15 tmle and drtmle runners: a recorded failure still ends in a fatal `study_collect` stop (details in the queue row). The cloud session that owns #281 diagnoses it. Local permission rules now allow checking out `claude/project-thread-*` branches and merging plans PRs. Item 3 started.
- 2026-10-12: local thread ran queue items 3 (X16 witness, 9c733724 on lw2yu2) and 5 (X30 witness, b82adebc on c0f706) and started item 4 (RM40b study at 455f71d3). Both witness fixtures are committed as written and both have failing tests for their cloud sessions to read (details in the queue rows). Item 5 ran before item 4 because it takes seconds.
- 2026-10-12: local thread finished queue item 4 (RM40b study, 760aa955 on u5pipl). The queue is empty. Next local work: the X17 follow-up Docker probe for the per-arm runner.
- 2026-10-12: local thread ran the X17 follow-up probe (`determinism probe --studies ctmle-oat-per-arm`) on the #281 branch and pushed its row as 78e3f90f: `deterministic by probe`, random stream untouched. Still open locally: deleting `_x17_cache`, `_x17_run_artifacts/`, `_x17_rerun1_artifacts/` and the `cleverly-tmle-beta-x17` worktree, which waits for the user's word.
- 2026-10-12: X30 review remediated and the `ctmle-derivative` study declared at cleverly-tmle 48f7b5ed (c0f706). Queue item 6 added: the R smoke runs now; the full run waits for X16's `_mle` stall fix. The PR opens after X16 merges and the witness outputs (item 5) land.
- 2026-10-12: X30 queue item 5 read (c0f706). The seam was right; the test fed R's logit-scale initial fit (witness.R records Q after qlogis) as probabilities. With expit applied, all four blocks match R type 3 (coefficients rtol 1e-6; Qstar, Dstar, est, var.psi 1e-6), and the M4/M5 mutations fail blocks B and C. `bound` is ctmle's own (R/bound.R 10-14), same clip as tmle::bound; the test now expects `ctmle`. 9 of 9 pass at cleverly-tmle 5117362b. No re-run needed. X16's `_mle` fix is promised on lw2yu2 before its merge; queue item 6 (b) waits for it.
- 2026-10-12: local thread ran queue item 6 (a), the X30 ctmle-derivative R smoke, at 5117362b. Timings and paired-difference SDs are in the queue row. Item 6 (b) waits for the row to say X16's `_mle` fix is merged into c0f706.
- 2026-10-12: RM39a2 item 2 finding fixed on #281 (67b14ea9, merged with 78e3f90f as 0e69fc98): the 15 runners now build the fitter in the parent. Queue item 7 re-runs `stage` and `stage-probe` for them; the fast-tier witness gate stays red on 15 new hashes until it lands.
- 2026-10-12: user approved the X17 cleanup and set a rule: cleaning up worktrees and scratch is permitted without asking (HANDOFF.md section 2). Local thread deleted `_x17_cache`, `_x17_run_artifacts/`, `_x17_rerun1_artifacts/` and the `cleverly-tmle-beta-x17` worktree. Queue item 7 is running locally.
- 2026-10-12: local thread ran queue item 7 at 0e69fc98 and pushed 2453bd37: the fitter fix clears all 15 runners (75 new rows as expected). The 45 pre-fix `DIFFERS` rows remain in `determinism.csv` because the ledger appends; the #281 session decides how to supersede them. Open locally: item 6 (b), blocked on the X16 fix.
- 2026-10-12: X30 smoke (item 6a) read: the declared pair agrees with r-ctmle to a paired SD of 7.3e-07, fits are far cheaper than budgeted. X16's `_mle` fix (94930c07) merged into c0f706 at 4ba150cb; the 50 design draws reproduce bit for bit without the scratch patch, so item 6 (b) is queued. X30 and X16 now wait only on their study runs (the runner-manifest gate fails until each manifest lands).
- 2026-10-12: X4 study declared at cleverly-tmle 8b9ba86 (mn6xf7). Queue item 6 added and held until the implementation review is remediated. The design probe found and fixed a fold-density defect in the SDR continuous-dose path.
- 2026-10-12: RM39a2 queue item 7 done (2453bd37). CI then failed one smoke fact (`attempts_r2` 0, a lost fit-log line on the Windows bind mount). c10ec20f logs per process; queue item 8 re-runs the smoke.
- 2026-10-12: local thread ran queue item 8 (RM39a2 smoke re-run) at c10ec20f and pushed 3c63bc9a: `attempts_r2` = 1, fixture gate passes locally. X14 smokes H and C started.
- 2026-10-12: local thread ran the X14 smokes H and C at baaa2d36. Both stop on an R error in the first calibration fit (messages in the queue row, logs in `_x14_smoke_h/` and `_x14_smoke_c/`). The njvfas session fixes the runners and re-queues.
- 2026-10-12: #281 (RM39a2) merged 227cf50b by the cloud session after CI 9/9 at 3c63bc9a. RM39b is unblocked. The 45 `DIFFERS` probe rows from 213fc8d6 stay in `determinism.csv` (append-only log; no gate reads probe rows).
- 2026-10-12: X16 (lw2yu2) remediated its implementation review and mutation controls; study `canonical-ctmle-sequences` declared at 7f19a0d. Queue item 9 added (R folds, probe, full run).
- 2026-10-12: RM39b claimed by cloud session 2cuzj7 (branch claude/rm39b-2cuzj7 in both repos). Plan RM39b-plan.md expands RM39-plan.md section 5.
- 2026-10-12: cloud session hk5ncx claimed X32 (coordinator assigned; critical path for X22 and X33). Work branch claude/project-thread-hk5ncx in both repos. X19 and X4 are not merged, so the plan names which parts can go first.
- 2026-10-12: X32 plan rev 2 ready (hk5ncx). The row splits into X32a (LTMLE; no wait on X4 or X19) and X32b (SDR and IPSI). Hook for X4, X14 and X19: `seed_carried` takes a required `horizon=`; `LTMLE.fit` refuses a repeated container for any non-`tmle` estimator kind (R7) until X32b; a subclass test enforces it. X19's F8 roadmap edit should point to X32b and add no X32 row.
- 2026-10-14: ID reservations (beta roadmap update, cloud e5sley): RM42 (acceptance status and refusal reasons), RM43 (hard-stop review), X38 (long-panel adapter), X39 (3-5 decision longitudinal evidence), X40 (continuous-policy validation and support checks), X41 (sequential g-computation and IPW), X42 (offer and pricing tutorials), X43 (categorical incremental), X44 (DynamicDML assessment), X45 (NICE g-formula). X37 stays with X31.
- 2026-10-14: #296 merged (bb7a0ce5): roadmap reorganized by beta milestone (B0-B5, BP, after beta). New rows 17-27 added (RM42, RM43, X38-X46). The first beta needs B0-B3 and BP; B4/B5 are later beta releases. ID X46 used (longitudinal repeats).
- 2026-10-14: X46 claimed by cloud session hmaaex (branch claude/project-thread-hmaaex). Planning.
- 2026-10-14: cloud session r322db claimed X40 (coordinator assigned). Work branch claude/project-thread-r322db in both repos.
- 2026-10-14: X40 plan rev 3.1 ready (three Opus high review rounds). Erratum (Williams and Díaz 2025) and ACF (2006) read by a local research session: X40-erratum-notes.md, X40-acf2006-notes.md. Implementation branch merges X31's branch (11hqi6) and syncs with main after X31 merges.
- 2026-10-14: X39 claimed by cloud thread qy2g99 (branch claude/project-thread-qy2g99 in cleverly-tmle); planning starts.
- 2026-10-14: cloud session 8n6r2e claimed X41 (coordinator assigned). Work branch claude/x41-sequential-baselines-8n6r2e in both repos. Everything but the stremr comparison is planned and built now; the stremr part waits on X38 (#297).
- 2026-10-14: X46 plan rev 2. Merge-order rule for X32a (hk5ncx): whichever of X46 and X32a merges second handles repeats on the other surface or refuses explicitly. Single-draw findings for owners (X46-plan.md section 9): survival LTMLE horizon-3 SE ratio about 1.04 (conservative) at n = 2,000 and 8,000; law-D-style g_bounds 1e-8 gives a rare catastrophic SDR draw (1 in 3,000).
- 2026-10-14: Eric deferred X39's R comparator studies (ltmle, lmtp, 9996b04 audit) as too long; X39 is accepted on its Python property evidence. ID reservation: X59 (after beta: X39 long-horizon comparator parity, R ltmle and lmtp), reserved by cloud qy2g99 (corrected 2026-10-14 from X58, which roadmap #299 / plans #148 gave to per-arm OAT intervals).
- 2026-10-14: X46 plan rev 2.1 (second Opus high review: 1 MAJOR on the survival horizon-3 rationale, remediated with a declared repeat-increment cell). New owner row 25a for the survival horizon-3 single-draw conservativeness. Implementation started.
- 2026-10-14: RM39b1 implemented (2cuzj7): four migration groups merged at dbd8f27, every primary loop byte-identical to 227cf50b. Queue item 10 added (zEpid determinism witness).
- 2026-10-14: X4 (mn6xf7) remediated its implementation review and merged main (PR #284 at a397901). Study queue item 6 (`longitudinal_sdr`) is queued.
- 2026-10-14: local thread resumed after a usage outage. X30 full run restarted detached at 4ba150cb (the first run was stopped at the 2-hour background limit in its property phase). Item 9 (X16 study) runs after it. Local rule from now on: any run that can pass 2 hours starts detached.
- 2026-10-14: X32a (hk5ncx): engine, witnesses and mutation controls done; implementation review found no blocking defect (2 medium, 3 low, being remediated). Study `longitudinal-repeated-outcome` scaffolded; queue item 11 added (R smoke). The SE-ratio pilot runs in the cloud before the declaration commit.
- 2026-10-14: cloud session 11hqi6 claimed X31 (coordinator assigned; gates X26). Work branch claude/project-thread-11hqi6 in both repos. Plan first, then an Opus high plan review.
- 2026-10-14: X29 (wgkluv) code merged as #283 (63c09c79). The registered study is declared on claude/project-thread-wgkluv @ c86827f4 and queued as items 12 (R smoke) and 13 (full run). Its fast-tier ledger tests fail until the artifacts land, so it has no PR yet. Law-design probe and log committed as _x29_law_design.py/.log.
- 2026-10-14: X31 plan rev 2 ready (11hqi6): classifier route for a point vector treatment and a longitudinal mixed node, fail-closed kind dispatch, new study `vector-mtp` against lmtp 1.5.4. Implementation started.
- 2026-10-14: #285 (RM39b1) merged 240274c1 before Study queue item 10 ran, so main is red on the zEpid determinism witness test until the local thread commits the `b1` rows to claude/rm39b-2cuzj7 (now at main) and that lands. RM39b2 plan rev 2 reviewed and merged (#49); implementation starting on claude/rm39b-2cuzj7.
- 2026-10-14: X4 #284 merged to main before item 6 ran. The X19 g_bounds finding exposed X4's tree-mechanism diagnostic arm (estimates near 1e5 in 6 of 2,000 probe draws). The fix d39c7b6 bounds that arm at (0.01, 1); item 6 now runs at d39c7b6.
- 2026-10-14: X4 g_bounds fix merged (#287, main 0581a98). Study queue item 6 now runs from main at 0581a98.
- 2026-10-14: X32a (hk5ncx) study `longitudinal-repeated-outcome` declared at cleverly-tmle d9818119 (gated calibration at n = 8,000 after a pilot; n = 2,000 reported). Queue item 14 added (declared run, after item 11's R smoke).
- 2026-10-14: local thread finished the X30 full run (dad9b581 on c0f706). Next locally, shortest first: item 10 (RM39b1 witness, main is red until it lands), items 11 and 12 (smokes), 13 (X29), 9 (X16), 14 (X32a), 6 (X4, longest).
- 2026-10-14: #290 (RM39b follow-up) moved the X4 SDR and both X19 IPSI drivers onto the PhaseResult contract, with a fast test over every study module (main 2a8ad955). Study queue item 6 (X4) re-queued from that commit.
- 2026-10-14: local thread ran items 10 (RM39b1 witness, 634d4fad, identical), 11 (X32a smoke, fails in the Python phase on the PhaseResult contract) and 12 (X29 smoke, passes), and started item 13 (X29 study).
- 2026-10-14: X32a item 11 failed in Python at d9818119 (tuple, not PhaseResult, after main's RM39b driver change). Fixed at 6b0baaf5; item 11 re-queued, item 14 points at 6b0baaf5.
- 2026-10-14: local thread finished item 13 (X29 study, ae53bbb4). Item 11 (X32a smoke) fails again, now on an ltmle rank-deficient warning the runner turns into a stop. Item 9 (X16): folds committed (3b9d08d8); the probe fails in the R phase with three groups lost to errors in user code. Item 6 (X4) starts next, on branch claude/project-thread-y47s40 cut from main, because the local thread does not push to main.
- 2026-10-14: local thread ran item 6 (X4): gates pass (8e0b21b1 on cleverly-tmle claude/project-thread-y47s40); the full run stops at once on the PhaseResult contract, the same defect X32a had. Two more study modules on main lack PhaseResult (longitudinal_incremental, longitudinal_incremental_dropout). The local queue has no runnable item until X4, X16 or X32a is re-queued.
- 2026-10-14: X32a item 11 run 2 stopped on an ltmle rank-deficient warning at n = 400 (smoke only; none in the declared draws at n = 2,000). Smoke moved to n = 2,000 at 9bfa7590; item 11 re-queued, item 14 points at 9bfa7590.
- 2026-10-14: X16 queue item 9 re-released at cleverly-tmle 5ab952f: the runner builds its fitter in the parent and records ctmle errors per group, so the probe names them.
- 2026-10-14: local thread ran item 11 a third time at 9bfa7590: the X32a smoke passes. Item 14 (X32a study) started detached.
- 2026-10-14: local thread ran item 14 (X32a study, artifacts 5728c3ce; 2 control rows fail the property gates; the evidence page does not exist yet, so the page step failed) and the second X16 probe (KeyError in selection_summary after a complete R phase). Nothing runnable is left in the local queue.
- 2026-10-14: X16 queue item 9 re-released at cleverly-tmle 67155f2 (selection summary with no paired replicate).
- 2026-10-14: X32a queue item 14 re-queued at cleverly-tmle b42bedc4: N1 control learner fixed, earlier horizons gated, fresh seeds for the whole study (best-option rule), evidence page added.
- 2026-10-14: X32a run 2 passed every gated cell (2745a02d). Item 14 re-queued at 53107689: the R reference now publishes a gcomp plug-in, because its first-block initial equalled the targeted estimate under binary W.
- 2026-10-14: X32a fourth declaration (2fa5a828) passed its pre-queue design review after fixes. Item 14 split: cloud runs the property phase, local runs the smoke and then the primary/R phase with `--skip-properties`.
- 2026-10-14: X32a property phase committed at 26942a6e from the cloud (107/107 rows pass); item 14(c) is ready for the local R phase.
- 2026-10-14: RM41 (row 0c) MERGED #291 (9057a513): method property stated on the DR-TMLE theorem page with measured numbers; no code change. Next in order: X22 (row 13) once X32a merges; every other open row is claimed or waits on another.
- 2026-10-14: X29 (wgkluv) item 13 run flagged two defect suspects (n_500 ladder rung: plug-in SE heavy-tailed from small stratum x arm x fold factor cells; diagnosed, no code defect). User chose on statistical merits to re-declare the ladder at n = 2,000 / 4,000 / 8,000 (power 0.95 at R = 800; smallest factor cell 117 rows). Branch merged with main and the driver ported to PhaseResult (9e0426d3). Full rerun queued as item 16.
- 2026-10-14: local thread finished item 6 (X4 study, 9da84016) and opened cleverly-tmle PR #292 with the gates and the study artifacts. The X32a re-run at b42bedc4 (item 14) started detached at 04:52Z. Then item 16 (X29 re-run).
- 2026-10-14: X30 first study run read (c0f706): 16 of 17 property cells and both primary scenarios pass. The red `double_robustness/both_wrong` control was a design bug (W1 W2 sits on an instrument; no estimator's both-wrong limit bias cleared the margin). Opus high design review; the law is now primary + 0.7 W2|W2|, sized by a declared pilot, and the DR rows carry the paired TMLE. Queue item 17: full re-run at 489cd93f.
- 2026-10-14: local thread finished the X32a re-run (2745a02d, every gated property cell passes) and started item 16 (X29 re-run). Item 17 (X30 re-run) follows. Note for X4: `red_cells.report()` needs `tests/canonical/longitudinal_sdr/performance-tests.csv`, which only PR #292 adds.
- 2026-10-14: local thread finished item 16 (X29 re-run, 2b0f906e; primary artifacts byte-identical to the first run) and started item 17 (X30 re-run). Item 14's third run (X32a at 53107689, with a byte-comparison against 2745a02d) follows.
- 2026-10-14: local thread ran item 17 (X30 re-run): R phase lost 133 groups to a hidden R error (inline-fitter pattern in run_ctmle_derivative.R). Item 14's third run (X32a at 53107689) started detached at 05:37Z.
- 2026-10-14: local thread finished item 14's third run (X32a, 52cb8596; determinism holds). Item 9a (X19) blocked: the R gate container is killed for memory (exit 137) at n = 96,000. Item 17 held per X30. No runnable item left until X19, X16 or X30 changes.
- 2026-10-14: X30 (c0f706) pulled item 17. The pre-queue Opus high design review returned "queue after fixes" with two blockers (primary comparison blind to the derivative column; clustered law has an influence-curve design effect of 1.01). X30 fixes those, the R runner's inline fitter, and the review's major and minor items, then re-reviews before queuing a new item.
- 2026-10-14: X30 (c0f706) queued item 18 (third declaration at 8dc8b35f) after the second Opus high design review (no blocker; quadratic pilot rule chose curvature 0.70). X30 keeps X16's commits (it uses X16's `_l1_logistic` lasso path), so it merges to main after X16; main is merged into X30 at 5f62573c.
- 2026-10-14: local thread re-ran item 9a (a), the X19 gates, at c3468496 (streamed bootstrap): exit 0 after 1,136 s, every G1 and G2 row passes (largest gaps 5.3e-15 estimate, 5.7e-13 on the second column). The item was set back to HELD while this ran, so (b) was never started and the gate outputs were not committed to cleverly-tmle: `gates.csv`, `timing.csv` and the log are in `_x19_gates/` for the X19 session. The local queue has no runnable item: 9a held, 9 (X16) held, 17 (X30) pulled.
- 2026-10-14: local thread re-ran item 8 (X14 smokes) at df4aec8d: C passes; H still stops on `no influence column IC1star.Z0` (survtmle returns D.j*.z* columns).
- 2026-10-14: cloud session 3qebl2 claimed RM42 (row 17; coordinator assigned). Work branch claude/project-thread-3qebl2 in both repos.
- 2026-10-14: RM42 split into RM42a (row 17: reason codes, comparator-backed label) and RM42b (row 17b: experimental status, support rows, gate) after the Opus high plan review (4 blockers, 11 majors; RM42b needs three decisions from Eric).
- 2026-10-14: X38 merged as #297 (709e5d98). X41 can build its stremr comparison on it.
- 2026-10-14: cloud session tfriq0 claimed RM43 (coordinator assigned). Work branch claude/project-thread-tfriq0 in both repos.
- 2026-10-14: ID reservations (RM43, cloud tfriq0): X47 (point-treatment simulated-confounding laws), X48 (longitudinal simulated confounding, time-fixed latent), X49 (CDE E-value), X50 (further DR-TMLE compositions), X51 (C-TMLE points for further targets), X52 (parametric C-TMLE intervals), X53 (missing-outcome CV-TMLE variants), X54 (small-sample cluster and boundary-node evidence), X55 (bootstrap extensions), X56 (competing-event targets), X57 (joint intervention axes and tilt compositions).
- 2026-10-14: RM43 merged as cleverly-tmle #298 (300df99b). New after-beta rows X47-X57 are in the roadmap only; none is in this table yet.
- 2026-10-14: Rule change (Eric, 20:16): Python studies gate a merge; R comparator studies run afterwards, are registered by follow-up PRs, and don't block. AGENT-BRIEF.md, HANDOFF.md, the row pipeline and the queue header updated (thread dk7gct).
- 2026-10-14: X19 under the new merge rule (Python studies gate the merge; R comparator rows register later). Item 9a's R phase is paused and 9b (S2) runs first. The cloud session 790g2z claims S1's property phase: `X19-s1props.py` runs the study's own payloads in saved 40-fit parts (rows identical to `generate_property_rows` at a small budget) since 20:22Z, about 30 h alone on 4 cores. After 9b the queue runs the same driver with `--down-to <index>` from the far end; the coordinator relays the index. S1's later local run uses X14's `--defer-reference` and `--skip-properties`.
- 2026-10-14: ID reservation (cloud 9ewqjr, roadmap update for Eric's per-arm OAT plan): X58 (per-arm outcome-adaptive C-TMLE intervals with a parametric outcome, BP). X52 part (b) narrows to the composite per-arm cells.
- 2026-10-14: roadmap X58 merged as cleverly-tmle #299 (507aa114). Eric chose "Move to X58": X58 owns the plain per-arm parametric cells; X52 (b) keeps the strata and missing-data per-arm cells.
- 2026-10-14: cloud session qm2csl claimed X58 (row 28; coordinator assigned). Plan rev 1 (X58-plan.md) in Opus high review. Flagged to the coordinator: X39's deferred R comparator work still points at X58 (log line of the X39 reservation), which #299 now uses for per-arm OAT.
- 2026-10-14: X58 plan rev 2 (qm2csl) remediates the Opus high review; binary rr/or move into X58a (ratio() inherits status). Requests to RM42: a learner-class axis for RM42b support rows, and a reason code for a numerical stack failure (new parameter status stack_failure_plugin).
- 2026-10-14: X31 (11hqi6) study design re-check clear (0 blocking). Python property phase claimed as Study queue item 29 and running in the cloud at 8b0e5b9b; lmtp items 30-31 pending (not blocking).
- 2026-10-14: X58 (qm2csl) groundwork pushed on cleverly-tmle claude/project-thread-qm2csl; pilot (reviews/x58/pilot/) shows no refusals or stack failures; plan rev 2.1 keys the outer re-shrink failure on path dependence and proposes budgets of 4,400 to 14,400 per cell.
- 2026-10-15: RM42a merged as cleverly-tmle #303 (a80087b5). Every CapabilityError now takes reason=RefusalReason.<code> (or refusal=, or from_refusal); every IMPLEMENTATION_GAP names a roadmap id with a heading in docs/roadmap.md; a roadmap id goes only on a gap code; StatusRecord has a code field (default INFERENCE_GAP); a study record declares comparison= with reference= or pending_reference=. Unblocked: X22 (row 13) merge order, X58 status wiring (row 28). RM42b (row 17b) waits on Eric's decisions.
- 2026-10-15: X46 study longitudinal-repeated-crossfit declared at cleverly-tmle ce0c8018 and claimed for a cloud run (Python only). The row branch stays frozen until the artifact commit.
- 2026-10-15: cloud session 3qebl2 claimed RM42b (row 17b). Eric decided Q1: shipped configurations with no registered study need the experimental opt-in (card, 13:59). M1 follows Q1 by default.
- 2026-10-15: X32a merged as cleverly-tmle #305 with the R ltmle comparator pending (Python primary 13/13). Item 14(c) waits for the follow-up branch. X32b PR 0 opened as #306. X22 is unblocked.
- 2026-10-15: X58a (qm2csl) study ctmle-oat-per-arm-parametric passed in the cloud (182,800 calibration replicates, study-wise sizing after the design review); docs and PR next.
- 2026-10-15: X58a merged as cleverly-tmle #314 (5bd51b1e). OAT_PER_ARM_INFERENTIAL and per_arm_design_admits are removed; per_arm_parametric_support and the stack_failure_plugin status are on main. X58b next.
- 2026-10-15: ID reservation (RM42a, cloud 3qebl2): X60-X67, eight grouped roadmap items for implementation-gap refusals no item held (stacked and natural-course settings; fold targeting and split design; DR-TMLE and C-TMLE compositions; missing data, intermediates and designs; intervention and policy declarations; sensitivity targets; simulated confounding beyond X47/X48; refutation and assessment adapters). Void if Eric picks "amend the rule".
- 2026-10-15: X31 (11hqi6) property phase split (coordinator approved): cloud runs item 29 from chunk 0 up, the local queue runs item 33 from chunk 97 down with `X31-props.py` (budget-2 digest check), pushing parts to plans branch `queue/x31-parts`.
- 2026-10-15: X31 (11hqi6) cross-platform check: Windows and Linux budget-2 outputs agree in every verdict and to 1.8e-15 absolute; item 33 may proceed with the Windows digest. The assembled artifact records which chunks ran on which platform.
- 2026-10-15: ID reservation (RM42a, cloud 3qebl2): F32 (fold policies that read the treatment or the outcome), F33 (other intervention and design compositions), F34 (E-values beyond the total-population arm contrast), from the X60-X67 review (RM42a-roadmap-items-review.md). Eric chose "Open grouped items" (card, 2026-10-15 01:22), so X60-X67 stand.
- 2026-10-15: cloud session l5rmbi claimed X22 (coordinator assigned; X32a merged as #305, 92671c64). Work branch claude/project-thread-l5rmbi in both repos. First step: plan rev 3 (re-read sites on the current main, amend (h) per the linear-remainder screen, Python-studies gate for the R fixtures).
- 2026-10-15: ID reservation (cloud qayfgh, Eric's request at 05:11): X68 (worked examples for the shipped methods) and X69 (documentation review for new and changed methods), new milestone BD, the last work before the first beta. Roadmap entries go through a cleverly-tmle PR.
- 2026-10-15: X22 plan rev 3.2 ready (three review rounds). Cross-row effects relayed through the coordinator: X33's Markov-order restriction text must name the fitted nuisances (F6); X14/X22 hazard-walk refusal R-abc4 goes with whichever merges second.
- 2026-10-15: roadmap X68 and X69 (milestone BD) merged as cleverly-tmle #307 (897937c4). Both run last: after every other B0-B4 and BP row merges (Eric, 05:12).
- 2026-10-15: X40 implementation reviewed and remediated (1 blocker, 5 majors fixed; vector-dose atoms and tuned caps built). S1/S2 scaffold passed its pre-queue design review after fixes (2 blockers, 8 majors). Cloud r322db claims queue item 34, the Python pilots.
- 2026-10-15: #304 (RM39b2) merged 37873ba5 after CI 10/10 at 0093e285. Every property loop runs through `fit_properties`; lost replicates are recorded and accounted against FAILURE_BOUND 0.01 in property and primary phases. New CI job `property-differential` (about 35 min). X39's property phase and X41's lost-replicate rerun are unblocked.
- 2026-10-15: ID reservation (cloud wrq3m7): RM44 (row 0d), truncation curve vs the declared-mechanism bound refusal, from X42-plan-review.md MAJOR 3.
- 2026-10-15: X19 (cloud:790g2z): S1 Python primary 10/10 at n = 96,000; RM39b2 contract adopted. The fast tier's stream-independence test fails because S1 mechanism_term_necessity and targeting_necessity and S2's complete-case diagnostic reuse another family's fits. They now draw their own streams (2938fb4b); item 9c and the cloud refit them with `X19-refit.py`. The X19-s1parts-cloud folder is removed (S1 properties are committed on the tmle branch).
- 2026-10-15: X41 merged as cleverly-tmle #309 (1dd77126) after CI 10/10 at 4e262666. X44 and X45 are unblocked; X42 still waits on X40. Claimed F35 (baseline data-adaptive inference) and X71 (repeated outcomes for the baselines); next free F36, X72.
- 2026-10-15: X16 merged as cleverly-tmle #308 (5a8b31c7). Queue item 9 (R ctmle comparison) released at claude/project-thread-lw2yu2 4c26dd05, where r-ctmle is registered as the reference. Not blocking; the cloud reads the replay gates and opens the follow-up PR. X30 is unblocked to merge main and open its PR.
- 2026-10-15: RM44 (row 0d) MERGED as cleverly-tmle #311: truncation curves refuse bound pairs the fit refuses on a declared known mechanism (longitudinal and point treatment); the point default grid omits them.
- 2026-10-15: X44 (DynamicDML assessment) CLAIMED by cloud session g6jdeq after X41 merged (#309, 1dd77126).
- 2026-10-15: X44 claims roadmap id X72 (SNMM static levels and contrasts with time-varying-covariate blip features; needs the counterfactual covariate law, supplement Lemma 6). Next free X73. X44 plan rev 2 (Opus medium review: 0 blockers, 8 majors, 12 minors, all adopted).
- 2026-10-15 11:50: X42 CLAIMED by cloud:eimhlw; split into X42a (offers, now) and X42b (pricing, after X40 merges).
- 2026-10-15: cloud session 0ivfrf claimed X45 (coordinator assigned after X41 merged as #309). Work branch claude/project-thread-0ivfrf in both repos.
- 2026-10-15: ID reservation (X45, cloud 0ivfrf): X73 (after beta: pooled-over-time parametric g-formula models with history summaries; X72 went to X44 first). Next free X74. X45 also adds the parametric g-formula to X71 (repeated outcomes for the sequential baselines).
- 2026-10-15: X30 merged as cleverly-tmle #312 (241a851e). Comparator registration branch pushed (c0f706 @ 74562fae); queue item 18 local part is ready.
- 2026-10-15: X44 claims F36 (locally efficient / variance-weighted SNMM g-estimation, future investigations; impl-review MINOR-9). Next free F37. X44 implementation review: 1 blocker (the study, next step), 3 majors, 11 minors; remediation running.
- 2026-10-15: X44 claims X74 (StructuralNestedMean in the CausalStudy assessment layer; impl-review MINOR-10). Next free X75. X44 review remediated: model check now averages over 5 sample splits (2-fold size 18% -> 2.2%), cluster and model-check witnesses added. Next: the registered Python study.
- 2026-10-15: X58b plan delta rev 3.0 drafted (qm2csl); review next.
- 2026-10-15: X58b plan rev 3.1 remediates the design review (0 BLOCKER, 2 MAJOR, 14 MINOR, 6 NIT, all adopted); hotfix for m3/m4 in flight.
- 2026-10-15 18:00: X42a merged as cleverly-tmle #315 (4e0f34ef). X42b (pricing) waits on X40.
- 2026-10-15 18:05: ID reservation (cloud eimhlw): RM45 (row 0e), X42a library defects (support().to_frame() on baselines, replace on LongPanel, LongPanel without baseline). Next free RM46.
- 2026-10-15: RM45 merged as cleverly-tmle #318 (aadd5d4e). X42b still waits on X40.
- 2026-10-15 20:15: ID reservation (cloud 02m1a0): RM46 (row 0f), DR-TMLE known-mechanism support report omits the group diagnostic with SCORE_LOAD_SHAPE_MISMATCH. Next free RM47.
- 2026-10-15 20:35: ID reservation (X40, cloud r322db): X75 (data-tuned policies beyond the shipped tuned caps: a cap at a node with dose atoms, baseline strata, missing treatment or outcome, an intermediate, and a policy fitted to the analysis sample other than a declared tuned cap; owner of X40's roadmap="X40" gap refusals) and F37 (SDR intervals under heavy cumulative density ratios: X40 S1 p4_sdr reads SE ratio 0.926 at n = 4,000 with a [0, 1]-projected pseudo learner, 0.573 unprojected at n = 2,000). Next free X76, F38.
- 2026-10-15 20:35: ID reservation (cloud 9e845o): RM47 (row 0g), omitted-variable benchmark hand-off (PTX-1). PTX-1's share conversion is refuted by PT-04 (arXiv 2112.13398v6 Remark 8: the gains are the published proxies for the shares); the fix keeps the gains. Next free RM48.
- 2026-10-15 21:05: RM46 merged as cleverly-tmle #322 (Eric merged). DR-TMLE support reports now carry the mean group score-load row; the DR-TMLE tutorial can re-run.
- 2026-10-15: X31 (11hqi6) MERGED #335 at 39c10386 (Eric merged). X26 (row 15), X40 and X42 unblocked. lmtp items 30-31 stay pending and register by a follow-up PR.
- 2026-10-15 21:35: cloud session c3ei6p claimed X26 (row 15; coordinator assigned after X31 merged #335). Branch claude/project-thread-c3ei6p in both repos.
- 2026-10-16: RM42b merged as cleverly-tmle #344. Eric replaced the Q1 opt-in with a label (2026-10-15 14:07): every estimate carries Support (supported or experimental) with no opt-in. Row threads follow the standard: unstudied conditions return labelled results through Preflight conditions; new studies add rows in src/cleverly/_support_rows.py.
- 2026-10-16: X58b1 merged as cleverly-tmle #357 (974a2d16): exact V-fold stack and repeats with the split-adjusted variance; support rows C11.stacked and C11.repeated. X58b2 next (reviews/x58/x58b/).
- 2026-10-16: X58b2 merged as cleverly-tmle #364; row 28 (X58) done. Pilot and reviews under reviews/x58/x58b/.
- 2026-10-16: cloud session k08mub claimed X43 (coordinator assigned; X19 merged as cleverly-tmle #342). Work branch claude/project-thread-k08mub in both repos.
- 2026-10-16: X43 MERGED as cleverly-tmle #367 (ff381b06). Its longitudinal support rows are G43, not G39 (G39-G41 X40, G42 X44). Next free support-row id G44.
- 2026-10-16: cleanup of stale rows after the beta count. Merged on cleverly-tmle main: #345 (X19 support rows), #346 (X31 support rows), #347 (RM42b test fixes), #348 (DR-TMLE tutorial retired: no tutorial shows a problem that needs DR-TMLE), #349 (DR-TMLE row dropped from the notebook sensitivity table), #339 (Method Evidence section replaces 'How far to trust this' in every tutorial) and #350 (example notebooks re-executed after the support labels; pricing notebook stays with X42b). Beta rows still to merge: X14, X22, X33, X21, X26, X32b, X39, X40, X42b, X43, X44, X45, X46, X58b, then X68 and X69 (16).
- 2026-10-16: Row 25a CLAIMED by cloud session khst95 (coordinator assigned after X19).
- 2026-10-16: X45 opened cleverly-tmle #352 (cloud 0ivfrf). Declared study ran in the cloud: 118 of 119 property cells pass; the red G1 treat-all calibration cell reads finite-sample under the declared reading (owner X45-finite-sample, stated limit on G29.g1). Support rows G29.g1, G29.g2_g5, G29.g3, G29.g4. Natural-extension verdict row renamed (ac) to (ad) after vector MTP took (ac). pygformula comparator follows in a separate PR.
- 2026-10-16 02:40: ID reservation (X22, cloud l5rmbi): X76 (studies of the targeting and fitting options X22 ships unstudied: declared stopping rules, outcome_by_arm, C-TMLE patience and treatment_adjustment; RM42b labels those fits experimental). Next free X77, F38.
- 2026-10-16: Row 25a DONE (cloud khst95): conservative horizon-3 SE is an order-1/n plug-in variance excess from estimated sparse mechanism cells; estimator efficient; no code change, no limitation line. Finding `25a-finding.md` (Opus medium review remediated). Note for X46 page and X19-competing-calibration owner inside.
- 2026-10-16 03:33: X45 merged as cleverly-tmle #352. Late CI fixes: a mixed treatment node is refused (X73 part (b) added); Eric approved review-list entries for gformula.py's treatment reads and its ndtri draw. Remaining X45 work: the pygformula comparator follow-up PR (local R/Docker queue).
- 2026-10-16: X32b PR A (IPSI repeated-outcome curves) merged as cleverly-tmle #354 (7473aad8). Support row ids G37.* are taken; X32b PR B uses G38.*.
- 2026-10-16: X22 (row 13) merged as cleverly-tmle #353 (59481bd5; Eric merged). Unblocks X33 (row 13b): (i) node bounds, model_restrictions, pins, replay, fixtures. X26 can rely on PointTreatment(treatment_adjustment=) on main.
- 2026-10-16: #358 (X39 code, experimental) merged efd10df1. X39 row stays open for its pilots, studies and the SupportRows follow-up PR. Row 41 checks out commit 67ac67df directly.
- 2026-10-16 15:09: X40 (row 21) merged as cleverly-tmle #359 (Eric merged). Eric chose the RM42b measured-shortfall label for the four tau5 price_down cells and extended the known-controls lists with term_dropped_control and population_truth_control. X42 pricing is unblocked. lmtp comparator runs follow on the queue.
- 2026-10-16 16:30: ID reservation (X42, cloud eimhlw): X77 (after beta, Eric 16:26: register censoring support for continuous price policies; extend mtp-pricing with a censoring draw on law P so censored pricing fits can be supported instead of experimental). Next free X78, F38.
- 2026-10-16: X44 (row 26) review remediation: the EconML `DynamicDML` container comparator phase is Study queue row 43 (local, Docker, non-blocking). The study's `PENDING_REASON` names it. The X44 support rows are renumbered `G42` (main's X40 holds `G39` to `G41`; `G38` is X32b's).
- 2026-10-17: ID reservation (X33, cloud 7ib1e3): X78 (bounded hazards and targeting rules on the hazard walk of survival_model="hazard"; takes R-abc4 from X33 unless Eric scopes it into X33). Next free X79. X33 resumed after X22 and X14: main merged at 01a0dc03; node bounds (i) and pooled cause hazards (j) in progress.
- 2026-10-18: X46 merged (cleverly-tmle #372, main d063842c). Repeats on LTMLE/SDR/IPSI; study longitudinal-repeated-crossfit 26/26 + 80/80; support rows G44.
- 2026-10-18: X31 (11hqi6) recorded item 30 (lmtp parity `exact` at main d063842c). Item 31 waits on X31's follow-up branch that moves lmtp to `reference`; paused under Eric's usage pause. Handoff: handoffs/X31.md.
- 2026-10-21 23:50: ID reservation (cloud wcd6aj, Eric request): X82 (refutation and sensitivity checks for every estimator; interpretation gated by theory and simulation). Proposes to absorb the known-calculation parts of X9, X11 (o), X47, X48, X49, X50 (e), X51 (f), X65, X67, X74 (a). Next free X83, F38.
- 2026-10-21: ID reservation (X46 thread, cloud hmaaex): X79 (row 25b, a repeat_stability control that can fail on its own; found in the #374 review). #374 merged 2026-10-19 (main 2977fab8) fixed main's red X46 tests. Next free X80.
- 2026-10-21: X31 (11hqi6) declared lmtp the vector-mtp reference on claude/project-thread-11hqi6 @ 40a39a1a after item 30's exact parity. Item 31 re-pointed there, without `--reference-jobs`. The cloud cannot build the lmtp image (CRAN, p3m.dev and GitHub archive downloads denied by the network policy), and local studies are paused, so item 31 waits.
- 2026-10-21: ID reservation (X33, cloud 7ib1e3): X80 (after beta: `ratio_trim=` with `survival_model="hazard"`, refusal R-d1; the hazard targeting has no trim of its clever covariates). Next free X81, F38. X33 PR cleverly-tmle #380 has every review finding fixed and waits on CI.
- 2026-10-21: X33 (row 13b) merged as cleverly-tmle #380 (01d85381) after CI 10/10 on 6fa273bd. Queue rows 45 (survtmle comparator) and 46 (R parity fixtures) added; both need a follow-up branch and do not block.
- 2026-10-21: X21 claimed by cloud alognj (X33 merged #380, so X21 is unblocked). X80 checked first and deferred: after-beta row with readiness "source audit".
- 2026-10-21: ID reservation (X21, cloud alognj): X81 (after beta: AdaptiveIPTW follow-ups: R16 repeats, R17 cross-fitted regimes with missing data, truncation_curve). Next free X82, F38.
- 2026-10-21: X30 (row 9b) DONE: the R ctmle comparator registration merged as cleverly-tmle #378 after merging main through #381 (row files converted to Parquet with the locked pyarrow 25.0.0). Queue item 18 registered. Thread resolved.
- 2026-10-22 04:45: ID reservation (cloud aatzp5, coordinator request): X83 (DR-TMLE reduced-regression fold leak; follow-up named by X21-red-cell-diagnosis.md). Next free X84, F38.
- 2026-10-22 19:40: ID reservation (cloud o0yp9l, Eric request via coordinator): X86 (tutorial notebook updates for the X82 checks; plan X86-plan.md). Next free X87, F38.
- 2026-10-22 21:00: ID reservation (cloud 8khsvc, coordinator confirmed): X87 (after beta: marginal sensitivity model bounds that need a second sensitivity parameter: a CDE and a missing treatment; longitudinal stays under F16). Next free X88, F38.
- 2026-10-22 23:30: X82 part J (cloud y7ra5x, Eric 22:40Z via coordinator): plan X82-J-plan.md rev 2 (Opus medium review X82-J-plan-review.md: APPROVE WITH CHANGES, all adopted). The placebo on a dose whose declared band reads the covariates or history (refused since cleverly-tmle #428) becomes a band-rank draw: permute each dose's position within its band and map it into the receiving unit's band; exact null, point and longitudinal. Code part J (Opus medium implements), study SJ (cells PJ1, LJ1, about 3 to 4 CPU-h, Sonnet runner), then X86 (i2) adds the placebo to the pricing notebook. Not started.
- 2026-10-22: X82 part H (cloud 8khsvc): plan X82-H-plan.md rev 2.1 merged (plans #364), rev 2.2 records the implementation adjustments. H1 (Tan marginal sensitivity bounds for binary-treatment TMLE/DR-TMLE on the ATE and arm means) in cleverly-tmle PR #425. Next: H2 compositions, study SH (Sonnet runner).
- 2026-10-22: X21 MERGED #395 (main 4e3040a7). X82 Part I (AdaptiveIPTW refutation checks) unblocked.
- 2026-10-22: X79 DONE (cloud 2pccj4): #387 merged by Eric (main 01a399ce). Artifacts converted to Parquet in the merge of main (byte-identical CSV text). Next free X80 unchanged.
- 2026-10-22 06:05: ID reservation (cloud m5s67b, Eric request via coordinator): X84 (fold-leak audit and remediation across the estimators other than AdaptiveIPTW and DR-TMLE). Next free X85, F38.
- 2026-10-22: X84 DONE (cloud m5s67b): audit found no fold leak outside X21 and X83; reviewed; no cleverly-tmle change.
- 2026-10-22 17:55: X82 part I (cloud jb62tt) MERGED cleverly-tmle #403 (main 56ea84d9); plan X82I-plan.md rev 2 (plans #352). AdaptiveIPTW now runs refute and simulated_confounding; method_axis encodes CTMLE[<strategy>] / AdaptiveIPTW[form] (SP registers C1 as CTMLE[greedy]). Follow-up SI (cell AI1) adds the registry rows.
- 2026-10-22 15:35: ID reservation (cloud onvakz, coordinator confirmed): X85 (after beta: typed study requests for the risk-ratio tilt, RiskRatioTiltMean/RiskRatioTiltEffect, and the policy-reading simulated-confounding replay moved from X82 part F (d)). Next free X86, F38.
- 2026-10-22: X82 part E (cloud uzyn34): E1 merged #402, E2 merged #406 (plasmode registry rows clusters_min=1). E5 (measurement-error bootstrap on panels and strata) in PR #407. DR-TMLE generated-outcome witness split out as E2b: a probe (n=500, law M, R=40, about 2 s per refit) showed no bias at that size, so E2b needs its own probe study. Remaining: E3 (regimes, MTP, IPSI, point MSM), E4 (longitudinal plasmode), E2b.
- 2026-10-23 23:40: ID reservation (cloud aatzp5): F38 (learner routing for the DR-TMLE gr2 reduced regression; X83 spline red row, reviews/x83/spline-diagnosis.md). Next free X89, F39. RELEASED 2026-10-24: fixed inside X83 (reduced_mechanism_residual_learner); F38 is free.
- 2026-10-23 23:55: ID reservation (cloud pxm3c4, Eric request via coordinator): X89 (readable result summaries, statsmodels-style output for every result seam; plan X89-plan.md). Next free X90, F39.
- 2026-10-23 00:45: ID reservation (cloud ffl0ii, Eric request via coordinator): X88 (plain-language rewrite of the example notebooks; plan X88-plan.md). Next free X89, F38.
- 2026-10-23 04:35: X88 (0b) claimed by cloud thread oh69tv (coordinator assigned). Baseline persona reviews of eight notebooks; survey and twins wait on X86 (f), (j).
- 2026-10-23 05:00: X88 (0b) done (cloud oh69tv): baselines for eight notebooks in reviews/x88/baseline/; (L) recommended with narrow scope (reviews/x88/library-output.md). Wave B can use them; survey and twins baselines wait on X86 (f), (j).
- 2026-10-23 13:35: X88 wave B longitudinal-survival claimed by cloud thread rhauxq (coordinator assigned), branch claude/project-thread-rhauxq.
- 2026-10-23 13:30: X88 wave B collaborative-TMLE claimed by cloud thread 06dmg9 (coordinator assigned; X86 (c) #445 merged).
- 2026-10-23 13:30: X88 wave B interventions claimed by cloud thread 42ot6c (coordinator assigned), branch claude/project-thread-42ot6c.
- 2026-10-23 15:00: X88 wave B collaborative-TMLE: cleverly-tmle PR #462 opened after three reader-review rounds (accuracy round 3 clean); reviews in reviews/x88/collaborative-tmle/.
- 2026-10-23 17:40: X88 interventions: 3 reader-review rounds done (accuracy pass on draft 4, quiz 5-6/7), cleverly-tmle PR #467 opened; merged 18:35Z after Eric chose to merge with the open persona flags listed.
- 2026-10-23 19:43: X88 wave B collaborative-TMLE DONE: cleverly-tmle PR #462 merged.
- 2026-10-23 22:35: X88 twins DONE (#470 merged 22:29Z); all ten notebook rewrites merged. (z) examples index and (L) library wording claimed by cloud thread 2awiof (coordinator assigned), branch claude/project-thread-2awiof.
- 2026-10-23 23:15: X88 (z) examples index DONE (cloud 2awiof): cleverly-tmle #471 merged; reviews in reviews/x88/examples-index/. (L) in progress.
- 2026-10-24 01:14: X88 (L) library wording DONE (cloud 2awiof): cleverly-tmle #472 merged. X88 complete. Main property-differential is red since #468 (clause bindings for marginal-bound-limit-coverage and ovb-limit-coverage), not from X88; reported to the coordinator.
- 2026-10-24: #475 (X39 studies and support rows) merged by Eric. Runs by two Sonnet runner threads (A: S2; B: S3 then S1) at 7c656fc1; results on plans branches claude/project-thread-0zmjbh (e95249f) and claude/project-thread-5naa6n (58700c0, 1a82268). Row files converted to Parquet with the owner's approval. X39 DONE.
- 2026-10-25 01:30: X68 claimed by cloud tlozpn; plan rev 2.1 (seven new example pages N1-N7, prep PR P0, U after X89 T6, Z index). TRACKER row 31 (X82) is stale: study SH registered in #468.
- 2026-10-30 14:10: cloud thread 6siw1b claimed X11 (row 37; Eric picked "Start X11 (B5) now" after the X90 check found X90 is only the next free ID). Next free X90, F39.
- 2026-10-30 06:40: X68 item U PR cleverly-tmle #516 opened (cloud tlozpn); Z merged as #515. Persona flags that predate U are listed for X69 in reviews/x68/index/persona-u-followups.md.
- 2026-10-30 07:40: X68 DONE (#516 merged, main df133299). X69 claimed by cloud tlozpn; plan rev 2 (X69-plan.md); scope card to Eric.
- 2026-10-31 20:45: Eric lifted the local queue pause (20:40Z). The local thread resumes the Study queue in order: rows 20 and 21 (X14 at 3828b2a8), then 31 (X31 at 40a39a1a); 14(c), 45 and 46 still wait for their rows to name a commit.
- 2026-10-31 21:50: rows 45 and 46 QUEUED on cleverly-tmle claude/project-thread-7fkpv0 @ c1184c05 after Opus-medium design reviews (7fkpv0 thread).
- 2026-10-31 21:15: X32a (x0xkyt) queue item 14(c) is runnable at cleverly-tmle claude/project-thread-x0xkyt 3e19f2a6 (ltmle moved to `reference`, Opus medium design review: ready). Run after rows 20, 21 and 31.
- 2026-10-31 23:59: X31 lmtp registration (cloud 8hza4v): cleverly-tmle #536 (row 31 run bdead595 + main merged) MERGED 2026-11-01 00:25Z at d2a7fe72. X31 is fully done. Stray branch claude/x31-lmtp-reference: local thread deletes it (Eric approved).
- 2026-11-01 04:55: X32a item 14(c) done (b7ac5f78) and registered as cleverly-tmle #538 (5ddd57b4). X32a is done.
- 2026-11-01 03:5x: queue row 20 (X14 study H, survtmle) done at cea85938; thread hv26xf registers it with row 21 in one cleverly-tmle PR. The X39 row of the main table had carried queue row 20's running state in its branch cell; restored.
- 2026-11-01 05:10: queue row 48 added (xdhljl): rerun `point-treatment-survival` with survtmle called once per arm; smoke (a) first, declared run (b) after the cloud thread reads the smoke. `survival-node-bounds` (row 45) already calls per arm on branch 7fkpv0.
- 2026-11-01 05:40: queue row 48 done at 2dc9df6f; registered in cleverly-tmle PR #542 (point-treatment-survival now 21/21 equivalent, the 8 superior cells were the survtmle both-arm defect).
- 2026-11-01: queue row 49 added (u07id6): `adaptive-iptw-pairing` smoke (a) now; declared run (b) after the declaration commit.
- 2026-11-01 06:1x: queue row 49 (a) read by u07id6; manifest-key stop fixed at cleverly-tmle 82f3c82a; (b) still waits on the declaration.
- 2026-11-01 11:2x: X14 comparator registration merged as cleverly-tmle #541 (24fb4731; queue rows 20 and 21). Branch claude/project-thread-njvfas can be deleted.
- 2026-11-01: X59 (thread 70tw4k) queued row 50, the smoke of the long-horizon R comparators (plan X59-plan.md rev 2.1; Eric capped the main run at 24 h wall). X39's R phases are no longer deferred.
- 2026-11-05 03:10: Eric approved the post-0.2.0 order (PRIORITIES.md). ID reservation (cloud r45xys): X90 (adaptive TMLE, arXiv:2405.07186). Next free X91, F39. P1 claimed by r45xys (row 38).
- 2026-11-05 03:30: ID reservation (cloud r45xys, Eric request): X91 (survival targets across the estimators, taking in X56). Next free X92, F39.
- 2026-11-05 04:2x: local research session landed P1-sources.md (EP-learner, arXiv:2402.01972v2) and X90-sources.md (A-TMLE, arXiv:2405.07186v2). Both are preprints; neither needs HAL. EP gives no intervals for the contrast; A-TMLE inference rests on an untestable oracle-approximation condition. Comparators: hte3 eac64673, atmle 84528088.
- 2026-11-05 05:0x: local research session appended "Second read (implementation details)" to X90-sources.md (App C CV-TMLE, Pi targeting, EIF components, Psi_2, atmle internals, ref [9] read as arXiv:2307.12544v2).
- 2026-11-05 05:2x: local research session appended "Third read" to X90-sources.md: A-TMLE is published (JCI 14:20240025, doi:10.1515/jci-2024-0025; full text not yet read, publisher blocks automated download), first-read status corrected; Karim 2026 (arXiv:2607.02787v2) summarized.
- 2026-11-05 04:10: cloud thread if3miw claimed X90 (row 39); plan X90-plan.md rev 1 written after the second source read (#473).
- 2026-11-05 05:4x: local research session landed hapc-sources.md (hapc 2.7.1 library; arXiv:2602.10613v2 and arXiv:2603.18204v1): an optional extra learner for P1/X90 nuisances, the EP CATE final stage and as an X90 working-model basis; no weights/offsets, no cp313 wheel, numpy<2.3 pin.
- 2026-11-05 (cloud thread if3miw, X90 T2): reserved F39, renumbered F40 on 2026-11-10 because X93 took F39 (adaptive TMLE: the testable oracle-approximation condition, and the binary-only and difference-scale scope; future investigations).
- 2026-11-07 02:45: ID reservation (cloud jis85z, Eric request via coordinator): X92 (plots and visualizations; plan X92-plan.md; ordered after tier 1 and before X91). Next free X93, F39.
- 2026-11-07 03:10: ID reservation (cloud jis85z, Eric decision card 03:06Z): X93 (smooth dose-response curve for a continuous treatment, its own row right after X92). Next free X94, F39.
- 2026-11-07 19:35: X92 build (cloud 4dm34x): PR-1 to PR-4 and fix PR #570 merged; PR-3 split into 3a/3b; PR-5 pilot passed, declared run queued.
- 2026-11-07 04:30: X91 claimed by cloud 9h4v0k; plan rev 2.1 merged via plans PR (two Opus medium reviews: rev 1 2 blockers/6 majors, rev 2 0 blockers/2 majors, all adopted). Sources X91-sources.md (#493); Stitelman 2010 unread (bot check). PR-A (eliminated competing events) starts in parallel with tier 1 per Eric 2026-11-07 03:42Z.
- 2026-11-07 05:0x: ID reservation (cloud 9h4v0k, Eric 04:44Z asked to consider dltmle and pytmle, deep learning in PyTorch as an optional install): X94 (PyTorch learners, optional extra `cleverly[torch]`). X91 plan rev 2.2 adds part G (continuous-time survival and competing-risks TMLE). Next free X95, F39.
- 2026-11-07 22:10: X92 examples (cloud 4kufof, plan X92-examples-plan.md rev 2, plans #500): plots added to existing example notebooks in cleverly-tmle #569 (conditional-effects, survey-nonresponse, cross-fitting, collaborative-tmle + figure-output tests), #571 (discharge-to-readmission, point-treatment-tmle overlap and contour; knife-edge plotting test fixed), #574 (msm-projections, weekly-outcomes, twins overlap and contour), all merged. Cut after reviews: weights plots on discharge and sequential-pricing, point-treatment forest, longitudinal-survival curve (reviews/x92-examples/). Remaining: conditional-effects targeting curve (V7) after X92 PR-5 merges.
- 2026-11-08 04:20: X93 claimed (cloud 7an8lw). Plan rev 1 X93-plan.md; reserves F39 (inference for the unsmoothed dose-response curve). Next free X95, F40.
- 2026-11-09 22:15: X93 DONE (cloud 7an8lw): cleverly-tmle #587 merged. Reserved X95 (dose-response intervals below the support floor; parts (b) clusters, (c) known mechanism and dose atoms) in the roadmap. Next free X96, F40.
- 2026-11-09 23:40: ID reservation (cloud 8jjtkz, Eric request via coordinator): X96 (trim and differentiate the example notebooks; docs-only). Next free X97, F40.
- 2026-11-10 00:10: X96 DONE (cloud 8jjtkz): cleverly-tmle #590 merged (7 notebooks trimmed, cross-fitting a sequel of point-treatment, "Which checks a page runs" rule in example-notebooks.md).
- 2026-11-10 23:05: X90 DONE (cloud if3miw): cleverly-tmle #604 merged (main 967ea3ca). Adaptive TMLE (`TrialWithExternalData`, `TrialATE`, `AdaptiveTMLEMethod`), studies adaptive-tmle-trial 17/17 and adaptive-tmle-selective (s6_cv bias leg accepted by named exception, Eric 2026-11-10), both off-grid until the R atmle comparator pairing. Roadmap F40 (open gaps). Next free X97, F41.
- 2026-11-11 01:15: X93 S2 DONE (cloud 7an8lw): cleverly-tmle #608 merged (npcausal ctseff comparator study, reporting, 2 red-cell owner rows).
- 2026-11-11 01:40: Fixes first (Eric 01:04Z, thread "Prioritize fixes on the roadmap"): PRIORITIES.md gains a fix tier ahead of the 2026-11-05 order. Stage 0 in-flight work finishes as is; then Fix-1 to Fix-8 (rows 45-52) take threads and compute before feature rows; X54 (d, f, g) and X76 moved up from tier 3. CDR-008 and Q2 added to the Codex triage table as Fix-1.
- 2026-11-11 02:55: Fix-1 DONE (cloud 40bbh4, thread "Fix the follow-up Codex reviews"): cleverly-tmle #611 merged. CDR-008 (transform_estimate keeps support=), Q2 (how-to-read.md states the pass-probability condition, one-replication reversal pinned), and a review-found defect (precedent restamp now carries the support record). Also formats tests/unit/test_missingness_tilt_interval_registry.py, which failed lint on main after #610. Next unblocked fix row: Fix-2 once the six-regimen band thread finishes, else Fix-3.
- 2026-11-11 06:05: RELEASE 0.2.3 DONE (local release thread, RELEASE-0.2.3-plan.md): cleverly-tmle #616 merged as release commit dbe07b1c, tag v0.2.3 pushed 05:52Z, publish run 42968507895 (TestPyPI, then PyPI approved under Eric's standing approval), https://pypi.org/project/cleverly/0.2.3/ has the wheel and sdist, and a clean install prints 0.2.3. Pages run 42968854202 deployed the release SHA at once (build 4.5 min, deploy 11 s), and the live site shows 0.2.3. G10: no tutorial reaches the cc_ls default (tracer over all tutorials, slow refits and Markdown examples). Freeze 03:14Z to 05:52Z; #614 was let through as the one exception (main red without it). The GitHub release was not yet created when this was written: the local permission check blocked `gh release create`, so Eric creates it. Later merges ship in 0.2.4.
- 2026-11-11 07:40: X4-finite-sample fix (cloud 8qp0iz, thread "Fix SDR finite-sample bias at n=2000", Eric 01:04Z): root cause is the study design (the family law's always-path cell holds ~2.9 rows at n = 2,000; EIF n_kappa 2,326), not SDR. Plan rev 2 (X4-finite-sample-plan.md; reviews in reviews/x4-finite-sample/): keep the law, keep the n = 2,000 cells (coverage now a below-tail-size reporting reading under the generalised X39-below-tail-size owner; Eric accepted 03:55Z that both_correct__n_2000 stays red), add gated twins both_correct__n_4800 and P_C__n_4800 (R 1,600) and weighted selection_weighted_n2400 (R 5,600), plus a study-wide tail-size guard. Declaration ca0d98fd; one combined longitudinal-sdr rerun with the band-finite-sample re-declaration, 699802be on claude/project-thread-obrtl5: 61/62 pass, new cells green (0.9294, 0.9525, 0.9366). X4 post-run edits ac104ae0 on claude/project-thread-8qp0iz; the band thread merges them into its combined PR. X4-finite-sample owner retired.

## Rows archived after 2026-11-11

Newest first, to 2026-12-22. Rows closed later each have a file in `archive/closed/`.

### X191 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 174 | X191 [Report degenerate negative controls accurately](rows/X191/scope.md) | S3 EFA-012 in batch F, PR #1245 open | none | Compare the adjustment-only and treatment-linked controls. |

### X304 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 287 | X304 [Distinguish gamma values in summaries](rows/X304/scope.md) | S3 EFA-121 in batch F, PR #1245 open | none | Compare boundary rows. |

### X291 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 274 | X291 [Summarize warnings from learner-check refits](rows/X291/scope.md) | S3 EFA-108 in batch F, PR #1245 open | none | Trace the shared refitter. |

### X283 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 266 | X283 [Describe noise added at each visit](rows/X283/scope.md) | S4 EFA-100 in batch F, PR #1245 open | none | Check both longitudinal noise settings. |

### X265 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 248 | X265 [Describe dependence in banded placebo reports](rows/X265/scope.md) | S3 EFA-082 in batch F, PR #1245 open | none | Trace dose labels. |

### X263 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 246 | X263 [Explain when a different classifier can receive a placebo verdict](rows/X263/scope.md) | S3 EFA-080 docs queued | none | Trace eligibility. |

### X262 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 245 | X262 [Reconcile the longitudinal placebo rejection count](rows/X262/scope.md) | S3 EFA-079 docs queued | none | Check LJ1 size. |

### X195 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 178 | X195 [Offer valid risk pairs for survival E-values](rows/X195/scope.md) | S3 EFA-009 in batch F, PR #1245 open | none | Contrast a difference-only fit with a two-mean fit. |
### X200 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 183 | X200 [Stabilize mutual adjustment in exposure ranking](rows/X200/scope.md) | S3 EFA-017 in progress (thread "Fix column-order effect in exposure ranking (X200)", claimed 2026-12-22); cleverly-tmle branch `claude/project-thread-c1zoai` | none | Merge cleverly-tmle #1242 when CI is green; no study run ([progress](rows/X200/progress.md)). |

- 2026-12-22: X200 claimed.
### X272 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 255 | X272 [Keep point band status beside exported bounds](rows/X272/scope.md) | S3 EFA-089 batch A, PR #1243 open | batch A | Merge on green CI. |

### X270 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 253 | X270 [Export longitudinal simultaneous limits](rows/X270/scope.md) | S3 EFA-087 batch A, PR #1243 open | batch A | Merge on green CI. |

### X206 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 189 | X206 [Attribute dose band evidence to the joint calibration cell](rows/X206/scope.md) | S3 EFA-023 batch A, PR #1243 open | batch A | Merge on green CI. |

### X205 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 188 | X205 [Keep dose band support with exported bounds](rows/X205/scope.md) | S3 EFA-022 batch A, PR #1243 open | batch A | Merge on green CI. |

### X204 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 187 | X204 [Report dose band status in plot notes](rows/X204/scope.md) | S3 EFA-021 batch A, PR #1243 open | batch A | Merge on green CI. |
### X229 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 212 | X229 [Check the reference distribution on repeated bands](rows/X229/scope.md) | S3 EFA-046 PR #1240 | X228 thread | Merge once CI is green, then close. |
### X196 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 179 | X196 [Give actionable continuous-dose mediation refusals](rows/X196/scope.md) | S3 EFA-010 fix queued | none | Follow the proposed keyword on MediatedTreatment. |

### X303 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 286 | X303 [Name invalid survival baselines](rows/X303/scope.md) | S3 EFA-120 fix queued | none | Trace direct input. |

### X300 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 283 | X300 [Explain a Fay pattern mismatch](rows/X300/scope.md) | S3 EFA-117 fix queued | none | Trace the refusal. |

### X253 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 236 | X253 [Name both columns in a duplicate panel key](rows/X253/scope.md) | S4 EFA-070 fix queued | none | Locate site-specific repeats. |

### X252 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 235 | X252 [Name the invalid mapped assignment probability](rows/X252/scope.md) | S4 EFA-069 fix queued | none | Check level. |

### X251 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 234 | X251 [Give workable advice for a missing adjustment](rows/X251/scope.md) | S3 EFA-068 fix queued | none | Trace missingness. |

### X247 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 230 | X247 [State the outcome-bound requirement in cross-fitting advice](rows/X247/scope.md) | S3 EFA-064 fix queued | none | Check scale. |

### X197 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 180 | X197 [Validate unused non-string column names](rows/X197/scope.md) | S3 EFA-011 fix queued | none | Add an unused integer label while keeping all role names fixed. |

### X199 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 182 | X199 [Refuse unidentified blips under equivalent binary coding](https://github.com/esbraun/cleverly-beta-plans/blob/1fdd329353163b098c8ce97e8af71320a96f6216/rows/X199/scope.md) | S1 EFA-016 merged in #1239 at e88577adc2a | audit/x199 | Closed after green main checks. |

| priority | row | finding | gate | owner |
| --- | --- | --- | --- | --- |
| S1.4 | X199 | EFA-016 · Preserve blip identification checks under recoding | [acceptance checks](https://github.com/esbraun/cleverly-beta-plans/blob/1fdd329353163b098c8ce97e8af71320a96f6216/rows/X199/scope.md#acceptance-criteria) and merge | audit/x199 |

- 2026-12-21: X199 2066 complete, review clear.
- 2026-12-21: X199 suite queued.
- 2026-12-21: X199 Fast suite started.
- 2026-12-21: X199 Windows source readers fixed.
- 2026-12-21: X199 PR #1239.
- 2026-12-22: X199 merged in [#1239](https://github.com/esbraun/cleverly-tmle/pull/1239) at e88577adc2a. PR, full matrix and all-cell verification passed.
- 2026-12-22: X199 closed after [main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/50972499133) and 237 post-merge tests passed. Replaying recoding.py refused both codings at 0 and 3. At 200 both gave slope 0.572939 and SE 0.083805. Fold-loss, mapped blip, additive and weighted checks passed. G42 distinguishes the floor from coverage and the diagnostic warning from identification. The reviewed 2,066-batch audit found no affected registered result.

### X186 (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 169 | X186 [Binary TMLE logistic bound](rows/X186/scope.md) | S1 EFA-002 merged in #1237 at 3122f6d1ab6 | audit/x186 | Closed after green main checks. |

| priority | rows in order |
| --- | --- |
| S1.3 | X186 | EFA-002 · Binary TMLE logistic bound | [acceptance checks](rows/X186/scope.md#acceptance-criteria) and merge | audit/x186 |

- 2026-12-21: X186 PR #1237 synced.
- 2026-12-21: X186 PR #1237 evidence.
- 2026-12-22: X186 #1237 merged at 3122f6d1ab6 UTC. All 46 applicable checks and 34 post-merge tests passed. Main runs 50938662852 and 50951759169 passed. T01.binary retains support at 0.9995. At 0.65 the estimate and both summaries name submodel_alpha and flag experimental support. C10 retains its measured 0.995. Linear updates no longer report an unused bound. No fitted interval or study result changed.

### RERUN-RULE (closed 2026-12-22)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 295 | RERUN-RULE Rerun studies only to fix them or when likely false | plan written, awaiting Eric | thread "Tighten when studies get rerun" | see progress.md |

### X185 (closed 2026-12-21)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 168 | X185 [Rare-cost ATE intervals](https://github.com/esbraun/cleverly-beta-plans/blob/aa04c3406d035369ad690664f9a3e714b2c59f9f/rows/X185/scope.md) | S1 EFA-001 merged #1233 @ fbfcb13694e | audit/x185 | Verified on main. |

| priority | row | finding | goal | owner |
| --- | --- | --- | --- | --- |
| S1.2 | X185 | EFA-001 · Rare-cost ATE intervals | [checks](https://github.com/esbraun/cleverly-beta-plans/blob/aa04c3406d035369ad690664f9a3e714b2c59f9f/rows/X185/scope.md#acceptance-criteria) and merge | audit/x185 |

- 2026-12-19: X185 queued as row 168 for EFA-001.
- 2026-12-20: X185 claimed.
- 2026-12-20: X185 reproduced.
- 2026-12-20: X185 plan 1.
- 2026-12-20: X185 review 1 red.
- 2026-12-20: X185 plan 2.
- 2026-12-20: X185 Review 2 clean.
- 2026-12-20: X185 Tests red.
- 2026-12-20: X185 Core pushed.
- 2026-12-20: X185 Docs.
- 2026-12-20: X185 Review red.
- 2026-12-20: X185 Four fixes.
- 2026-12-20: X185 Code clean, guide red.
- 2026-12-20: X185 Guide fixed.
- 2026-12-20: X185 Reviews clean.
- 2026-12-20: X185 Diff clean.
- 2026-12-20: X185 11 verified.
- 2026-12-21: X185 Fast suite red, surface checks fixed.
- 2026-12-21: X185 Windows plan 1.
- 2026-12-21: X185 Windows review clean.
- 2026-12-21: X185 All red cases fixed.
- 2026-12-21: X185 Local suite started.
- 2026-12-21: X185 Local green, PR #1233.
- 2026-12-21: X185 CI worker exit.
- 2026-12-21: X185 Worker review red.
- 2026-12-21: X185 Worker fix clear.
- 2026-12-21: X185 Worker fix pushed.
- 2026-12-21: X185 EFA-001 closed in cleverly-tmle #1233 (fbfcb13694e). Undeclared continuous tails now get experimental support and a warning even without treated shocks. Binary and bounded cases state population assumptions. Gaussian and stress intervals unchanged. No coverage improvement claimed or study rerun required. All 44 applicable PR checks and 41 post-merge regression tests passed. Main push 50835337664 and full 50835372733 green after a lost runner on the latter and a successful failed-job retry on identical code.
- 2026-12-21: X185 local queue cleanup handoff for the next authorized sweep. Automatic approval review blocked policy-restricted removal of %TEMP%/X185tutorial (including its detached tree), %TEMP%/X185grid, %TEMP%/X185source and %TEMP%/X185witness. Leave in place pending clearance.

### X184 (closed 2026-12-20)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 167 | X184 Preserve distinct survival horizons | S1 EFA-014 closed, #1231 merged at dc4701487b40 | audit/x184 | Verified on main. |

| Priority | Row | Finding | Resolution | Owner |
| --- | --- | --- | --- | --- |
| S1.1 | X184 | EFA-014 · Preserve distinct survival horizons | [Acceptance checks](https://github.com/esbraun/cleverly-beta-plans/blob/9ecd3ab2fac49c900d1a2174b2075bc7a292f338/rows/X184/scope.md#acceptance-criteria) passed in [#1231](https://github.com/esbraun/cleverly-tmle/pull/1231) | audit/x184 |

- 2026-12-19: X184 queued first in the external follow-up audit for EFA-014.
- 2026-12-20: X184 claimed.
- 2026-12-20: X184 reproduced.
- 2026-12-20: X184 plan 1.
- 2026-12-20: X184 review 1 red.
- 2026-12-20: X184 plan 2.
- 2026-12-20: X184 review 2 clean.
- 2026-12-20: X184 B5 lookup passed.
- 2026-12-20: X184 fixed scope lookup at b0720eea6ec7.
- 2026-12-20: X184 review cleared at 24f98342bdf3.
- 2026-12-20: X184 opened #1231 at 24f98342bdf3.
- 2026-12-20: X184 CI docs fix.
- 2026-12-20: X184 CI retry at cfb7262ebf3e.
- 2026-12-20: X184 EFA-014 merged in cleverly-tmle #1231 at dc4701487b40 after 32 green checks. Both variance routes preserve all 12 curve identities, limits and singleton selections and all 16 estimates including ratios through export and reload. No study inputs changed. The merged tree matched the reviewed head. Nine targeted regressions and B5 observe.py passed on main, including the two treated relapse risks 0.080032048 and 0.119964236. Main push 50728452937 and full 50728470844 passed. No PR jobs left running.

### X142 (closed 2026-12-19)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 123 | X142 Continuous-treatment densities and density checks at wide p (scaling review 2026-12-03) | in progress (thread "Audit C-TMLE and DR-TMLE (X153)", claimed 2026-12-16): part 1 (9v, #1184), part 2 (9aa, #1187), 9ab (#1190), 9y (#1189), part 3 (point memory budget for continuous treatments, #1192) and 9z (X158-F9: #1193, #1194, #1195, #1197, #1198) merged; no fix-table entry left; scope `rows/X142/scope.md`, handoff `rows/X142/progress.md` | none | plan `rows/X142/remaining/plan.md` READY; F, G2, G1, I-a, H (#1228) merged; I-b grid folded, code PR #1230 in CI; then close the row |

| wave | rows |
| ---: | --- |
| S6 | X142 Continuous-treatment densities and density checks | binned density never fits at p 500, sparse route off above p about 22, ratio and `DoseSecondOrder` copies, coverage test SVD | refuses cleanly today |

- 2026-12-15 23:4x: X158-F7, F8 (blockers, dose-curve label with a lowered floor or an unmeasured kernel) fixed by cleverly-tmle #1167 (ec7e03db). X158-F9 (scale major) to X142 as fix-table 9z. X158 closed; evidence kept in `external-review/library-audit-2026-12-06/evidence/X158/`.
- 2026-12-16: X143 part 5: the point MTP fit's memory ladder (14.2 GB at 1M x 100, 4.94 designs at R0), found by C12c, to X142 as fix-table 9y; X143's C12 memory rule amended to the increment over one refit (`external-review/library-audit-2026-12-06/evidence/X143/plan-part5-memory-ruling.md`).
- 2026-12-16 18:5x: X142 part 2 merged (cleverly-tmle #1187: density hazard table filled in row blocks, byte-identical, fill 7x, R0 overhead 0.17x); fix-table 9aa removed.
- 2026-12-16 18:5x: X142 9ab merged (cleverly-tmle #1190: vector treatments' designs built by rows; C12d at 1M from about 12.3 to 5.6 GB, estimates identical); fix-table 9ab removed.
- 2026-12-16 19:4x: X142 9y merged (cleverly-tmle #1189: classifier-ratio stack built once, covariate frame over a read-only view; point MTP at 1M from about 14.2 to 5.6 GB, estimates identical); fix-table 9y removed.
- 2026-12-16 21:5x: X142 part 3 merged (cleverly-tmle #1192: the point memory guard counts a continuous dose's density table or classifier stack, so `max_memory_bytes=` covers point MTP fits and continuous-dose MSMs; 17 calibration cells, MARGIN 1.35 and FACTOR 2.0 unchanged; tuned or fitted policies, atoms on the density route and vectors still refuse).
- 2026-12-17 17:4x: X142 9z merged (cleverly-tmle #1193, #1194, #1195, #1197, #1198): the dose curve and continuous MSM fit at 100k x 100 at 17 bins (overhead curve 76 s, was 1,641; MSM 52 s), defaults refused by truthful guards, R1 confirmed; memory lines amended by Eric (table and node allowance; at R1 the learner's own table copy counts as learner memory); fix-table 9z removed.

### X141 (closed 2026-12-18)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 122 | X141 Wide dictionaries: adaptive TMLE, Riesz representer, blip projection (scaling review 2026-12-03) | claimed 2026-12-07 (thread "Cut adaptive TMLE memory (X141)"); part 1 = adaptive TMLE (X154-F1 blocker, X154-F2, X154-F3, byte guard included); part 1 merged 2026-12-16 (cleverly-tmle #1185; C1 passed, `rows/X141/c1/cloud/`; study moved: none), fixing X154-F1 and F3; F2 speed stage A (exact homotopy) and X141-F1 merged 2026-12-17 (cleverly-tmle #1196; C1 `rows/X141/f2/c1/`, study moved: none); stages B and C merged 2026-12-18 (#1206, #1207); part 4 (X159-F5) merged (#1209); part 2 (Riesz) plan merged (plans #1691), code on `claude/x141-p2` in review; part 3 (blip, SNMM) plan rev 3.1 merged, code on `claude/x141-p3` | none | part 2 guard and studies |

| wave | rows |
| ---: | --- |
| S8 | X141 Wide dictionaries | adaptive TMLE p^2/2 dictionary, Riesz J^d dictionary, blip kron design | partly intrinsic; refuses or needs analysis choices |

### X165 (closed 2026-12-18)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 146 | X165 Learned regimens, separable effects, blip projections and the SNMM (adversarial audit, wave 4) | release work done (thread "Deliver audit row X165"): findings F1-F10 fixed in cleverly-tmle #1090, #1096, #1138, #1142 (F6 with X182, F8 with X168-F2) | none | after 0.2.11: the few-fold study (`snmm_few_folds`, design review, runner, `G42.repeated` support row), then close; handoff `rows/X165/progress.md` |

### X169 (closed 2026-12-18)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 150 | X169 Survival C-TMLE, the risk-curve C-TMLE and SurvivalDRTMLE (adversarial audit, wave 5) | fixing (thread "Deliver audit row X169"): audit at tmle 4b50873d done (promises, probes, coverage); findings X169-F1, F2 major, F3, F4 minor (findings review 1 done); plans `rows/X169/fixes/F1/plan.md`, `F2/plan.md`; scope `rows/X169/scope.md` | none | F2 merged (cleverly-tmle #1150), F3/F4 (#1133) and F1 item 1 (#1134) merged; F1 items 2-3 wait on X138 part A (cleverly-tmle #1098); handoff `rows/X169/progress.md` |

### X179 (closed 2026-12-17)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 160 | X179 Nuisance validation tools (adversarial audit, wave 4) | fixing (thread "Audit nuisance validation tools", claimed 2026-12-07; resumed 2026-12-15); findings F1-F7 filed and reviewed; F1 fixed (cleverly-tmle #1169), F4/F7 fixed by X142 (#1184), minors merged (#1157); fix table 9w (X131 Part C, cleverly-tmle #1173); coverage `external-review/library-audit-2026-12-06/evidence/X179/coverage.md`; handoff `rows/X179/progress.md` | none | waits on X131 Part C (9w: F3's PIT half, #1173) |

- 2026-12-16 08:2x: X179-F1 merged (cleverly-tmle #1169, 90cf30d4): `learners()` prices its refitting checks before they run (default-library fit counts, time once X138 COSTS land) and names `alternatives=`, `checks=`, `plan_only=True`; fix-table 9u (X179-F1) removed.
- 2026-12-16 15:2x: X179 confirmed F4 and F7 fixed by X142 part 1 (cleverly-tmle #1184): point history 443 MB above the fit at 100k x 100 (was 1,232), plan only 58 MB, the printed estimate covers the whole call, remaining redraw time accepted by Eric; fix-table 9v removed.
- 2026-12-17 23:5x: X179 closed: F1 (cleverly-tmle #1169), F2/F6 and F3's learner half (#1157), F3's censored PIT half (X131 Part C #1173, e067329e), F4/F7 (X142 part 1 #1184), F5 (`with_article` on main). Evidence kept in `external-review/library-audit-2026-12-06/evidence/X179/`.
### X131 (closed 2026-12-17)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 112 | X131 Survival nuisance calibration: censored PIT (D-calibration) of the fitted survival and censoring curves, global then local, then longitudinal and continuous-longitudinal forms; TMLE estimators only (Eric 2026-11-30); scope `rows/X131/scope.md` | in progress (thread "Resume X131 Parts B and C"); Part A done: censored PIT merged 2026-12-04 (cleverly-tmle #991, ee5d248d; study `survival-calibration-continuous`, all gates pass), engine underflow fixes #986 and #989, bootstrap underflow screen and rerun of the 52 flagged bootstrap fits #1000 (db62f9e7; no verdict moved); plan `rows/X131/plan.md`, rerun plan `rows/X131/plan-bootstrap-rerun.md`; progress `rows/X131/progress.md` | #981, #986, #989, #991, #1000 | Parts B and C resumed 2026-12-06 (thread "Resume X131 Parts B and C"); Part B plan `rows/X131/plan-B.md` rev 1, plan review next; then Part C plan |

- 2026-12-07 02:3x: Fix-21 opened (row order 166) from X131 Part C P0: continuous-time hazards read follow-up past the last target; plan rev 1, thread "Fix continuous-time censoring fit window".

### X170 (closed 2026-12-17)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 151 | X170 Continuous-time survival and competing risks (adversarial audit, wave 4) | fixing (thread "Speed up continuous-time survival fits (X170)"): F1, F2 merged (#1135); F4 fixed and F3's cost statement merged in #1191 (2026-12-16); re-measure registered in `rows/X170/scale/remeasure/`; scope `rows/X170/scope.md` | Eric's decision on F3's close (fix-table 9r) | close F3 per that choice, then close the row; handoff `rows/X170/progress.md` |

- 2026-12-09 04:3x: X152, X160 and the other unclaimed audit rows claimed by thread "Work through unclaimed audit rows"; 15:0x X170, X173, X183 to their own threads.

### X154 (closed 2026-12-17)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 135 | X154 Adaptive TMLE with external data, and adaptive IPTW (adversarial audit, wave 3) | fixing (thread "Audit adaptive TMLE (X154)"); audit done (`rows/X154/coverage.md`); minors (#1047) and F6 (#1063) merged; F1-F3 with X141 | X141 | close when X141 merges F1-F3 |

### X171 (closed 2026-12-16)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 152 | X171 Continuous-time longitudinal TMLE (adversarial audit, wave 5) | fixing since 2026-12-10: F6, F8, minors F1-F4 and F7 and the F7 regeneration merged in cleverly-tmle #1144 (2026-12-11); F5 implemented on `claude/x171-f5`, waits on X138 #1098; scope `rows/X171/scope.md`, handoff `rows/X171/progress.md` | X138 part A (#1098) | F5 PR after #1098 merges |

- 2026-12-10: X171 audit done (thread "Deliver audit row X171"): majors F5, F6 (plan rows/X171/fixes/F5/plan.md rev 2), F8; minors F1-F4, F7; fix-table 9t, 9u, 9v added; row status fixing.

### X166 (closed 2026-12-16)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 147 | X166 Non-TMLE auxiliaries (adversarial audit, wave 5) | fixing (thread "Audit positivity, truncation and balance (X177)", claimed 2026-12-07; findings F1-F4, F6-F9, F5 merged into X182-F4); scope `rows/X166/scope.md` | none | F1 #1158, F9, F8 (runner grid), minors PR (F2, F3, F4, F6, F7); then close |

- 2026-12-07 18:2x: X166 claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-16 15:1x: X166 closed: F1 (cleverly-tmle #1158), F9 (#1163; R0 8.15 GB to 2.45 GB), F8 (#1166, GLM density allowance on 93 cells), minors F2, F3, F4, F6, F7 (#1162), all merged 2026-12-15; fix-table 1k, 9t, 9u and 6 (X146-F9, #1084) removed; evidence moved to the audit folder.

### X143 (closed 2026-12-16)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 124 | X143 Sensitivity, balance and refutation at wide p (scaling review 2026-12-03) | in progress (thread "Cut sensitivity analysis memory (X143)", claimed 2026-12-07); part 1 merged: X175-F2 and X176-F2 fixed (cleverly-tmle #1048, plans #1442); part 2: X181-F4 balance over time at 100k, bitwise rewrite on branch `claude/x143-part2` over #1046, plan rev 7 `external-review/library-audit-2026-12-06/evidence/X143/plan-part2.md`, median-of-five gate passed; merged as cleverly-tmle #1068 (85d4d087), X181-F4 fixed; part 3: point `covariate_balance` at one table copy, merged as cleverly-tmle #1159 (284e64dd); part 4 (plug-in nu2 stack) plan rev 3 in review, `external-review/library-audit-2026-12-06/evidence/X143/plan-part4.md`, decision D4 with Eric | thread "Cut sensitivity analysis memory (X143)" | X181 thread closes fix-table row 11b; X143 next: part 4 PR (cleverly-tmle #1176); part 5 cells measured on `claude/x143-part5` (C11 passes; C12a-d pass on the increment over one refit under the amended rule, the MTP fit's own 14.2 GB ladder open under X142 as fix-table 9y); C13 open under X179-F1 |

| wave | rows |
| ---: | --- |
| S5 | X143 Sensitivity, balance and refutation | benchmark-covariate calibration about 50 copies of X, plugin nu2 stack, quantile LP, balance copies, refuter per-draw copies | first diagnostics users run |

- 2026-12-07 10:1x: X143 claimed (thread "Cut sensitivity analysis memory (X143)"); first part fixes X175-F2 and X176-F2.
- 2026-12-07 16:3x: X143 part 1 merged (cleverly-tmle #1048, plans #1442): X175-F2 and X176-F2 fixed; fix-table entry 9e (X175-F2) removed.
- 2026-12-07 17:2x: X143 part 2 merged (cleverly-tmle #1068): X181-F4 fixed, balance over time at 100k 22 s median, 0.68 GB, values bitwise.
- 2026-12-10 15:xx: X173 closed (cleverly-tmle #1121 F1-F6, #1129 F6 level-study docs; F6 inconclusive per plan 5.2 branch 3, J1/B1 straddle 0.10); evidence, F5/F6 plans, F6 study code and outputs, and scale tables moved to external-review/library-audit-2026-12-06/evidence/X143/x173/.
- 2026-12-15 23:0x: X143 part 3 merged (cleverly-tmle #1159): point `covariate_balance` at 1.06 table copies (main 3.04), values bitwise.

### X147 (closed 2026-12-16)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 128 | X147 Study API and data ingestion (adversarial audit, wave 1) | auditing C4/C5 (thread "Audit C-TMLE and DR-TMLE (X153)", claimed 2026-12-16; X145 fuzzer and cross-check running on cleverly-tmle e211f7cd); C1-C3, C6, C7 done; F1-F3 fixed (#1007, #1004); minors F4-F12 merged (#1013); F13 merged (#1069, #1147) | none | read the fuzz and cross-check lines for the study API, file findings, close |

| wave | rows |
| ---: | --- |
| 1 | X147 study API and data, X168 discrete survival, X182 catalog and label cross-check |

- 2026-12-16: X147 closed: C4/C5 read from the full X145 fuzz and support cross-check on cleverly-tmle e211f7cd (0 crashes, no refusal after learner work, no plan/fit disagreement, every `supported` label traced; no new finding). Evidence kept in `external-review/library-audit-2026-12-06/evidence/X147/`.

### X153 (closed 2026-12-16)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 134 | X153 Collaborative TMLE and DR-TMLE (adversarial audit, wave 3) | fixing (thread "Audit C-TMLE and DR-TMLE (X153)"): F1-F8 filed, coverage `rows/X153/coverage.md`; X140 evidence `rows/X140/audit-evidence-X153.md` | X153 thread | F1 fix PR, then F2/F8, then the minors PR (F3-F7)

- 2026-12-07 18:3x: X153 claimed (thread "Audit C-TMLE and DR-TMLE (X153)").

### X136 (closed 2026-12-16)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 117 | X136 Covariate-matrix copies, memory preflight and saved size on point-treatment routes at 1M rows x hundreds of features (scaling review 2026-12-03) | in progress (thread "Cut memory of parallel nuisance fits (X136)"): A1 #1022, A2 #1057, B1 #1086, B2a #1161, B3 #1172 (point memory guard), C #1174 (saved result stores the data once) merged; audit entries done; handoff `rows/X136/progress.md` | none | B4: assess the remaining copies (mediation per-fold predictions, exposure-ranking kept data, `to_frame` per tuned policy) |

| wave | rows |
| ---: | --- |
| S2 | X136 Covariate-matrix copies, memory preflight and saved size on point routes | about 3.1 copies of X plus the frame on every point fit, no preflight, `n_jobs` copies, fingerprint copies, X saved twice | every user's default path |

- 2026-12-09 23:2x: X162 closed: cleverly-tmle #1095 merged (F1, F9, F3-F8); fix-table 1g and 9k removed; 9l (X162-F2 memory) stays with X136, its scale cells in `rows/X136/X162-scale/`.
- 2026-12-10: X152 closed (cleverly-tmle #1089 F2, #1103 F1/F3/F4); fix-table 1f, 9j and 1h removed; scale cells moved to rows/X136/X152-scale.
- 2026-12-15: X150-F8 (fix-table 9b) closed: Eric 2026-12-06 chose a documented cost of a user-chosen `n_jobs`; X136 A1 #1022 and A2 #1057 merged.
- 2026-12-15: X162-F2 (9l), X163-F9 (9e), X164-F6 (9m) closed: X136 B2a #1161 merged (mediation 2.6 designs, 1M x 100 extrapolates to 7.4 GB; R0/R1 reruns in `rows/X136/X162-scale/b2a/`); Eric 2026-12-15 accepted the `n_jobs` memory of LTMLE and SDR as a documented cost (guide sentence in #1161).

### X182 (closed 2026-12-16)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 163 | X182 Catalog, support-label and docs cross-check (adversarial audit, wave 1) | fixing (this thread): F5, F7, F8, F9, X151-F12, X156-F8, X150-F6 and minors merged (cleverly-tmle #1010, #1023, #1029, #1044, #1060, #1072, #1074; F8 with study `clustered-in-sample-tmle` and row T12 in #1099) | none | F13/F14; refusal-table cross-check against X145; A7 horizons |

- 2026-12-09 20:1x: fix-table entries whose fix merged removed for the byte budget: 1e X164-F3, F1 (#1093), 1g X182-F10 (#1105).
- 2026-12-11: X182-F8 confirmed done for 0.2.11: cleverly-tmle #1099 merged 2026-12-10 (3b2c9c21) with the `clustered-in-sample-tmle` study (135 of 135 property rows pass) and row T12.

### X158 (closed 2026-12-15)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 139 | X158 Dose-response curve and MSM projections (adversarial audit, wave 2) | audit and fixing (thread "Audit dose-response curves (X158)"): C1 promises, probes p01-p11 at 4e57880a; F1 blocker fixed (cleverly-tmle #1030, merged); F2 major fixed with the integral dose-MSM targeting, `T16.dose_identity` and `T16.dose_logit` licensed "calibrated at n = 8,000" (#1122, merged); minors F3-F5 fixed (#1043, merged); A1 alarm ran and filed F6 major, fixed with the weighted fluctuation, node-Kish floor 60 and vanishing score-weight cap (#1151, merged); idle cleverly-tmle branches `claude/x158-f2-ckpt`, `claude/x158-f2-mapfix` (prune) | none | F6 merged (cleverly-tmle #1151, 14ca3dc2; fix-table 9d closed); prune the F6 run, checkpoint and results branches listed in `rows/X158/progress.md`; scale cells; findings review |

| wave | rows |
| ---: | --- |
| 2 | X158 dose-response and MSM, X159 EP learner |

- 2026-12-07 09:3x: X158 claimed (thread "Audit dose-response curves (X158)").
- 2026-12-07 10:4x: X158-F1 (blocker, T16.dose_identity label) and X158-F2 (major, continuous-dose MSM estimand) filed.
- 2026-12-07 late: X158-F6 (major, dose-curve TMLE under-covers at `supported` pairs) filed from the A1 alarm study.
- 2026-12-07 10:3x: X158 F1 fix PR cleverly-tmle #1030 opened; F2 plan Rev 2; minors F3-F5 filed.
- 2026-12-10 13:0x: X158-F2 merged (cleverly-tmle #1122, dose MSM licensed calibrated at n = 8,000); fix-table 1d (F1, #1030), 9c (F2) and 9f (F3-F5, #1043) removed.
- 2026-12-15: X158-F6 fix-table 9d removed (cleverly-tmle #1151 merged 2026-12-12); X158 findings review run, scale cells measuring.

### X148 (closed 2026-12-10)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 129 | X148 Result surfaces, summaries and saved artifacts (adversarial audit, wave 1) | fixing; F1-F11 in `rows/X148/progress.md`; #1015, #1025 merged; F11 reruns `rows/X148/fixes/F11/brief.md` | none | F11 runs, then PR; C5 |
### X168 (closed 2026-12-15)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 149 | X168 Discrete-time survival and competing risks (adversarial audit, wave 1) | all findings fixed: F1 + F3 (cleverly-tmle #1146, merged 2026-12-11), F2 (#1116), F4 (#1104), F5 (X137 #1130), F6 (#1021), F7 (#1085); handoff `rows/X168/progress.md` | none | close the row once X136, X137 and X138 stop naming its scale and probe files (close-row refuses while they do) |

- 2026-12-10 05:2x: X168-F7 merged (cleverly-tmle #1085); fix-table 9g removed.
- 2026-12-10 06:4x: X168-F4 merged (cleverly-tmle #1104); fix-table 3b removed.
- 2026-12-11 21:2x: X168-F1/F3 merged (cleverly-tmle #1146); all X168 findings fixed.

### RELEASE-0.2.11 (closed 2026-12-14)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 165 | RELEASE-0.2.11 PyPI release | published v0.2.11 | coordinating Codex session on eudaimonia | #1154 merged, 41/41 main jobs passed, both indexes and Pages verified, merge freeze lifted |

- 2026-12-14: RELEASE-0.2.11 completed. cleverly-tmle #1154 merged at 5535a74b62a626d1de2b75dcd0d9d20686870487. Main CI 49391995064 passed 41/41. Tag v0.2.11, publish run 49405731580 (TestPyPI and PyPI), GitHub release and Pages 49407122766 succeeded. Production pandas smoke test passed. Merge freeze lifted.

### X164 (closed 2026-12-12)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 145 | X164 SDR and repeated outcomes (adversarial audit, wave 4) | fixing (thread "Deliver audit row X164"): F1-F4 merged (#1093, #1101); F6 to X137; F5 major (fix 9u): study `cumulative-bound-rate` passed and is registered on cleverly-tmle `claude/x164-f5`; scope `rows/X164/scope.md` | none | merge the F5 PR, close row |

- 2026-12-09 03:4x: X164 claimed by thread "Deliver audit row X164" (re-points the claim in #1484).
- 2026-12-09 05:2x: X164-F3 (blocker) and X164-F1 (major) filed; fix cleverly-tmle #1093 (fix-table 1e). Eric chose a declared study for X164 alarm A1.

### X157 (closed 2026-12-12)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 138 | X157 Incremental and known stochastic interventions (adversarial audit, wave 3) | fixing (thread "Audit incremental interventions (X157)"); F1-F3, F10 fixed; minors #1073; F6 fixed by X137 (#1143); F7 in cleverly-tmle #1149 (CI) | none | F7 |

### X161 (closed 2026-12-11)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 142 | X161 Learned and optimal treatment rules (adversarial audit, wave 4) | fixing (thread "Deliver audit row X161"): audit at tmle 7f92b9e2 done (promises P1-P32, probes, coverage, findings review 1, R0, R1, fuzzer); findings X161-F1 (major, memory) to F5 (blocker); F2-F5 in cleverly-tmle #1091, F1 in #1094; scope `rows/X161/scope.md` | none | merge #1091 and #1094 after red main (#1088); close-out |

- 2026-12-09 05:xx: X161 fixing (thread "Deliver audit row X161"): X161-F5 blocker and F1 major in the fix table; fixes in cleverly-tmle #1091 (F2-F5) and #1094 (F1).

### X167 (closed 2026-12-11)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 148 | X167 Deep LTMLE and the torch layer (adversarial audit, wave 5) | in progress 2026-12-10, thread "Deliver audit row X167"; scope `rows/X167/scope.md` | none | probes C2-C6, then findings and coverage |

### X174 (closed 2026-12-11)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 155 | X174 Refutation: longitudinal and survival structural tests (adversarial audit, wave 5) | audit done 2026-12-10 by thread "Deliver audit row X174": no blocker or major; minors F1 (checkpoint), F2 (z label); R1 folded in (pass); scope `rows/X174/scope.md` | none | implementation phase: batched minors fix (F1, F2), then close-row |

### Fix-21 (closed 2026-12-11)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 166 | Fix-21 Continuous-time hazards fitted on the window the targets read (bug from X131 Part C P0: censoring fit read the administrative end of follow-up) | plan rev 2.1 `rows/Fix-21/plan.md`; progress `rows/Fix-21/progress.md`; code branch `claude/project-thread-u176r5` | thread "Fix continuous-time censoring fit window" | implementation, PR next |

- 2026-12-07 16:3x: Fix-21 is row order 166; Eric chose code first.

### X160 (closed 2026-12-10)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 141 | X160 Targeting curves, external scores and exposure ranking (adversarial audit, wave 3) | fixing (thread "Work through unclaimed audit rows"); F2 (#1114) and minors (#1123) merged; pass 1 reruns done (plans #1535); heap fix #1127 merged; pass 2 done (plans #1546), its standalone timing read the cache (plan Rev 4) | cache card to Eric | pass 3 reruns |
### X132 (closed 2026-12-10)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 113 | X132 Inverse-weight calibration and tested balance: binned inverse-weight identity and intervals on the balance tables, per mechanism and node; TMLE estimators only (Eric 2026-11-30); scope `rows/X132/scope.md` | Part A (`point`) merged 2026-12-04 (cleverly-tmle #998, 73047960; study `inverse-weight-calibration`, 19 gated cells pass). Parts B (`plan-B.md` rev B4, longitudinal and blip) and C (`plan-C.md` rev C4, remaining families and designs) planned and reviewed, final for implementation (Eric chose to plan them, 2026-12-04); progress and handoff `rows/X132/progress.md` | none (Eric chose separate families, 2026-12-04) | Part B merged 2026-12-05 (cleverly-tmle #1003, 7fec4e78; study `inverse-weight-calibration-longitudinal`, 106 gated cells pass); Part C families code reviewed, declared study `declared-C.md` rev 2 at tmle 7f60fe2863; next: declared run plus A and B reruns (`brief-declared-C.md`), then the families PR, law CS regeneration, designs PR (2.6)

### X173 (closed 2026-12-10)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 154 | X173 Refutation: generated-outcome tests (adversarial audit, wave 4) | fixing: F1-F6 merged (cleverly-tmle #1121); R1 plasmode and sim pass (`rows/X143/audit-evidence-X173.md`) | none | R0/R1 reassign cells (`rows/X143/x173/brief-reassign.md`), then the F6 level study, per `rows/X173/progress.md` |

- 2026-12-10 05:1x: X173 F1-F6 merged (cleverly-tmle #1121); fix-table entries 1i (X173-F5) and 9n (X173-F1) removed.

### X152 (closed 2026-12-10)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 133 | X152 Point estimand extensions (adversarial audit, wave 3) | fixing (thread "Work through unclaimed audit rows"); audit, coverage and findings review done; F2 in cleverly-tmle #1089, F1, F3, F4 in #1103 | none | merge #1089, #1103; close |

### X159 (closed 2026-12-10)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 140 | X159 Conditional effects and the EP learner (adversarial audit, wave 2) | audit (thread "Audit conditional effects and EP learner (X159)"): coverage C1-C7 with verdicts after two findings reviews; F1 blocker fixed in cleverly-tmle #1027 (merged); F2 minor in X149's #1017; F3 blocker fixed in #1040 (merged); F4 blocker, F6 major and minors fixed in #1036 (merged); F5 major (interactions memory) routed to X141; EP outcome-types study registered and label flipped (cleverly-tmle #1092, merged) | none | CatBoost scale cells |

- 2026-12-07 09:3x: X159 claimed (thread "Audit conditional effects and EP learner (X159)").
- 2026-12-07 10:5x: X159-F1 (blocker, EP label ignores outcome type) filed; fix cleverly-tmle #1027.
- 2026-12-10 08:3x: X159-F1 EP outcome-types study registered, label flipped (cleverly-tmle #1092, merged).

### X183 (closed 2026-12-10)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 164 | X183 Shipped datasets and their truths (adversarial audit, wave 4) | done: F1-F7 (six minor, one nit) fixed with X165-F8 and X168-F2 in cleverly-tmle #1116 (merged 12-10); F7 tightens the two-decision cutoffs (0.23430305, 0.32500161) and the default capped shift ATE (0.7761698); studies moved: none | none | none |

### X162 (closed 2026-12-09)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 143 | X162 Mediation (adversarial audit, wave 4) | audit done (thread "Deliver audit row X162"): C1-C7, T7, tutorial, scale; findings F1 blocker, F2 and F9 major (fix table), F3-F8 minor; reviews 1-3 done; F1, F9 and F3-F8 fixed in cleverly-tmle #1095; F2 owned by X136; progress `rows/X162/progress.md` | none | merge #1095 and this plans PR; close row |

- 2026-12-09: X162 audit (own thread): findings F1 (blocker), F2, F9 (major), F3-F8 (minor); F1 and F9 fixed on its tmle branch.

### X5 (closed 2026-12-09)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 105 | X5 Natural and interventional mediation effects | claimed 2026-11-29; roadmap X5 (Díaz et al. 2021, `medoutcon`; Hejazi et al. 2023 IPSI, `medshift`). Plan rev 9.0 `rows/X5/plan.md`; PR 1 cleverly-tmle #948 merged 2026-11-30; PR 2 (IPSI) #983 merged 2026-12-03 (475340fe), studies `mediation-incremental` and `mediation-incremental-slow-g` registered (all gated rows pass). Progress `rows/X5/progress.md` | idle; open: the R `medoutcon` and `medshift` comparator runs (local, non-blocking) and the remaining compositions in roadmap X5 | queue the comparator runs on the local RC queue when capacity is free; X132 Part C's `mediation` is unblocked |

| wave | rows |
| ---: | --- |
| 17 | 5 | X5 mediation | on R1 where it helps |

### X2 (closed 2026-12-09)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 104 | X2 Replicate-weight designs | claimed 2026-11-29; roadmap X2. Sources `rows/X2/sources.md`, `sources-local.md` (plans #979). Plan rev 6.1 `rows/X2/plan.md` (reviews `plan-review*.md`, loop ended; X129 learner policy applied): `ReplicateDesign` (BRR, Fay, JK1, JKn, bootstrap, other), linearized replicate variance by default, opt-in GLM refit (`replicate_refit_plugin`); two PRs. PR 1 code on cleverly-tmle `claude/project-thread-xe2yph` (implementation reviews `impl-review*.md`, loop ended). S1 `replicate-weight-tmle` declared (`rows/X2/s1-declaration.md`; 2 shards, about 111 CPU-h with margin; design reviews `design-review*.md`, review 6 queue as is); pilot read clean (`rows/X2/s1-pilot-reading.md`); S1 run, read and registered (`rows/X2/s1-reading.md`: 54/54 gated green, floor stays 15, 12 rows `T59`; post-run review `post-run-review.md` remediated). Progress `rows/X2/progress.md` | cloud thread "Deliver X2 roadmap row" | PR 1 merged (cleverly-tmle #951, 11-30); PR 2 merged (cleverly-tmle #979, 12-02: LTMLE, SDR, IPSI and binned-survival replicate variances; S2 `replicate-weight-ltmle` registered, rows `G67`). Python studies done; open only for the R comparators (non-blocking, local queue). Idle branches to prune: tmle `claude/project-thread-fx9gox-s2-run`, `-s2-run-ckpt`, `-s2-pilot` |

| wave | rows |
| ---: | --- |
| 18 | 5 | X2 replicate-weight designs | |

### X6 (closed 2026-12-09)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 58 | X6 Continuous-time survival and competing risks: what X91 part G left open (roadmap X6 (a) to (f)) | plan `rows/X6/plan.md`; progress `rows/X6/progress.md` (copied 2026-11-28 from plans branch `claude/project-thread-jceyf4`). Merged: C (#664), assessment (#657), A (#723), B (#725), D (#730, bootstrap, every kind experimental), jump bound (#732), bootstrap declaration (#744), band-less bootstrap speedup (#746), in-sample supported from 1,000 units (#751), bootstrap registration (#891, in-sample record 12/12 gated rows pass; harness `account_failures` fix and recount), bootstrap lesson (#897), cross-fitted bootstrap record (#966, reported), E1 and E2 continuous-time longitudinal TMLE with its study (#863, #871, #872; the one lost E2 fit accepted by exception, Eric 11-26). F `concrete` phase (#967; item 64 record, all three gated readings pass). Open: (a2) corrected first-quartile interval, plan `rows/X6/plan-a2.md` rev 7; declared run done 12-03 (f3b7e3cd): no-ship (no first-quartile gain over shipped), all gates pass; no-ship applied and record registered, PR A2 #987 merged 12-03 | cloud thread "Continue X6 part (a2)" (h3vi15); earlier "Add continuous-time survival and competing risks"; bootstrap registration: cloud thread "Register X6 bootstrap results" | none for (a2) until a derived candidate exists; idle branches claude/x6-a2-run, -pilot, -shard-1..4 go to hygiene |

| wave | rows |
| ---: | --- |
| 7 | 2 | X6 continuous-time survival and competing risks | row 58, what X91 part G (merged #636) left open: the early-time SE finding, one-cause and >2-cause studies, result methods (curve, ratio, RMST), bootstrap, time-varying treatment, `concrete` comparator |

### X178 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 159 | X178 Diagnostics core (adversarial audit, wave 2) | fixing: audit done 2026-12-07 against main 4e57880a (findings review clean after one repeat); majors X178-F1, F2, F3 in the fix table; minors F4 to F7 for one batch PR; evidence `rows/X143/audit-evidence-X178.md` | thread "Audit diagnostics core (X178)" (h6som5) | fix plans for F1 to F3, then the code PR |
| 159 | X178 Diagnostics core (adversarial audit, wave 2) | claimed 2026-12-07 by thread "Audit diagnostics core (X178)"; audit against cleverly-tmle main 4e57880a; promises.md in progress | thread "Audit diagnostics core (X178)" (h6som5) | promises.md (C1), probes, findings, coverage.md |

- 2026-12-07 09:3x: X178 claimed by thread "Audit diagnostics core (X178)" (h6som5); pinned cleverly-tmle main 4e57880a.
- 2026-12-07 10:4x: X178 audit phase done: 7 findings (F1 to F3 major, in the fix table; F4 to F7 minor), findings review clean after one repeat; status fixing.

- Fix table at close: 12 X178-F1 (cache keys), 12b X178-F3 (score units), 12c X178-F2 (DR-TMLE E-value refit), all merged in cleverly-tmle #1041; F4 to F7 in the same PR.
### X177 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 158 | X177 Positivity, truncation and balance (adversarial audit, wave 2) | fixing (thread "Audit positivity, truncation and balance (X177)"); findings X177-F1 to F6 (F4 major, merged as cleverly-tmle #1046; the rest minor); scale evidence in `rows/X143/audit-evidence-X177.md` | none | merge the minors PR cleverly-tmle #1037 (F1, F2, F3, F5, F6), then close |

- 2026-12-07 09:3x: X177 claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07 10:2x: X177 audit phase done (findings review 1, remediation); F4 major joins the fix table (11c); minors F1, F2, F3, F5, F6.
### X156 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 137 | X156 Continuous modified treatment policies and densities (adversarial audit, wave 2) | audit done (thread "Audit learners, then shift policies (X156)"): C1-C7 at 4e57880a, findings review 1; F1 major (fixed in cleverly-tmle #1034 with F2-F4 and X157-F1), F6 major (X150), F8 blocker (X182), F7 minor (X182, X147), F5 nit; scale evidence to X142 | none | merge #1034; close the row when it merges |

### X175 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 156 | X175 Omitted-variable sensitivity and simulated confounding (adversarial audit, wave 2) | done 2026-12-07: findings F1 (major, fixed #1028), F2 (blocker, X143 owns the fix), F3 and F4 (fixed #1032); coverage C1 to C7 and T11 pass otherwise; scale evidence `rows/X143/audit-evidence-X175.md` | none | closed |

- 2026-12-07 09:3x: X175 claimed by thread "Audit omitted-variable sensitivity (X175)"; audit started.
### X94 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 43 | X94 part D: opt-in improved Deep LTMLE joint fit (full-path targets, seed ensemble, stacked initial) and study S-d `deep-ltmle-stack` | Resumed 2026-12-06. S-d primary DONE and read: registers with a conservative SE (risk_always) and a 0.22 SD learner-remainder bias limit on ate_t5 (`rows/X94/sd-primary-reading.md`); artifacts on cleverly-tmle `claude/project-thread-icanou` 04b9844fd6 | cloud thread "Fix joint learner interval width" | registration built on `claude/project-thread-icanou` (owners, page, G68), under review; then the cleverly-tmle PR. Handoff `rows/X94/progress.md` |
### X150 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 131 | X150 Point TMLE: core targets and targeting options (adversarial audit, wave 1) | fixing ("Audit point TMLE core targets"); F1-F4, F7 fixed (cleverly-tmle #1019, 12-07); X156-F6 fixed (#1042, 12-07); F5 X151's study; F8 major (fix table, X136); C6 done | X182 (F6) | close when X182's F6 merges |
### X172 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 153 | X172 Refutation: row-set and noise tests (adversarial audit, wave 1) | audit non-scale done, review 1 clean; F1, F2 major, F3-F9 minor | X145 (scale only) | fix F2, F1; scale cells after X145; minors PR |
### X163 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 144 | X163 LTMLE: end of study, regimes, MSMs and panel ingestion (adversarial audit, wave 1) | fixing (thread "Audit LTMLE regimes, MSMs and panels"); findings X163-F1 to F10; F1 (cleverly-tmle #1014), F4 with F6 and F7 (#1009), F2 and F5 (#1020) merged; F3 to X149; F8 fix on code branch claude/x163-f8 (reviewed; PR after X150's #1042); scale C6 read ([evidence](rows/X137/audit-evidence-X163.md)): L0 and CatBoost time pass, F9 (memory, X137/X136) and F10 (default unusable, X138) filed | none | open and merge the F8 PR, then close the row (F9, F10 stay with their scaling owners) |
### X149 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 130 | X149 Inference plumbing (adversarial audit, wave 1) | fixes merged (thread "Audit inference plumbing"): F1 (cleverly-tmle #1005); F2-F4, X163-F3, X159-F2 (#1017); C6 scale passed | X145 fuzzer, cross-check | C4 fuzzer and C5 cross-check readings |
### X155 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 136 | X155 Riesz-representer TMLE, point and longitudinal (adversarial audit, wave 3) | fixing (thread "Audit Riesz-representer TMLE (X155)"): audit done, findings review 1; F1, F4, F5 merged (cleverly-tmle #1035, #1050, #1051), F3 minor merged (#1052); F2 major in #1054, F6 minor in #1055; F7 minor (time) for Eric | none | merge #1054 and #1055; then close the row |

- 2026-12-07 10:xx: X155 claimed (thread "Audit Riesz-representer TMLE (X155)"); X155-F1 (blocker: longitudinal riesz_tmle OOM, planned_fits misses R-D4) filed and fixed on a branch.
### X181 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 162 | X181 Plots: diagnostic displays (adversarial audit, wave 2) | fixing (thread "Audit diagnostic plots (X181)"); audit filed, findings review clean: F1-F3, F5 minor (minors PR cleverly-tmle #1033), F4 major to X143 | none | merge #1033 on green CI, then close-row |
### X176 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 157 | X176 Sensitivity bounds (adversarial audit, wave 2) | fixing (thread "Audit sensitivity bounds (X176)"); F1-F11 filed, `rows/X176/progress.md` | X176 thread | merge #1039, #1061, #1065; close |

- 2026-12-07 09:3x: X176 claimed (thread "Audit sensitivity bounds (X176)").
- 2026-12-07 11:xx: X176 findings filed (F1 blocker, F2-F4 major, F5-F10 minor); fix-table entries X176-F1 to F4; status fixing.

### X180 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 161 | X180 Plots: result displays (adversarial audit, wave 2) | fixing (thread "Audit result plots (X180)"); audit done, findings review 1 clean; X180-F1 to F6 minor, F7 nit, all in the minors PR cleverly-tmle #1031 | none | merge #1031 on green CI, close the row |

- 2026-12-07 09:3x: X180 claimed (thread "Audit result plots (X180)").

### X146 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 127 | X146 Learners, cross-fitting and the user-learner contract (adversarial audit, wave 1) | DONE (fixes #1006, #1008, #1018; F7 via #1015; C4, C5 pass) | none | none |

| wave | rows |
| ---: | --- |
| 1 | X146 learners, X147 study API and data, X148 results and saved artifacts, X149 inference, X150 point TMLE, X163 LTMLE, X168 discrete survival, X172 refutation (row-set and noise), X182 catalog and label cross-check |

### X145 (closed 2026-12-07)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 126 | X145 Audit harness, composition fuzzer and support cross-check (adversarial audit, wave 0) | tools merged (#1387, #1389); fuzz run done, observations routed; `rows/X145/progress.md` | none | merge fuzzer hardening; close |

| wave | rows |
| ---: | --- |
| 0 | X145 harness, composition fuzzer, support cross-check |

### X130 (closed 2026-12-04)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 111 | X130 Learner-assessment tools: let users judge their chosen nuisance learners on their own data or a semi-synthetic copy (faithful plasmode, a subsampling SE check against the influence-curve SE, prediction drift across subsample sizes (no fitted rate), overfit gap, outcome, density and ratio calibration, learner sensitivity, one summary call); scope in `guide/x129-assessment.md` section 4 | plan rev 7.1 (`guide/learner-assessment/plan.md`: Part A point, Part B continuous dose, observation processes and clusters, Part C longitudinal, Part D the remaining result families and `mediation`; one PR each); sources read first-hand (`sources.md`), local reads in `sources-local.md`; review 7 says implement, its minor and nits remediated (`plan-review*.md`) | thread "Continue X130 after part A" | Part A done (#950, #963, #964, #965). User docs #972 on green CI. Part A3 and Part B plan revisions drafting (`plan-A3.md`, `plan-B.md`), then their reviews; C and D after. Handoff notes in `rows/X130/progress.md` |

- 2026-11-29 23:4x: X130 (learner-assessment tools) opened as row 111 from the X129 decision; scope is X129's assessment, section 4.
- 2026-11-29 23:5x: X130 claimed by thread "Build learner-assessment tools for users"; plan rev 1 written (four parts; subsampling replaces the refit bootstrap for the SE check).
- 2026-11-30 00:2x: X130 plan rev 2 remediates Opus plan review 1.
- 2026-11-30 00:3x: X130 plan rev 3 remediates Opus plan review 2.
- 2026-11-30 00:5x: X130 plan rev 4 remediates Opus plan review 3.
- 2026-11-30 01:0x: X130 plan rev 5 remediates Opus plan review 4.
- 2026-11-30 01:3x: X130 plan rev 6 remediates Opus plan review 5.
- 2026-12-01 02:4x: X130 Part A registered (cleverly-tmle #964, evidence page learner-assessment-point); toctree fix #965.

### X135 (closed 2026-12-03)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 116 | X135 Pending R comparator runs of registered records (Eric 2026-12-02: keep the local queue moving): (1) `adaptive-iptw` `drtmle`, nothing to run (registered in `adaptive-iptw-pairing`; the pending label is Fix-7 part E's pointer); (2) `mtp-pricing-censored` `lmtp`; (3) `longitudinal-incremental` `npcausal`; (4) `mediation-static` `medoutcon`. Each runs reference-only on the local queue and never blocks a row | (1) needs no run; (2) `lmtp` 12/12 G1 rows (2.3e-9), (3) `npcausal` 20/20 G1 rows (1.9e-14), (4) `medoutcon` 12/12 paired rows with the declared S iie reference-coverage exception: all three registered on cleverly-tmle `claude/project-thread-nybilo`, PR #993 (implementation review and CI running) | cloud thread "Prepare pending R comparator runs" | merge #993, then close the row |

- 2026-12-03 01:xx: X135 opened (thread "Prepare pending R comparator runs", coordinator brief after Eric's 2026-12-02 21:58Z ask to keep the local queue moving) for the pending R comparator runs of registered records; `adaptive-iptw`'s `drtmle` already ran in `adaptive-iptw-pairing`, nothing to queue.

### X139 (closed 2026-12-03)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 120 | X139 Cox hazard learner and continuous-time survival engines at 1M rows (scaling review 2026-12-03) | thread cmsg_01SGEzGjUnRawkmyRzYxJfL9FnsDQdXCWiidXRzGU7PBYv (2026-12-03); plan rev 2.2 `rows/X139/plan.md` (PR A Cox gemm + guard + threads, PR B longitudinal blocks); PR A implemented and impl-reviewed on branch, 5.1 equivalence run pending | none | 5.1 + K1-K6, then open PR A |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| S1 | X139 Cox hazard learner and continuous-time survival engines | O(n q^2) non-BLAS Cox Hessian (exact gemm form prototyped 36-140x), stale memory guard refusing fits about 100x early, serial nuisance fits, quadratic walk time, unchunked continuous-time longitudinal TMLE | blocker with a cheap exact fix; false refusals already hit n 5k-20k |

### X7 (closed 2026-12-03)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 106 | X7 Two-phase and outcome-dependent sampling | claimed 2026-11-29; roadmap X7 (two-phase correction of Hejazi et al. 2021 and `txshift`; case-control weighting under known prevalence, van der Laan 2008); progress `rows/X7/progress.md`; cleverly-tmle branch `claude/project-thread-w0dhq8`; plan rev 6.3 `rows/X7/plan.md`, plan done (reviews `plan-review.md`: 3 blockers, 8 majors; `plan-review-2.md`: 2 blockers, 2 majors; `plan-review-3.md`: 2 majors; `plan-review-4.md`: 2 majors; `plan-review-5.md`: minors only, implement; all adopted); sources `rows/X7/sources.md` (plans #976) (Part A two-phase augmented TMLE, Part B case-control with known prevalence; studies `two-phase-tmle`, `case-control-known-prevalence`, `txshift` comparator later). Delivered: cleverly-tmle #952 merged 2026-11-30 (cccc14bb); S1 `two-phase-tmle` and S2 `case-control-known-prevalence` registered | cloud thread "Deliver X7 roadmap row" | S3, the R `txshift` comparator: design `rows/X7/S3-txshift-design.md` (pairs on the gated record's own shift draws, reference-only), reviewed and queued as Study queue item 67 on cleverly-tmle `claude/project-thread-id4q1z-x7` @ d444f8ce; when it reports, register (pending to reference, PR) and `close-row X7` |

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 67 | X7 study S3 / `txshift` comparator of `two-phase-tmle` (R, reference-only) | cleverly-tmle `claude/project-thread-id4q1z-x7` @ d444f8ce | `rows/X7/S3-txshift-brief.md`: stage 1 (plain smoke and three mutation smokes, `--reference-prefix 20`), then stage 2 `tests/canonical/two_phase_tmle/regenerate.py --reference-only --jobs $J --reference-jobs $J --output <new dir> --cache <dir>` | under 1 local CPU-h plus the image build; stop above 5 | `rows/X7/S3-txshift-design-review.md` (review 1: 1 blocker, 2 majors, fixed; re-review: run) | queued 2026-12-02; pending (not blocking). The X7 S3 thread ("Prepare X91 lmtp comparator run") reads and registers |

- 2026-11-29 04:1x: X7 claimed by cloud thread "Deliver X7 roadmap row" (row 106); source audit next.
- 2026-11-29 04:5x: X7 plan rev 1 written; published sources requested from the local research thread; plan review waits for them.
- 2026-11-29 05:0x: X7 sources read locally (plans #976); plan rev 2 folds them in; plan review next.
- 2026-11-29 05:4x: X7 plan review 1 (3 blockers, 8 majors) adopted as plan rev 3; repeat review next.
- 2026-11-29 06:0x: X7 plan review 2 (2 blockers, 2 majors) adopted as plan rev 4; repeat review next.
- 2026-11-29 05:0x: X7 plan review 3 (2 majors, 5 minors) adopted as plan rev 5; narrow repeat review next.
- 2026-11-29 05:1x: X7 plan review 4 (2 majors: case-control score kept, case-control retarget) adopted as plan rev 6; narrow repeat review next.
- 2026-11-29 17:3x: X7 plan review 5 (minors only, implement) adopted as plan rev 6.1; implementation next.
- 2026-11-29 22:0x: X7 implemented on cleverly-tmle `claude/project-thread-w0dhq8` (implementation reviews 1-3, majors fixed, review 3 accept); S1 and S2 declared; study design review next.
- 2026-11-29 23:1x: X7 study design reviews 1 (1 blocker) and 2 (run pilots) done; S1 and S2 pilots briefed for four cloud runners.
- 2026-11-30 01:4x: X7 pilots read (R = 3,600); tilt step-cap bug fixed, support rows unpinned per the nuisance policy; design reviews 3 and 4 done; case-cohort re-pilot briefed.
- 2026-11-30 02:0x: X7 case-cohort re-pilot done (R stays 3,600); design review 5: run; declared runs briefed for one cloud runner.

### X91 (closed 2026-12-03)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 40 | X91 survival targets on as many shipped estimators as possible | parts A (#580), B (#597), C (#586), D (#585, stall fix #626), F (#618) and G (#636, plans #586) merged; E refused (no EIF in any source); AdaptiveIPTW survival and SNFTM dropped (Eric 2026-11-07). Plan rev 2.3: `X91-plan.md`. Delivered: Eric 2026-11-18 moved X91 to roadmap-delivered (cleverly-tmle #696) | cloud thread "Prepare X91 lmtp comparator run"; local queue item 66 | the R `lmtp` comparator (declared and design-reviewed on cleverly-tmle `claude/project-thread-id4q1z` @ 259ef1f6, brief `X91-A-lmtp-brief.md`): run item 66, then register it (move `pending_reference` to `reference`, PR) and `close-row X91` |

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 66 | X91 part A / `lmtp` comparator of the eliminated-competing-events study (R, reference-only) | cleverly-tmle `claude/project-thread-id4q1z` @ 259ef1f6 | `X91-A-lmtp-brief.md`: stage 1 (plain smoke and two mutation smokes, `--reference-prefix 4`), then stage 2 `regenerate.py --reference-only --jobs $J --reference-jobs $J --output <new dir> --cache <dir>` | about 13 local CPU-h (first attempt: 255 samples in 10 min on 7 workers); stop above 50 | `X91-A-lmtp-design-review.md` (review 1 fix first, remediated; review 2 clean) | queued 2026-12-02; first stage 2 attempt stopped at replicate 282 on a ratio-screen false alarm, fixed in 259ef1f6, smokes and stage 2 rerun; pending (not blocking). The X91 thread reads and registers |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 5 | 2 | X91 survival targets across the estimators | delivered (Eric 2026-11-18: moves to roadmap-delivered); only the R `lmtp` comparator run is pending (row 40), queued behind the fix and X106 studies |

- 2026-11-18 00:2x: X91 delivered (Eric 00:15Z): it and X58 move to roadmap-delivered in a cleverly-tmle PR; row 40 stays open for the R `lmtp` comparator run, queued behind the fix and X106 studies. X70 closed with the close-row citation fix (weekly hygiene thread).

### X99 (closed 2026-12-02)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 108 | X99 History-dependent treatment effects by targeted estimation: (a) a targeted estimator of the blip at node $t$ as a projection on declared history features, (b) its interval and registered study | claimed 2026-11-29; roadmap X99, tier 5, rank 19b. Sources `rows/X99/sources.md` (cloud: Vansteelandt and Joffe 2014, Lewis and Syrgkanis 2021) and `rows/X99/sources-local.md` (plans #1055: the reduction of van der Laan, Petersen and Joffe 2005 and the TMLE of Petersen et al. 2014; the join is the row's own derivation). Plan rev 6.6 `rows/X99/plan.md` (rev 6.6: one size rule moves Q-cf and V-cf to n = 16,000, about 206 CPU-h to run; rev 6.5 folds in the declared study: N-sl on the study Super Learner with CatBoost at 5 folds, P-is reporting, V-cf at n = 16,000, about 198 CPU-h to run; rev 6.4 records PR 3's laws, horizons and the stage-B zero rule; rev 6.3 records PR 2's test layout and window numbers; rev 6.2, 2026-11-30: learned cell N-dl on the default library, no learner-keyed row, per X129), plan done (reviews `plan-review.md` 5 majors, `plan-review-2.md` 4, `plan-review-3.md` 4, `plan-review-4.md` 1, `plan-review-5.md` 1, no blockers, all adopted; `plan-review-6.md` minors only, implement): `BlipProjection`, the shipped pooled MSM pass on a node-$t$ sub-panel per declared node, identity link with the same basis and weight in both cells, plus a pre-node targeting stage for censoring before $t$; four PRs; study `blip-projection` (R = 4,400 per calibration cell with a fixed extended-pilot path and a delta-method stop; about 228 CPU-h, budget 285, cloud). Progress `rows/X99/progress.md` | cloud thread "Deliver X99 history-dependent effects" | Handoff state in `rows/X99/handoff.md`. Estimator PRs 1-3 done on cleverly-tmle `claude/project-thread-dg0dco` @ 0956b2b2; study `blip-projection` run and registered on `claude/x99-study-wt` @ c68c67e1 (all gates pass, 0 failed fits); PR stage (merge into the estimator branch, docs review, PRs) waits for Eric's 2026-11-30 pause to lift |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 19b | 5 | X99 history-dependent treatment effects by targeted estimation | Eric 2026-11-14; a first-hand source read (local research thread) comes first |

- 2026-11-14 05:2x: X99 reserved (Eric): history-dependent treatment effects by targeted estimation, the TMLE counterpart of what `StructuralNestedMean` reports; roadmap item in cleverly-tmle #647; source audit first.
- 2026-11-29 18:5x: X99 claimed by cloud thread "Deliver X99 history-dependent effects" (row 108); source audit first.
- 2026-11-29 19:4x: X99 local readings merged (plans #1055); plan rev 1 written; plan review next.
- 2026-11-29 20:xx: X99 plan review 1 (amend: 0 blockers, 5 majors) remediated as plan rev 2; narrow review 2 next.
- 2026-11-29 20:3x: X99 plan review 2 (amend: 0 blockers, 4 majors on study controls and laws) remediated as plan rev 3; narrow review 3 next.
- 2026-11-29 21:xx: X99 plan review 3 (amend: 0 blockers, 4 majors on sizing, the red-cell reading and a clip) remediated as plan rev 4; narrow review 4 next.
- 2026-11-29 21:xx: X99 plan review 4 (amend: 0 blockers, 1 major, the pilot path's dispersion stop) remediated as plan rev 5; narrow review 5 next.
- 2026-11-29 22:xx: X99 plan review 5 (amend: 0 blockers, 1 major, the pilot stop's bound) remediated as plan rev 6 (R fixed at 4,400, delta-method stop simulated end to end); narrow review 6 next.
- 2026-11-29 21:2x: X99 plan review 6 (minors only, implement) folded in as plan rev 6.1; plan done, implementation of PR 1 next.
- 2026-11-29 22:4x: X99 PR 1 code (BlipProjection core) pushed to cleverly-tmle `claude/project-thread-dg0dco` @ 59028907; implementation review next.
- 2026-11-29 23:4x: X99 PR 1 implementation review 1 (1 blocker, 1 major, both doc wording) remediated on cleverly-tmle `claude/project-thread-dg0dco` @ c33825b5; narrow re-review next.
- 2026-11-29 23:5x: X99 re-review 1b (1 major, doc wording) remediated @ 38180c13; PR 1 review closed; PR 2 (pre-node stage) started.
- 2026-11-30 01:1x: X99 plan rev 6.2 for the X129 nuisance policy: learned cell N-sl (bespoke Super Learner, spline member, computed bound) becomes N-dl (default library); `G66.learned` dropped; in-sample rows read the shared Donsker gate; N-dl and ladder repriced by the PR 4 smoke.
- 2026-11-30 06:xx: X99 PR 2 (pre-node targeting) code pushed; main merged (blip verdict renumbered to part (aw), since main took (av)); implementation review 2 next.
- 2026-11-30 12:3x: X99 re-review 2b: merge (3 nits); PR 2 review closed; PR 3 started.
- 2026-11-30 1x:xx: X99 PR 3 (survival, competing, repeated, eliminate=, horizons) built; review 3 found a stage-B bug on survival outcomes at t ≥ 3 (fixed @ f103e0ec with law El3); plan rev 6.4; PR 4a started in parallel.
- 2026-11-30 15:xx: X99 study declared (PR 4a/4b on `claude/x99-study-wt`); default library priced at about 2,450 CPU-h, so Eric chose the study Super Learner at 5 folds (about 284 CPU-h); study design review: fix first.

### R1 (closed 2026-12-02)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 103 | R1 Nested Riesz engine and initial catalog | claimed 2026-11-29. Sources `rows/R1/sources.md`. Plan rev 9 `rows/R1/plan.md` (reviews 1-5 and study design review adopted): `method="riesz_tmle"` with analytic, direct and provided representers; studies `riesz-point`, `riesz-direct`, `riesz-regimen`, `riesz-weak-overlap` (about 107 CPU-h budgeted plus 21 contingency, cloud). Progress `rows/R1/progress.md` | cloud thread "Deliver R1 roadmap row" | C1-C6 implemented and reviewed; all four studies design-reviewed (queue); all four studies green and registered; pause lifted 12-02; main merged into the code branch; regimen support key fixed (RZ04, RZ05); PR next; steps in progress.md |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 16 | 4 | R1 nested Riesz engine | R2 targets follow one by one |

- 2026-11-29 04:1x: R1 claimed by cloud thread "Deliver R1 roadmap row" as row 103; source audit first.
- 2026-11-29 04:3x: R1 source audit (`rows/R1/sources.md`): arXiv:2604.21721 has a v2 (2026-11-18) that the plan follows; 11 paper/code discrepancies recorded; Econometrica locator check sent to the local research thread.
- 2026-11-29 05:xx: R1 plan rev 1 (`rows/R1/plan.md`); plan review next.
- 2026-11-29 05:3x: R1 plan review 1 (amend then implement: 1 blocker, the default dictionary did not span the outcome class; 4 majors) remediated as plan rev 2; repeat review next.
- 2026-11-29 06:3x: R1 plan review 2 (amend: 2 blockers, the rate gate could not separate its control and the flexible outcome learner was not consistent; 2 majors) remediated as plan rev 3; repeat review next.
- 2026-11-29 18:xx: R1 plan review 3 (amend: 0 blockers, 1 major, 3 minor) remediated as plan rev 4; repeat review next.
- 2026-11-29 18:4x: R1 plan review 4 (amend: 0 blockers, 1 major, 2 minor) remediated as plan rev 5; verification says implement. Implementation starts.
- 2026-11-30 01:4x: R1 plan rev 6 (X129 learner policy on support text; budget unchanged); C1, C2 implemented, C3 running.
- 2026-11-30 06:xx: R1 C1-C5 implemented; implementation reviews 1-4 (1 blocker, 4 majors, all fixed); freeze-1 study drafts written, pilots running in the cloud session.
- 2026-11-30 11:xx: R1 C6 done; freeze-1 pilots found no defect; plan rev 8 (control-variate SE-ratio leg, R1-only, awaiting Eric); study design review running.

### X94 (closed 2026-12-02)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 43 | X94 PyTorch training core in the optional extra `cleverly[torch]` and the Deep LTMLE joint learner; no nuisance learner (Eric 11-30) | claimed 2026-11-29. Plan rev 3.7 `rows/X94/plan.md`. (a) core delivered (#927; #934 dropped the MLPs). (b) dropped. K1 merged (#943), K2 merged (#953). C (`LTMLE(joint_learner=TDTransformer())`, hooks, joint-site keeping) built and reviewed (newest on cleverly-tmle `claude/project-thread-uaoq5d`; pilot code on `claude/x94-c`); S-c pilot done (verdict extend; J's plug-in SE ratio 1.08 to 1.16, failing); S-c `deep-ltmle-crossfit` re-costed to about 344 CPU-h (`design-review-sc.md`), Eric sizes the run after the pilot. Roadmap X94, tier 5, rank 19c | cloud thread "Deliver X94 PyTorch learners" | paused by Eric (11-30): register S-c (J conservative, K calibrated; `rows/X94/sc-diagnosis.md`) and open PR C; register S-c; PR C. Handoff state in `rows/X94/progress.md` |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 19c | 5 | X94 PyTorch nuisance learners (`cleverly[torch]`) | Eric 2026-11-23 asked for a roadmap tier; roadmap item X94 added at tier 5, after X99 |

- 2026-11-29 04:1x: X94 claimed by cloud thread "Deliver X94 PyTorch learners"; source audit and plan next.
- 2026-11-29 04:3x: X94 plan rev 1 (three PRs, three cloud studies); plan review next.
- 2026-11-29 05:xx: X94 plan review 1 (amend then implement: control laws could not fail, S-c positivity); plan rev 2 adopts every finding; repeat review next.
- 2026-11-29 05:3x: X94 plan reviews 2 (0 blockers, 2 majors) and 3 (implement); plan rev 2.2; PR A code and docs written, implementation review next.
- 2026-11-29 23:3x: X129: Eric chose Path B with B2 (no learner certificates; Donsker gate on every in-sample fit; tools row next). X94's S-a and S-b runs stop.

### P1 (closed 2026-12-02)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 61 | P1 EP learner compositions: the compositions the shipped refusals name, and the EP rule interval with a declared sieve or learner | PR 1 (#701), PR 2 (#738), PR 3 (#757) and PR 4a (#773: refusals recoded, F42, P1 leaves the roadmap) merged; `learned-rule-ep-declared` registered (#753). Open: PR 4b, the `ep-hte3` comparison artifact, declared on cleverly-tmle `claude/p1-pr4b` (2d5b4b49; R = 100 per cell, 20 for M1 and M2) | cloud thread "Extend EP learner compositions" | stage 2 run of `rows/P1/runner-brief-hte3.md` (queue item 65), then PR 4b and close-row |

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 65 | P1 PR 4b / `ep-hte3` comparison | `claude/p1-pr4b` @ 2d5b4b49 | `rows/P1/runner-brief-hte3.md` stage 2 | about 40 CPU-h uncontended (smoke projected 73 when oversubscribed) | `rows/P1/design-review-hte3.md` | run complete 2026-12-01 15:20Z (6,414 s wall, 14 jobs, 24.9 CPU-h), driver exit 0, no lost replicate, all 14 gated cells non-inferior, similar and `emulation_agrees`; results 11f8992c4 pushed to `claude/p1-pr4b` (83 tests pass, 3 skip because the comparison has run). The P1 thread reads and registers. Image removed per the brief; `/tmp/hte3-run-1` and `/tmp/hte3-smoke` (WSL) kept until it has read them |

- 2026-11-14 06:xx: P1 plan rev 2.1 final after three reviews; F42 reserved (cloud p7j75p): "EP learner theory", the theory-blocked EP claims (EP curve interval, CV sieve size, greedy final learner) and the repeated-row reporting owner, moved there in P1 PR 4.
- 2026-11-14 10:3x: P1 PR 1 implemented and reviewed (impl review merge after fixes, re-review merge; design review queue after fixes, review 2 queue after pilots); projection-compositions pilot queued locally (queue 59); F42 re-applied to the IDs line after a concurrent merge reset it.
- 2026-11-14 16:xx: P1 projection-compositions pilot done (cloud runner, cf8219fc): computed R 20,400; diagnosis found no defect (finite-sample, shared composite construction); declared at R 20,400 (07943c57) and queued locally (queue 60, about 170 CPU-h).
- 2026-11-18 11:5x: P1 PR 1 merged as cleverly-tmle #701 (main a8a1162b) after implementation review of the registration and three main merges (each result-neutral at seed 0 across all 13 groups); `projection-compositions` registered (queue items 59, 60 done and archived); `learned-rule-ep-declared` declared, waits for Fix-3's interval-default PR.
- 2026-11-18 21:xx: P1 learned-rule-ep-declared unblocked (Fix-3 PR 3 on main); design review 3 fixes applied (fe674c96); pilot queued as item 61.

### X129 (closed 2026-12-02)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 110 | X129 Nuisance-learner policy: labels and studies stop certifying nuisance learners; users judge theirs with library tools (Eric 11-29) | closed 2026-11-30: PR 1 (#933, #938), PR 2 (#941), PR 3 (#954), PR 4 (#958, follow-up #959). Status `guide/x129-plan.md` section "Status and handoff" | thread "Assess dropping nuisance-learner support studies" | none |

- 2026-11-29 23:4x: X129 (nuisance-learner support policy) opened as row 110 for Eric's assessment request; assessment `guide/x129-assessment.md` awaits his decision.
- 2026-11-30 00:xx: X129 plan rev 5 after four Opus reviews; PR 1 implementation next.

### Fix-18 (closed 2026-12-02)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 75 | Fix-18 Scale-policy standard error on the classifier ratio route: on longitudinal MTP fits (LTMLE and SDR) the SE of scale policies runs about 5% low against the density route on the same draws, while shift policies read 1.02 to 1.03 (found by Fix-9's pilot reading) | plan rev 3 (`rows/Fix-18/plan.md`, review `plan-review.md`); Stages 1a, 1b and 2 done. Stage 3 (n = 8,000, R = 400) read (plans #870 merged): the fitted curve stays at 0.80 / 0.81 of the EIF variance at n = 2,000 / 8,000 while the estimate is unbiased (SE ratio 0.894, coverage 0.928 at 8,000), so the shortfall does not shrink with n; remedy branch, Stage 4 plan (`rows/Fix-18/progress.md`, 2026-11-28) | cloud thread for the Stage 3 reading | Stage 4 remedy arms per `rows/Fix-18/progress.md`, then the fix PR |

- 2026-11-18 00:2x: Fix-18 opened from Fix-9's pilot reading (coordinator, after Eric lifted the usage pause): the classifier-route SE for scale policies runs about 5% low on longitudinal MTP fits; pre-existing, low priority.
- 2026-11-26 20:3x: Fix-18 claimed by cloud thread "Review over-time example notebooks" (after X118 and X119 closed; first unblocked, unclaimed row past the docs tier); planning.

### X134 (closed 2026-11-30)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 115 | X134 Docs for the nuisance-learner policy (Eric 2026-11-30) | claimed; docs-only, `rows/X134/scope.md`; cleverly-tmle #956 open (reviewed, no blockers or majors); state in `rows/X134/progress.md` | thread "Rewrite docs for nuisance policy" | merge #956 on green, close row; drop the verdict-exception sentence after X129 PR 4 |

### X11 (b2)(1) (closed 2026-11-30)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 63 | X11 (b2)(1), the value of learned rules at more than two nodes (`LTMLE(regimens=LearnedRegimen())` at K nodes; studies `learned-regimen-ltmle-three-node` and `learned-regimen-ltmle-three-node-adaptive`, support row G66) | done 2026-11-30: cleverly-tmle #947 merged (main d298e201). Plan rev 10 `rows/X11/plan-b2.md` (plans #1098, #1147). Both studies passed every declared verdict; the adaptive study (every nuisance a data-adaptive sieve) reads calibration SE ratio 0.966 (99% 0.947 to 0.986), coverage 0.946, and joins G66's evidence with its limits as information | none | none |

- 2026-11-30 19:3x: X11 (b2)(1) done: cleverly-tmle #947 merged (main d298e201) with `learned-regimen-ltmle-three-node` and its adaptive arm `learned-regimen-ltmle-three-node-adaptive` registered on G66. Row 63 archived on its own; `rows/X11/` stays for row 63b.

### X81 (closed 2026-11-30)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 100 | X81 AdaptiveIPTW follow-ups | claimed 2026-11-29; roadmap X81 (a) to (d) and the fold-mechanism cache. Plan rev 5.3 `rows/X81/plan.md`, plan review done (five PRs: cache, (b), (a), (c), (d); studies `adaptive-iptw-repeats`, sized by `per_arm_replicates` over 7 cells from a two-stage sizing input of 4,000 (+20,000 if needed, rev 5.3) fresh paired frames, expected R about 16,000, about 68 CPU-h total at planning, ceiling 212, four cloud runners and `adaptive-iptw-regime-missing-crossfit` (1 CPU-h), cloud); reviews 1 to 5 (`plan-review.md`, `-2.md` to `-5.md`) all adopted, review 5 implement; WP302 read first-hand (`sources.md`, plans #934); Eric decided Q1 (2026-11-29): (c) and (d) ship with unit tests, no study | cloud thread "Plan rank 15 rows X81, X80, X75" | PRs 1, 2, 5 merged (cleverly-tmle #893, #902, #910). PR 3 (a) on `claude/x81-pr3`: code and declared study pushed; sizing stage 2 raised to 20,000 frames (plan rev 5.3) and under review; then sizing on cloud runners. Then PR 4 (c), cleanup, close-row |

- 2026-11-29 00:1x: feature rank 15 claimed: rows 100 (X81), 101 (X80), 102 (X75) opened; the three touch separate estimators, so they plan in parallel threads.
- 2026-11-29 01:5x: Eric decided X81 Q1: parts (c) and (d) ship with unit tests only, no study (decision card).
- 2026-11-29 06:3x: X81 plan done: rev 1 to 5.1 through five reviews (majors in reviews 1 to 4, all adopted; review 5 implement); implementation of PR 1 (cache) next.
- 2026-11-29 06:5x: X81 PR 1 (cache) implemented on cleverly-tmle `claude/project-thread-ej9y71` @ 9633cb2 (plus 432070a, a Super Learner NaN-treatment pre-fit fix); implementation review started.
- 2026-11-29 07:xx: X81 PR 1 implementation reviewed twice (review 1: 1 major, the untasked SuperLearner three-arm crash, fixed; review 2: merge); opened as cleverly-tmle #893.
- 2026-11-29 09:xx: X81 PR 2 (b) implemented on `claude/x81-pr2` with its study declared; implementation and design reviews remediated (b3505bc4e); design review 3 running.

### X54 (closed 2026-11-29)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 99 | X54 Few-cluster intervals: parts (j), the stacked-family redeclaration, and (k), the arm-mean cells below the default floors | S-j, S-k and S-k2 run and read (2026-11-29): stacked floor 6 at measured truncation, stacked jackknife an option from 10, arm-mean floors 8 (fold-evaluated), 15 (DR-TMLE), 12 (in-sample LTMLE), 9 (cross-fitted LTMLE), in-sample and stacked TMLE keep 10; every red owned, no defect suspect. Registration, docs and roadmap (j)/(k) to delivered, remainder as (l), on cleverly-tmle `claude/project-thread-9wjk78`; `rows/X54/progress.md` | cloud thread "Deliver X54 few-cluster parts" | open the cleverly-tmle PR, admin merge on green CI |

- 2026-11-28 06:2x: X54 reopened as row 99 for parts (j) and (k) by cloud thread "Deliver X54 few-cluster parts"; planning.
- 2026-11-28 06:5x: X54 plan rev 1; plan review started.
- 2026-11-28 07:xx: X54 plan review 1 (amend then implement: 1 blocker, 4 majors); plan rev 2 adds arm-mean laws, gates the fixed-bounds arm; repeat review started.
- 2026-11-28 07:2x: X54 plan review 2 (0 blockers, 2 majors); rev 2.1 answers it; review 3 (narrow) started.
- 2026-11-28 07:4x: X54 plan review 3 (0 blockers, 1 major); rev 2.2 answers it; review 4 (narrow) started.
- 2026-11-28 08:1x: X54 plan review 4 (0 blockers, 1 major: arm-mean reds unowned); rev 2.3 gives `arm_mean_floor` its own owners loop; review 5 (narrow) started.
- 2026-11-28 08:3x: X54 plan review 5: no blocker or major (3 minor); rev 2.4 answers the minors; plan approved, implementation started.
- 2026-11-28 08:1x: X54 stages A (routing, package tests) and B (S-j, S-k, S-k2 modules, design tests) committed; pilots started in the cloud.
- 2026-11-28 15:3x: X54 implementation review: merge after fixes (0 blockers, 0 majors, 4 minor); fixes pushed (38db3cf27); plan rev 2.5 records the departures; pilots restarted after a container restart.
- 2026-11-28 18:4x: X54 pilots done and declared (cleverly-tmle 43bd0051f): S-j floor 10 expected, S-k arm-mean floors 30 expected, S-k2 40 expected; in-sample TMLE's ATE transfer check at "auto" reads red at J7-J8. Study design review started.
- 2026-11-28 20:xx: X54 design review: S-j and S-k2 queue as is; S-k fixed (09abd59f6), repeat review running. Launchers a0e5c0479. Brief `rows/X54/runner-brief-sj-sk2.md` for one cloud runner (S-j then S-k2).
- 2026-11-28 19:2x: X54 S-j relaunched at 68f6b12f3 after a primary-size crash fix. S-k design reviews 2 and 3 done (B2 fixed in fbe60eab3; review 3 queue as is); plan rev 2.6; S-k brief `rows/X54/runner-brief-sk.md`.
- 2026-11-29 21:4x: X54 S-j, S-k and S-k2 read and registered on cleverly-tmle `claude/project-thread-9wjk78`; PR next.

### X75 (closed 2026-11-29)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 102 | X75 Data-tuned policies beyond the shipped tuned caps | plan rev 5, plan review done (`rows/X75/plan.md`): parts (a) to (f) and (g), `repeats` on the longitudinal population target; studies S1 `mtp-tuning-extensions` and S2 `point-mtp-tuning`; reviews `plan-review.md` (1 blocker, 6 major) `plan-review-2.md` (1 blocker, 3 major) `plan-review-3.md` (2 major) and `plan-review-4.md` (minors only), adopted | cloud thread "Plan X75 data-tuned policy extensions" | implementation on cleverly-tmle `claude/project-thread-8g37jr`, then implementation review |

- 2026-11-29 00:5x: X75 own thread takes row 102; source audit done (Hjort and Pollard arXiv:1107.3806 read first-hand, Hubbard et al. 2016 Section 2 re-read); plan rev 1 written, plan review next.
- 2026-11-29 01:1x: X75 plan review 1: amend then implement (1 blocker, 6 major, 10 minor); plan rev 2 adopts them; repeat review next.
- 2026-11-29 01:xx: X75 repeat review of rev 2: amend then implement (1 blocker, 3 major); plan rev 3 adopts them; repeat review of rev 3 next. Row 102's next step, which the X80 rev 4 merge (9d57ce77) set to X80's branch, is restored.
- 2026-11-29 02:xx: X75 repeat review of rev 3: amend then implement (0 blocker, 2 major); plan rev 4 adopts them; repeat review of rev 4 next.
- 2026-11-29 02:xx: X75 repeat review of rev 4: implement (minors only); plan rev 5 folds them in; plan review done, implementation next.
- 2026-11-29 18:1x: X75 merged as cleverly-tmle #901: parts (a) to (g), FittedPolicy, studies `point-mtp-tuning` (42/42) and `mtp-tuning-extensions` (27/27) registered, no red cells; row 102 closed.

### Fix-7 (closed 2026-11-29)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 51 | Fix-7 study-design faults | claimed 2026-11-29. No open row regenerates any of the five owners' studies, so waiting would leave them red indefinitely; the thread plans standalone re-declarations and regenerations: `stochastic-categorical-ltmle` power cell (`F1-power-design`), `weighted-ltmle` control law (`RM18-ordinary-weighted`), the `weighted-ltmle-crossfit` `lmtp` SE convention (`RM18-boundary`), the four refuter studies' sanity phases (`X82-short-study-sanity`), `adaptive-iptw` (`adaptive-iptw-composite-l3`). Plan rev 6 `rows/Fix-7/plan.md`: five parts A to E, one cleverly-tmle PR each, complete reruns (A, B, D, E cloud; C local, R). Plan reviews 1 to 4 adopted, review 5 clean (`plan-review-5.md`). Design reviews: B and C (`design-review-bc.md`) and A and D (`design-review-ad.md`), should-fix items applied. Code on cleverly-tmle `claude/fix7-a` @ d54dd2e, `claude/fix7-b` @ 65f5cf4, `claude/fix7-c` @ ae1c857, `claude/fix7-d` @ 8090f1b; `claude/fix7-e` @ e4138ae (design reviews `design-review-e.md`, `-e-2.md`: queue). A ran green (218292b), B ran as declared (6e83e77) | cloud thread "Fix Fix-7 study-design faults" | registration PRs cleverly-tmle #895 (A), #890 (B), #896 (C) reviewed (`pr-review-a.md`, `-b.md`, `-c.md`), fixes pushed, merge on green CI; D and E running in the cloud |

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 67 | Fix-7 part C / `weighted-ltmle-crossfit` (complete run with R; run ahead of 64 to 66) | `claude/fix7-c` @ ae1c857 | `rows/Fix-7/runner-brief-c.md` | under 2 h on the laptop (R part well under 1 h) | `rows/Fix-7/plan.md` section 5 | run complete 2026-11-29 06:35Z (618 s wall, 16 jobs, no restarts), driver exit 0; results 82c341cdf pushed to `claude/fix7-c`. The Fix-7 thread reads and registers |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| 7 | Fix-7 study-design faults | `F1-power-design` (power cell declared at n = 4,000; exact power 0.80 needs 7,460), the `RM18-ordinary-weighted` control law, the `RM18-boundary` `lmtp` SE convention, `X82-short-study-sanity` (200-replication sanity phases), `adaptive-iptw-composite-l3` | each is re-declared in the study's next regeneration. No standalone run | the next regeneration of each study |

- 2026-11-29 04:1x: Fix-7 claimed by a cloud thread; standalone re-declarations planned instead of waiting for regenerations no row schedules.
- 2026-11-29 04:4x: Fix-7 plan rev 1 (five parts, standalone re-declarations); plan review next.
- 2026-11-29 05:1x: Fix-7 plan review 1 (1 blocker, 8 major) all adopted as plan rev 2; repeat review next.
- 2026-11-29 05:4x: Fix-7 plan review 2 (3 major) adopted as plan rev 3; repeat review next. Parts A to D declarations started on their branches.
- 2026-11-29 06:0x: Fix-7 plan review 3 (2 major) adopted as plan rev 4 (`R_CAL` = 4,400; SE-ratio readings that can fail); repeat review next.
- 2026-11-29 06:2x: Fix-7 plan review 4 (1 major: owner-close condition) adopted as plan rev 5; narrow repeat review next.

### X80 (closed 2026-11-29)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 101 | X80 Ratio trimming on the hazard path | claimed 2026-11-29; roadmap X80, refusal R-d1. Plan rev 6 `rows/X80/plan.md` (each regimen its own walk under a trim; study R = 1,200) (lmtp per-node trim carried to the hazard clever covariate; study `option-ratio-trim-hazard`); reviews `plan-review.md` (1 blocker, 3 majors), `plan-review-2.md` (2 majors) and `plan-review-3.md` (minors only), resolved; sources `rows/X80/sources.md` (plans #932: no source trims hazard weights) | cloud thread "Plan X80 ratio trimming on hazard path" | cleverly-tmle PR #892 in CI, merges on green (study `option-ratio-trim-hazard` registered: 57/57 cells pass, support rows `G65`; implementation reviews 1 to 4 and design reviews 1 to 4 done) |

### X116 (closed 2026-11-29)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 86 | X116 Technical reference: method pages | all five PRs merged (cleverly-tmle #807, #808, #809, #810, #812); plan `rows/X116/plan.md` | none | W1 delivered in cleverly-tmle #891 (X6 bootstrap registration); close-row X116 |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D11 | X116 Technical reference: method pages | docs | all five PRs merged; W1 delivered in #891; close-row next |

### X128 (closed 2026-11-29)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 107 | X128 Rename `variable_importance` to `rank_exposures` (Eric 2026-11-29: "variable importance" reads as predictive feature importance). Not a roadmap item; code and docs only, no study rerun | claimed 2026-11-29. Plan rev 4 `rows/X128/plan.md` (reviews `plan-review.md` 4 majors, `plan-review-2.md` 1 major, `plan-review-3.md` minors only; all adopted). Implementation on cleverly-tmle `claude/project-thread-4ap9ln` @ 827dc80: function, plan, result classes, module and assessment family renamed, no deprecated alias; the study `variable-importance` keeps its slug and artifacts; notebook re-executed. Reviews `impl-review.md` (2 majors) and `docs-review.md` (3 majors) remediated; `impl-review-2.md` verdict merge | cloud thread "Rename variable importance to rank_exposures" | cleverly-tmle PR #889 open: admin-merge on green CI; then close-row |

- 2026-11-29 06:0x: X128 opened by the coordinator from Eric's request (rename `variable_importance` to `rank_exposures`, with a docs review); plan rev 1.
- 2026-11-29 06:2x: X128 plan review 1 (amend then implement: 4 majors) adopted as plan rev 2; implementation started.
- 2026-11-29 07:0x: X128 plan rev 4 (review 3 minors only); implementation, docs and repeat reviews done (verdict merge); cleverly-tmle PR next.

### X125 (closed 2026-11-29)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 95 | X125 Registered study of variable importance | sources read (plans #862); design rev 2 (`rows/X125/design.md`): step-down max-T default, Benjamini-Hochberg experimental, n = 4,000, R = 3,200; code and declaration in draft cleverly-tmle #875 (`claude/x125-max-t`). The pilot (69e2ad30, 2026-11-27) found no R up to 4,800 that sizes the family (pass probability 0.834) | cloud thread for the design review | design review of the pilot result (Opus), redeclare, declared run, register, then X114 (a) reads the label |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D19 | X125 Registered study of variable importance | study | code and declaration in draft cleverly-tmle #875; the pilot found no R up to 4,800 that sizes the family, so the design goes back to review |

- 2026-11-25 06:1x: docs review (thread "Audit docs and add priority roadmap rows", Eric 05:36Z): 35 review threads, 579 findings; rows X107 to X125 opened at the top of the priority order; Eric chose to keep the notebook word limit (`guide/decisions.md`).
- 2026-11-26 19:0x: X125 claimed by cloud thread "Deliver next docs review rows"; reading brief sent to the local research thread.

### X106 (closed 2026-11-28)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 73 | X106 Scaling and efficiency work from the 2026-11-14 assessment (plans #645, review procedure #646) | every part done (A, B, C1, C2, D #794, #801 and #823, E, F, G (G2 #740, G3 #741, G5 #742), H #743, I, J1 to J3, K1 to K8, L); acceptance files under `rows/X106/<part>/`. Open: the part D follow-up, a learner memory allowance for the default library only, on cleverly-tmle `claude/x106-part-d` (559826fb, review REVISE answered) with held-out and resident-memory results on plans branch `claude/project-thread-o48jot` (3fd343f2, 2026-11-27) | cloud thread for the part D follow-up (two runner threads) | the D follow-up is in recalibration with two runner threads in flight; then review, its PR and merge on green; then close-row |

- 2026-11-14 19:1x: X106 opened and claimed by cloud thread "Implement plans PR 646 next" (s366xu): Eric 18:58Z made the plans #646 scaling work the top priority after the 0.2.6 release, ahead of every row not already in flight.
- 2026-11-14 20:xx: X106 plan rev 3 final after two Opus medium reviews (all findings adopted); 12 parts in three waves; roadmap item (scale tier) committed on cleverly-tmle branch, PR after the 0.2.6 release.
- 2026-11-14 21:47Z: X106 part A merged (cleverly-tmle #684, #685, by Eric ahead of CI to free runners); post-merge timing check on main passed, bitwise.
- 2026-11-14 21:xx: X106 part A accepted under the review procedure (two design reviews, implementation review, acceptance review): A1, A2, A3a in one PR; A4 re-measured on its declared cell and split to its own PR. Plan 2.1 adds one shared facade-level memory override after the guards exist (C1 design review).
- 2026-11-20 03:1x: X104 claimed by cloud thread "Deliver roadmap row X104" (X101 closed, plans #736); planning. X106 part G waits on it.
- 2026-11-28 02:4x: local queue checked on the machine (read only): only item 62 runs (2,736 of 3,200, done about 11-28 evening UTC); items 63 to 66 not started; no finished local run is missing from GitHub. X106 is not ready for close-row: the D follow-up is in recalibration.

### X122 (closed 2026-11-28)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 92 | X122 New tutorials for shipped methods that no example fits | parts (b) #861, (c) #857, (d) #855, (e) #862, (f) #856 merged | cloud thread for part (a) | part (a), exact event times and competing risks; the bootstrap reads experimental now and its label follows the X6 bootstrap registration |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D18 | X122 New tutorials for shipped methods that no example fits | docs | parts (b) to (f) merged; part (a), the exact-time tutorial, is left |

- 2026-11-26 17:1x: X122 claimed by cloud thread "Deliver next docs review rows" after X120 closed (#855).
- 2026-11-26 18:5x: X122 part (f) (two-decision learned-rule tutorial) opened as cleverly-tmle #856; plan, reviews and reader review in `rows/X122/`.

### X121 (closed 2026-11-28)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 91 | X121 Policy, rule and effect-curve example notebooks, one notebook per part | parts (a) #844, (b) #841, (c) #842, (d) #845, (e) #840 and #851, (f) #843 merged; (a2) the point shift with a learned density reads experimental and its study is declared (#853). Open: (b2) `point-shift-learned-density`: the declared run finished 2026-11-27 on cleverly-tmle `claude/learned-density-run-results` (dec727a7; strip the committed `__pycache__` files before registering) | cloud thread for the (b2) registration | read and register the (b2) study, then close-row |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D17 | X121 Policy, rule and effect-curve example notebooks | docs | parts (a) to (f) merged; only the (b2) `point-shift-learned-density` registration is left, then close-row |

### band-finite-sample (closed 2026-11-12)

| work | thread | state |
| --- | --- | --- |
| band-finite-sample: six-regimen band wave 2 (PR 1 #617 and the default band flip PR 2 #629 merged; Fix-2 archived) | "Fix six-regimen simultaneous band coverage" | done: wave 2 read flip and was installed with #629 |

### X54 (closed 2026-11-25)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 60 | X54 Few-cluster intervals for TMLE and LTMLE: remaining parts (a), (b), (c), (e), (h), (i) (Fix-4 delivered (d), (f), (g)) | DONE: A (#658), B (#670, #675), C (#680, #690), D (#729, parts a, b, c), E (#749, part h). Residual (h) scope is a roadmap row. Progress copied 2026-11-28 from plans branch `claude/project-thread-49byk0` | none | `close-row X54` (next housekeeping PR) |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| 8 | 3 | X54 few-cluster intervals | parts (d), (f), (g) delivered by Fix-4 (#632) |

- 2026-11-14 04:3x: X54 claimed by cloud thread "Add few-cluster intervals for TMLE" (49byk0), Eric's OK 04:14Z via the coordinator; remaining parts (a), (b), (c), (e), (h), (i); reading of Fang et al. (arXiv:2510.08438) requested.
- 2026-11-14 05:2x: X54 plan rev 3 final after three review rounds (study design included); implementation of PR A starts.

### X119 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 89 | X119 Over-time example notebooks, one notebook per part | in progress; (a) done #816; (c) PR #822, (e) PR #821, (b) and (d) in own threads; scope `rows/X119/scope.md` | cloud thread "Review over-time example notebooks" (row admin) and one thread per part | merge (b) to (e), then close-row |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D15 | X119 Over-time example notebooks | docs | 5 parts; (c) unblocked: Fix-9 merged 11-25 (#748) |

### X120 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 90 | X120 Survival example notebooks, one notebook per part | planning; scope `rows/X120/scope.md` | cloud thread "Deliver next docs review rows" | plan the first part |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D16 | X120 Survival example notebooks | docs | 3 parts |

- 2026-11-26 12:30: X120 claimed by cloud thread "Deliver next docs review rows" after X117 closed.

### X118 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 88 | X118 Point-treatment example notebooks, one notebook per part | planning; scope `rows/X118/scope.md` | cloud thread "Review over-time example notebooks" (row admin, part (a)); parts (b) to (h) one thread each | plan part (a) |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D14 | X118 Point-treatment example notebooks | docs | 8 parts, one thread each |

### X114 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 84 | X114 New user-guide pages: variable importance, run time and memory, plots | implementing; plan `rows/X114/plan.md` | cloud thread "Deliver X116 method pages" | PR (a) variable importance page |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D13 | X114 New user-guide pages: variable importance, run time and memory, plots | docs | |

### X117 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 87 | X117 Technical reference: evidence pages, navigation and a nuisance-learner page | planning; scope `rows/X117/scope.md` | cloud thread "Deliver next docs review rows" | plan the first part |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D12 | X117 Technical reference: evidence pages, navigation and a nuisance-learner page | docs and test | |

- 2026-11-26 04:20: X117 claimed by cloud thread "Deliver next docs review rows" after X113 closed.

### X112 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 82 | X112 User guide: analyses over time and survival | implementing; plan `rows/X112/plan.md`; (a) cleverly-tmle #788 and (b) #789 merged | cloud thread "Update user guide design and estimand pages" | plan (c) to (g) |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D8 | X112 User guide: analyses over time and survival | docs | (c) unblocked: Fix-9 merged 11-25 (#748); (f) re-reads X54 floors |

- 2026-11-26 00:40: X112 (a) cleverly-tmle #788 and (b) #789 merged; X111 (c) #790 open.
- 2026-11-25 23:55: X112 claimed by cloud thread "Update user guide design and estimand pages" while X111 (c) waits on X110.

### X113 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 83 | X113 User guide: conditional effects and trials with external data | planning; scope `rows/X113/scope.md` | cloud thread "Deliver next docs review rows" | plan the first part |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D9 | X113 User guide: conditional effects and trials with external data | docs | |

- 2026-11-26 00:15: X113 claimed by cloud thread "Deliver next docs review rows" after X110 closed.

### X115 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 85 | X115 Technical reference: shared inference, validation and scope pages | implementing; plan `rows/X115/plan.md` | cloud thread "Fix technical reference shared pages" | PR 1 (stale statements) |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D10 | X115 Technical reference: shared inference, validation and scope pages | docs and test | shares `scope-and-refusals.md` with X116 (d) |

### X127 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 98 | X127 Docs kept current with every PR: a code-to-docs map, a PR docs-impact check with stated waivers, and a required pre-PR docs review (Eric, 2026-11-26) | implementing; plan rev 2 `rows/X127/plan.md`, review `plan-review.md` | cloud thread "Keep docs current with every PR" | implementation review, then the cleverly-tmle PR |

- 2026-11-26 01:2x: X127 opened and claimed by cloud thread "Keep docs current with every PR" (Eric 01:09Z via the coordinator): a framework that makes a docs review and fix a required step before every cleverly-tmle PR.
- 2026-11-26 02:1x: X127 merged as cleverly-tmle #802 (0ad3c5fa); docs review is now step 6 of a row's path; row closed.

### X111 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 81 | X111 User guide: designs and estimands | in progress; plan `rows/X111/plan.md`; (a) #782, (b) #783 and code fixes #784 merged | cloud thread "Update user guide design and estimand pages" | (c) after X110 |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D7 | X111 User guide: designs and estimands | docs | (c) after X110 |

- 2026-11-25 23:50: X111 (a) cleverly-tmle #782 and (b) #783 merged; #784 (vector-treatment refusal messages, randomizer refusal doc) merged.
- 2026-11-25 21:1x: X111 claimed by cloud thread "Update user guide design and estimand pages"; planning parts (a) and (b).

### X110 (closed 2026-11-26)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 80 | X110 User guide: intervals, assessment, sensitivity and refutation | planning; scope `rows/X110/scope.md` | cloud thread "Deliver next docs review rows" | plan part (a), then (b)+(c) as one rewrite, then (d) |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D6 | X110 User guide: intervals, assessment, sensitivity and refutation | docs | |

- 2026-11-25 20:5x: X110 claimed by cloud thread "Deliver next docs review rows"; planning part (a).

### X108 (closed 2026-11-25)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 78 | X108 Example notebooks: shared upkeep, word budget and freshness guards | implementing; PRs 1 to 4 merged (cleverly-tmle #759, #768, #778, #760) | cloud thread "Add shared notebook upkeep and freshness checks" | PR 6 (shared wording), then PR 5 (weights and balance over time), per plan rev 3 |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D4 | X108 Example notebooks: shared upkeep, word budget and freshness guards | docs and test | (a), (b), (d) and (e) merged 11-25 (#759, #768, #778); X118 to X121 may add main-path text within the gated budget |

- 2026-11-25 07:1x: X108 claimed by cloud thread "Add shared notebook upkeep and freshness checks"; plan rev 2 after review 1 (implement after fixes, applied).
- 2026-11-25 21:2x: X108 PRs 1 to 4 merged (cleverly-tmle #759, #768, #778, #760): notebooks re-executed on 0.2.8, freshness guards, word-budget gate with 19 trims, index tables. PR 5 and PR 6 (X124 closed) planned in plan rev 3 after review 3.

### X109 (closed 2026-11-25)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 79 | X109 User guide: capability map and configuration reference | planning; scope `rows/X109/scope.md` | cloud thread "Add user guide capability map" | plan parts (a) and (b), then review |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D5 | X109 User guide: capability map and configuration reference | docs | |

- 2026-11-25 17:1x: X109 claimed by cloud thread "Add user guide capability map"; planning.
- 2026-11-25 18:2x: Fix-20 opened by the coordinator from the X109 docs finding (`screen_by_correlation` keeps every covariate at `min_retain=None`); the thread "Fix correlation screening defaults" also found the screen tests association with treatment, where R `tmle` `prescreenW.g` screens on the outcome; planning.

### X123 (closed 2026-11-25)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 93 | X123 Public API gaps the documentation needs | planning; scope `rows/X123/scope.md` | cloud thread "Close public API gaps the docs need" | per-part plans (a), (b), (d), (e), (f); (c) waits on Eric (non-TMLE extension, decision 2026-11-14) |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D3 | X123 Public API gaps the documentation needs | code | X109 (c), X112 (b) and X121 (b) build on it |

- 2026-11-25 06:3x: X123 claimed by cloud thread "Close public API gaps the docs need"; planning per part.

### Fix-20 (closed 2026-11-25)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 97 | Fix-20 Treatment-model covariate screening: screens on treatment rather than the outcome, and keeps every covariate at the default min_retain=None | claimed; plan in `rows/Fix-20/` | cloud thread "Fix correlation screening defaults" | plan |

### X107 (closed 2026-11-25)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 77 | X107 Front door pages: getting started and workflow | plan rev 2 reviewed (`rows/X107/plan.md`); part (a) accuracy implemented on cleverly-tmle `claude/project-thread-55nl39`, in implementation review | cloud thread "Refresh getting started and workflow pages" | part (a) PR and merge, then parts (b) and (c) |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D2 | X107 Front door pages: getting started and workflow | docs | part (a) first |

- 2026-11-25 06:5x: X107 claimed by cloud thread "Refresh getting started and workflow pages"; plan rev 2 after review; part (a) in implementation review.

### X124 (closed 2026-11-25)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 94 | X124 Messages, docstrings and records that misstate the code | implementing plan rev 2 (`rows/X124/plan.md`): PR A cleverly-tmle #755 (impl review: merge), PR B and PR C in review | thread "Fix messages that misstate the code" | merge #755, then PRs B and C |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| D1 | X124 Messages, docstrings and records that misstate the code | code, small | land the separable item before X120 (c) |

### Fix-9 (closed 2026-11-25)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 55 | Fix-9 MTP density-ratio tail weighting: the binned density route of the shift ratio (`HazardMTP` and the iterated-mean MTP path) mis-weights an unbounded dose's upper tail | plan rev 3.4 (`rows/Fix-9/plan.md`, six reviews, sources #589). Corrected grid and segmented log-polygon reading (stage PR 1, reviewed: merge-ready after studies); classifier policy steps per row (PR 4) and default `ratio=None` resolving to the classifier with an isolated-cluster warning (PR 5, Eric 2026-11-14 04:08); MTP plot/refute coverage (W15) and the `ratio_trim` no-op on continuous nodes fixed in PR 5. One cleverly-tmle PR after `mtp-density-tails` (about 1,090 CPU-h), RM18 and all moved-study regenerations (about 527 CPU-h) pass on one commit | cloud thread "Fix MTP density-ratio tail weighting" | DECLARED at cleverly-tmle 58538bfa (11-19; whole-study predictive pass 0.926, gate reads the shipped interval). Running P1 to P11 (`runner-brief-declared.md`, 486 CPU-h), regenerations (`runner-brief-regenerations.md`: cloud G1 to G4, local Q1 to Q9), then the assembly; one PR |

| rank | row | kind | note |
| ---: | --- | --- | --- |
| 1b | Fix-9 MTP density-ratio tail weighting | the binned density route of the MTP shift ratio. On a Gaussian dose law (A ~ N(c(W), 1.5²), shift A + 1) the upper quantile bins are wider than the shift, so the ratio reads about 1 where the truth is 5 to 8; the influence curve misses the exact EIF by 0.17 to 0.71 efficiency SDs at n = 2,000 and 0.11 to 0.29 at n = 20,000 (classifier route 0.02), and the two routes' estimates differ by 0.3 to 0.7 SE on the same draws. Shared by the iterated-mean MTP path | a corrected density ratio whose IC gap to the exact EIF falls at the root-n rate on unbounded and truncated dose laws, with its own registered study; X70's untruncated reported row turns gated or is re-read | none; coordinate with X70, which gates its density cells on a truncated dose law meanwhile |

- 2026-11-13 15:0x: Fix-9 opened (Eric's OK 14:54Z, via the coordinator) and claimed by cloud thread "Fix MTP density-ratio tail weighting" (3rxpsh): MTP density-ratio tail weighting found by X70 design review (c), finding 1. Ranked 1b, a confirmed defect ahead of the interval rows.
- 2026-11-14 06:5x: Fix-9 plan rev 3.4 after six reviews; stage PR 1 (density grid and reading) implemented and reviewed on cleverly-tmle branch `claude/project-thread-3rxpsh`; Eric flipped the MTP default ratio route to the classifier (04:08Z).

### X104 (closed 2026-11-20)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 71 | X104 Assessment facades for fit results that have none: diagnostics, refutation and sensitivity rows for effect curves (CATE by EP and TMLE), the structural nested mean model, dose response and variable importance | planning (X101 closed 11-20); found by Fix-15 PR 2 (the remaining `UNSWEPT` exemptions now owned here) | cloud thread "Deliver roadmap row X104" | plan rev 1, then Opus review |

- 2026-11-14 09:0x: X104 opened (cloud abqnh4): assessment facades for effect curves, the structural nested mean model, dose response and variable importance, which Fix-15 PR 2's sweep cannot ask; their `UNSWEPT` exemptions now name X104. Fix-15 PR 1 is cleverly-tmle #656 (CI); PR 2 adds 26 sweep kinds and fixes two row/call mismatches (projection E-value with an explicit estimand, learned-regimen truncation and refute rows).

### Fix-19 (closed 2026-11-20)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 76 | Fix-19 Silent undersizing in study calibration: `calibration_replicates` returns R = 400 when the pilot heterogeneity bound tau is large (about 0.1 or more), because the pooled quadrature evaluates the cell pass probability at negative SE ratios, returns NaN, and `nan < family_pass` is False (found by P1) | plan rev 2 (`rows/Fix-19/plan.md`, review `plan-review.md`); implemented (zero pass probability at ratio <= 0, non-finite guards, grid integral for the pooled reading); audit so far finds no study sized by a NaN | cloud thread "Fix silent undersizing in study calibration" | implementation review, then the cleverly-tmle PR |

### X101 (closed 2026-11-20)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 69 | X101 Assessment of continuous-time survival fits: diagnostics, refutation and sensitivity facades for the X91 part G result, which has none (the free functions raise `AttributeError`) | plan rev 2 (`rows/X101/plan.md`, review `plan-review.md`). Core (#657) and PR 1 (#671) merged; parts (b) and (d) remain | cloud thread "Review refutation and sensitivity coverage" | parts (b) and (d) |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 7b | 2 | X101 assessment of continuous-time survival fits | row 69; roadmap tier 2 order X91, X6, X101 |

- 2026-11-14 06:2x: refutation and sensitivity coverage review (cloud thread "Review refutation and sensitivity coverage", abqnh4, Eric 05:22Z via the coordinator): Fix-15 (confirmed assessment defects and the missing sweep kinds, rank 1c) and X101 (assessment of continuous-time survival fits) opened and claimed; X102 reserved for refutation and sensitivity of the adaptive TMLE of a trial with external data (roadmap only, on demand). Evidence `rows/X101/coverage-review.md`.
- 2026-11-14 12:xx: X101 plan rev 2 after review 1 (amend then implement, all findings adopted); X105 claimed (roadmap only): negative-control, generated-outcome and resampling refits of continuous-time survival fits. Fix-15 PR 2 is cleverly-tmle #666 (CI), PR 3 (refutation p-values read the control fit's Wald test) reviewed.

### Fix-3 (closed 2026-11-18)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 47 | Fix-3 Wald intervals in small strata and sparse arms | plan rev 4 final (`rows/Fix-3/plan.md`; reviews `plan-review.md`, `-2`, `-3`, implement and run confirmed). Range-logit Wald for bounded binary means and differences, t at max(nu, 5) for unclustered continuous-outcome targets, two withheld statuses; study `small-sample-wald` with three held-out laws. PR 1 (functions, study modules, declaration, run), PR 2 (default flip, audit, regeneration). Decision E1 (library-wide logit default) with Eric. PR 1 merged (#633, #637) | cloud thread "Fix small-strata Wald intervals" | PR 2 |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 3 | Fix-3 Wald intervals in small strata and sparse arms | `X8-drtmle-small-stratum`, `F3-difference-near-bound`, `F3-skewed-continuous` (roadmap fix 2; `composite-high-arm`, `F4-calibration-draws`, `X8-logit-small-stratum` and `X8-identity-small-stratum` are not scheduled, and `strata-boundary-mean` sits with roadmap fix 1). Each reads a shortfall in a stratum of about 400 rows or an arm with a small mechanism, shared with the R comparator where one ran | one small-sample interval correction, read first-hand (local research thread), with its own registered study over these cells | Fix-2 for the stratified band cells |

- 2026-11-12 20:10: Fix-3 claimed by cloud thread "Fix small-strata Wald intervals"; one joint reading request (Fix-2 and Fix-3) sent to the local research thread; `strata__simultaneous_band` stays with the band thread (Fix-2).
- 2026-11-12 23:30: Fix-3 plan rev 4 final after three review rounds (study design review included); F41 reserved for intervals for a constant arm cell or an estimate on its bound (Fix-3 plan 8.1).

### Fix-17 (closed 2026-11-18)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 74 | Fix-17 Cox hazard fit on separated data: `CoxHazard`'s step-halving accepts a non-finite trial log-likelihood, so a separated fit ends with coefficients of about 160 to 240 instead of a reported, bounded fit (found by X106 K4/K7/K8) | claimed; defect reproduced, paused 11-15 00:50Z for usage (state and next steps in `rows/Fix-17/progress.md`) | cloud thread "Fix Cox fit on separated data" | plan, building on X106 K8 |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 1e | Fix-17 Cox hazard fit on separated data | `CoxHazard` step-halving accepts a non-finite trial log-likelihood, so a separated fit ends with unbounded coefficients instead of a reported fit (row 74) | a bounded or refused separated fit, with a nonzero witness | X106 K8 |

- 2026-11-15 00:5x: Fix-17 opened and claimed by cloud thread "Fix Cox fit on separated data" (hpktcg), coordinator 00:41Z: `CoxHazard` step-halving accepts a +inf trial log-likelihood on separated data (found by X106 K4/K7/K8). A confirmed defect, ranked with the fix rows.
- 2026-11-18: Fix-17 closed: cleverly-tmle #699 merged (main cdfcc610), two Opus medium reviews; gated study rows result-neutral, the continuous-time-survival reported cell positivity_4k changes (15 of 192,000 Cox fits) and regenerates in X6 PR A; row files archived at plans 6a1aa4f.

### X70 (closed 2026-11-15)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 54 | X70 Hazard targeting beyond a held baseline treatment | DELIVERED 2026-11-15: parts (d) (#638, G60), (c) (#646, G61), (b1) (#659, G63.held, study `hazard-time-varying`), (a) (#669, G62, study `hazard-multinode`) and (b2) several treatment nodes with covariates after baseline (#694, G63.multinode, study `hazard-time-varying-multinode`, plan rev 3.8) merged, with #652, #661, #677 and #683; X70 is in roadmap-delivered. `close-row X70` waits until the live rows that cite `rows/X70/` files (X106, X54, Fix-9, X6, P1, Fix-3, X101 and others) close, so their citations stay readable | cloud thread "Add hazard targeting beyond held baseline" | none (close-row when the citing rows close)

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 6 | 2 | X70 hazard targeting beyond a held baseline treatment | DELIVERED 2026-11-15 (all parts merged, last #694); row stays open only until the rows citing its files close (see row 54) |

- 2026-11-13 05:4x: X70 claimed by cloud thread "Add hazard targeting beyond held baseline" (tkiwcw); planning; first-hand reading of Stitelman et al. (2012) and Rytgaard et al. (2022) requested from the local research thread.
- 2026-11-13 20:5x: X70 part (d) merged (cleverly-tmle #638, main cad94194). Parts (c), (a), (b1) on their own branches; (b) split into (b1)/(b2) after plan review 3 (Eric chose to build (b)).
- 2026-11-14 14:5x: X70 parts (c) (#646), (b1) (#659) and (a) (#669) merged, with sweep and plot coverage (#652) and a hazard-mtp study cleanup (#661). Only (b2) remains.
- 2026-11-15 07:0xZ: X70 part (b2) merged (cleverly-tmle #694, main 5d34744c): declared run passed (21/21 performance, 55/55 property), support rows G63.multinode.*. X70 delivered; its files stay until the rows that cite them close (coordinator 07:10Z).

### X103 (closed 2026-11-14)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 72 | X103 Covariate balance over time (plots and diagnostics) | plan rev 2 (`rows/X103/plan.md`, review `plan-review.md`: amend then implement, all findings adopted). One PR, no studies (descriptive report, storage-only engine field) | cloud thread "Add covariate balance over time" | implementation on cleverly-tmle `claude/project-thread-oa3wlu` |

- 2026-11-14 16:3x: X103 claimed by cloud thread "Add covariate balance over time" (oa3wlu); planning from `rows/X103/sources.md`.

### X100 (closed 2026-11-14)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 66 | X100 Plots for survival, adaptive and longitudinal fits: `curve` for a continuous-time survival fit (after X6 PR C), `overlap` for a treatment given at baseline and per time point (X92's open request), `learners`/`calibration` per node and the survival CTMLE selection path, continuous-survival `weights`, longitudinal `balance` (source read first) | plan rev 2 (`rows/X100/plan.md`, review `plan-review.md`: amend then implement, all findings adopted); balance over time split to X103 | cloud thread "Review plots for new estimators" | PR 1 merged (cleverly-tmle #655); PR 2 (continuous-time survival overlap, weights, learners) reviewed, in remediation; PR 3 (`curve` and the `plots.ipynb` figures) after X6 PR C |

- 2026-11-14 05:5x: Fix-13 (plot crashes and misleading refusals) and X100 (plots for survival, adaptive and longitudinal fits) opened and claimed by cloud thread "Review plots for new estimators" (oeq4qj) from Eric's 05:22Z ask to review plots against merged and in-flight rows; ranked list posted in the thread.
- 2026-11-14 06:3x: X103 reserved (cloud oeq4qj): covariate balance over time for longitudinal and continuous-time fits, split from X100 at its plan review; roadmap item in X100 PR 1; Jackson (2016) first-hand read first. Fix-13 merged as cleverly-tmle #649 (80895cf8, merged by Eric); follow-up #650.

### Fix-15 (closed 2026-11-14)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 68 | Fix-15 Assessment rows and bounds that disagree with the fit: marginal sensitivity limits on a normal quantile beside a t-reference fit; `marginal_bounds()` defaulting to the ATE of an ATT, ATC or ratio fit; `truncation_curve` rows of `SurvivalDRTMLE` and `SurvivalCTMLE` reading available where the call refuses; and the fit kinds the capability sweep lacks (the `UNSWEPT` map of Fix-14) | claimed; evidence `rows/Fix-15/coverage-review.md` | cloud thread "Review refutation and sensitivity coverage" | plan |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 1c | Fix-15 assessment rows and bounds that disagree with the fit | `marginal_sensitivity_bounds` builds its limits on a normal quantile and ignores the fit's t reference, so on a 12-cluster fit (t, 10 df) the Γ = 1 limits are ±1.24 beside the fit's ±1.41; with no estimand it bounds the ATE of an ATT, ATC or risk-ratio fit, past the deferral gate of the other operations; the `truncation_curve` rows of `SurvivalDRTMLE` and `SurvivalCTMLE` read available and the call refuses. The capability sweep lacks many fit kinds | each call agrees with its row, the fit's reference distribution and its estimand, with witnesses, and the sweep covers the kinds Fix-14's `UNSWEPT` names | none; X54 lowers the cluster floors this reads |

### Fix-16 (closed 2026-11-14)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 70 | Fix-16 Weighted TMLE with a known treatment mechanism: with `treatment_probabilities=` and observation weights that depend on treatment or outcome, the clever covariate uses the design g0 instead of the weighted target's mechanism g_w = g0·E[w|A,W]/E[w|W], so a misspecified outcome model leaves bias that does not shrink with n (X11 PR 2 review probe: +0.006 at n = 20,000, SE 0.0053). Covariate-only weights are unaffected. Audit LTMLE, SDR and DR-TMLE with known mechanisms and weights | claimed | cloud thread "Fix weighted TMLE with known propensity" | exact-law witness, plan |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 1d | Fix-16 weighted TMLE with a known treatment mechanism | a known `treatment_probabilities=` beside observation weights that depend on treatment or outcome: the clever covariate is built from the design mechanism, not the weighted target's, so double robustness is lost (bias +0.006 at n = 20,000, SE 0.0053, X11 PR 2 review) | the clever covariate targets the weighted estimand's mechanism, or the composition is refused with its reason; exact-law witness and a registered study if the fix moves results; the same audit over LTMLE, SDR and DR-TMLE | none; X11 docs point at the fix |

### X77 (closed 2026-11-14)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 64 | X77 Censored data for continuous-treatment modified policies | plan rev 3 (`rows/X77/plan.md`); design review `rows/X77/design-review.md` (queue after fixes; all fixed); declared at cleverly-tmle f860021c | cloud thread "Add censoring to continuous-treatment policy fits" | declared run on a cloud runner (`rows/X77/runner-brief.md`), then read and register |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 9 | 3 | X77 censoring for continuous-treatment policies | |

- 2026-11-14 07:0x: X77 declared at cleverly-tmle f860021c (n = 2,400, calibration R = 10,800); runner brief filed; row renamed to continuous-treatment policies (Eric 05:17Z).
- 2026-11-14 04:3x: X77 claimed by cloud thread "Add censoring to price-policy fits" (hkp7cr), Eric's OK 04:14Z via the coordinator. Díaz et al. (2023) read first-hand on arXiv v4 (reachable from the cloud); JASA locators requested from the local research thread.

### X35 (closed 2026-11-14)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 62 | X35 Efficient known-score ATT and ATC: the g-weighted plug-in at a declared mechanism, as an option on the known-mechanism ATT and ATC | claimed; Hahn (1998) Theorem 2 reading requested from the local research thread | cloud thread "Add efficient ATT with known propensity" | plan |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 10 | 3 | X35 efficient known-score ATT and ATC | |

- 2026-11-14 04:3x: X35 claimed by cloud thread "Add efficient ATT with known propensity" (hutgbn), opened by Eric 04:14Z via the coordinator; Hahn (1998) first-hand reading requested.

### Fix-14 (closed 2026-11-14)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 67 | Fix-14 Assessment and plot coverage of every estimator: a coverage test that fails when a result class, method, engine, target family, estimand or support-key value has no fit in the capability sweep; the plan and review templates ask for plot and assessment support | templates merged (plans #618, #620); coverage test cleverly-tmle #648; plan rev 2 (`rows/Fix-14/plan.md`, reviews). Stays open until the plot-matrix axis follow-up merges after Fix-13 | cloud thread "Make plots and refuters a new-estimator check" | merge #648; then the plot axis PR after Fix-13 |

- 2026-11-14 05:4x: Fix-14 opened and claimed by cloud thread "Make plots and refuters a new-estimator check" (1i60xq), Eric 05:22Z via the coordinator: plot and assessment support as a standing check for new estimators. Plot coverage uses the Fix-13 result matrix.
- 2026-11-14 07:3x: Fix-14 done: coverage test cleverly-tmle #648, docs #651; templates plans #618, #620, #621. Plot coverage comes from Fix-13's matrix (#649), which plots every sweep kind.

### Fix-13 (closed 2026-11-14)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 65 | Fix-13 Plot crashes and misleading refusals: `influence`, `weights`, `repeats` and `balance` raise AttributeError on fits they should draw or refuse (`repeats` on a cross-fitted LTMLE with `repeats=2`); `learners` rejects every longitudinal, hazard and adaptive fit; `overlap` refuses with a false reason; the module plot table is malformed | first PR cleverly-tmle #649 is on main (80895cf8); follow-up #650 (g-computation refusals) in CI; plot result matrix `tests/unit/test_plotting_result_matrix.py` on main | cloud thread "Review plots for new estimators" | merge #650, then `close-row Fix-13` |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 2 | Fix-13 plot crashes and misleading refusals | plots that raise AttributeError or refuse with a false reason on shipped result types (survival, adaptive, cross-fitted longitudinal). No wrong number is drawn | each plot draws the fit or refuses it with a true reason, with a test per result type | none |

### Fix-5 (closed 2026-11-14)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 49 | Fix-5 heavy inverse weights (`X40-sdr-heavy-ratios`, `mtp-pricing-calibration`) | implemented and reviewed on cleverly-tmle `claude/project-thread-rjlmr8`; study `mtp-policy-variance` declared at a1c62db0 after design review; A/B replay of the default path equal on 131 of 132 studies (the other nondeterministic on main, routed) | cloud thread "Fix heavy inverse-weight intervals" | queue item 58, then register and PR |

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 58 | Fix-5 / `mtp-policy-variance` (PRIORITY: fix study) | `claude/project-thread-rjlmr8` @ `a1c62db0` | `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python tests/canonical/mtp_policy_variance/regenerate.py --output "$HOME/study-runs/mtp-policy-variance-<UTC stamp>" --jobs 16`, after the smoke of `rows/Fix-5/runner-brief.md` | 57 CPU-h measured, 72 with margin; about 4.5 h wall at 16 jobs; stop at 9 h | module docstring of `tests/studies/canonical_mtp_policy_variance.py` (red-cell reading) | `queued`; runs before row 55 (fix studies first) |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 5 | Fix-5 heavy inverse weights | `X40-sdr-heavy-ratios`, `mtp-pricing-calibration` (support rows `G39.ltmle.tau5`, `G39.sdr.tau5` read experimental) | the owner's acceptance | none. The X4 finite-sample fix (#617) found a study-design cause, not an SDR correction |

- 2026-11-12 20:1x: Fix-5 claimed by cloud thread "Fix heavy inverse-weight intervals" (rjlmr8); planning.
- 2026-11-12 23:14: Fix-5 plan rev 3.1 after three reviews (`rows/Fix-5/`): diagnosis is SE dispersion coupled with error below the tail size, not an estimator defect; fix is a `policy_weighted` variance option; sources `rows/Fix-5/sources.md` (#566).
- 2026-11-13 17:2x: Fix-5 study `mtp-policy-variance` declared at cleverly-tmle a1c62db0 (design review rows/Fix-5/design-review.md, fixes applied); queue item 58 filed ahead of row 55 (fix first); about 72 CPU-h with margin.

### Fix-6 (closed 2026-11-13)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 50 | Fix-6 DR-TMLE one-correct bias on the pooled construction | plan rev 2.6 (`rows/Fix-6/plan.md`): pooled cells stay standing records; three gated records of the foldwise default declared and design-reviewed (`design-review.md`, fixes in cleverly-tmle `9ace1a3c`); support rows D12/D13 follow the runs | cloud thread "Fix DR-TMLE single-nuisance bias" | two cloud runners: `runner-brief-A.md` (multi-arm + n1500, about 8.5 CPU-hours) and `runner-brief-B.md` (stratified + ladder, about 63 CPU-hours) |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 6 | Fix-6 DR-TMLE one-correct bias | `RM18-one-sided-bias`, `X8-drtmle-one-sided-bias`. The cells fit `reduced_crossfit="pooled"`, the R `drtmle` parity construction, while foldwise is the default since X83 | a planning call first: whether these cells should measure the shipped default. If not, they stay standing records. Also, found by Fix-6 and owned by Fix-6 (coordinator, 2026-11-12): the default cross-fitted multi-arm and stratified `DRTMLE` read `experimental` while `reduced_crossfit="pooled"` reads `supported`; closes when support rows for both defaults ship with the reading their registered truth and coverage rows earn | none |

### Fix-12 (closed 2026-11-13)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 59 | Fix-12 Markov window drops the held treatment: on a held design, `markov_order=` drops the node-1 treatment (its arm, rule or policy block) from every later node's outcome regression and censoring mechanism, although each identity node's arm is that treatment | plan rev 1.1 (`rows/Fix-12/plan.md`; plan and implementation reviews adopted); `window_arm_start` keeps the held arm, exact-law witnesses and two half-mutation controls; no study moves | cloud thread "Check Markov-window history drop in LTMLE" | cleverly-tmle #642 green, merge, `close-row Fix-12` |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 1c | Fix-12 Markov window drops the held treatment | a held design with `markov_order=` (labelled experimental, no support row). The window drops the node-1 treatment from later nodes' outcome regressions and censoring mechanisms. With every learner saturated on an exact law whose nuisances read the order-0 window, `SequentialIPW` misses every regimen by 1.1e-2 to 1.3e-2 under treatment-dependent censoring, `SequentialGComputation` misses a rule or a stochastic policy at node 1 by 7e-3 to 3.2e-2, and `LTMLE` and `SDR` miss them by about 1.3e-2; outcome-side double robustness fails at 1.5e-2 to 1.8e-2 without censoring. Found by X70 (b1) implementation review | the held treatment stays in every window, with exact-law witnesses of each estimator and a bit-for-bit check that non-held designs are unchanged | none; coordinate with X70, whose H32 refuses the hazard path's version |

- 2026-11-13 20:5x: Fix-12 opened by the coordinator from X70 (b1) implementation review (`rows/X70/impl-review-b1.md` Re-review, plans 8b61775) and claimed by cloud thread "Check Markov-window history drop in LTMLE" (mcn8p3). Exact-law probes confirm the bias; ranked 1c, a confirmed defect.
- 2026-11-13 21:57: Fix-12 merged as cleverly-tmle #642 (main 742e0762): `window_arm_start` keeps the held treatment in every Markov window; exact-law witnesses for LTMLE, SDR, SequentialGComputation and SequentialIPW; no study moves.

### Fix-11 (closed 2026-11-13)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 57 | Fix-11 Seeded Super Learner candidates: `adaptive-tmle-selective` does not replay run to run | cause: an unseeded SAGA lasso candidate inside a seeded `SuperLearner` reads numpy's global RNG. Plan rev 2 (`rows/Fix-11/plan.md`; reviews `plan-review.md`, `impl-review.md`, all findings fixed): every `random_state` left `None` takes the fit's seed (`seed_unset`), in `SuperLearner`, `resolve_learner` and the direct-fit sites; the longitudinal replay audit follows. Eric 2026-11-13: no regeneration, run 2 stays with a README note. cleverly-tmle #639 open | cloud thread "Fix nondeterministic adaptive-TMLE study" | A/B replay of the other studies, green CI, merge |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 1d | Fix-11 seeded Super Learner candidates | `SuperLearner(random_state=s)` leaves a library candidate with `random_state=None` on numpy's global RNG, so a seeded fit is not a function of its data and seed. `adaptive-tmle-selective` (SAGA lasso candidate) differs on all 40 rows between two runs at one commit (median 2e-5, max 0.007 in the estimate); its committed artifacts cannot be replayed | a seeded ensemble and a seeded estimator are bit-identical under any global RNG state, with a deliberate-mutation witness; the A/B replay of every study shows only the intended change; the study's artifacts are regenerated or the owner keeps them by decision | none |

- 2026-11-13 17:2x: Fix-11 opened (coordinator, from the Fix-5 thread's A/B replay) and claimed by cloud thread "Fix nondeterministic adaptive-TMLE study" (1tqhtc): `adaptive-tmle-selective` does not replay run to run; cause is an unseeded SAGA lasso candidate inside a seeded `SuperLearner`. Ranked 1d: a confirmed reproducibility defect, no wrong estimate.
- 2026-11-13 21:xx: Fix-11 done: cleverly-tmle #639 merged (main 45ef4eb); every learner `random_state` left `None` takes the fit's seed; A/B replay of the other 139 studies equal at `--rtol 0`; `adaptive-tmle-selective` keeps run 2 (Eric).

### Fix-10 (closed 2026-11-13)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 56 | Fix-10 Hazard step search reports false nonconvergence | diagnosis (`rows/Fix-10/diagnosis.md`) and plan rev 2.1 (`rows/Fix-10/plan.md`; review `plan-review.md`, amend then implement, all findings adopted): the step length becomes the root of the exact slope of the loss along the direction (brentq), at the point fit and the hazard walk; `walk_loss` split into helpers so X70 part (c) swaps its node weights. X70's 3.3e-5 two-cause case is slow real convergence cut by `max_iter=20`, not a stall. `option-stopping-point` gets a complete regeneration (its step-bound cell moves by about 1e-8) | cloud thread "Fix hazard step-search false nonconvergence" | re-review of rev 2.1, then implementation |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 1c | Fix-10 hazard step search reports false nonconvergence | `step_bound=` fits of the hazard walk (and the point fit if it shares the fault) report `converged=False` at the default `tol` while the estimate is right | no `step_bound=` walk stalls above the round-off floor; one-cause fits on the diagnosis law converge within the default `max_iter`; several-cause fits converge with a `max_iter` set from the measured rate (`GridLaw(causes=2)`: 24 to 101 iterations); nonzero witnesses pin the slope and the step | none. Coordinate shared hazard files with X70 and X91 |

- 2026-11-13 15:2x: Fix-10 opened (Eric approved fix rows 14:54Z, via the coordinator) and claimed by cloud thread "Fix hazard step-search false nonconvergence" (sln0rg): the `step_bound=` search floor near 1.5e-8 leaves hazard fits `converged=False` at `tol=1e-10` (X70 plan rev 2.5). Ranked 1c: a wrong convergence report, not a wrong estimate.
- 2026-11-13 16:0x: Fix-10 plan rev 2.1 after one review (1 blocker, 3 majors, all adopted); definition of done reworded (several-cause walks converge linearly and need a larger `max_iter`); X70's 3.3e-5 case read as slow convergence, not a stall.
- 2026-11-13 19:5x: Fix-10 closed: cleverly-tmle #640 merged (main d25c4631, main CI green); option-stopping-point regenerated at 3f6ece6 (only the step-bound diagnostic cell moved, at most 1.8e-8).

### Fix-2 (closed 2026-11-13)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 46 | Fix-2 the other five `band-finite-sample` cells | claimed; diagnosis and plan rev 3.1 (`rows/Fix-2/diagnosis.md`, `rows/Fix-2/plan.md`), reconciled with Fix-3's plan rev 2 (shared `kish_count` and cap at 5; a constant-cell estimate refuses the band as `constant_arm_cell`; held-out strata cell at n = 1,000 declared at risk). After Wave 2 three cells remain: `categorical_ltmle`, `cde_z0` (`default-simultaneous-bands`) and `strata` (`canonical-stratified-tmle`, shared with Fix-3). Route: opt-in per-coordinate t reference on the band (`band_reference="t"`, df = Kish count, floor 5) with its own study `band-t-reference`; decisions D1 to D7 for Eric | cloud thread "Fix six-regimen simultaneous band coverage" | plan review of rev 3.1 |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 2 | Fix-2 simultaneous bands below 0.95 | the other five `band-finite-sample` cells: `all_reported` of `canonical-ltmle-survival`; `categorical_ltmle`, `categorical_ltmle_crossfit` and `cde_z0` of `default-simultaneous-bands`; `clustered_regimens` of `clustered-cross-fitted-ltmle` | the owner's acceptance: a small-sample band correction with its own registered study, or re-declared cells, passes | the six-regimen thread. If it finds a defect or ships a correction, apply it here first |

- 2026-11-12 21:47: Fix-2 claimed by the band thread ("Fix six-regimen simultaneous band coverage"); diagnosis of the three remaining red band cells (all 7,200 replicates refitted; no defect) and plan rev 1 written (`rows/Fix-2/`), plan review next.
- 2026-11-12 22:08: Fix-2 plan rev 2: review findings addressed; reconciled with Fix-3's plan (one function, two rules; withheld estimates stay in the band or refuse it); `rows/Fix-2/sources.md` applied (common-df arm added as a diagnostic). Plan review of rev 2 next.
- 2026-11-12 22:34: Fix-2 plan rev 3: rev 2 re-review addressed (3 majors, 13 minors); reconciled with Fix-3 plan rev 2 (no df withholding; constant-cell estimates refuse the band); held-out strata cell kept at n = 1,000, declared at risk (planning 0.9345, pass probability 0.70 at R = 4,000). Plan review of rev 3 next.
- 2026-11-12 22:45: Fix-2 plan rev 3.1: rev 3 re-review addressed (2 majors, 4 minors); Fix-3's status split adopted (band refuses only on `constant_arm_cell_plugin`; `out_of_range_plugin` keeps today's band); declared R 5,200 with control clauses in the sizing; held-out cell a reporting row.
- 2026-11-13 18:46: Fix-2 closed: opt-in `band_reference="t"` shipped in cleverly-tmle #634 with registered studies `band-t-reference` (gated, R = 5,600, all 11 t-band cells pass; red cells 0.946/0.954/0.954) and `band-t-reference-held-out` (reporting, 0.954). By owner decision the three red default-band cells stay owned until the default flips; their owner text names the option. Shared `kish_count` with Fix-3; Fix-3's `constant_outcome_cells` agreement test is in the band design test.

### Fix-8 (closed 2026-11-13)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 52 | Fix-8 X76 parts (a) to (g), studies of shipped options | plan rev 2.1 reviewed: implement (`rows/Fix-8/plan.md`); OQ1 (widened stopping-rule interval) with Eric | cloud thread "Add studies for X76 options" | PR 0 plumbing, then parts A, D, B, F, E, C, G |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 8 | Fix-8 shipped options with no registered study | X76 parts (a) to (g): `stopping=`, `outcome_by_arm=`, `patience=`, `treatment_adjustment=`, `ratio_trim=`, `markov_order=`, a binding `isotonic=True`. These are the X69 evidence gaps; the fits read experimental today. Moved up from tier 3 | a registered study per part and a support row naming the option | none |

- 2026-11-11 01:40: Fixes first (Eric 01:04Z): fix tier ahead of the 2026-11-05 order; Fix-1 to Fix-8 (rows 45 to 52); X54 (d, f, g) and X76 moved up from tier 3.
- 2026-11-12 20:2x: Fix-8 claimed by cloud vd8dst (thread "Add studies for X76 options"); planning.
- 2026-11-12 22:xx: Fix-8 plan rev 2.1 reviewed (implement); support-row ids T52-T54, C12, G55-G57 reserved; PR 0 implementation next.

### Fix-4 (closed 2026-11-13)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 48 | Fix-4 X54 parts (d), (f), (g), owner `F28` | implemented and reviewed on cleverly-tmle `claude/project-thread-91h5zs` (declaration 2d70b571); refusal of `cv_evaluation=True` at unequal cluster masses approved by Eric 2026-11-12; design review fixes applied | cloud thread "Fix clustered intervals" | queue item 57 (five regenerations), then register and PR |

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 57 | Fix-4 / five regenerations: S1 `clustered-unequal-cvtmle`, S3 `learned-rule-compositions`, S4 `learned-rule-stacked`, S5 `few-cluster-cross-fitted-ltmle`, S2 `clustered-few-cluster-tmle` (with R `ltmle`), one at a time. PRIORITY: fix study | `claude/project-thread-91h5zs` @ 2d70b571 | `rows/Fix-4/runner-brief.md` | about 25 CPU-h, 1.5 to 2 h wall on 16 cores | `rows/Fix-4/plan.md` rev 2 section 5; `rows/Fix-4/design-review.md` | queued after row 54 (fix priority, ahead of row 55) |

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 4 | Fix-4 clustered intervals | X54 parts (d), (f) and (g), owner `F28`: the fold-evaluated degrees-of-freedom rule at 40 clusters or more, a fold-evaluated point at informative unequal sizes, a calibrated cross-fitted `DRTMLE` cluster variance or a redesigned IID control. Moved up from tier 3 | each part's registered study passes | none |

- 2026-11-12 21:0x: Fix-4 claimed by cloud thread "Fix clustered intervals"; plan rev 1 written (`rows/Fix-4/plan.md`), plan review next.
- 2026-11-12 21:5x: Fix-4 plan review (amend then implement: 1 blocker, 2 majors, 8 minors) all adopted in plan rev 2.
- 2026-11-12 23:xx: Fix-4 implementation (d, f, g) reviewed and remediated; S2 pilot and design review (queue after fixes) done; declaration 2d70b571; queue item 57 filed.
- 2026-11-13 05:2x: Fix-4 merged as cleverly-tmle #632 (main 9246a334): t(J - V) for fold-evaluated clustered fits, `cv_evaluation=True` refused at unequal cluster mass (Eric 2026-11-12), paired two-clause few-cluster IID control; five regenerations green (queue item 57 done f4e0c604); F28 owner row removed; X54 (d), (f), (g) delivered.

### X97 (closed 2026-11-12)

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 53 | X97 paired risk comparison of two external CATE scores, `assess_score(compare=)` (from the causaltune review) | PR cleverly-tmle #627 open (head c552e4b); `score-assessment` registered; `conditional-projection` rerun passed and registered (44a4b6d); part C dropped by Eric 2026-11-11 23:48Z (`rows/X97/sources.md`) | cloud thread "Add paired risk comparison of CATE scores" | CI green, merge, close the row |

- 2026-11-11 23:2x: X97 reserved (cloud guuuq5, Eric chose option C of the causaltune review, doc https://claude.ai/artifact/NWyBgTudfHpXfwNeUzVAhU). Source read briefed for the local research thread; part C waits on it. Next free X98, F41.
- 2026-11-11 23:5x: X97 part C dropped (Eric, after `rows/X97/sources.md`: no published theorem for CV selection with a CATE pseudo-outcome or EP loss). Part B plan rev 1 on branch claude/project-thread-guuuq5, in review.
- 2026-11-12 00:3x: X97 plan rev 2.1 reviewed twice (Opus medium): implement.
- 2026-11-12 03:5x: X97 score-assessment declared at cleverly-tmle 804cfea (design review + re-review: queue as is); run branch `claude/x97-score-assessment-run`; cloud runner brief `rows/X97/score-assessment-runner-brief.md` (~4.1 CPU-h).
- 2026-11-12 05:1x: X97 implementation review 2 fixed (cleverly-tmle c449be6); conditional-projection full rerun queued as item 56 on run branch `claude/x97-conditional-projection-run`.
- 2026-11-12 16:4x: X97 conditional-projection rerun passed (local, 44a4b6d: 3 of 3 primary, 64 of 64 property cells); queue item 56 done. PR cleverly-tmle #627 opened.
- 2026-11-12 16:5x: X97 closed: cleverly-tmle #627 merged (main dde1dc4); row files archived at plans 0cf9781.
- 2026-11-07 04:30: X91 claimed by cloud 9h4v0k; plan rev 2.1 merged via plans PR (two Opus medium reviews, all findings adopted). Sources `X91-sources.md` (#493).
- 2026-11-07 05:0x: ID reservation (cloud 9h4v0k): X94 (PyTorch learners, optional extra `cleverly[torch]`). X91 plan rev 2.2 adds part G (continuous-time survival and competing-risks TMLE).
- 2026-11-11 12:36: X91 part F merged as cleverly-tmle #618 (main f22208d8).
- 2026-11-11: plans repo reorganized (thread "Reorganize plans repo and roadmap"): `README.md` and `guide/` replace HANDOFF, AGENT-BRIEF, STEP-PROMPTS and PRIORITIES; finished rows moved to `archive/`.
- 2026-11-12 16:0x: X91 part D stall fix merged as cleverly-tmle #626 (main 621294cf): iterative TMLE and full-Jacobian fallbacks, `cell_separated`; declared `separable-effects` rerun at 31f57eb (99.28% of cross-fitted fits converge); three near-tol `newton_stalled` fits investigated and recorded (Eric). Plans `X91-D-stall-*.md` (#543, #545, #552, #553).
- 2026-11-12 17:2x: X98 reserved (cloud guuuq5): roadmap item "Score assessment compositions" in cleverly-tmle #628, the roadmap id the X97 score-assessment refusals name (main CI fix after #627). Roadmap only, no row.
- 2026-11-13 18:04: X91 part G merged as cleverly-tmle #636 (d4da13c0; main CI green at d25c4631). Row 40 stays open for the R `lmtp` comparator runs of part A.
- 2026-11-13 20:2x: X6 claimed by cloud thread "Add continuous-time survival and competing risks" (jceyf4) after X91 part G (#636); roadmap X6 parts (a) to (f) remain; planning.
- 2026-11-14 01:xx: X6 plan rev 5 after four reviews (sources plans #600); PR C implemented, reviewed and its study declared at cleverly-tmle bd03c0eb; pilot runner requested.
- 2026-11-19 07:4x: X6 PR A merged (cleverly-tmle #723): switched variance default, three continuous-time studies pass; next PRs B, D, F.
- 2026-11-14 04:2x: P1 compositions opened (Eric's OK 04:14Z, via the coordinator) and claimed by cloud thread "Extend EP learner compositions" (p7j75p); first PR scoped to the natural-extension compositions.
- 2026-11-14 06:0x: Fix-16 opened by the coordinator from the X11 PR 2 review finding (known treatment mechanism beside treatment- or outcome-dependent weights) and claimed by cloud thread "Fix weighted TMLE with known propensity" (jl10mo); rank 1d, a confirmed defect.
- 2026-11-20 04:3x: Fix-19 opened by the coordinator from P1's report (calibration sizing silently returns R = 400 when the pooled pass probability is NaN at large tau); claimed by cloud thread "Fix silent undersizing in study calibration".
- 2026-11-20 07:0x: Fix-19 closed: cleverly-tmle #731 merged (zero pass probability at SE ratio <= 0, non-finite guards on every sizing rule, grid integral for the pooled reading); audit of all 143 study and design test files found no study sized by a NaN, so no rerun.
- 2026-11-29 05:1x: X125 closed: cleverly-tmle #875 (step-down max-T by default; `variable-importance` registered, 144/144 primary and 73/73 gated property cells pass) and #888 (its clause-binding witnesses) merged; the max-T claim reads supported on the measured configurations, Benjamini-Hochberg stays experimental.
- 2026-11-29 11:2x: X80 merged as cleverly-tmle #892 (main d942eeea): hazard-path ratio trim, study `option-ratio-trim-hazard` registered (57/57 cells), support rows `G65`; row 101 closed.
- 2026-11-29 18:5x: X11 (b2)(1) (learned rules at more than two nodes) claimed by thread "Extend learned rules past two nodes"; row 63 now separates (b2)(1) from (b2)(2), which stays blocked on a source audit.
- 2026-11-30 19:3x: X11 (b2)(1) done: cleverly-tmle #947 merged (main d298e201) with `learned-regimen-ltmle-three-node` and its adaptive arm `learned-regimen-ltmle-three-node-adaptive` registered on G66. Row 63 archived on its own; `rows/X11/` stays for row 63b.
- 2026-11-14 04:2x: X11 (j3), (k2), (f3) opened (Eric 04:14Z, via the coordinator) and claimed by cloud thread "Add learned-rule TMLE value compositions" (n5dquw) as row 63; (b2) stays blocked.
- 2026-11-14 04:3x: Eric removed the roadmap items that only extend non-TMLE estimators: X71, X72, X73, X74, F35, F36 (thread "Pick next roadmap rows to open"; cleverly-tmle roadmap PR). Their refusals redirect to LTMLE, SDR or IPSI.
- 2026-11-14 08:1x: X11 PR 1 (j3, k2) merged as cleverly-tmle #654 (main cfe5678c); PR 2 (f3) implementation reviewed (no blockers), fixes applied; the known-g weighting defect went to Fix-16.
- 2026-11-14 15:1x: X11 (j3), (k2), (f3) done: #654 and #665 merged (main fe2f8a59); study learned-rule-optimal-compositions passed and registered as rows T57. Row 63 stays open, unclaimed, as the home of rows/X11/ for the remaining parts.
- 2026-11-26 05:xx: stale-branch cleanup (thread "Clean up stale branches", Eric 04:19Z, "regular, not ad hoc"): weekly `branch-hygiene` workflow and `tools/branches.py`; rules in `guide/process.md` "Branches".
- 2026-11-28 06:1x: branch cleanup, part 2 (local thread "Clean up stale git branches", Eric 05:27Z, "a process other agents can pick up"): `tools/branches.py` also deletes branches whose changed files all read the same on main and honors cleverly-tmle `.github/branch-keep.txt`; cleverly-tmle `docs/development/pull-requests.md` gets a "Branches" section; `TMLE_BRANCH_TOKEN` is still unset, so the weekly job only lists cleverly-tmle. One-time sweep (Eric 06:10Z): 68 finished or stale cleverly-tmle branches deleted, each archived at `refs/archive/branches/<branch>/20261128`; 46 kept.

## Log lines of open rows moved for TRACKER space (2026-12-07)

- 2026-11-23 19:xx: Eric (weekly hygiene thread): X94 gets a roadmap item at tier 5, rank 19c after X99 (cleverly-tmle roadmap PR); end-to-end release permission is now standing (`guide/decisions.md`).
- 2026-11-25 18:2x: X126 (readings of Díaz arXiv:2610.09234 and Susmann et al. arXiv:2509.26554) parked at Eric's request: not a roadmap item, not in the priority tiers; pick-up notes `rows/X126/scope.md`.
- 2026-11-28 02:xx: tracker brought up to date after a branch sweep of both repos (thread "Review status and pick up work"): X54, P1 (but 4b), X106 (but the D follow-up), X121 (but b2) and X122 (but a) state from merged PRs; X6 and X54 progress copied from their plans branches; band wave 2 line closed (#629); queue items 54 and 61 done, items 62 to 66 added from the rows' progress files.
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
- 2026-11-29 21:xx: X2 PR 1 code pushed to cleverly-tmle `claude/project-thread-xe2yph` @ 65fd7a8dc; implementation review next.
- 2026-11-29 22:xx: X2 implementation review 1 (2 blockers, 4 majors) remediated @ 30e6cdeca; repeat review next.
- 2026-11-29 23:0x: X54 reopened as row 109 for part (l) (parts (j), (k) closed: cleverly-tmle #921, plans #1077); plan next.
- 2026-11-30 01:3x: X131, X132 and X133 opened as rows 112 to 114 from the X130 survey (`guide/learner-assessment/survey.md`), at Eric's ask for rows of nuisance-validation tools.
- 2026-11-30 01:5x: X130 plan rev 7 remediates Opus plan review 6; X131 to X133 scopes remediate split review 3.
- 2026-11-30 01:2x: X6 plan rev 8 (nuisance rule); #897 merged.
- 2026-11-30 03:2x: X11 row 63 split: (b2)(1) stays row 63 (declared run of `learned-regimen-ltmle-three-node` since 00:55Z after plan rev 9 and two study design reviews, plans #1098); (b2)(2) becomes row 63b, blocked on a source audit.
- 2026-11-30 12:xx: X99 implementation review 2 (0 blockers, 4 majors) remediated @ df989d8a; plan rev 6.3 records the PR 2 test layout, the shipped Markov window's M16 numbers and the fold-own scaling range. Main's cache-budget census failure (learners/library.py, from #935) reported to the coordinator for X94.
- 2026-12-01 13:5x: X6 item 63 registered (cleverly-tmle #966); PR F (item 64) open as #967.
- 2026-12-01 15:5x: X6 PR F merged as cleverly-tmle #967 (item 64 registered); X6 left with (a2) only.
- 2026-12-02 01:1x: Eric approved the X131 to X133 split; rows 112 to 114 claimed (progress files made) and queued at features rank 19d behind the open rows.
- 2026-12-02 10:4x: X6 (a2) picked up by cloud thread "Continue X6 part (a2)" (h3vi15); candidate found on committed fits, plan `rows/X6/plan-a2.md` rev 1 written; plan review next.
- 2026-12-02 13:0x: X131 picked up by thread "Add survival nuisance calibration (X131)" (p97afc); Part A plan rev 1 written; plan review next.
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
- 2026-12-07 17:3x: fix-table rows moved here on merge: X159-F1 (#1027), X159-F3 (#1040), X159-F4 and X159-F6 (#1036).
| 1h | X159-F1 | blocker: the EP learner's `supported` label ignores the outcome type its studies measured ([finding](external-review/library-audit-2026-12-06/findings/X159-F1.md)). Owner: X159 thread, cleverly-tmle #1027 | merged with label witnesses; the outcome types return to `supported` only through the `ep-outcome-types` study (thread "Build EP outcome-type study (X159)") | X182-F5 (#1010) |
| 1f | X159-F3 | blocker: any declared EP schedule reads `supported`, a constant or zero one included ([finding](external-review/library-audit-2026-12-06/findings/X159-F3.md)). Owner: X159 thread | size below 1 refused, only the measured schedule reads `supported`, witnesses, merged | X159-F1 |
| 1g | X159-F4 | blocker: a modifier named like a generated term (`a:b`) silently drops a projection coefficient, and on a binary outcome the survivor reads `supported` ([finding](external-review/library-audit-2026-12-06/findings/X159-F4.md)). Owner: X159, minors PR #1036 | duplicate term names refused before any learner, merged | none |
| 9f | X159-F6 | major: a repeated projection whose SE is withheld (DR-TMLE, estimated mechanism, `repeats=2`) raises on `to_frame()` and `summary()` ([finding](external-review/library-audit-2026-12-06/findings/X159-F6.md)). Owner: X159, minors PR #1036 | the frame and summary report the fit, merged | none |
- 2026-12-07: fix-table entries X155-F1 (#1035), X155-F4 (#1050), X155-F2 (#1054) and X155-F5 (#1051) closed, all merged; X155 minors F3 (#1052) and F6 (#1055) merged; F7 (default direct fit 11-17 min at n = 600) is information for Eric.
- 2026-12-07 16:4x: X175 closed. cleverly-tmle #1028 (X175-F1, merged; its fix-table entry removed) and #1032 (X175-F3, F4). X175-F2 stays in the fix table with X143. Scale route, specs and records moved to `rows/X143/X175-scale/`.
- 2026-12-07 18:4x: fix-table entries whose fix merged removed to keep TRACKER under its budget: X156-F1 (#1034), X156-F6 (#1042), X156-F8 (#1044), X172-F1 and X172-F10 (#1058), X148-F7 (#1025), X181-F4 (#1068).
- 2026-12-09 04:xx: plans PR backlog folded (27 PRs from 12-07) with the 12-07 hygiene fixes: X2, X5 and X6 closed (R comparators for X2 and X5 queued as items 82 and 83), closed rows dropped from the audit wave table, stale queue note and rank 19d list trimmed, X130 archive cite 48ba2db.
- 2026-12-11: X171 cleverly-tmle #1144 merged (F6 2 GiB cache ceiling, F8 nuisance-phase cuts and `longitudinal_nuisance_bytes`, minors F1-F4 and F7, the `continuous_time_longitudinal` regeneration that closed the Fix-21-censoring-variance carried row); fix-table 9u and 9v removed; 9t now F5 only, waiting on X138 #1098.
- 2026-12-11 20:4x: X161 closed: cleverly-tmle #1091 (F2-F5) and #1094 (F1) merged; fix-table 1g and 9j removed.
- 2026-12-15: X153 audit done (thread "Audit C-TMLE and DR-TMLE (X153)"): blocker F1 (greedy cache memory), majors F2, F8, minors F3-F7; fix-table 1l and 9x; X140 evidence `rows/X140/audit-evidence-X153.md`.
- 2026-12-16 08:3x: X153 closed: F1 fixed (cleverly-tmle #1165), F3-F7 (#1170), F8 and F2 (#1171); R0 evidence in plans #1626, archived with the row.
- 2026-12-18 00:1x: X169 closed: F1 items 2-3 merged (cleverly-tmle #1205: the survival C-TMLE selection priced as serial work from calibrated solve, build and Newton terms, CostWarning before the selection with any learner; R0 about 12,000 core-hours); fix-table 9p removed; probes moved to rows/X140/X169-probes/.
- 2026-12-18 11:xx: X165 closed: F1-F2 (cleverly-tmle #1090), minors F3-F5, F7, F9 (#1096), F10 floor (#1138), F10b (#1142, #1199, #1201; `G42.repeated` rows and the 2 x 11 study in #1214, 11329cf3); F6 fixed by X182 (#1106), F8 by X183 (#1116), F11 by X137 (#1140) with the SNMM guard at X141; fix-table 9g, 9i, 9n, 9o removed; evidence, plans and Eric's decisions kept in `external-review/library-audit-2026-12-06/evidence/X165/`. Open, non-blocking: #1216 (SNMM honors `n_jobs`), owned by the X165 thread.

## Log lines of open rows moved for TRACKER space (2026-12-20)

- 2026-12-21: X186 claimed.
- 2026-12-21: X186 reproduced, plan 1.
- 2026-12-21: X186 review 1 red.
- 2026-12-21: X186 plan 2.
- 2026-12-21: X186 plan clear.
- 2026-12-21: X186 core pushed.
- 2026-12-21: X186 claims reviewed.
- 2026-12-21: X186 local fast suite.
- 2026-12-21: X199 claimed.
- 2026-12-21: X199 reproduced.
- 2026-12-21: X199 Plan rev 1 ready.
- 2026-12-21: X199 weight underflow.
- 2026-12-21: X199 plan 2.
- 2026-12-21: X199 Rev 2 review clean.
- 2026-12-21: X199 5 red.
- 2026-12-21: X199 Guard passed 42 checks.
- 2026-12-21: X199 185 passed, audit declared.
- 2026-12-21: X199 tie test fixed.
- 2026-12-21: X199 Code clear, claims in remediation.
- 2026-12-21: X199 Claims fixed. Audit review red.
- 2026-12-21: X199 Impact verification launched.
- 2026-12-21: X199 1794 batches saved.
- 2026-12-21: X199 Resumed at 1794.
- 2026-12-21: X186 linear warning.
- 2026-12-21: X186 review clear.
- 2026-12-21: X186 6357 passed.
- 2026-12-21: X186 base CI green.
- 2026-12-21: X186 PR #1237.

## TRACKER lines of no open row, moved when the row files replaced it (2026-12-22)

| 1 | X147-F1 | blocker: `treatment_adjustment` naming a column dropped as a duplicate empties the treatment model; biased estimate reads `supported` (`findings/X147-F1.md`) | fix merged with a regression witness | none |
| 4 | X147-F2 | major: C-TMLE listed for RR, OR and EY crashes at its default `selection_estimand` (`findings/X147-F2.md`) | fix merged (same thread as X147-F1) | none |
| 9h | X157-F7 | major: guard refuses parallel IPSI. Owner: X157 | IPSI and SDR shares refit with a fixed fold term; audit cell 3.4x to 1.80-1.97x; fixed (cleverly-tmle #1149; X157 archived, `archive/INDEX.md`) | none |
| 1j | X167-F1 | blocker: a Deep LTMLE fit (`LTMLE(joint_learner=TDTransformer())`) pads every token to the baseline width in float64 and copies the panel whole several times: about 120 designs above the input, 0.39 GB per 1,000 units (about 39 GB at R0), about 540 designs at `n_jobs=4`; the memory guard has no joint term ([finding](external-review/library-audit-2026-12-06/findings/X167-F1.md)). Owner: X167 thread | compact token storage with padded batches built on demand (inputs bit-identical), guard joint term within 1-2x of measured, R0/R1/`n_jobs=4` under 8 designs and 3 GB, fixed (cleverly-tmle #1141; plan archived with X167, `archive/INDEX.md`) | none |
| 1l | X153-F1 | blocker: default greedy C-TMLE caches every candidate's propensity; 12.2 GB at R0 at 2.4% of its fits ([finding](external-review/library-audit-2026-12-06/findings/X153-F1.md)). Owner: X153 | cache eviction and lazy fold scoring, fixed (cleverly-tmle #1165; R0 greedy 1.35 GB flat at 30 min) | none |
| 9x | X153-F2, F8 | major: default greedy C-TMLE about 20 h at R0 with no cost statement; a selector path keeps every candidate's arrays, 3.1 GB at R0 ([F2](external-review/library-audit-2026-12-06/findings/X153-F2.md), [F8](external-review/library-audit-2026-12-06/findings/X153-F8.md)). Owner: X153 | count-based CostWarning before the search (fires at R0 with 1,579,750 fits) and slim path with rebuilt selection (R0 ordered 11.43 to 2.65 GB, same estimate), fixed (cleverly-tmle #1171; minors F3-F7 #1170) | X153-F1 |
- 2026-12-19: Queued X187–X247 (170–230) for EFA-003–013 and EFA-015–064. No study launched. X193 retained trial figures and attribution. X221 extended to both weighted hazard routes. X237 gained independently recounted 25-variable confirmation.
- 2026-12-20: Queued X248–X280 (231–263) for EFA-065–097. X221 now includes G32.
- 2026-12-20: Queued X281–X308 (264–291) for EFA-098–125 (lines merged for the byte budget). X221 covers four survival rows; X216 covers learned density (EFA-033).
- 2026-12-20: Queued X309 (293) for EFA-126.

| batch | area | rows | shared files and order | owner | status |
| --- | --- | --- | --- | --- | --- |
| A | Dose and simultaneous bands | X204, X205, X206, X270, X272 | none | Claude batch A thread, 2026-12-22 | closed 2026-12-22, cleverly-tmle PR #1243 |
| D | Refusals and input checks | X196, X197, X247, X251, X252, X253, X300, X303 | none | claude/project-thread-1g6v3h | done: merged as cleverly-tmle PR #1241 on 2026-12-22, all eight rows closed |
