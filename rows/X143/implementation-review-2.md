# X143 part 1: implementation review 2

- Reviewed cleverly-tmle commit: `3285d436b81edb4c94d3e1c83a6bc470bdb3f9ae` (branch
  `claude/project-thread-1qxgmk`, baseline `4e57880a`)
- Previous review: `implementation-review-1.md`, at commit `26fc8a42`
- Date: 2026-12-07
- Scope: narrow repeat review of `git diff 26fc8a42 HEAD` against review 1's findings and its
  Remediation table
- Verdict: **REMEDIATE** (one minor and two nits; the fixes themselves are correct)

## What was checked

- Read `git diff 26fc8a42 HEAD` line by line against review 1's wanted fixes and the baseline.
- **Longitudinal calibration rewrite** (`_simulated_confounding_longitudinal.py:613-635`). The
  eager `prepare` calls run under exactly the same conditions as the `binary=True` calls of
  `row`: treatment nodes whose kind is `"binary"`, and the outcome when
  `not request.survival and data.family == "binomial"`. So no target is prepared that the
  baseline did not fit, and none is missed. The emitted rows keep the baseline's loop: names
  outer, then nodes, then the outcome or survival row. `_block_strength` copies each row block
  before zeroing it, and `_classes_separate` does not write to its input, so passing the
  uncopied `design` when the mask is all True cannot leak a mutation. Only one masked copy is
  alive at a time.
  I probed baseline (`4e57880a`, `PYTHONPATH=src`) against HEAD with exact comparison (`==`,
  with NaN matched to NaN) of every field of every row. The cases called `_calibrate` directly:
  (A) binary, continuous and binary nodes, a binomial outcome with 15% NaN, and non-constant
  weights with 12 zero rows; (B) two binary nodes, a Gaussian outcome and constant weights;
  (C) a separable binary node (the separation method, NaN strength) plus a continuous node;
  (D) continuous nodes only, with a binomial outcome that has 20% NaN; and (E) one binary node,
  a binomial outcome with 30% NaN, and weights. A further case (S) ran the public API on the
  survival fixture (`_panel(800, 4)`, `_hazard_ltmle`, two names). All six cases are
  identical, in row order and in values.
- **Masked-design sharing** (`simulated_confounding.py:1845-1874`, `_calibrate`). Both
  `data.observed` and `data.treatment_recorded` are `BoolArray`, so equal `tobytes()` keys
  mean equal masks, and a shared copy is always the right rows. The key costs n bytes. Peak
  memory is at most two persistent masked copies (the treatment mask and the outcome mask),
  and none when every row is recorded. The baseline's `_calibration_row` made two transient
  full copies on every row, `covariates[recorded]` and `design[recorded]`, even when every row
  was recorded. So the change is no regression against the baseline. The missing-laws witnesses
  (three-arm missing treatment, weighted categorical with zero weights, unconverged) pass, and
  they compare with the frozen baseline using `==`.
- **`_binary_model`**: skips the copy when every weight is positive. The zero-weight path is now
  exercised: the weighted fixture zeroes 10 rows and asserts that a zero weight is present.
- **Fit-site allow-list** (`tests/unit/test_keep_learners_sites.py:47, :82`). The edit is
  needed and does not game the gate. `_binary_calibration` no longer calls `.fit` directly; the
  `LogisticRegression.fit` call moved to `_binary_model`, so the rename is the same post-fit
  check (`_CHECK`) at its new site, and the stale-entry assertion keeps it honest.
  `_LinearQuantile._fit_primal` calls `QuantileRegressor.fit` inside
  `_LinearQuantile.fit`, and the marginal bounds reach that through `marginal._fit`, which
  calls `fit_learner`. `_INSIDE` is the correct reason, by the same precedent as
  `("cleverly.learners.library", "fit")`. No unrelated entry was added or widened.
  `test_keep_learners_sites.py` and `test_fit_warnings.py` pass.
- **Default-candidate end-to-end test**: it can fail. On the `gaussian` fixture the linear
  candidate is the one selected. Removing it from the default set moves the bounds (for
  example, the lower bound from 0.638 to 0.612), so a wrong dual fit would change the
  compared values.
- **Work guards**: the near-separated guard now runs `_dense_classes_separate` at 20,000 x 50
  and 6,000 x 150. On one core it takes 2.0 s and 6.4 s, and the selected tests peak at 0.65 GB
  RSS, which is acceptable for the fast tier. The verdict assertions (`expected is (p == 150)`,
  `1 < len(records) <= 10`) make both cases non-vacuous. The overlap guard is restored.
- Ruff check and ruff format (over `src tests docs`) are clean, and mypy on the three changed
  source modules is clean. The new tests in `test_marginal_sensitivity.py` and the point-laws
  and missing-laws modules pass, as does the longitudinal count test.

## Per-finding status of review 1

| review-1 finding | status |
| --- | --- |
| 1 fit-site gate | fixed; the allow-list edit is needed and correct |
| 2 E501 | fixed |
| 3 longitudinal per-node copies | code fixed and equal to the baseline; the guard assertion asked for was not added (finding 1 below) |
| 4 `_binary_model` copy, shared masks | fixed; one leftover copy (finding 3 below) |
| 5 frozen dense copy, single-class witness | fixed; message not matched (finding 2 below) |
| 6 overlap and near-separated guards | fixed |
| 7 zero-weight witness | fixed |
| 8 default-path end-to-end | fixed, and the test can fail |
| 9 docstring | fixed |
| 10 all-zero weights | fixed, with a witness |
| 11 numpydoc ignore | rejected with reason; accepted |

## Findings

1. **minor**: `src/cleverly/sensitivity/_simulated_confounding_longitudinal.py:618-623` and
   `src/cleverly/sensitivity/simulated_confounding.py:1861-1868`.
   Problem: review 1 finding 3's wanted fix included a guard "so the copy cannot come back"
   (for example `prepared[key][1] is design` on a fixture with no missing rows). The
   remediation table marks the finding as adopted, but neither the longitudinal `prepare` nor
   the point `_calibration_target` sharing has a test. A change that reintroduces
   `design[keep]` on an all-True mask, or one copy per vector component, passes every test,
   because the values are identical. The only evidence of the memory fix is the code.
   Wanted fix: add a small witness for each. (a) Longitudinal: monkeypatch `_binary_model` to
   record its `design` argument and assert `recorded is design` on the uncensored `fitted`
   fixture; alternatively assert `np.shares_memory`. (b) Point: on a fit with a missing
   treatment, record the `design` passed to `_binary_model` for the treatment and the
   outcome, or call `_calibration_target` twice with one `masked` dict, and assert that targets
   with equal masks receive the same object (`is`). On a fit with every row recorded, assert
   that they receive `design` itself.

2. **nit**: `tests/unit/test_simulated_confounding_point_laws.py:879-885`.
   Problem: `test_a_single_class_raises_in_both_programmes` uses a bare
   `pytest.raises(ValueError)` for `_classes_separate`. Review 1 finding 5 asked for the new
   message to be matched. Any `ValueError` from a later step, such as `linprog` on an empty
   programme, would also pass, so the explicit guard is not pinned.
   Wanted fix: `pytest.raises(ValueError, match="at least two classes")` on the
   `_classes_separate` call. The dense copy keeps its bare `ValueError`, which comes from
   `vstack`.

3. **nit**: `src/cleverly/sensitivity/simulated_confounding.py:1861-1868`.
   Problem: `_calibration_target` builds and stores the masked design copy for a non-binary
   target too, such as a continuous treatment or a Gaussian outcome with missing values. But
   `_calibration_row` reads `prepared.design` only on the binary branch. The Gaussian branch
   indexes `data.covariates`. The copy is wasted, and it stays alive for the whole name loop.
   This is no regression against the baseline, which copied on every row.
   Wanted fix: when `not binary`, set `rows_design = design`. It is never read, so the full
   design stands in without a copy. Alternatively make the field optional.

## Remediation

Code commit 50e0494d on cleverly-tmle `claude/project-thread-1qxgmk`.

| # | Severity | Decision | Change |
| --- | --- | --- | --- |
| 1 | minor | adopted | `test_the_calibration_fits_each_binary_target_once` records the `design` passed to `_binary_model` and asserts the treatment and outcome receive the same object on a fully recorded fit. `test_the_calibration_tests_each_node_once_for_every_covariate` asserts, within each run, that every fully recorded node receives the one standardized design (`is`). Each run standardizes its own design, so identity is checked per run. |
| 2 | nit | adopted | The `_classes_separate` call now uses `match="at least two classes"`. |
| 3 | nit | adopted | `_calibration_target` reuses `design` for a non-binary target, so no masked copy is built. |

Review 2 left no blocker or major, and every finding is adopted, so the review loop ends here.
