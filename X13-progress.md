# X13 progress (implementation agent)

Worktree: C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13, branch agent/beta-x13,
stacked on agent/beta-x12 (62300372 at start; includes main d7727727).
Venv: worktree .venv (cleverly.__file__ under the worktree, checked).

## Log

- 2026-10-06 start. Read brief, plan rev 2, review. Reproduced the no-censoring crash with
  `_x13_review_probe.py` (ValueError: This solver needs samples of at least 2 classes).
- Crash fix implemented: `cross_fit_predictions(..., constant_folds=[])` (fold with one target value
  on its positive-weight rows fits no learner, predicts that value; `_ConstantFit`), and
  `fit_mechanism` short-circuits a censoring node with no censored eligible unit
  (`_retains_every_eligible_unit`): factor exactly 1, `censoring_observed` ones, no diagnostics,
  `Mechanism.no_censoring_nodes` / `no_censoring_folds`. Nuisance report: omission reasons
  `LONGITUDINAL_NO_CENSORING`, `LONGITUDINAL_NO_CENSORING_IN_FOLD` (exported from
  `cleverly.assessment`). Tests `tests/unit/test_no_censoring_node.py` (6, incl. two mutation
  controls that remove the guards and see the solver crash return).
- Study-move check (plan step 3): every registered censoring law has per-node censoring
  probability >= 5% (survival_grid_law p_c <= 0.95; make_longitudinal* expit(2.2..2.4) ~ 0.9),
  with hundreds of at-risk rows per node and training fold, so P(no censored eligible unit) is
  below 1e-10 per node-replicate; and every glm-type censoring learner would have crashed, which
  would have failed the run. The guard fires only where the engine crashed, or where a learner
  returns exactly 1 on a constant target (CellMeans; pinned bit-identical by
  `test_the_fixed_factor_is_what_a_learner_that_accepts_the_target_returns`). No study moves.
- A3: `tests/canonical/survtmle/Dockerfile` (rocker 4.5.2 digest, CRAN archive tarball sha256
  d2867992...ce23d0) builds in ~1 min; image cleverly-survtmle:1.1.1 (manifest list
  sha256:8818824733a5...). Smoke `_x13_survtmle_smoke/smoke.R`: method="mean", glm.ctime with
  numeric I(t==k) indicators, Gcomp=TRUE initial estimate all run on R 4.5.2. No fallback needed.
- Commit 1e05ac49: crash fix. Commit f25a9459: held design (data/regimen/sequential/estimator/study/
  validation), from_time_to_event + to_time_to_event, TimeToEvent design, grid horizons/rmst/rmtl/
  curve/to_frame time column, make_point_survival + point_survival_truth (truth checked against
  n=40k cell-mean fits: max |z| <= 2.05 over 9-18 names), exact laws tests/discrete_law_point_survival.py
  (+ test_point_survival_law, test_point_end_of_study_law, test_point_policy_mtp: all identities
  hold to ~1e-15; D5(b) point-TMLE reduction holds). Regression subset (2695 tests) green except
  docs/api pages for TimeToEvent and make_point_survival (docs phase).
- Reader sites changed (plan 2.1): data.policy_names/policy_frame/history_design/encode_assignment,
  regimen._resolve_plan (held nodes never policy/MTP), resolve_regimens(held=) + _held_plan (R9),
  sequential.preflight_mechanism_support (skip held, decision_name), fit_mechanism (held branch),
  validation._longitudinal_nuisances (LONGITUDINAL_HELD_DECISION), study._check_prepared,
  _identify_longitudinal (treatment=data.treatment_names; history one decision), estimator
  bootstrap_design_kind (held -> None), LongitudinalConfig.describe (held line, grid line).
  regimen.policy_density/_resolve_mtp_node/refuse_continuous_assignments index node 1 only.
- Trap found: a cyclic quarter-grid hazard gives every arm the same risk at the last node (blind
  witness). Exact law now uses explicit tables (HAZARD/SPLIT) with distinct arm curves.
- Commit 2717dfab: converter tests (R1-R11 each before any learner), mutation controls (floor
  binning, censor-first map, cause swap, third arm, per-node rule re-evaluation, penalised
  learner witness). e2e tests/e2e/test_point_survival.py. architecture-invariants: held-node and
  no-censoring-node rules.
- Commit 95015153: studies A (point-treatment-survival, survtmle) and B
  (point-treatment-survival-crossfit, no comparator) declared, registered, design tests green.
  DEVIATIONS from plan, declared before any run:
  * Seeds: plan's 20261010/11/12 are used by other studies -> A 20261060/2026106001,
    B 20261061/2026106101, C 20261062/2026106201.
  * Study A primary = S1 (survival, report visits 1,3,5) and S2 (competing, visits 2,4) only:
    the equivalence harness needs reference rows for every primary cell, so S3 (three arms+L),
    S4 (continuous), S5 (end of study), RMST, weighted and clustered are property cells
    (interval_calibration / clustered_inference), as the plan's "unpaired" column implies.
  * Clustered cell: 25 clusters of 80 sharing W1,W2 (make_point_survival(cluster_size=)), not
    40x50: with W-sharing only, the exact IID/cluster SE ratio at m=50 is 0.81-0.84 > the 0.80
    control ceiling; at m=80 on risk[arm0@5] it is 0.733 (pinned). 25 clusters -> Student t
    (J-2 df) intervals, above MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS=20.
  * Weighted cell weight 1 + W1/2 (whole-number weights trigger WeightingWarning).
  * Initial estimates: cleverly's steps[0].initial is the node-1 regression of targeted
    pseudo-outcomes, survtmle Gcomp=TRUE is the pure untargeted recursion; they agree at t=1
    (1e-12) and differ ~1e-3 later. Targeting witness = each side's own displacement (>0 on all
    rows in the 4-replicate smoke). Paired estimates agree to ~5e-5 (smoke _x13_smoke_A).
  * Study A property families: double_robustness (survival_t5, 4x1200), root_n (1k/2k/8k x800,
    1k control), interval_calibration (survival_t5 9600; rmst_5 from same fits; competing_t4,
    three_arm_t3, continuous_t4, end_of_study, weighted_t5 1600 each), power (4000 x 800,
    exact power ~1), clustered_inference (1600), simultaneous all_reported (15 params, 9600).
    Study B: DR 4x1200, calibration survival_t5 9600 + three_arm_t3 1600, joint band.
  * Exact efficiency bounds by support enumeration (point_survival_common.efficiency_sd),
    checked against large-n IC SDs (all within MC error).
  * Control limits (8 draws x 8k): A both_wrong 1.121+-0.173, B (5 folds) 1.476+-0.191.
  * Failure probes (streams 0-19): zero failures in every fit set of A and B.
  * Timing: fits 0.03-0.5 s; A Python ~2-3 CPU-h, B ~2 CPU-h (far under the plan's 16).
    survtmle R side: 4 replicates of both scenarios in well under a minute on 4 cores.
- Commits 69944c35 + 049809b8: study C (point-treatment-survival-policies, lmtp) declared and
  described. FINDING: lmtp with trt of length 1 evaluates every node's regression at the shifted
  treatment, i.e. applies a non-idempotent policy once per node (minus-one sat +0.02 above truth
  and cleverly at visit 5 in the smoke). The plan/review's "lmtp trt length 1 = native held MTP"
  is therefore not the held estimand. The pairing uses K copied treatment columns with the
  shift at node 1 and identity after (Diaz 2023 Def. 1); with it lmtp == cleverly to ~1e-4
  (smoke _x13_smoke_C, 3 reps). New adapter tests/canonical/lmtp_held_survival_adapter.R
  (shared adapters untouched). Study C plans renamed "natural course", "baseline policy",
  "baseline minus one" (natural/mtp already described elsewhere). Policy q(1|W)=0.5+0.25W1+
  0.25[W2>=2] (contrast -0.037 at visit 5); the first draft (0.25+...) gave a contrast of 0.002.
  Exact bounds checked against 20k-row IC spreads (5%) in all three design tests; this caught a
  bug in the enumerator (shifted() read the dose law for the binary law), fixed.
  Calibration cells only (policy_t5, mtp_t5; 1,600 each), failure probe 0.
- Docs drafted (not yet committed): longitudinal-tmle.md (held design, time-to-event input,
  no-censoring node, grid RMST, bootstrap kind), user-guide/longitudinal.md (TimeToEvent
  example, executed by test_documentation_runtime), evidence.md (3 rows + RMST row),
  scope-and-refusals.md (R9 as a different question, R11 as wrong by construction with the
  closed-form bias test), references.md (Benkeser 2018, survtmle), method-benchmarking.md
  (survival comparator survey), validation-methods.md + results-assessment.md (omission
  reasons), technical-reference/index.md row, API pages (TimeToEvent, make_point_survival,
  point_survival_truth), EXAMPLE_TARGETS += cleverly.TimeToEvent.
- Commit 88364cc5: docs (sphinx -W clean twice; prose ledger 0 undecided, unchanged). Merged
  local agent/beta-x12 (c89e6e4c) as 60a978bd, clean. Post-merge: mypy + ruff clean; regression
  subset (5,033 tests, -n 4) green except docs/examples/interventions.ipynb x2 (X12's pending
  notebook regeneration, not X13).
- Budget smoke (declared before any run; time x declared replicates x 1.25):
  properties A 2.6, B 2.7, C 0.5 CPU-h; primary 20-rep smokes with R: A 77 s, C 89 s wall on 4
  cores -> A primary ~8.6, C primary ~9.9 CPU-h (R dominates). Total ~25 CPU-h < plan's 42.
- Registered-study artifact tests (test_method_evidence, test_study_provenance manifest test)
  fail for the three unrun studies exactly as for X12's unrun studies; expected until the runs.

## STATUS 2026-10-06: ready for impl review (branch agent/beta-x13, not pushed)

Remaining steps, in order:
1. Impl review; remediate.
2. After X12 merges: `git merge origin/main`; roadmap edits (plan step 10): delete the X13 row
   and section; X14 dependency -> "the shipped point-treatment survival design", add tmle3
   ed72f8a as a part (b) candidate with the same-grid note; X6 link + note that concrete
   stochastic interventions map to a held design plus F1; X22 gains survtmle `bounds=`; record the
   lmtp trt-length-1 finding where X14/X6 cite lmtp; grep `X13` and `#x13-` and fix every hit
   (docs/roadmap.md links from evidence.md/index.md use X14 anchor only).
3. Push agent/beta-x13 (run guard), then run sequentially, one heavy run at a time, nothing
   else on the machine:
   `python -m tests.canonical.point_survival.regenerate`,
   `python -m tests.canonical.point_survival_crossfit.regenerate`,
   `python -m tests.canonical.point_survival_policies.regenerate`.
   Red-cell policy (declared in the module docstrings): band -> band-finite-sample; clustered ->
   the X24/X25 cluster owner; paired lmtp row -> X12 owner of that comparator; other ->
   X13-finite-sample (new roadmap owner row, only if a cell is red). No re-run with more
   replicates, margins or a new law; a failed replicate fails the run.
4. Post-run: method-evidence pages for the three studies (documents named in each StudyRecord),
   validation-grid rows, claims.py quotes, red-cell ledger, descriptions for any new keys,
   manifests; then the full fast suite (`pytest -q -n auto --dist loadgroup`), `nox -s docs`,
   prose --update, and the PR body (reword the acceptance: D1 survtmle replaces tmle3; D7 "outside
   the grid" = R1/R11; lmtp pairing via copied columns).

## Impl-review remediation (2026-10-06), X13-impl-review.md 14 findings

- #1 study C: module docstring + REFERENCE_METADATA["reference_construction"] now name trt of
  length K (copied columns, identity after node 1). Pre-run declaration change.
- #2 continuous held dose: `continuous_treatment: bool` added to `from_time_to_event` and
  `TimeToEvent` (reconciled in `_check_prepared`). Tests: held Shift(0.5) == copied
  DynamicRegimen((Shift, Shift(0), Shift(0))) bit-exact once copied columns enter each regression
  once (`_FirstCopy` learner wrapper; a penalized fit on duplicated columns otherwise differs ~1e-4,
  censoring included); densities node 1 only. Long continuous fit == wide held continuous fit.
  evidence.md row text fixed.
- #3 event-free node: engine reads a node regression whose fitted rows hold one value as that
  value (`sequential.constant_target`), no learner, fluctuation skipped when initial == value
  (else the bounded logistic moves 0 to 5e-4). Outer-fold training complement with one value
  likewise (old fold-level refusal gone; preflight now checks followers only). Omission
  `LONGITUDINAL_CONSTANT_TARGET` (record gains regimen/cause/horizon). `msm=` refuses a cell
  whose followers hold 0 or 1 (CapabilityError); a constant inside (0,1) (intercept-only Dummy
  carried back) still fits. Tests: tests/unit/test_event_free_node.py (risk 0, IC 0, omission rows,
  no one-valued learner fit, n_folds 1 and 2; mutation constant_target->None moves risk off 0;
  MSM refusal). e2e tests that expected refusals rewritten (horizon w/o events -> 0, horizon-2
  equals horizons=(2,) fit; cause w/o events -> 0; rare cause fits at 2 folds). Study comments in
  ltmle_survival(_crossfit)_properties / crossfit_longitudinal_msm_properties note the refusal
  they cite no longer applies (declared sets unchanged; comment-only).
- #4 R9 parametrized (static, rules, policies, MTP+Shift(0)s, DynamicRegimen of labels).
- #5 `resolve_regimens(held_nodes=)`: repeated static plan must be length 1 or K; (1,1) on K=3
  now gets the shipped "assigns 2 arm(s) but the data has 3 treatment node(s)" DataError.
- #6 `_check_prepared`: default-grid check for grid=None, causes vs cause_labels/event_codes,
  continuous flag. Test added.
- #7 doc: "every censoring time is at least g_1". #8 censoring names `time>=g`. #9 all getattr
  fallbacks in validation/longitudinal.py removed (incl. densities). #10 CausalStudy docstring.
  #11 initial_estimate paragraphs in study A and C docstrings (pre-run). #12/#13 comments.
- Checks: ruff/mypy clean; nox -s docs (-W) passes; prose --update leaves the ledger unchanged.
  Targeted pytest -n 4 (longitudinal/point/doc/study subset of tests/unit + e2e ltmle and
  point_survival): every failure is either the unrun studies' artifacts (method_evidence,
  study_provenance, red_cell_ledger for point-treatment-survival*, policy-point-mtp,
  longitudinal-mtp, shift-policies) or docs/examples/interventions.ipynb tutorial checks, which
  fail on HEAD before this change too (X12 notebook). Full fast suite needs > 58 min at -n 4;
  deferred to the post-run step as planned.
- Committed 98cf2535 "Read an event-free node as hazard zero and close the X13 review".

## STATUS 2026-10-07: impl-review remediated; next = steps 2-4 above (after X12 lands)

## Registered-study replay of the constant reading (2026-10-07)

- A/B on canonical-ltmle property cells (first replicate of every spec): the general reading
  (any one-valued target) moved the intercept-only (Dummy) cells by 3.3e-16 with 18 triggers;
  with the reading disabled the replay was bit-exact. Fix (commit after 98cf2535): read only
  targets that are all 0 or all 1 (`sequential.constant_target`); msm= refusal and the
  omission follow; witness `test_a_constant_inside_the_unit_interval_is_not_read` (kills the
  general-reading mutant). Rerun: canonical-ltmle 0.0, triggers 0.
- Instrumented replays after the fix (counters on constant_target and fold-level _ConstantFit):
  * `replay_committed` primary, 5 replicates, 15 longitudinal studies: triggers 0 everywhere;
    max gap 1.7e-15 (longitudinal-msm), within the tool's documented cross-platform noise
    (identical code path when nothing triggers). full-refit-bootstrap and default-bands: the
    tool does not support them (draw_and_fit unpack error).
  * property replay (first replicate per spec): canonical-ltmle, longitudinal-msm,
    canonical-ltmle-crossfit, canonical-ltmle-survival, canonical-ltmle-survival-crossfit,
    canonical-ltmle-competing: all 0.0 diff, triggers 0. default-bands probe hit the 2 h limit
    (stopped). Modules without a payload/replicate API (weighted, categorical, stochastic
    categorical, crossfit MSM, clustered, few-cluster, competing-crossfit) not replayed.
- Why no committed row can move: the 0/1 reading fires only where the old code refused (a
  one-class classification node or fold, so no committed run reached it) or on a pseudo target
  all 0 or all 1, which a bounded fluctuation in [5e-4, 0.9995] cannot carry back. No study moves;
  nothing to regenerate.

## Merged origin/main (X12, 30fa501e) — 2026-10-07

- Merge f30a8c6d, no conflicts. ruff/mypy clean; X13 + X12-adjacent tests (468) pass at -n 4,
  including test_density_bins_consistency and the continuous held-dose tests under the new
  growing-bin density default. docs -W and prose tests pass.
- Constant-target replay re-run after the merge: primary replay_committed (5 reps, 16
  longitudinal studies incl. longitudinal-mtp) triggers 0, gaps unchanged (max 1.7e-15 noise;
  longitudinal-mtp 0.0); property replay (6 studies) all 0.0, triggers 0.
- Roadmap (plan step 10) committed: X13 row and section removed; X14 dependency + tmle3 ed72f8a
  part (b) candidate with the same-grid note + held-design start; X6 concrete -> held design,
  stochastic -> known policy at node 1; X22 (h) survtmle bounds. X14/X6 cite no lmtp, so the
  trt-length-1 finding stays in study C's docstring. No `X13`/`#x13-` hits left (only the
  declared red-cell owner name `X13-finite-sample`).
- Pushed agent/beta-x13. Study runs A, B, C wait for the orchestrator's go (X12 S2 first).

## Study A first run aborted; learner fix (2026-10-07)

- Run 1 of A (8cbce09a) stopped: `QuasiBinomialGLM` raised "quasibinomial IRLS did not converge".
  Scan of all 1,600 primary replications: competing 189, 1008, 1302, 1398 raise. Replication 189:
  W1 = 0 cell with no event of one cause at one node -> W1 coefficient diverges (step ~0.01 at
  iteration 100), deviance settled at 94.018982 (quasi-complete separation). R glm returns it
  with a warning. Diagnosis: test-learner defect (red-cell rule (a), in the shared test learner).
- Fix f1a8743a: on non-convergence, keep the last iterate with QuasiBinomialSeparationWarning when
  the relative deviance change |D_k - D_{k-1}| / (|D_k| + 0.1) < 1e-8 (R glm.control); else still
  raise. Converging fits: same iterates (only the raising branch changed); test_fractional_glm
  pins bit-identity against the old loop on 6 laws, the separation case, a not-settled control
  (max_iter=2 still raises), and replication 189 now fits with finite estimates/SEs.
- Proof no other study moves: replay_committed (5 reps) over the 25 registered studies whose
  modules use the learner with the separation warning as an error: branch taken nowhere; gaps
  0 to 1.8e-15 (the documented cross-platform noise; same code path). fold-evaluated-cvtmle,
  repeated-crossfit-tmle, default-bands, full-refit-bootstrap: the tool cannot replay them
  (unpack error); for them the bit-identity test is the argument.
- Post-fix scan of A/B/C primaries: 0 failures; separated fits A 4 (competing 189, 1008, 1302,
  1398), B 0, C 2 (mtp 1003). Declared in each study docstring (fresh declaration, pushed).
- Run 2 of A launched on f1a8743a (all cores).

## Study A published (run 2, 35c27d86) — 2026-10-07

- Gates: performance 42/42 pass; equivalence 21/21 pass, reference valid; properties 34/35.
- Red: interval_calibration/weighted_t5__correctly_specified. Failing criterion: SE-ratio
  interval 0.9807-1.0762 not inside the band (0.93, 1.07) (point 1.0269). Coverage 0.9569
  (0.942-0.969) inside (0.92, 0.98); reported-efficiency ratio 1.0007 (0.99995-1.00145) and
  empirical-efficiency ratio 0.9745 (0.930-1.020) both inside (0.90, 1.10); bias equivalent.
- Diagnosis: no defect. The reported SE equals the weighted efficiency bound to 0.07%, and the
  empirical spread's interval contains the bound, so the estimator and its curve are calibrated
  to the bound; the SE-ratio interval at 1,600 replications is wide enough (half-width ~0.048)
  to reach past 1.07 from a point of 1.027 (empirical SD 2.5% below the bound, inside its own
  interval). Route: finite-sample / Monte Carlo resolution -> reporting under the declared
  owner `X13-finite-sample` (owner row to add in docs/roadmap.md). No margin or budget change.
- Study B launched: PID 30060, log cleverly-beta-plans/_x13_runB.log (+ .err).

## Study B published (b06a42a8) — 2026-10-07

- Gates: performance 17/17; properties 11/12 (no reference, so no equivalence rows).
- Red: interval_calibration/three_arm_t3__correctly_specified. Failing criterion: empirical
  efficiency interval 1.010-1.108 not inside (0.90, 1.10) (point 1.058). Reported efficiency
  1.067 (1.059-1.076) is inside the band; SE ratio 1.008 (0.965-1.056) and coverage 0.957 pass.
- Diagnosis (probe cleverly-beta-plans/_x13_b_probe.py, fresh seeds 9,100,000+, study fit and
  bound): reported SE / bound = 1.0003 in sample at n=2000 (60 reps) -> bound and truth right
  (rules out c); cross-fitted n=2000: 1.0822 at 5 folds (60 reps, SE of mean 0.022), 1.0554
  at 10 folds; n=8000 5 folds: 1.0085 (40 reps, 0.0012); n=8000 in sample 1.0009. The excess
  shrinks with the training-fold size and vanishes with n, and the SE ratio stays calibrated
  (reported and empirical inflate together) -> (d) finite-sample cost of cross-fitting the
  saturated cell means of the three-arm law with a post-baseline covariate (many cells per
  training fold), not a fold-local update (a) or a mis-scaled curve (b), both of which would
  persist at n=8000. Route: reporting, owner X13-finite-sample. No band change.
- Study C launched: PID 20676, log cleverly-beta-plans/_x13_runC.log (+ .err).

## Study C passed; local finishing work (2026-10-07, uncommitted)

- C gates: performance 36/36, equivalence 18/18 (reference valid), properties 6/6. No red.
- Commit+push of C's artifacts was DENIED by the auto-mode classifier ("Out-of-Place
  Publication"); orchestrator took it to the user. Nothing committed since b06a42a8. Hold.
- Local, uncommitted: three pages (point-treatment-survival.md, cross-fitted-point-treatment-
  survival.md, point-treatment-survival-policies.md) filled by `tests.studies.evidence.document`;
  method-evidence index toctree; validation-grid rows (names = record names); technical-reference
  index row; evidence.md rows (no longer "pending"); red_cells.py OWNERS X13-finite-sample (2
  cells) + roadmap owner row; red-cells.md regenerated; B docstring separation paragraph
  corrected (B fits cell means, the learner rule does not reach it; result-neutral). Evidence
  gates for the 3 studies + ledger + prose/doc API tests pass; prose ledger unchanged; nox docs
  passes; ruff/mypy clean; no CRLF. Draft PR body: cleverly-beta-plans/X13-pr-body.md.
- Still to do after the user's decision: commit + push C artifacts and the local work; merge
  origin/main; full fast suite -n auto (machine held by X12-s2); push.

## Pushed after user approval (2026-10-07)

- 388acb2c study C artifacts (LF verified); 7809aeba pages, grid rows, red-cell owner, B docstring.
- origin/main had no new commits (merge no-op). ruff/mypy clean; targeted evidence, ledger,
  provenance, prose and learner tests: 806 passed, 73 skipped at -n 2.
- Pushed agent/beta-x13 to 7809aeba. Remaining: full fast suite at -n auto once X12-s2 frees the
  machine; then open the PR with cleverly-beta-plans/X13-pr-body.md.

## Follow-ups after PR #270 merged red (2026-10-07/08)

- PR A #271 (agent/beta-x13-rootpin, 109d380b): TimeToEvent in the pinned root set; API, contract
  and documentation tests 2433 passed at -n 2. Not merged.
- PR B (agent/beta-x13-followup from origin/main 5149315d), in progress:
  * F2: new parameter status `constant_node_plugin` (PARAMETER_STATUSES; sits beside the fit's
    status; inference_status() mixes it by precedence; reported_status() = fit status).
    Stamped per parameter in `_estimates` when `sequential.constant_nodes(fit)` is non-empty, and on
    contrasts reading such a fit; rmst/contrast inherit it; bands exclude it; DataWarning once per
    fit; summary stars the plug-in spread with "not reported"; curve/to_frame show the status and
    NaN intervals. Roadmap F31 + status table row. Witness + mutation in test_event_free_node.py.
  * F6: SequentialStep.constant_folds / StitchedInitial.constant_folds; omission
    LONGITUDINAL_CONSTANT_TARGET_IN_FOLD (folds field); e2e rare-cause witness + mutation.
  * F3: B page cites _pooled_targeting; diagnostic tests/diagnostics/x13_crossfit_three_arm/ (seeds
    = original probe seeds 9,100,000 + 1,000 i + r) — run pending.
  * F4: owner-row closure requires a pre-declared sizing rule. F5: structural argument in the
    learner docstring (verified: no study puts QuasiBinomialGLM in SL or a bootstrap refit).
  * Registered-study check: no committed row in any study has std_error == 0; scanning A/B/C
    primaries for constant-node parameters (n_jobs=2) — pending.
- PR #271 merged (a0dab44b, CI green). PR B opened as #274 (agent/beta-x13-followup, merged
  origin/main 572501b8 first; head f0494317). Scans: A/B/C primaries 0 constant-node parameters;
  46,400 property draws 0 constant nodes (positive control flags); no committed row has SE 0.
  Diagnostic reproduces 1.0003/1.082/1.055/1.0085. Full fast suite not run (machine shared).
- PR #274 review remediation (71266cef, pushed; body updated with remediation + audit tables):
  CausalStudy _narrow_bands filter (+e2e test & mutation), incidence_total per-row status (+test &
  mutation), architecture-invariants rewrite + docstrings, assess() note, flagged-reference test
  (+drop-base mutation), exact fold-read pin (reviewer's every-fold mutation now fails), wording,
  study A weighted diagnostic (tests/diagnostics/x13_weighted_calibration, SE ratio 1.022,
  coverage 0.957), omission text, curve plug-in columns, warning cap. 8768 passed at -n 2.
  origin/main has since moved (#275); not merged into the branch.
- PR #274 merged after re-check fixes (e5f0d599; CI 9/9 green).
