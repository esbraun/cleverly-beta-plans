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
