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
