# X46 progress: repeated cross-fitting for longitudinal fits

Plan: `X46-plan.md` rev 2.1. Branch `claude/project-thread-hmaaex` in cleverly-tmle. Scratch:
`_x46/impl/`.

## 2026-10-14 stage 1 (library change, tests, docs)

Base: `300df99` (origin/main; the merge of origin/main into the branch was a no-op).

### Golden record and A/B

- Golden `repeats=1` record captured at `300df99` before any source edit:
  `tests/unit/_longitudinal_repeats_golden.py`, written by
  `tests/unit/_longitudinal_repeats_support.py:golden_records` (LTMLE, SDR, IPSI, MSM,
  survival, clustered, long-panel fits).
- Same-machine A/B dump at base: `_x46/impl/ab.py dump _x46/impl/ab_base.pkl` (18 fits: the
  seven fixture fits at two seeds each, plus the `ltmle_crossfit_properties.fit` and
  `longitudinal_incremental_common.fit` primary scenarios at two seeds). The builders are
  frozen in `_x46/impl/ab_support.py` so later edits of the test support cannot move them.
  A second base dump compared with the first at rtol=0: 0 differences (the dump is
  deterministic).

### Decisions (plan silent or adjusted)

(appended below as they are taken)

#### Decisions taken during implementation (2026-10-14)

1. Helper placement. `median_derived`, `median_covariance`, `transform_estimate` and the shared
   `repeat_spread` / `split_noise_lines` live in `inference/results.py`; `influence.py` cannot
   import them without a cycle. `median_bands` lives in `inference/multiplier.py`.
   `_median_adjusted_variance` (influence.py) is the one scalar helper behind the reported
   variance and the one-name `covariance()`.
2. `replay_recipe` is per draw (`LongitudinalRepeat.replay_recipe`); `LongitudinalResult` reads
   draw 0 through a property, like the other five read-through fields.
3. Score rows carry a one-based `draw` column (only when R > 1) instead of a `[draw r]` name
   suffix. Plan 1.1 named the suffix after `validation/score.py`; a column keeps the
   regimen/horizon/time columns machine-readable and the R = 1 frame byte-identical.
4. The MSM model is evaluated once before the draws: it reads labels and horizons only.
5. Preflight errors at R > 1 are re-raised by `_named_draw` ("draw r of R: ...", original type).
6. `describe()` prints "multiplier seed: X (drawn, random_state=None)" when the fit drew it.
7. `incidence_total()` at R > 1 uses the per-draw `linear_functional` route (`_linear`).
8. `truncation_curve()` on a repeated fit sums the truncated/evaluated score-cell counts over
   draws; psi per bound is precedence + median over the draw replays.
9. `CausalStudy` narrows `repeats[r].estimates` at R = 1 too (one draw, same names).
10. `test_each_draw_reproduces_a_single_draw_fit` covers 12 designs: the 7 golden fixtures plus
    weighted (weights_type/weights_estimated), competing risks, known mechanisms (SMART),
    MTP (continuous_treatment, density_bins, ratio), a `settings` design that moves every
    inference/bookkeeping keyword off its default, and `from_time_to_event`.
11. Registry: five tables in `test_longitudinal_repeats.py`. Every row cites a test function
    (refusals cite their refusal test). The data-declaration table introspects the `is_*`
    flags, the public classmethods of `LongitudinalData` (which include `from_time_to_event`,
    not in the plan) and the longitudinal designs in `CausalStudy.__init__`'s `design` hint
    (which include `TimeToEvent`, not in the plan). PointTreatment is excluded by name.
12. `test_status_is_the_precedent_of_the_draws`: "the matrix is labelled a diagnostic" is read
    as "covariance() returns a finite matrix and the level stays out of the band"; an ndarray
    carries no label.
13. `test_all_draws_preflight_before_any_learner`: law-D frame with A1 = 1 kept on two
    always-followers only (rows 7, 9), random_state=1: draws 1 and 2 separate them, draw 3
    puts them in one fold, so draw 3 fails `preflight_mechanism_support`.
14. `test_converged_reads_every_draw`: max_iter=1, tol=1e-6, random_state=3 gives per-draw
    convergence [True, True, False] naturally (no monkeypatch).
15. `test_unavailable_capabilities_keep_their_reason` compares the raised type and text at R = 1
    and R = 3 rather than requiring CapabilityError: `result.sensitivity.benchmark()` on a
    longitudinal fit raises `AttributeError: 'LongitudinalData' object has no attribute
    'is_continuous_treatment'` (sensitivity/_parameters.py:155) at R = 1 as well. Pre-existing,
    not X46; reported to the parent.
16. Transform refusal: `_transform_slope` warns `RuntimeWarning: invalid value encountered in
    log` before the refusal, as the single-draw path does. Left unchanged; the test filters it.
17. scope-and-refusals.md: the bootstrap refusal is a new "Not written yet" row; the SDR and IPSI
    ratio rows state the per-draw check; row 359 is scoped to point treatment. The n_folds=1
    and per-draw transform refusals are statements about the input and the sample, so they
    sit in the longitudinal-tmle.md refusal table only.
18. Roadmap: the X46 row and its section stay (coordinator override). No cross-reference to
    them went stale. The X46 section text "Longitudinal fits take `n_folds` only" is now out
    of date; left for the study stage, which closes the row.
19. methods-learners.md: the example of a refused point-only control is now `targeting_scheme=`.
20. user-guide/longitudinal.md example binds `repeated`, not `result`: the page's blocks share
    one namespace and a later block calls `truncation_curve()` on `result`.

#### Validation (2026-10-14)

- Same-machine A/B after every source edit: `_x46/impl/ab.py compare ab_base.pkl ab_new2.pkl`
  -> "18 fits compared at rtol=0; 0 differences" (`_x46/impl/ab_compare2.log`).
- New tests: `pytest tests/unit/test_longitudinal_repeats.py` -> 94 passed.
- Mutations M1-M16 (`_x46/impl/mutate.py`, log `_x46/impl/mutations.log`): each file backed up
  under `_x46/impl/mut_backup/`, mutated, named tests run, restored, sha256 verified equal to
  `_x46/impl/pre_mut_sha.txt`. All 16 turn every named test RED, each for the intended reason
  (M8 by the never-called `fit_mechanism`, M12 by the per-draw ValueError instead of the
  draw-named CapabilityError, M15 by the last-bit gap, M16 by "declares different inference
  statuses").
- ruff format / ruff check (whole tree): clean. mypy: "Success: no issues found in 114 source
  files".
- prose: 6 new paragraph-length findings fixed by splitting; `--update` -> 3 findings,
  0 undecided (all pre-existing).
- Fast suite `.venv/bin/pytest -q -n 2 --dist loadgroup` (`_x46/impl/fast1.log`): 19458 passed,
  305 skipped, 6 failed in 34 min. The 6 failures were `test_documentation_links.py` on six pages
  I was editing while the suite ran (it started before the docs commit and saw a link to
  `#repeated-fold-draws` before the target heading existed). Rerun on the final tree:
  `pytest tests/unit/test_documentation_links.py` passed; `pytest tests/unit/test_documentation*.py
  tests/unit/test_longitudinal_repeats.py` -> 2525 passed (`_x46/impl/docs_tests.log`).
- `nox -s docs` exits 1 with 161 warnings, all intersphinx `python:`/`numpy:` term and label
  resolutions in this sandbox. The same sphinx-build at `300df99` (worktree, same nox venv) gives
  the identical 161-warning set (`diff` of normalized warnings: empty;
  `_x46/impl/docs1.log`, `_x46/impl/docs_base.log`). The branch adds no warning.
- Commits pushed to `origin/claude/project-thread-hmaaex`: 0393f19 (library), 42f6a10 (tests),
  4c6b800 (docs).

## Stage 2: the study `longitudinal-repeated-crossfit` (2026-10-15)

### Commits (pushed to `origin/claude/project-thread-hmaaex`)

- 60d2e71 merge of origin/main (#299-#301), pushed.
- ebbd837 study drivers: `tests/studies/longitudinal_repeated_crossfit{,_properties}.py`,
  `tests/canonical/longitudinal_repeated_crossfit/{regenerate,part,README}`, driver test
  `tests/unit/test_longitudinal_repeated_crossfit_study.py` (4 tests: primary row contract at
  n = 2,000, chunked resume of `rate_2000`, part list, part scratch = driver scratch).
- 112dbaf sizing probe `tests/diagnostics/x46_sizing/run.py` and its reading (`reading.csv`,
  `rows.csv.gz` 3.5 MB, `bands.csv.gz`, `stability.csv.gz`).
- NOT committed: `tests/unit/test_longitudinal_repeated_crossfit_design.py` (copy in
  `_x46/study/staged/`). 79 pass, 4 fail, all law I (below). It is held until the law-I size is
  decided, so the branch's fast tier stays green.
- Staged, not applied: `_x46/study/staged/registration.patch` (registry entry, evidence page
  skeleton `repeated-cross-fitted-longitudinal.md`, validation-grid row with `RUN` placeholders,
  technical-reference index row, method-evidence toctree, longitudinal-tmle.md cross-reference,
  roadmap B4 row and X46 section deleted). `git apply --check` passes on 112dbaf. Apply it in
  the artifact commit; fill the grid row and descriptions (`tests/studies/evidence/descriptions.py`
  keys: implementation, scenarios, families `repeat_increment`, `single_draw_reading`,
  `split_displacement`, `ipsi_primary` and their cells; `test_method_evidence` names each one).

### Design decisions

1. Law I's primary rows are the property family `ipsi_primary` (n = 40,000, 1,600 reps), read by
   the three primary rules; a `StudyRecord` has one n.
2. Every property fit set goes through `replication.fit_replicates` with label
   `properties/<set>/<requested count>`; each replicate is a checkpoint under the driver scratch.
   Any recorded failure raises: main has no property failure accounting; `FAILURE_BOUND = 0.01`
   is declared for RM39b2 (whichever merges second migrates).
3. Per-part runs: `part.py --part <primary|fit set|stability_d|stability_i> [--first K]` writes
   into the declared run's own scratch (same resume key, same refusals); the declared run reuses
   every finished replicate. Same commit and same `LOCALAPPDATA` required (key includes HEAD).
4. Projection rule: X19's `projected` reads an SE ratio above 1 as 1. The design test keeps an
   excess at its reading (plan 5.4 rule 1 "not projected"); otherwise the C and M 2,000 witnesses
   and the plan's M numbers cannot be reproduced. Review.
5. Registration, page, grid and index rows wait for artifacts (tests require committed
   artifacts for every registered study); staged as above.
6. Slip: in stage 2 I ran `pkill -f "props_smoke.py 12"`, which matched my own shell (exit 144).
   No other process was affected.

### Smoke runs (scratch, not committed)

- Property smoke, budget 12 per set, all 11 sets, 2 jobs (`_x46/study/props_smoke12.log`):
  first pass 507 s, 912 rows, `summarize_properties` ran to the end; a second pass reused every
  set ("reusing 12 checkpointed replicates") in 1 s and returned identical rows.
- Primary smoke: `LOCALAPPDATA=_x46/study/localappdata python -m
  tests.canonical.longitudinal_repeated_crossfit.regenerate --replicates 20 --jobs 1 --output
  _x46/study/smoke_out`: 100 scenario fits, 56 s wall, 6 artefacts and a manifest written.

### Sizing probe reading (seed base 9,460,000; `reading.csv`)

| law | samples | calibration cell: bias (SD), SE ratio | pass at 3,600 / 4,800 / 6,000 | predictive at 6,000 |
| --- | --- | --- | --- | --- |
| D-LTMLE / D-SDR static | 2,000 | -0.012, 1.019 | 0.955 / 0.991 / 0.998 | 0.925 |
| D dynamic | 2,000 | -0.058, 1.011 | 0.992 / 0.999 / 1.000 | 0.969 |
| I x2 contrast (n = 40,000) | 600 | +0.138, 1.032 | 0.711 / 0.851 / 0.929 | 0.664 |
| I x0.5 contrast | 600 | -0.124, 1.041 | 0.427 / 0.574 / 0.696 | 0.557 |
| S h2 risk difference | 2,000 | -0.016, 1.023 | 0.911 / 0.975 / 0.994 | 0.889 |
| C static contrast | 1,600 | -0.027, 0.991 | 0.996 / 1.000 / 1.000 | 0.972 |
| M duration | 4,000 | -0.006, 1.018 | 0.958 / 0.992 / 0.999 | 0.968 |

- Family (independent product): 0.237 / 0.462 / 0.639 at 3,600 / 4,800 / 6,000 -> FAILS at 6,000
  because of law I. Without law I the seven cells give 0.989 at 6,000.
- Primary bias at 1,600: every D, S, C, M row 1.000; law I contrasts 0.611 (x2) and 0.801 (x0.5),
  means >= 0.988. FAILS. Under the same rule law I needs about n = 80,000 for the primary
  (0.944 at 60,000, 0.991 at 80,000). The x0.5 calibration cell stays at 0.70 at any n under
  decision 4 (its 1.041 ratio is about 1.3 Monte Carlo SE above 1 on 600 samples).
- At n = 2,000 the rule binds for C (0.0008) and M (0.000), not for D and S (1.000).
- Bands: every gate passes with >= 0.988 (predictive), every pointwise control has power 1.000
  (pointwise joint coverage D 0.80, I 0.86, S 0.72, C 0.89, M 0.90).
- repeat_increment h3: +0.0165 (bootstrap SE 0.0039 at 2,000); pass 0.9997, predictive 0.965;
  control power 1.000.
- Stability ratios: D 0.62 / 0.72, I x2 0.62; pass 1.000; natural-course split SD 8.9e-16.
- Bounds: `g_bounds` smallest cumulative products 0.0352 (law D, `always`), 0.0401 (S, C), 0.0487
  (I); law-I fallback bound 7.9e-24 SE.

### Budget restated (probe median CPU per three-draw fit with band, single thread)

D-LTMLE 0.61 s and D-SDR 1.24 s (8,000), S 1.19, C 0.97 (+0.58 sampling), M 0.68, I 19.38 s
(40,000). Primary replicate (five scenarios) 5.3 s.

| part (`part.py --part`) | CPU-h | wall at 4 workers |
| --- | --- | --- |
| primary (1,600) | 2.3 | 0.6 h |
| calibration_d / _s / _c / _m (6,000 each) | 3.1 / 2.0 / 2.6 / 1.1 | 0.8 / 0.5 / 0.7 / 0.3 h |
| calibration_i (6,000; chunks of 1,200 via `--first`) | 32.3 | 8.1 h (1.6 h per chunk) |
| ipsi_primary (1,600) | 8.6 | 2.2 h |
| rate_2000 / 8000 / 32000 (800 each) | 2.3 total | 0.6 h |
| stability_d / stability_i (400) | 0.3 / 2.9 | 0.1 / 0.7 h |
| total | about 57 (plan 61; plan for 70) | about 15 h |

Law I is 76% of the total. Doubling law I to 80,000 would put the study near 105 CPU-h, above
the plan's 85 CPU-h report threshold.

### Validation

- ruff format --check / ruff check over the tree: clean (1108 files).
- mypy (project config checks `src/cleverly` and `scripts`; tests are not in `files`): the new
  modules type-check clean when named explicitly.
- `pytest tests/unit/test_longitudinal_repeated_crossfit_study.py`: 4 passed (12 s).
- Design test: 79 passed, 4 failed (law I primary x2 and x0.5, calibration x0.5, family).
- Fast suite `pytest -q -n 2 --dist loadgroup` (design test deselected, `_x46/study/fast1.log`):
  19488 passed, 305 skipped, 1 failed in 39.6 min. The failure was
  `test_package_metadata::test_runtime_version_matches_distribution_metadata`: the merged main
  bumped the version to 0.1.3, and the venv's editable install still carried 0.1.2. Fixed by
  `uv pip install --no-deps -e .`; the test then passed (7 passed).
- `python -m tests.prose`: no unjudged finding (no reader-facing file changed in committed tree).
  The staged page was checked with `--path`; its findings were fixed in the staged copy.
- `nox -s docs` on HEAD: exit 1, 161 warnings (the sandbox intersphinx set). The same
  sphinx-build on a worktree with `registration.patch` applied: the identical 161 warnings
  (normalized diff empty; `_x46/study/docs_head.log`, `docs_staged.log`).

### Run commands

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
    export LOCALAPPDATA=/home/claude/x46-runs   # persistent; the scratch holds every checkpoint
    python -m tests.canonical.longitudinal_repeated_crossfit.part --part primary --jobs 4
    python -m tests.canonical.longitudinal_repeated_crossfit.part --part calibration_i --first 1200 --jobs 4
    ... (--first 2400, 3600, 4800, then no --first), then each other part
    python -m tests.canonical.longitudinal_repeated_crossfit.regenerate --jobs 4 --output <empty dir>

### Still open

- Law I's size and the x0.5 calibration cell: the reading fails the declared rule at n = 40,000.
  A parent decision before the declaration (raise n, which exceeds 85 CPU-h, or change the rule
  of decision 4, or move law I's cells to a declared owner).
- S h2 calibration predictive 0.889 (point 0.994): reported, no floor in the plan.
- Then: commit the design test, declare, run, apply the staged patch, fill descriptions.

### Law I re-sizing (parent decision, 2026-10-15)

Decision: raise law I's n to the smallest size at which every law-I cell (ipsi_primary rows,
both calibration cells, family with the other seven >= 0.95) passes, read from a pilot at that n.
Law unchanged; 6,000 calibration replications kept.

- One fit at 80,000 (three draws + band): 40.6 s CPU, peak RSS 825 MB (`_x46/study/mem80.py`).
- Pilot `i@80000`, 1,200 samples, seed index 11 (`_x46/study/sizing80.log`, 1,015 s per chunk of
  100 at 4 workers), reading `_x46/study/eval80_1200.log`:

| cell | bias (SD) | SE ratio | pass |
| --- | --- | --- | --- |
| primary contrast x2 / x0.5 (1,600) | +0.067 / -0.077 | 0.979 / 0.976 | 0.9998 / 0.9993 |
| primary means x0.5 / x1 / x2 | -0.022 / +0.008 / +0.035 | about 1.00 | 1.000 |
| calibration x2 / x0.5 at 3,600 / 4,800 / 6,000 | | | 0.950, 0.989, 0.998 / 0.927, 0.981, 0.996 |
| family (nine cells) at 3,600 / 4,800 / 6,000 | | | 0.686 / 0.919 / **0.9825** (predictive 0.51) |
| band / pointwise control | 0.946 / 0.858 | | 0.9995 / power 1.000 |

  At 600 samples the same pilot read family 0.940 (x2 SE ratio 0.967), so the 1,200 reading is
  the declared one.
- Projection of that reading: 60,000 gives family about 0.94 (fails); 70,000 about 0.97. A
  direct pilot `i@70000` (1,200 samples, seed index 13) runs now (`_x46/study/sizing70.log`).
- Stability at 80,000 (`stability_i@80000`, 120 trials): x2 spread ratio 0.728 (bootstrap SE
  0.045), pass 1.000; natural-course split SD 1.7e-15.
- **Chosen n = 80,000** (commit 3031871, pushed): `IPSI_N = 80_000`; design test 84 passed;
  `test_study_drivers`, `test_study_provenance` and the X46 driver test also pass (174 total);
  ruff clean over the tree. `reading.csv` now holds only complete probe sets (`complete()` in
  `run.py`). The staged registration patch now says 80,000 and still applies.
- The 70,000 pilot was still running at that commit (200 of 1,200 samples, 900-1,600 s per
  chunk). If its full reading passes every law-I cell, 70,000 is the smaller passing size and
  `IPSI_N` drops to 70,000 in one more commit; otherwise 80,000 stands.
- Budget at 80,000 (probe median CPU; law I 39.9 s per fit, peak 825 MB per worker):

| part | CPU-h | wall at 4 workers |
| --- | --- | --- |
| primary | 2.3 | 0.6 h |
| calibration_d / _s / _c / _m | 3.1 / 2.0 / 2.6 / 1.1 | 0.8 / 0.5 / 0.6 / 0.3 h |
| calibration_i (5 chunks of 1,200) | 66.5 | 16.6 h (3.3 h per chunk) |
| ipsi_primary | 17.7 | 4.4 h |
| rate_2000 / 8000 / 32000 | 2.3 total | 0.6 h |
| stability_d / stability_i | 0.3 / 5.9 | 0.1 / 1.5 h |
| total | about 104 | about 26 h |

  Law I is 87% of the total. 104 CPU-h exceeds the 85 CPU-h report threshold; per the parent's
  decision that threshold is not a cap.

### 2026-10-15 parent decision: law I stays at n = 80,000

The 70,000 pilot was stopped at about 200 of 1,200 samples. A smaller n could only lower study cost; it cannot improve the estimator's finite-sample behaviour, so under the best-theoretical-option rule the size that passes every law-I cell (80,000) stands without searching for the smallest passing n. The predictive family probability at 80,000 (0.51, reported, not gated) goes to the pre-queue design review for a judgement.

## 2026-10-15 merge of X32a, repeated-outcome handling, implementation-review remediation

Scratch: `_x46/rem_impl/`.

### 1. Merge of origin/main (X32a #305, #306): commit 2c214cc, pushed

- Conflicts kept both sides: `scope-and-refusals.md` (the IPSI ratio row keeps the per-draw
  sentence; X32a's "SDR or IPSI on a repeated outcome" row added), `_inference_status.py`
  (X32a's "true outcome variance" wording plus the X46 "in at least one draw" sentence),
  `estimator.py` imports (`format_draw` and `Repeated`).
- Semantic fix: X32a's parameter-space warning read `reported.contributors[name][0].horizon`;
  the repeated fit has no `reported`, so it reads `parameter_index[name][2]` (same index in every
  draw when there is no working model).
- X46 + X32a tests after the merge (`merge_tests.log`): 623 passed, 1 failed, the registry's
  `data declarations` table flagging `is_repeated`. That is the registry doing its job; fixed in
  the next commit.

### 2. X32a merge-order rule: decision = extend repeats (no refusal)

A repeated-outcome LTMLE fit is the single-draw fit; each reported name
(`ey_regimen[d @ t=h]`, `ate_regimen[d vs ref @ t=h]`) is a per-draw scalar with the per-draw
expansion of the truncated end-of-study fit. So the standard steps apply unchanged: the median
per name with (3.14), the in-fit contrast formed per draw, the band with the median critical
value, the matrix rule for `covariance()`. `curve(scale="mean")` reads the combined estimates
(no monotonicity is claimed for a repeated outcome). The bootstrap is already refused at R>1.
No part of the surface (no curve object, no joint covariance, no new result member) lacks a
standard-step justification, so nothing is refused.

- Witnesses: design `repeated` in `_longitudinal_repeats_support.DESIGNS`
  (`make_longitudinal_repeated(n=1500, seed=7)`, X32a's `REGIMENS`/`COLUMNS`), so
  `test_each_draw_reproduces_a_single_draw_fit[repeated]` and `test_point_is_the_median_of_draws
  [repeated]` run; `test_repeated_outcome_curve_is_the_median_of_draws` (curve rows = median,
  variance = hand (3.14), CI = reported CI, paired contrast, nonzero witness that a row's median
  differs from draw 1); band case `[repeated-3]`.
- Registry: `_live_data_declarations` now reads the kinds from `typing.get_args(OutcomeKind)`
  and asserts each `_EACH_KIND` design has that `config.outcome_kind`; rows `kind:repeated` and
  `is_repeated` added. Mutation controls REG1 (drop `is_repeated` row) and REG2 (drop the
  repeated kind) both turn the registry RED.
- Mutation controls RM1 (curve reads draw 1) and RM2 (repeated fit runs every draw on draw 1's
  folds): RED.
- Docs: repeated-fold-draws table row and repeated-outcome composition row
  (`longitudinal-tmle.md`), user guide sentence.

### 3. Implementation review remediation: commit acaf82d, pushed

| finding | fix |
| --- | --- |
| major 1 | band test parametrized on (`ltmle`, R=4) and (`repeated`, R=3) with precondition `critical_value != draw_critical_values[0]`; P_M7 (`critical_values[0]`) RED on both |
| major 2 | `longitudinal-tmle.md` "Why the median keeps each draw's expansion" and `cv-tmle.md`: the rates hold under the single-draw row's conditions (product rate or known mechanism; SDR one-nuisance and boundary/few-cluster have no interval); a draw with no inference gives the median none |
| minor 1 | `LongitudinalDiagnostics.draw_max_share_truncated` / `draw_converged` (every draw); `_support_warning` grades every draw and names the breaching draws; `_support_item` appends "the rows describe draw 1 of R" |
| minor 2 | R1 incidence_total SE = sqrt(`_median_adjusted_variance`) of per-draw totals (+ displacement moves a row); R2 split-noise lines in summary; R3 `test_a_later_draw_truncation_reaches_the_warning_and_assess` (law D, g_bounds (0.02, 1), seed 3: shares 0, 0, 0.0595); R4 `test_causal_study_band_without_a_seed_reads_the_recorded_multiplier_seed`. All four mutations RED |
| minor 3 | `test_unavailable_capabilities_keep_their_reason` asserts every sensitivity route unavailable at R>1 |
| minor 4 | the "16 source mutations" claim removed from `longitudinal-tmle.md` and `evidence.md` (the review mutations are scratch, not committed) |
| minor 5 | `assert any(gaps)` -> `pytest.skip` with the reason |
| minor 6 | `covariance()` Returns names the single-draw and repeated cases |
| minor 7 | `median_derived` Raises lists ValueError, KeyError, TypeError, CapabilityError |
| nit 1 | "twelve designs" -> "every design in `tests/unit/_longitudinal_repeats_support.py`" (now 14) |
| nit 2 | "combines each draw on the {scale} scale" (+ test string) |
| nit 3 | dead `log_psi` in the transform branch removed |
| nit 4 | vacuous `or` dropped |
| nit 5, 7 | prose rewrapped; the scale sentence split |
| nit 6 | the staged `registration.patch` already replaces the roadmap link; the patch was rebuilt on acaf82d by `git apply -3` in a temporary worktree (roadmap conflict: drop the B4 X46 row, keep main's BP X32b row). `git apply --check` passes on acaf82d; no `x46-repeated` link remains after it |
| pre-existing bug | `arm_parameters` returns `{}` for a non-point fit, so `result.sensitivity.benchmark()` on a longitudinal fit raises the row's `CapabilityError` ("no longitudinal benchmarking derivation is registered"); test `test_sensitivity_benchmark_refuses_a_longitudinal_fit_by_capability`; mutation S1 RED |

Mutation controls: `_x46/rem_impl/mutate.py`, log `mutations.log`: 12 mutations, every named
test RED, each file restored and sha256-verified.

### Validation

- ruff format / ruff check over the tree: clean. mypy: "Success: no issues found in 114 source files".
- Touched tests (`tests3.log`): test_longitudinal_repeats, test_repeated_outcome*,
  test_documentation*, test_assessment*, test_sensitivity*, and every unit file that reads the
  support report: 4414 passed.
- `python -m tests.prose`: one new paragraph-length finding (user guide) fixed by splitting;
  `--update`: 4 findings, 0 undecided (all pre-existing).
- `nox -s docs` (`_x46/rem_impl/docs.log`, incremental build): exit 1 with 83 warnings, every one
  an intersphinx `python:`/`numpy:` term or label of the sandbox set (none of another kind); the
  one new docstring in the list is X32a's `make_longitudinal_repeated` from main, same class.
  No new non-intersphinx warning.
- Fast suite `.venv/bin/pytest -q -n 2 --dist loadgroup` (`_x46/rem_impl/fast.log`) on acaf82d:
  20104 passed, 382 skipped, 0 failed in 40.6 min.
- Staged `_x46/study/staged/registration.patch` rebuilt on acaf82d; `git apply --check` passes.
- Process slip: this agent twice called `mcp__hearthbot__no_reply_needed` while waiting on a
  background run, against its boundary. It posted nothing.

## 2026-10-15 pre-queue design review remediation (`X46-design-review.md`)

Scratch: `_x46/dr_fix/`. Run procedure: `_x46/run/RUNBOOK.md` (scripts `x46run.py`,
`smoke_restore.sh`).

### Commits (pushed to `origin/claude/project-thread-hmaaex`)

- 0dcef8d remediation: property failure accounting, `RED_CELL_POLICY`, `PASS_PROBABILITIES`,
  joint predictive family and ladder in the design test, stability floor, README.
- ce0c801 merge of origin/main (RM42a #303, coordinator request): conflicts in `study.py`
  (imports), `longitudinal/estimator.py` (scale refusals keep the per-draw text and take main's
  reason and alternative; truncation-curve replay keeps the per-draw loop and takes main's
  reason), `scope-and-refusals.md` (main's code column, X46 rows ported). X46 refusals coded:
  repeats above 1 with one fold -> `MethodConfigurationError` `invalid_declaration`; with the
  bootstrap -> `MethodConfigurationError` `inference_gap` (alternative named); contrast transform
  undefined at one draw and `repeat_spread()` on one draw -> `CapabilityError`
  `invalid_declaration`. All stay `ValueError` subclasses. No X46 refusal cites `roadmap="X46"`.
  `test_refusal_codes.py` 69 passed. **Declaration candidate: `ce0c8018cca14931fe8378a0ca6344f0d47cc552`.**

### Findings and fixes

| finding | fix |
| --- | --- |
| MA1 resume across reclaim | Guard read: `rm18_shared.refusals` needs a clean tree and `HEAD == @{u}` (any upstream name); the key holds `git.head` and the Python/numpy/scipy/pandas/sklearn versions. Procedure: freeze the row branch at the pushed declaration commit; build the venv with `uv sync --frozen --extra dev --python 3.13.16` into `/home/claude/x46-venv` (key verified identical after a no-cache rebuild: 220b272ea8ac at ce0c801; the old `.venv` gives another key, 7f02cf0df02c at acaf82d, because it is not built from the lock); `x46run.py chunk` pushes every finished `*.pkl.gz` and `_key.json` to plans branch `x46-checkpoints` every 15 min and at exit; `restore` pulls them back, refuses on a key mismatch or a running part, and clears `_lock`, `.started`, `.kills`, `.tmp` (also mi7) |
| MA2 failure accounting | Main has no property-phase accounting (RM39b2 is unmerged), so the study implements the a2 count locally: `_fit` passes `validate=invalid_rows` and no longer raises; each fit set's rows carry `failed_replicates`; `summarize_properties` = `failure_counts` (refuses unaccounted loss) -> `survivors` (renumbered, pairing kept, identity with no failure) -> shared summary -> `apply_failure_bound` (over `floor(0.01 R)` red; `root_n_rate` takes its rungs). Witnesses: `test_a_recorded_failure_costs_one_replicate_and_replays_on_resume`, `test_the_summary_reads_survivors_and_applies_the_bound`, `test_survivors_leave_a_complete_table_unchanged`, `test_an_unaccounted_loss_is_refused`. Mutations (bound 10**9; survivors keep failed count) each turn a test red |
| MA3 red-cell reading | `RED_CELL_POLICY` (11 rules) and `RED_CELL_OWNER = "X46-finite-sample"` in the properties module: excluded-1 path, ipsi_primary, stability (incl. floor), increment, ladder, recorded failures, controls, declared probabilities. Module docstring states what each family can see (mi1) |
| MA4 joint family | `joint_predictive_family()` in the design test: pilot bootstrap per probe set (2,000 draws, seed 46), cells multiplied within a draw, vectorized rule pinned to the scalar one. 0.5497 at 6,000 (independent product 0.5115). Declared in `PASS_PROBABILITIES` (0.55) and `RED_CELL_POLICY` rule 11. 6,000 kept; no law or margin moved |
| mi1 blind cells | evidence page skeleton: Limitations row (shares 1.2e-4 to 0.0050, at most 0.25% of an SE; only stability and increment h3 read the repeat layer); red-cell section rewritten as a table; patch regenerated (`git apply --check` passes at ce0c801) |
| mi2 stability floor | `STABILITY_SPREAD_FLOOR = 1e-8`: median share 1.7e-15 and one-draw split variance share 4.1e-26 on the natural course; declared names at least 6.1e-5 and 3.5e-4. Design test asserts both readings above it for each label and below it for the natural course; `stability_verdicts` turns a label red at run time below it (`test_a_stability_label_at_rounding_spread_is_red`; mutation red) |
| mi3 ladder | `test_the_smallest_rung_cannot_fail` (every count at 800 passes the shared rule; cannot be fixed without changing the shared rule, so the rung is declared non-evidence); `test_every_slope_row_is_sized`: 32,000 rung projected with an n^-1/2 excess decay (the conservative model), spread slope -0.567, pass 0.98 at the reading, 0.87/0.86 predictive; reported-SE slopes 1.00 |
| mi4 thread env | README and RUNBOOK export `VECLIB_MAXIMUM_THREADS=1`; `x46run.py` sets all five |
| mi5 plan stale | `X46-plan.md` rev 2.2: law I 80,000 in 5.1/5.2, 5.4 note, 5.6 reading, 5.7 procedure, 5.8 budget table (104 CPU-h, 26-40 h), remediation log |
| mi6 wall band | RUNBOOK and plan: 3.3-5.3 h per calibration_i chunk, 26-40 h total |
| mi7 two reclaims | `restore` deletes `.kills` and `.started` |
| mi8 grid row | "1,600 replications x n=8,000 on four laws and x n=80,000 on law I; worst bias and lowest coverage include `ipsi_primary`" |
| n1 | plan 5.2: upper bound below 0.95 |
| n2, n4 | page Limitations rows (SDR = LTMLE under cell means; one fold partition per draw) |
| n3 | not done (optional second shrunken arm at 0.90) |

### Validation

- ruff format/check over the tree: clean (1132 files). mypy: Success, 115 source files; the
  three X46 test/study modules clean when named.
- Design test 92 passed (10.7 s); driver test 9 passed; with `test_study_drivers.py` and
  `test_study_provenance.py`: 188 passed (before the merge); after the merge the refusal,
  repeated, documentation, X46, drivers, provenance, sensitivity and causal-study tests:
  3394 passed.
- `python -m tests.prose`: 0 undecided after `--update`; staged page: no finding.
- Restore smoke (`_x46/run/smoke_restore.sh ce0c8018...`, log `_x46/dr_fix/smoke.log`): SMOKE
  PASSED. Key 220b272ea8ac before and after a no-cache venv rebuild; foreign `_lock` and stale
  `.started` cleared; resume printed "reusing 2 checkpointed replicates"; rows from the restored
  checkpoints equal a fresh fit; restored files byte-identical. Periodic push (`--every 5`):
  three pushes during one part (`_x46/dr_fix/smoke_periodic.log`).
- Fast suite `.venv/bin/pytest -q -n 2 --dist loadgroup` on ce0c801 (`_x46/dr_fix/fast.log`): 20405 passed, 382 skipped, 0 failed in 40.8 min.

## 2026-10-15 re-declaration on current main for the local Windows run

Scratch: `_x46/redecl/`. **Declaration commit: `e1b27e0f572921e7749604db0566d55d8179744d`**
(pushed to `origin/claude/project-thread-hmaaex`; it supersedes `ce0c8018`). Freeze the branch
at this commit until the artifact commit.

### Commits

- 9688ddd merge of origin/main (RM39b2 #304 at 37873ba5 and the other rows): no conflict.
- 1998d59 cherry-pick of f2c00d0c: `CALIBRATION_REPLICATES = 24_000` (Eric's decision card),
  pins recomputed (joint predictive family 0.89). The `x46-24k` worktree and branch are removed.
- e1b27e0 the RM39b2 property contract (below).

### RM39b2 contract

| item | change |
| --- | --- |
| loops | `_fit` calls `fit_properties(keys, fit_rows, draw=draw, cells_of=cells_of, cell_of, replicate_of, derived=DERIVED_CELLS)`; the draw (fit-set sample, or the law's fixed stability sample) runs outside the classifier; label `properties/<fit set>_r<R>` |
| declarations | `FAILURE_BOUND = 0.01`, `PROPERTY_WITNESS = SAMPLE_WITNESS`, `DERIVED_CELLS` (shrunken-SE control per calibration label, inflated-SE control of h3), `declared_cells()`, `PROPERTY_RULES`; `STUDY.failure_bound = {"cleverly-repeated-longitudinal": 0.01}` |
| rules | `repeat_stability`: one S9 clause, spread ratio upper < 1 and one-draw share > `STABILITY_SPREAD_FLOOR` (new summary column `one_draw_spread_share`); `repeat_increment`: two S5-type clauses (gated pair below 0.03, control at or above), group `family`; `ipsi_primary`: S1 bias equivalent, S2 coverage floor, S5 SE ratio in the sanity band. `interval_calibration`, `simultaneous_coverage`, `root_n_*` read the shared rules; `single_draw_reading` and `split_displacement` are diagnostic rows |
| MA2 replaced | `failure_counts`, `survivors`, `apply_failure_bound`, `allowed_failures`, `invalid_rows` and the `failed_replicates` stamping in `_fit` are removed: the driver stamps, reconciles, summarizes survivors (`require_accounted`, `paired` in the increment) and accounts each cell |
| parts | `fit_part` opens `replication.recording(STUDY.implementation)`, so a part's checkpoints land under the subject the declared run reuses (outside a collector `fit_properties` would write under `properties/` and raise on a failure) and a recorded failure is printed, checkpointed and replayed |
| differential | the module joins `SYNTHETIC_MODULES` and `UNCOMMITTED_MODULES`; 15 rows in `tests/canonical/clause-bindings.csv`, one `fixed at size` reason (root-n control `coverage resolves` at R = 800) |
| policy | `RED_CELL_POLICY` rule 9 reads the contract (bound, worst case, `property-failures.csv`); rule 11 now says a red calibration row has probability about 0.11 (joint 0.89), replacing "likely". `PASS_PROBABILITIES` unchanged from f2c00d0c |
| registration | not applied (the contract does not need it; `declared_cells` and the synthetic subject cover the checks). `_x46/study/staged/registration.patch` rebuilt with the page updated for 24,000, 0.89 and the accounting; `git apply --check` passes at e1b27e0 |

### Validation

- One key of every fit set and stability law through `fit_properties` (`one_key_each.log`): no
  `CellsOfMismatch`, no failure. Law I at 80,000: about 43 s per calibration key, 42 s per
  `ipsi_primary` key, 56 s per `stability_i` trial.
- ruff format/check over the tree: clean (1137 files). mypy: Success, 115 source files.
- Design, driver (8, including the new resume-with-failure and driver-accounting witnesses),
  `test_property_loops`, `test_refusal_codes`, `TestDeclaredRules`, `TestPropertyDifferential`:
  188 passed. `test_study_drivers.py` + `test_study_provenance.py`: 87 passed.
- Property differential for this subject
  (`pytest -n 2 --dist loadgroup tests/canonical/property_differential.py -k longitudinal_repeated_crossfit`,
  `differential_x46.log`): 81 passed in 11.3 min (61 perturbations, extra columns, reach,
  binding, F18 with 112 candidates, 15 witnesses, 1 reason). The other subjects' cases were not
  rerun; nothing they read changed.
- `python -m tests.prose`: no new finding; `--update`: 4 findings, 0 undecided. `nox -s docs`
  not run (one word in a table cell of `method-benchmarking.md`).
- Fast suite `.venv/bin/pytest -q -n 2 --dist loadgroup` (`fast.log`): 21484 passed, 382
  skipped, 0 failed in 42.5 min.
- Run guard at e1b27e0: `refusals(False) == []`.

### Run

Local Windows thread, procedure and command in `_x46/run/RUNBOOK.md` section "Local run".
About 330 CPU-hours (calibration_i about 270); 24-40 h wall at `--jobs 14`. No Docker, no R.

## 2026-10-16 notes for the artifact step

- Row 25a finding (plans `25a-finding.md`, #245): the horizon-3 survival LTMLE conservativeness is not a defect. The evidence page reports the reading and its sign (variance estimate high, shrinking ~1/n; coverage 0.956–0.961). Name the cause (estimated mechanism) only if the matching known-mechanism rows are committed. Read the file before writing that section.
- Support rows: X31 took G35/G36 and X19 G33/G34; take the next free G number at registration.
- Prepared main merge: local `x46-main-merge` 1e1f78e3 (bundle `_x46/merge/x46-main-merge.bundle`, needs e1b27e0f and main 3ab83f10); re-merge current main before use. Staged rows: `_x46/study/staged/support-rows.patch`.
