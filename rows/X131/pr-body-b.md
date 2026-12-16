<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqMXWbTALDQx337NB4mEGL5p)_

<!-- Guides: docs/development/contributing.md and docs/development/pull-requests.md -->

## What this changes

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
  - Fail-only verdicts (X179-F3, decision 2026-12-02): a covered reading of Part A's or Part B's
    prints `passed=False` on a rejection at 5% and `passed=None` otherwise, with its
    `scope_sentence`. Plot and assessment wording key on the scope sentence. This is result-neutral,
    because the studies read rejections only.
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

### Result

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

## Evidence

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

## Docs

- `docs/technical-reference/method-evidence/survival-calibration-local.md` (new), its index
  entry and its validation-grid row.
- `docs/technical-reference/continuous-time-survival.md`: the local calibration subsection and
  its registered scope.
- `docs/technical-reference/nuisance-learners.md`, `validation-methods.md`, `index.md`.
- `docs/roadmap.md`: Part B ships.
- `docs/user-guide/plots.md`, `survival-exact-times.md`.
- `docs/api/methods.md`, `object-index.rst` and `plotting.md`.

Docs-waiver: docs/development/pull-requests.md: the only change is two test modules joining the artifact tier list in tests/tiers.py; the page's rules are unchanged.
Docs-waiver: docs/development/testing-strategy.md: the tier rules are unchanged; two modules join an existing tier.
Docs-waiver: docs/user-guide/assessment.md: assessment.py only changes how the nuisance_models detail words a censored PIT verdict; the page does not describe the censored PIT readings or their wording.
Docs-waiver: docs/user-guide/refutation.md: it does not mention the censored PIT or the local test; the change adds verdict rows for a nuisance-curve diagnostic, not a refutation.
Docs-waiver: permute_x: a value of the study-only private `_mutation` hook of `_pit.split_test`; users never pass it.
Docs-waiver: same_half: a value of the study-only private `_mutation` hook of `_pit.split_test`; users never pass it.

`python -m tests.docs_impact --worktree` passes against main. `sphinx-build -W` passes.

### Shared-test edits

- `tests/unit/test_method_evidence.py`: `censored_pit_local` joins `ENDPOINT_GATED_PROPERTIES`.
  Each published row's verdict is recomputed from its own count through the driver's
  `reading_verdict`. A reading must carry the diagnostic role, and a gated row must not.
- `tests/unit/test_survival_calibration_continuous_registry.py`, `test_censored_pit.py` and the
  Part B tests pin the fail-only verdict. A licensed non-rejection is now `None` with its scope
  sentence, where it used to be `True`.
- Guards main added while this waited, each with its reason:
  - `tests/unit/test_few_cluster_reference.py` `ALLOWED`: `survival/_pit.py`'s one-sided normal p-value, a diagnostic and not an interval.
  - `tests/unit/test_assessment_cache_budget.py`: the split's seeding sites, which take a `SeedSequence` from `_local_seed` and never `None`, and the split regressor's direct fit, a post-fit check that is never cached.
  - `tests/unit/test_keep_learners_sites.py` `ALLOWED`: `split_test`, a post-fit check that keeps nothing.
  - `tests/canonical/clause-bindings.csv`: the three witnesses the property-differential search found for `survival-calibration-local`.
  - `interval-audit-screen.csv` and `asymmetric-audit-screen.csv`: the study's rows from `screen_row`.
- No threshold was changed and no assertion was loosened.

Merge order: after Fix-21 (#1082), which carried Part A and is on main. Part C follows in its own pull request.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass (changed files)
- [x] `mypy` passes on the changed `src/` modules
- [ ] `pytest -q -n auto --dist loadgroup`: not run in the cloud session (project rule); the targeted suites above pass and CI runs the full suite
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `nox -s docs` passes
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XdJwfuVCjUYzujWWy
