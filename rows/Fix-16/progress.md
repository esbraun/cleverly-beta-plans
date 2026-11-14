# Fix-16 progress

One dated entry per step, newest last.

- 2026-11-14: row opened.
- 2026-11-14: stage A (point treatment) implemented, cleverly-tmle `c92ad0c` on
  `claude/project-thread-jl10mo` (base `80895cf`), pushed.
  - What: `mechanism_law` on `KnownMechanism.law` (and the field only on `KnownNodeMechanisms`);
    `KNOWN_WEIGHTED_LAW_REFUSAL` (DataError, INVALID_DECLARATION) at `_build` (from_frame,
    from_arrays), `with_known_mechanism`, and again in `TMLE._refuse_known_compositions` for a
    container built by `replace`; keyword on TMLE.fit/_prepare, `cleverly.tmle`, PointTreatment
    (+ `_check_prepared` compares `law`), DRTMLE companion carries it. `"sample"` route in
    `fit_nuisances` (v = w/g0(A|W), `cross_fit_companion(..., mean_one_weights=True)`,
    `TiltedPropensity`, IPSI/policies on the estimated path, `diagnostics["tilt_effective_n"]`,
    no `treatment_fits`). Predicate `divides_by_declaration` at every section-4 point site as
    amended by 12.8; refusals `KNOWN_SAMPLE_DRTMLE_GUARD/EVALUATION_REFUSAL`,
    `KNOWN_SAMPLE_ADAPTIVE_IPTW_REFUSAL`, `unweighted_tilt_refusal` (12.5).
  - Tests: new `tests/unit/test_known_mechanism_weights.py` (30 tests: W1 all point entries incl.
    hand-built container, W1b, W2-W9, W11, W12). `WeightedCellClassifier` and `ReplicaFolds`
    moved into `_known_mechanism_support.py`. Call sites given `mechanism_law="target"`:
    test_learned_rule_ep (2), test_adaptive_iptw_refute/status/support, test_omitted_variable_
    plugin_limits, test_stratified_drtmle_exact, tests/studies/canonical_adaptive_iptw.py (law WT),
    tests/studies/support_cases.py. E9 moved to W2; simulated-confounding spy takes **options.
  - Validation: ruff format/check clean over the tree; `mypy` (configured, 240 files) clean;
    1674 passed in the required targeted set (new file, known-mechanism, learned-rule EP,
    AdaptiveIPTW exact/refusals/refute/status/support, refusals incl. before-the-nuisance-fit,
    sweep coverage, plot matrix, provenance, serialization, documentation_api); 750 passed in
    support_rows + sensitivity files; an earlier batch of 24 point files passed apart from the
    sites fixed above. W2 bit for bit: the E9 fit at `80895cf` and the `"target"` fit now give
    identical hex psi, variance and sum |IC| for all 12 estimands. Source mutations (file copied
    with sha256, restored and re-hashed): v -> w (5 tests fail), dropped g0 factor (7), raw
    predicate (7), DRTMLE guard refusal removed (1), raw fingerprint test (1), learner refusal
    removed (2).
  - Decisions:
    1. **Plan W3 mutation is wrong (reported, test corrected).** normalize(g0 r) with
       r = P_v(A|W), v = w/g0, equals P_w(A|W) for *any* positive g0, since
       P_v(A=a|W) ∝ P_w(A=a|W)/g0(a|W). So `"sample"` is exact on the case-cohort law too;
       the reading decides known vs estimated (robustness to the outcome learner, efficiency),
       not consistency when the classifier is right. W3 now asserts target exact, target with
       the as-drawn arm shares misses, and sample exact (both g0 choices). Section 2.2's
       "design information" argument is about what r must learn (flat when g0 = g_s and w hardly
       reads A), not identification; the docs (stage B / docs step) should say so.
    2. Refusal and predicate key on non-constant weights (`np.ptp > 0`, 12.9); a `"sample"`
       declaration beside constant weights divides by g0 and reads known (W1b).
    3. `iptw.py:913` and `_has_known_keys` use the predicate instead of raw test + assertion:
       `_inference_status` can be asked before the preflight refusal, and the predicate is the
       correct answer there; the fold-slab sites in `_nuisance.py` assert no TiltedPropensity.
    4. `mechanism_law` without a declaration is refused (DataError) at the constructors and
       PointTreatment; at `TMLE.fit` beside a prepared container without `treatment_
       probabilities=` it is a ValueError (the container carries its own law).
    5. Plasmode draws carry `law`: the drawn A* is independent of the resampled w given W, so
       both readings are valid there; carrying keeps the validated configuration.
    6. Simulated confounding adds `tilt_estimated` and a report line under `"sample"`; the data
       summary and `CausalData.__repr__` drop "known" under `"sample"` (no new vocabulary).
    7. The 0/1 exemption is longitudinal only (point declarations lie in (0, 1)); stage B.
  - `nox -s docs` (sphinx -W) succeeded.
  - Still open: test_summary_contract (3,206 cases) and test_capability_row_sweep not run here;
    `available_methods` on a design cannot know weights are non-constant, so DRTMLE(guard) and
    AdaptiveIPTW show available and refuse at fit under `"sample"`; stage B items unchanged.
- 2026-11-14: stage B (longitudinal, sweep and plots, docs) implemented, cleverly-tmle `a081220`
  on `claude/project-thread-jl10mo`, pushed.
  - What: `mechanism_law` on `LongitudinalData.from_frame` / `from_long_panel` /
    `from_time_to_event` / `with_known_mechanisms`, `panel.from_long_panel`, `LTMLE.fit` (SDR, IPSI)
    and the `LongitudinalTreatment`, `TimeToEvent`, `LongPanel` designs (`_check_prepared` compares
    it). `KNOWN_NODE_WEIGHTED_LAW_REFUSAL` with the per-node 0/1 exemption (1e-12) and the
    constant-weight exemption. Per-node predicates `divided_*_at` / `tilted_*_at` at every
    longitudinal site (sequential, `_known_factors`, `_resolve_tilts`, gformula, fingerprint,
    Markov placebo, simulated confounding, `_setup.py`, product bound, fold-support preflight).
    `"sample"` nodes: tilt classifier on the at-risk rows with v = w / declared chance, mean one
    per training fold, composed normalize(g0 r); retention r at each plan's history, r0 at the row
    (12.6). Unweighted-learner refusal; LTMLE odds tilt on a sample node refused (12.3).
  - Tests: new `tests/unit/test_known_mechanism_weights_longitudinal.py` (23: W1, W1b, W10, W12);
    repeats witness design `known_sample`; sweep kinds `tmle_known_sample_weights`,
    `ltmle_known_sample_weights` (named in mutations M3 and M8); plot matrix families;
    `test_sample_plots`, `test_sample_operations` in the point file. Source mutations (copied with
    sha256, restored, re-hashed): dropped g0 (5 fail), v -> w (6), fit_rows ignored (1),
    retention at observed design (1), g-formula composition dropped (1). Every-row training is a
    monkeypatch control.
  - Validation: ruff format/check clean; mypy clean (240 files); 1817 passed in the verify set
    (new files, long-horizon, known node, SDR/IPSI/gformula, node bounds, placebo, simulated
    confounding longitudinal, weighted longitudinal, time-to-event, panel, docs API, provenance,
    serialization); 1673 passed earlier in the broad longitudinal batch; repeats + mixed-node 185;
    sweep/plot targeted 178; prose 0 undecided; `nox -s docs` succeeded.
  - Decisions:
    1. **Plan 12.6 estimate-level mutation cannot fail.** Predicting r at the observed design
       instead of the plan design changed no estimate (difference exactly 0) for LTMLE, SDR
       (static, early, stochastic at either node) and IPSI (x1, x2, x12): no shipped estimator
       reads a tilted factor where the plan history differs from the observed one. The plan
       convention is implemented; the witness is mechanism-level
       (`test_w10_the_tilted_retention_is_read_at_each_plan_s_history`).
    2. On the SMART law g1 = 1/2, so a dropped g0 is invisible at node 1; the g-formula witness
       sits at node 2, where the tilted factor equals g2 but the classifier alone is 1/2.
    3. The degenerate exemption is per node for the route too: a 0/1 node is divided by under
       "sample". Tilted retention nodes leave pooled censoring and are fitted per node; a tilted
       retention of 1 for a unit that left is refused. `TiltedNodeModel` keeps SequentialIPW
       from reading a tilt as a GLM factor. Markov placebo law: "target", or "sample" when a
       retention is tilted (the placebo treatment is independent of history and w, the
       retention is not). `PanelLayout` has no law field (the container carries it).
    4. Data-summary header: "known mechanism" when a treatment node is divided, or for a
       censoring-only declaration when a retention is divided.
    5. No changelog file exists (release notes are drafted at release from the template), so no
       entry was added; the commit message carries the change.
  - Still open: Kish ESS of v is recorded on the point route only (12.11), not per longitudinal
    node; evidence.md row waits for the study; full test_capability_row_sweep (all kinds x
    mutations, > 25 min) and test_summary_contract not run here; variable_importance takes no
    declaration, so the reading never reaches it.
- 2026-11-14: impl-review fixes (B1, M1, m1 to m5, n1), cleverly-tmle `b4ddef4` on
  `claude/project-thread-jl10mo`, pushed.

  | finding | status | change | evidence |
  | --- | --- | --- | --- |
  | B1 | fixed | `data-design.md`: non-response weights (1 / chance of answering) moved to the `"target"` paragraph as loss before the weights undo it; `"sample"` example is now an analysis weight on arm and covariates applied to the randomized rows (`analysis_weighted`, column `analysis_weight`, added to the doc-runtime prelude). Grep of `src/` and `docs/` found no other page or docstring that used a non-response example for `"sample"` (study.py, causal_data.py, known_mechanism.py docstrings already say randomization before sampling for `"target"`) | `test_documentation_runtime.py -k data-design`; prose 0 undecided; mechanical reader report PASS (1645/2000 words) |
  | M1 | fixed | new `test_w10_the_g_formula_draw_score_with_a_declaration_is_the_composed_law_s_score` (binary, binary with odds tilt, three levels; central finite difference of the composed log-likelihood vs `draw_score(offset=log g0)`) and `test_w10_a_g_formula_sample_fit_with_glm_matches_the_target_fit_on_the_tilted_law` (`GLM()` at node 1, declaration constant; `"sample"` psi equals a `"target"` fit declaring `P_w(A1 \| L0)` to 1e-8, differs from the raw declaration; spy asserts the offset reaches `draw_score`) | mutations (sha256 restored): offset branch removed -> 3 fail; `- shift[:, 0]` removed -> 2 fail; caller passes `offset=None` -> 1 fail |
  | m1 | fixed | `Mechanism.tilt_effective_n` (by node column) filled by `_categorical_node` and `_retention_factor` from the Kish ESS of v on `fit_at` | `test_w10_each_tilted_node_records_the_effective_sample_size_of_its_weights` (A1, C1, A2 by hand; C2 0/1 absent; target empty) |
  | m2 | fixed | spies on `_nuisance.fit_on_rows`: point cross-fitted 5 folds with `LogisticRegression(C=0.1)`, longitudinal 2 folds x 3 tilted nodes | `test_w9_the_tilt_weights_have_mean_one_in_each_training_fold`, `test_w10_each_tilt_classifier_trains_on_weights_of_mean_one`; mutation flag off -> both fail |
  | m3 | fixed | longitudinal-tmle.md: "A treatment or retention factor reads the classifier at each plan's history and the declaration at the observed row" | matches `_composed(declared, values)` |
  | m4 | fixed | `IdentifiedEffect.available_methods`: `_estimated_declaration()` (CausalData, declared, not `divides_by_declaration`) makes `adaptive_iptw` -> `KNOWN_SAMPLE_ADAPTIVE_IPTW_REFUSAL`, `drtmle` -> `KNOWN_SAMPLE_DRTMLE_GUARD_REFUSAL` (point only). Decision: `DRTMLEMethod(guard=())` is then refused by the study too; it is the TMLE fit (W11), which `method="tmle"` gives | `test_w11_available_methods_reports_the_sample_refusals_of_a_study` (treatment and covariate weights; target keeps both) |
  | m5 | fixed | data-design.md and point-treatment-tmle.md: under `"sample"`, a weight reading Y undoes randomization in the weighted rows (no causal reading without a further argument); a weight on (A, W) keeps it (factorisation shown in the reference) | review |
  | n1 | fixed | refute.py placebo detail: when the Markov placebo law is `"sample"` (tilted retention), says the refit estimates each node's weight-tilted mechanism from the kernel | `test_w12_the_placebo_report_names_the_refit_s_reading` (both cases) |

  - Reader review: mechanical report PASS. Fresh persona and accuracy reviewer subagents were not
    available in this session (no agent tool); the section was self-checked against the persona
    card and the claims against the code (`P_w(A|W) ∝ g0 π / π = g0` for a correct non-response
    weight; `∝ g0 w(A,W)` for an analysis weight). A fresh persona round remains open if the
    maintainer wants it.
  - Validation: ruff format/check clean; mypy clean (240 files); 932 passed (both known-weight files, three g-formula files, adaptive IPTW API/refusals, causal study, known treatment mechanism, refusal paths, capability row predicates); 693 passed (sweep coverage, plot matrix, documentation API and runtime, longitudinal refutation); prose 0 undecided (ledger unchanged); `nox -s docs` succeeded.

- 2026-11-14: design-review fixes, every finding adopted (M1 to M3, m1 to m7, n1 to n4).
  Redeclaration commit cleverly-tmle `26b53828` on `claude/project-thread-jl10mo`, pushed; the
  runner brief's RUN_COMMIT is now `26b53828`.
  - Cells: 26, all gated. New: `sample_misspecified` gated on its bias at all four labels (the
    direct witness of the tilt, calibration published ungated); `target_reading_control/lw_n4000`
    and `sample_misspecified/lw_n4000` with an intercept-only node-one regression;
    `tilt_misspecified/sw_n4000` (W2-only tilt, correct Q) and its `both_misspecified/sw_n4000`
    control. Exact control limits: SW -0.033047, LW +0.455021 (closed form, MC-checked), both
    wrong -0.034797; pilot -0.0329 to -0.0331, +0.4549, -0.0346.
  - LW: five-fold cross-fit with `q_bounds=(-25, 25)` (P(|Y| > 25) < 1e-30, guarded in the
    design test). The `"target"` LTMLE refused a declared cumulative product below 0.01 on a rare
    pilot draw, so LW `g_bounds` moved to (1e-4, 1.0); smallest products over 3.2 x 10^7 rows are
    about 0.007 declared and 0.0009 tilted, so the bound never binds (tested).
  - Pilot: LW block rerun (8,000 draws, 3 fits) and the two SW tilt fits on the sw_4000 draws.
    LW gated cell: SE ratio 0.998, coverage 0.9496, bias -0.010 SD, spread 0.748.
  - Sizing on the log-scale SE half (m2): R = 4,000 stays the rule's value; family pass 0.956
    predictive, 0.988 plug-in; SW n = 1,000 calibration binds (0.970 predictive). Budget 0.65
    CPU-h of fits, about 30 to 45 min wall at 4 jobs.
  - Brief: keepalive by `timeout 240 tail -n 5 -f`, `EXIT=` status line written by the job, logs
    and scratch under `~`, checkpoint path and the lost-checkpoint relaunch, own-session
    trailers, report filtered to gated rows.
  - Open for the guide's owner (review m4): `guide/studies.md` "Design rules" asks distinct
    seeds for check and control cells, while `docs/development/method-benchmarking.md` 409-411
    asks shared seeds for paired controls; this study keeps shared draws per size.
  - Validation: design test 51 passed; smoke gate passed (2 draws); study provenance, declared
    run, property loops, study drivers, declared rules, property differential and runner parity
    tests passed; the bindings search bound 9 of 9 clauses.

- 2026-11-14: run registered. cleverly-tmle `4e062801` (merge of origin/main) and `323c1298`
  (registration) on `claude/project-thread-jl10mo`, pushed.
  - Merge: kept both sides of the sweep's benchmark-refusal set and the plot matrix. After X100
    part 1 the LTMLE-shaped families (`ltmle_known_sample`, and main's own `hazard_msm`,
    `hazard_mtp`, which failed on main) draw overlap and calibration, refuse balance under X103
    and learners with the no-nuisance message, as `ltmle_repeats` does.
  - Registered: record in `registered()`; evidence page `method-evidence/known-mechanism-sample-weights.md`
    (generated accuracy/properties tables, measured values, six limits); grid row; support rows
    `T55` (point, fixed weights, stacked) and `G62` (LTMLE, bounded continuous, complete,
    cross-fitted) with cases; descriptions; families bias-gated in `document.py` and
    `test_method_evidence.py`; `SAME_DRAW_FAMILIES` entry for the declared paired design;
    clause bindings by slug (search on committed rows, 9 of 9); interval-audit screen row
    (neutral); evidence.md rows, technical-reference index, point and longitudinal Weights
    sections and data-design cite the study. No comparator (stated).
  - Provenance: record docstring and merged `longitudinal/estimator.py` declared result-neutral
    (LW fits bitwise equal at `26b53828` and the merged tree). `regenerate.py` inserts the repo
    root on `sys.path` (not hashed; siblings also need PYTHONPATH, unchanged).
  - Validation: ruff format/check clean; mypy clean (244 files); design test, provenance,
    support rows, interval audit 923 passed; known-weight tests, sweep coverage, plot matrix,
    X100 plots, continuous-survival assessment, declared run, runner parity 828 passed;
    documentation API + sweep known-sample kinds 308 passed; `test_method_evidence.py -k slug`
    60 passed and its 31 global tests passed; property differential for the slug 74 passed;
    prose 22 findings, 0 undecided (ledger unchanged); `nox -s docs` succeeded.
  - Not run: full `test_method_evidence.py`, full capability row sweep, full property
    differential (CI job).
- 2026-11-14: coordinator follow-up, cleverly-tmle `72f96f9e`: support-key qualifier
  `tilted_mechanism` (point: `estimates_declared_tilt`; longitudinal: `tilts_node_declarations`);
  `T55` and `G62` require it. Before registration ordinary weighted cross-fitted TMLE/LTMLE fits
  read experimental (nearest T02.binary / G04); after registration they read T55/G62; with the
  qualifier they read experimental again, and the study's fits keep T55/G62. Checks: support
  rows/key, known-weight tests, design, provenance, sweep coverage, plot matrix, documentation
  API, check summaries 1491 passed; summary contract -k qualifier/known/weight 98 passed;
  method evidence -k slug 60 passed; capability sweep known_sample 22 passed; prose 0 undecided;
  docs build passed.
