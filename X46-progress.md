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
