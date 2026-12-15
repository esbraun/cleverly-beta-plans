<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqMXWbTALDQx337NB4mEGL5p)_

<!-- Guides: docs/development/contributing.md and docs/development/pull-requests.md -->

## What this changes

X131 Part C reads the calibration of a longitudinal fit's own hazards along each unit's observed
path. It covers `LTMLE`, `SurvivalCTMLE`, SDR, IPSI and Riesz-TMLE fits, and `ContinuousLongitudinalTMLE` fits. It
registers the study `longitudinal-calibration`, which licenses the verdicts.

`censored_pit(result)` and `local_calibration(result)` now return a dict keyed by clock on every
family:
- `"survival"`;
- `"censoring"`;
- in continuous time, `"visit"`.

There are two readings:
- **The global reading** bins each path's censored PIT interval. The interval is a coupling with a
  unit-rate Poisson clock, and it is Czado's randomized PIT per step. The reading tests the bin
  masses with a Wald test on unit or cluster sums.
- **The per-step reading** regresses each at-risk step's residual $dN - \hat\lambda$ on the unit's
  full observed history on half of the units. It reads the other half's unit sums one-sided (Kim
  and Ramdas 2024, Lemma 2.1). The global reading is calibrated for any filtration, so it cannot
  see a covariate omitted after baseline; the per-step reading is there for that.

Read first:
- the plan, `rows/X131/plan-C.md` rev 4 in cleverly-beta-plans;
- then `cleverly.survival._path_calibration`;
- then the path branches of `censored_pit` and `local_calibration` in
  `cleverly.survival.diagnostics`;
- then the driver `tests/studies/longitudinal_calibration.py`.

- **Library.**
  - `_pit.py`: `path_intervals`, `groups=` and `weights=` on the Wald reading, and `step_test`.
  - `_path_calibration.py`: the `Clock` arrays of the longitudinal family, read off the record with
    no refit.
  - `ContinuousLongitudinalTMLE` gains a clock pass after the fit, `record.clocks` (`ClockRows`). It
    predicts each fold model of the largest cap for its own held-out units at the observed design,
    at about the cost of one targeting pass, and the memory guard counts it.
  - `CensoredPIT.curve` and `LocalCalibration.curve` take `"visit"`, and `LocalCalibration` gains
    `form`. Part A's and Part B's callers, tests, docs and plot paths use the mapping.
  - Refusals and withheld clocks follow plan-C section 2.6.
  - Fail-only verdicts (X179-F3): Part B (#1156) brought them to Parts A and B; this extends them
    to the path readings, so a licensed non-rejection prints `passed=None` with its
    `scope_sentence`.
- **Licence.**
  - Two new instruments, `path_pit` and `path_step`, with one rule per clock and nine L2 rows.
  - A row covers a composition only where the study ran both a passing fitted size cell and a
    passing power cell (`check_scope_containment`).
  - `path_calibration_configuration` reads the scope axes. `_longitudinal_axes` is factored out of
    `_longitudinal_configuration` with no estimand.
  - A fit whose treatment is decided at more than one node reads descriptive before the registry
    is asked.
  - On a licensed reading the clock notes go to `caveats`.
- **Study.**
  - P0 fixed the effect sizes on Fix-21's windowed fits and moved the continuous-time drift cells
    to $n = 4000$ and $n = 8000$.
  - An Opus study design review and a post-window check came first.
  - Three cloud shards ran the declared run at b07f56f7 (merge f31e6f09). After it, X171-F7
    (#1144) changed the `ContinuousLongitudinalTMLE` window (baseline previous treatment 0.5 and a
    `1{k=0}` column), so CF1's refit no longer reproduced. An Opus check
    (`rows/X131/study-C-f7-check.md`) chose a full rerun with no pilot. The rerun ran at 041cd884,
    which pins the window width and the column the laws read, and a plain-likelihood
    `LogisticRegression` mechanism; its merged result is 21a66c04.
  - The LTMLE cells (LF*, LO1, L1LD, LC, M1 to M3) and the true-hazard CT cells (CO1, CO2)
    reproduce the first run. Every fitted CT cell moved; the table below gives the rerun.
- **Registration.** The study joins:
  - the evidence registry, descriptions, measured cell, interval and asymmetric audits;
  - `EXEMPT_STUDIES` and the endpoint-gated verdict check;
  - the validation grid and the method-evidence index, with its own page and fixture README.
  The design (`rows/X131/registration-C.md`) had an Opus review: 6 majors, all adopted in rev 2.

#### Result

Every one of the 62 gated cells passes. No reading is a defect suspect.

| reading | rates |
| --- | --- |
| size, fitted hazards (LF1, LF5 to LF7, CF1; 3,000 each) | 0.0003 to 0.018 (CF1 0.0007 to 0.0143) |
| size, true hazards (LO1, CO1, CO2; 6,000 each) | 0.044 to 0.057 |
| per-step power, omitted covariate (LF2, LF3, CF2 to CF4) | 0.965, 0.992, 0.888, 0.849, 0.891 |
| global power, quadratic term (LF4h, LF4c) | 0.984, 0.875 |
| global power, change of effect at day 10 (CF5d at n = 4,000, CF5c at n = 8,000) | 0.948, 0.967 |
| mutations M1 to M3 (3,000 each) | at least 0.9993 |
| M4 controls, baseline history or permuted rows | 0.011 to 0.046 |
| LC, cluster sums / unit sums (global, per-step) | 0.0525, 0.0535 / 0.172, 0.068 |
| L1LD, L1CT at n = 8,000 (500 each) | at most 0.024 |

The primary sanity row passes: bias -0.0002, coverage 0.952, SE ratio 1.006.

Licensed:
- both readings of the event and censoring clocks of `LTMLE` hazard fits on six-node survival
  panels with a treatment decided at baseline;
- the per-step reading of the three `ContinuousLongitudinalTMLE` clocks;
- the global death reading at $n \ge 4000$ and the global censoring reading at $n \ge 8000$.

Descriptive, because no power cell ran them:
- competing risks, `SurvivalCTMLE`, end-of-study outcomes;
- clustered or weighted fits, declared censoring nodes;
- the global visit reading;
- SDR, IPSI, Riesz-TMLE and `SurvivalDRTMLE`.

## Evidence

- `tests/unit/test_longitudinal_calibration_registry.py`: 71 passed. It checks:
  - containment, the share ranges and wider rows;
  - the rates in the sentences and pages;
  - refits of LF1, LF5, LF6, LF7 and CF1 keys through the public readings, which reproduce
    the recorded p-values;
  - the multi-node treatment and explicit-regressor cases.
- `tests/unit/test_path_calibration.py`, `test_censored_pit.py`, `test_local_calibration.py`,
  `test_continuous_longitudinal.py`, `test_longitudinal_calibration_design.py`, and Part A's and
  Part B's registry tests: passed.
- `tests/unit/test_method_evidence.py -k "longitudinal-calibration or longitudinal_calibration or grid"`:
  passed.
- A smoke of LF1, LO1 and CF1 keys through `key_record` after the licence wiring reproduces their
  committed records exactly.
- Regenerated: `longitudinal-calibration` (21a66c04) at 041cd884, after X171-F7 moved the CT fits.
- The interval and asymmetric audit screens and the clause bindings gain the study's rows
  (`path_calibration`: control rejection/0.5, power se_low, size rejection/0.1).
- Implementation reviews (Opus):
  - the library part: `rows/X131/impl-review-C.md`, remediated;
  - the registration design: `rows/X131/registration-C-review.md`, remediated in rev 2;
  - the registration implementation: `rows/X131/impl-review-registration-C.md`, remediated (constant censoring nodes read descriptive, a visit cap below the units' visits reads descriptive, builder and cap witnesses, page rates pinned, X131 moved to the delivered roadmap).

## Docs

- `docs/technical-reference/method-evidence/longitudinal-calibration.md` (new), its index entry
  and its validation-grid row.
- `docs/technical-reference/longitudinal-tmle.md`, `continuous-time-longitudinal.md`: the
  calibration sections and their registered scope.
- `docs/technical-reference/continuous-time-survival.md`: the return type.
- `nuisance-learners.md`, `validation-methods.md`, `index.md`.
- `docs/roadmap.md` and `docs/roadmap-delivered.md`: X131 moves to the delivered items.
- `docs/user-guide/plots.md`, `survival-exact-times.md`, `docs/api/methods.md`.

Docs-waiver: docs/development/pull-requests.md: the only change is two test modules joining the artifact tier list in tests/tiers.py; the page's rules are unchanged.
Docs-waiver: docs/development/testing-strategy.md: the tier rules are unchanged; two modules join an existing tier.
Docs-waiver: docs/user-guide/refutation.md: it does not mention the censored PIT or the path readings; the change adds verdict rows for a nuisance-hazard diagnostic, not a refutation.
Docs-waiver: docs/user-guide/survival-exact-times.md: its continuous-time survival readings and their licences are unchanged; it does not index the readings, so the mapping needs no change there.
Docs-waiver: docs/user-guide/assessment.md: assessment.py only iterates the readings' new mapping; the page does not describe the censored PIT pair or its type.

`python -m tests.docs_impact --worktree` passes against main. `sphinx-build -W` passes.

### Shared-test edits


- `tests/unit/test_method_evidence.py`: `path_calibration` joins `ENDPOINT_GATED_PROPERTIES`.
  Each published row's verdict is recomputed from its own count through the driver's
  `reading_verdict`. A reading must carry the diagnostic role, and a gated row must not.
- `tests/unit/test_survival_calibration_local_registry.py` and Part A's and Part B's callers read
  the readings' mapping.
- `tests/unit/test_assessment_cache_budget.py`: `_DIRECT_FITS` counts two direct fits in
  `survival/_pit.py` (`split_test`, `step_test`); `tests/unit/test_keep_learners_sites.py` allows
  `step_test`; the quantile allow-list of `test_few_cluster_reference.py` names both tests. Each is
  a regressor fit inside a calibration reading, not a nuisance fit of the estimator.
- No threshold was changed and no assertion was loosened.

Merge order: after Part B (#1156).

## Checks

- [x] `ruff check .` and `ruff format --check .` pass (changed files)
- [x] `mypy` passes on the changed `src/` modules
- [ ] `pytest -q -n auto --dist loadgroup`: not run in the cloud session (project rule); the targeted suites above pass and CI runs the full suite
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `nox -s docs` passes
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XdJwfuVCjUYzujWWy
