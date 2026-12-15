<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqMXWbTALDQx337NB4mEGL5p)_

<!-- Guides: docs/development/contributing.md and docs/development/pull-requests.md -->

## What this changes

This pull request carries X131 Parts B and C. Part A landed with Fix-21 (#1082). Part C's
branch is built on Part B's, so the two merge together.

### Part B: local calibration of continuous-time survival curves

X131 Part B adds a local calibration test of a continuous-time survival fit's curves, with its
registered study `survival-calibration-local`.

Part A's censored PIT is a global test. It passes a curve that equals the law given fewer
covariates, such as one that omits an interaction. Under a calibrated curve, and censoring
independent of the event times given the arm and covariates, each row's censored PIT bin masses
have mean 1/B given its arm and baseline covariates, not only on average.

The new test works as follows:

1. It splits the rows in half.
2. On one half, it regresses each bin's mass on the arm and the covariates with a fixed
   histogram gradient boosting regressor.
3. On the other half, it studentizes the mean of `(c_i - w)^T (r(X_i) - w)`, read one-sided
   (Kim and Ramdas 2024, Lemma 2.1).

The test needs no model of the other curve.

Read first: the docstring of `cleverly.survival.diagnostics.local_calibration`, then the driver
`tests/studies/survival_calibration_local.py`.

- **Library.**
  - `src/cleverly/survival/_pit.py` adds `contributions`, `split_test` and `local_reading`. The
    study-only `_mutation` hook (`"same_half"`, `"permute_x"`) drives the M1 and M2 controls.
  - `src/cleverly/survival/diagnostics.py` adds `LocalCalibration`, `local_calibration(result, *,
    regressor=None, seed=None)` and `default_regressor()`. It also adds:
    - the arm coding;
    - the seed derivation from the fit's `random_state`;
    - the withheld texts (in sample, no data, no estimator, under 200 rows, a degenerate split);
    - the caveats;
    - the "where" table.
  - The test reads the censoring run up to the fit's last time, as Part A does on Fix-21's
    windowed fits.
  - `cleverly.plotting.calibration` draws a reading or the pair.
- **Licence.**
  - `VERDICT_EVIDENCE` adds `censored_pit_local/survival` and `/censoring` at rung L2. Each names
    F1 to F3 and its two power cells, one with one cause and one with two.
  - The scope is Part A's literal with the local kind and tag. The observed-share ranges are
    survival 0.1735 to 0.5685 and censoring 0.2355 to 0.636.
  - A verdict prints only with the default regressor. Any other reading prints its p-value with
    `passed=None` and a reason.
- **Study.**
  - P0 fixed the interaction sizes: INT55 0.55, INT55c 0.7, CINT and CINTc 0.55. It reran on the
    windowed fits and selected the same sizes.
  - Two cloud shards ran the declared run at ef741538. The merged result is in 73ea0236.
  - The earlier run before Fix-21 (5ecd9043) is a pilot only.
  - The oracle cells O1 to O3 and the mutation M1 read no fit. All 28,000 of their per-key rows
    reproduced that run's rows exactly, except `record_seconds`, as the declaration required.
- **Registration.** The study joins the evidence registry, descriptions, measured cell, interval
  and asymmetric audits, `EXEMPT_STUDIES`, the endpoint-gated verdict check, the validation grid
  and the method-evidence index, with its own page and fixture README.

#### Result

Every one of the 19 gated cells passes. No reading is a defect suspect.

| reading | survival run | censoring run |
| --- | --- | --- |
| size, fitted curves (F1 to F3, 3,000 each) | 0.0243 to 0.0320 | 0.0257 to 0.0297 |
| size, true curves (O1 to O3, 3,000 each) | 0.0457 to 0.0510 | 0.0367 to 0.0420 |
| power (D1, D2 / D3, D4; 1,000 each) | 0.993, 0.870 | 0.978, 0.935 |
| global censored PIT on the same fits | 0.023, 0.016 | 0.030, 0.018 |
| L1, n = 8,000 (reading) | 0.032 | 0.030 |
| M1, regression on the tested half (500) | 1 | 1 |
| M2, covariates permuted, D1's fits (1,000) | 0.035 | |

The primary sanity row passes: bias 0.00008, coverage 0.946, SE ratio 0.966.

### Part C: path calibration of longitudinal hazards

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
  - Fail-only verdicts (X179-F3, decision 2026-12-02): a covered reading of Part A's, Part B's or
    Part C's prints `passed=False` on a rejection at 5% and `passed=None` otherwise, with its
    `scope_sentence`. Plot and assessment wording key on the scope sentence. This is result-neutral,
    because the studies read rejections only.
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
  - Three cloud shards ran the declared run at b07f56f7, and the merge is f31e6f09.
- **Registration.** The study joins:
  - the evidence registry, descriptions, measured cell, interval and asymmetric audits;
  - `EXEMPT_STUDIES` and the endpoint-gated verdict check;
  - the validation grid and the method-evidence index, with its own page and fixture README.
  The design (`rows/X131/registration-C.md`) had an Opus review: 6 majors, all adopted in rev 2.

#### Result

Every one of the 62 gated cells passes. No reading is a defect suspect.

| reading | rates |
| --- | --- |
| size, fitted hazards (LF1, LF5 to LF7, CF1; 3,000 each) | 0.0003 to 0.018 |
| size, true hazards (LO1, CO1, CO2; 6,000 each) | 0.044 to 0.057 |
| per-step power, omitted covariate (LF2, LF3, CF2 to CF4) | 0.965, 0.992, 0.899, 0.858, 0.900 |
| global power, quadratic term (LF4h, LF4c) | 0.984, 0.875 |
| global power, change of effect at day 10 (CF5d at n = 4,000, CF5c at n = 8,000) | 0.947, 0.969 |
| mutations M1 to M3 (3,000 each) | at least 0.9993 |
| M4 controls, baseline history or permuted rows | 0.011 to 0.046 |
| LC, cluster sums / unit sums (global, per-step) | 0.0525, 0.0535 / 0.172, 0.068 |
| L1LD, L1CT at n = 8,000 (500 each) | at most 0.018 |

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

### Part B

- `tests/unit/test_local_calibration.py` and `tests/unit/test_survival_calibration_local_design.py`:
  passed.
- `tests/unit/test_survival_calibration_local_registry.py`: 27 passed. It refits one declared key
  through `local_calibration`, and checks the hand-written rates on the page, the grid row and the
  reference by phrase.
- `tests/unit/test_method_evidence.py -k "survival-calibration-local or survival_calibration_local
  or grid"`: passed.
- Documentation links, prose and API tests: passed.
- Regenerated: `survival-calibration-local` (73ea0236) at the declared commit ef741538.
- Implementation reviews (Opus):
  - The library part was reviewed and remediated earlier (`rows/X131/impl-B-review.md`).
  - The registration review found no blockers or majors. Its minors are fixed in e9b9b8ee:
    - the sentences name the interaction sizes;
    - phrase-level docs checks;
    - the licence text in nuisance-learners;
    - "conservative" in place of "mildly conservative".

### Part C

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
- Regenerated: `longitudinal-calibration` (f31e6f09) at the declared commit b07f56f7.
- Implementation reviews (Opus):
  - the library part: `rows/X131/impl-review-C.md`, remediated;
  - the registration design: `rows/X131/registration-C-review.md`, remediated in rev 2;
  - the registration implementation: `rows/X131/impl-review-registration-C.md`, remediated (constant censoring nodes read descriptive, a visit cap below the units' visits reads descriptive, builder and cap witnesses, page rates pinned, X131 moved to the delivered roadmap).

## Docs

Part B:

- `docs/technical-reference/method-evidence/survival-calibration-local.md` (new), its index
  entry and its validation-grid row.
- `docs/technical-reference/continuous-time-survival.md`: the local calibration subsection and
  its registered scope.
- `docs/technical-reference/nuisance-learners.md`, `validation-methods.md`, `index.md`.
- `docs/user-guide/plots.md`, `survival-exact-times.md`.
- `docs/api/methods.md`, `object-index.rst` and `plotting.md`.

Part C:

- `docs/technical-reference/method-evidence/longitudinal-calibration.md` (new), its index entry
  and its validation-grid row.
- `docs/technical-reference/longitudinal-tmle.md`, `continuous-time-longitudinal.md`: the
  calibration sections and their registered scope.
- `docs/technical-reference/continuous-time-survival.md`: the return type.
- `nuisance-learners.md`, `validation-methods.md`, `index.md`.
- `docs/roadmap.md` and `docs/roadmap-delivered.md`: X131 moves to the delivered items.
- `docs/user-guide/plots.md`, `survival-exact-times.md`, `docs/api/methods.md`.

Docs-waiver: docs/development/pull-requests.md: the only change is three test modules joining the artifact tier list in tests/tiers.py; the page's rules are unchanged.
Docs-waiver: docs/development/testing-strategy.md: the tier rules are unchanged; three modules join an existing tier.
Docs-waiver: docs/user-guide/refutation.md: it does not mention the censored PIT or the local test; the change adds verdict rows for a nuisance-curve diagnostic, not a refutation.
Docs-waiver: permute_x: a value of the study-only private `_mutation` hook of `_pit.split_test`; users never pass it.
Docs-waiver: same_half: a value of the study-only private `_mutation` hook of `_pit.split_test`; users never pass it.
Docs-waiver: docs/user-guide/assessment.md: assessment.py only iterates the readings' new mapping; the page does not describe the censored PIT pair or its type.
Docs-waiver: docs/user-guide/survival-exact-times.md: its continuous-time survival readings and their licences are unchanged; it does not index the readings, so the mapping needs no change there.

`python -m tests.docs_impact --worktree` passes against main. `sphinx-build -W` passes.

### Shared-test edits


- `tests/unit/test_method_evidence.py`: `censored_pit_local` joins `ENDPOINT_GATED_PROPERTIES`.
  Each published row's verdict is recomputed from its own count through the driver's
  `reading_verdict`. A reading must carry the diagnostic role, and a gated row must not.


- `tests/unit/test_method_evidence.py`: `path_calibration` joins `ENDPOINT_GATED_PROPERTIES`.
  Each published row's verdict is recomputed from its own count through the driver's
  `reading_verdict`. A reading must carry the diagnostic role, and a gated row must not.
- `tests/unit/test_survival_calibration_local_registry.py` reads `local_calibration`'s mapping.
- `tests/unit/test_survival_calibration_continuous_registry.py`, `test_survival_calibration_local_registry.py`,
  `test_censored_pit.py` and `test_local_calibration.py` now pin the fail-only verdict. A licensed
  non-rejection is `None` with its scope sentence, where it used to be `True`.
- No threshold was changed and no assertion was loosened.

Merge order: after Fix-21 (#1082), which is on main.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass (changed files)
- [x] `mypy` passes on the changed `src/` modules
- [ ] `pytest -q -n auto --dist loadgroup`: not run in the cloud session (project rule); the targeted suites above pass and CI runs the full suite
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `nox -s docs` passes
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XdJwfuVCjUYzujWWy
