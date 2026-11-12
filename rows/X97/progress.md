# X97 progress

One dated entry per step, newest last.

- 2026-11-11: row opened.
- 2026-11-11: local research session read the 12 brief sources first-hand; findings in `sources.md` (verdict first).
- 2026-11-12: stage 1 (plan section 7 steps 0 to 3) implemented on cleverly-tmle
  `claude/project-thread-guuuq5`, pushed: `0dcce18` (refactor onto `_pooled_targeting`),
  `351e083` (TMLE `score_assessment`, `compare=`, refusals, both defect fixes, support tables,
  summary), `3f586f8` (tests T1 to T17). Plan anchors re-checked: `git diff f22208d8 3d16b52`
  is empty for every cited `src` and test file.
  - **T15 record.** Step 0: a scratch script (`t15.py`, deleted) run in a worktree at
    `f22208d8` (`PYTHONPATH=<worktree>/src:<worktree> OMP_NUM_THREADS=1
    OPENBLAS_NUM_THREADS=1 python t15.py capture pre.npz`) saved 96 arrays: on the
    `_misspecified()` fixture of `test_targeting_curves.py` (score `W1 + 0.1 W2`), `_target`'s
    `tau`, `targeted`, `one_step` and span record, the estimates, standard errors and 200
    half-sample draws; on `targeting-curves` cell H, replicate 0 of the property stream
    (`targeting_curves_properties._draw("H", 0)`) fitted through `study.fit_group` with the
    curve captured by a spy, the targeted and one-step scores, span, estimates, standard
    errors, band and 2,000 half-sample draws. A second capture at `f22208d8` compared equal
    (the capture is deterministic). At branch head `0dcce18`, `python t15.py compare pre.npz`:
    "compared 96 arrays; not bit-equal: []", exit 0 (`np.array_equal`, `equal_nan=True`).
    `tests/unit/test_targeting_curves.py`: 81 passed.
  - **Witness numbers reproduced** (six-cell law, computed through the code): TMLE error
    1.6e-14 (difference) and 8.1e-14 (log ratio); plug-in miss 0.963 and 2.115;
    psi12 -0.180, psiL12 -0.0189; mutation (a) 0.0316 and 0.0084; (b) 0.224; T2 separate-fit
    miss 0.00148 and 0.00241; T8 identity 4e-15 and 3e-14, initial one-step against TMLE
    0.060 and 0.894, untruncated-covariate break 0.211 and 0.137. Fitted span ranks 3, 8 and 5.
  - **Source mutations** (file copied outside the repo with its sha256, restored and the hash
    checked): the paired sign reversed fails T1, T2 and T3 on both scales (6 tests); the
    difference-scale paired curve built with tau in place of D-tilde fails T1 and T5.
  - **Decisions.**
    1. *Mutation (c) misses by 2.115, not the reviewer's 0.076/0.087.* The plan says the
       log-ratio loop reports the beta the last covariate used (2.4), so with the alternation
       frozen the reported calibration is the projection of Qbar^0, not of the frozen Qbar*.
       The risk rows are exact under freezing (their columns never read beta, oracle g), so
       only the calibration rows can see (c); the test reads the max over all rows. Mutation
       (c) is applied by setting `effect_curves.DEFAULT_MAX_OUTER` to 0 (no round runs).
    2. *T2's, T3's and T4's mutations are computed in the test, not monkeypatched.* T2 fits the
       two scores separately and asserts their difference misses the joint paired row; T3 and
       T4 assert the size of the term a wrong builder would drop or reverse. Each is the
       same quantity the monkeypatch would produce.
    3. *Summary wording.* The plan's METHOD line ("one pooled fluctuation ...") fails the
       summary contract, whose `INTERNAL_TERMS` bans "fluctuation" and "pooled". It reads
       "TMLE: an ATE fit's outcome model, updated once for all rows", and the full report's
       span section is titled "Model update". The paired row prints its parameter as
       `risk_difference` (the score column reads `S - SB`) so the table fits the width.
    4. *`to_frame()` status columns.* Each row's `support` and `support_reason` (filled on
       every row) are the status; no duplicate `status` column. `ScoreAssessment.status` and
       `status_reason` hold the worst label and its reasons, as `TargetingCurve` does.
    5. *`SCORE_PAIRED_MEASURED` is a mapping* in the form of `SCORE_ASSESSMENT_MEASURED`
       (plan: a frozenset with comments), so a supported paired row names its studies as
       evidence and T14's registry test reads its groups. Supported reasons say "Validation
       studies measure this configuration: ...".
    6. *`PooledFit` returns the AIPW weights and `y`*, not `D*`, so the targeting curve keeps
       its `gamma_star` expression byte for byte (T15); the span record is built by each caller.
       `TARGETING_SPAN_RTOL` moved to `_pooled_targeting` and is re-exported under its name by
       `targeting_curves`; `_clever_propensity` became `_pooled_targeting.clever_propensity`
       and the two targeting tests that patch it were updated.
    7. *T14 registry test* skips a study whose `properties.csv` is not committed, so the
       `score-assessment` groups skip until step 7 and the `conditional-projection`
       `assess_score_2k` cells are checked now (they pass, on the one-step run).
    8. *The paired point is computed by its own formula* (R(s1) - R(s2) from the augmented
       risks), not as the difference of the single rows, so T1 checks the formula and T2 the
       joint fit.
  - **Validation.** `ruff format .` (2146 unchanged) and `ruff check .` clean; `mypy` (231
    files) clean; targeted tests: the new module, `test_conditional_contrast`,
    `test_targeting_curves(_design)`, `test_plotting_targeting`, `test_band_scale`,
    `test_ep_contract`, `test_ep_assessment_design`, `test_fold_targeted_cvtmle_study`,
    `test_estimator_contract`, `tests/e2e/test_variants.py`: 489 passed, 7 skipped (T14
    registry, score-assessment); `test_summary_contract -k conditional`: 120 passed;
    `test_documentation_api`: 264 passed; doctests of `effect_curves`, `_pooled_targeting`,
    `targeting_curves` and `assess_score` pass; numpydoc checks of `docs/conf.py` clean on
    every new or changed public object. One `assess_score_2k` sample through
    `conditional_projection.fit_group` (not a study run): 0.17 s per fit.
  - **Still open for later steps.** `_support_rows.EXEMPT_STUDIES` gains `score-assessment`
    only when the study is registered (`test_support_rows.py:173` requires every exempt slug
    to be registered); it is an allow-list other rows edit. Open question 5 (refuse a fold
    scheme and `cv_evaluation` in `targeting_curve` too) is not built. Until both studies
    register, the support tables name `score-assessment` groups that have not run, and
    `assess_score_2k` reads `supported` on cells that measured the one-step.
