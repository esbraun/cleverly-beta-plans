# Implementation review 1: X141 part 4 (X159-F5), `claude/x141-p4` (a9537287bf, 8d0f79042b)

Verdict: the code is value-preserving to rounding and the memory claim holds. There are no
blockers. One major finding is about the record, not the code: "bitwise unchanged" is false for
the influence curves on wide bases. There are two minors (a scipy warning on a singular Jacobian,
and a test gap at the scan's block boundary) and a few nits.

## Findings

### MAJOR 1: "results are bitwise unchanged" is false for wide bases (commit a9537287bf message; evidence.md "The fix (exact)")

The `lu_factor`/`lu_solve` block solve in `src/cleverly/inference/influence.py:5276-5293` is not
the same arithmetic as `np.linalg.solve`, for two reasons:

- numpy and scipy ship different LAPACKs here: numpy has scipy-openblas 0.3.34, scipy has
  0.3.31.dev. Full solve, numpy against scipy, on random SPD J: bitwise for p=5, differs in the
  last ulp from p=17 up (max abs diff / scale about 2e-16).
- Splitting the right-hand sides into blocks changes bits at large p, with numpy alone. At
  p=466, `np.linalg.solve` on the first 4096 columns differs from the same columns of the full
  solve.

The end-to-end A/B swapped only `effect_modification_coefficients` back to main's source
(`scratchpad/p4/exp/ab.py`), with n=3000, a binary outcome and logistic learners:

| modifiers (terms) | scale | to_frame numbers bitwise equal |
| --- | --- | --- |
| 4 (11) | difference | yes |
| 10 (56) | difference | yes |
| 10 (56) | log_ratio | yes |
| 20 (211) | difference | **no**: 412 of 1477 differ, max rel 9.2e-15 |

So the claim fails in the regime X159-F5 is about (wide bases). The evidence's 14-fit A/B seems to
have used narrow bases. The difference is rounding, and the repo policy tolerates rounding, so
"Study moved: none" still holds. Only its stated reason is wrong.

Fix: reword the commit message and evidence.md:
- Say the scan, the score blocks, the projection closed form and the submodel are bitwise
  unchanged.
- Say the influence curves agree to rounding (relative about 1e-14). On wide bases they differ in
  the last bits, because the factorization comes from scipy's LAPACK and the right-hand sides are
  blocked.
- Add one wide-basis A/B row (for example 20+ modifiers) to the evidence.

No code route restores bits: per-block `np.linalg.solve` still differs at p=466. Do not claim
"same operations in same order" for the solve.

### MINOR 1: a singular Jacobian now emits scipy's `LinAlgWarning` before the `LinAlgError` (`influence.py:5276`)

`scipy.linalg.lu_factor` warns `LinAlgWarning("Diagonal number k is exactly zero. Singular
matrix.")` whenever getrf reports a zero pivot. Checked on scipy 1.18.1. `LinAlgWarning`
subclasses `RuntimeWarning`, and `pyproject.toml:146-149` sets `error::RuntimeWarning`. Two effects:
- Under pytest the warning is raised as the exception, so a test expecting `LinAlgError` fails.
- For users, an extra scipy warning comes before the error.

The path is reachable on the log-ratio scale: `_newton_log_ratio` falls back to `lstsq` on a
singular `jac` (`effect_modification.py:806-809`), and that jac reaches this solve. On the
difference scale the earlier `np.linalg.solve(gram, ...)` in `project` refuses first.

The evidence says an "exactly singular Jacobian still raises `LinAlgError("Singular matrix")`".
That is true only outside pytest, and even there it comes with a stray warning.

Fix: wrap the factorization in `with warnings.catch_warnings(): warnings.simplefilter("ignore",
LinAlgWarning)` (or call `scipy.linalg.lapack.dgetrf` and test `info > 0`). Keep the explicit
diagonal check that raises `LinAlgError`. Add a unit test that feeds a singular `fit.jacobian`
and expects `LinAlgError` with no warning.

The non-finite case is unchanged and needs nothing: with `check_finite=False`, a NaN J gives a
NaN diagonal, `np.all` is True, and NaNs propagate, as `np.linalg.solve` did.

### MINOR 2: no correctness test crosses the 4096-row pattern-block boundary (`tests/unit/test_exact_hot_paths.py:342-387`)

Every differential cell test has n < 60. The 160k-row memory witness asserts nothing about the
result, and its patterns all occur in its first 64 rows. Two mutants of `_distinct_rows` pass all
six cell, pattern and position tests, checked by monkeypatching `tmle._distinct_rows`:
- `first.append(offset)` instead of `start + offset`
- `label[offset] = code` instead of `label[start + offset]`

Fix: in `test_positions_read_the_rows_of_the_whole_design` and the two existing random
differential tests, `monkeypatch.setattr(tmle_module, "_PATTERN_BLOCK", b)` for b in
(1, 3, 7, 4096), as the score test does with `_SCORE_BLOCK`. Optionally also assert
`found == _cells_reference(...)` in the memory witness.

### NIT 1: the influence block test skips the corrections branch and uses a 4-term basis (`test_exact_hot_paths.py:409-445`)

The correction slicing (`correction_pair[0][rows] - correction_pair[1][rows]`, `influence.py:5287`)
runs only on a DR-TMLE projection. Add a DR-TMLE parametrization, or a direct call with synthetic
`corrections`, and a basis wider than a few terms.

### NIT 2: NaN keys differ from `np.unique` (`tmle.py` `_distinct_rows`)

The byte keys merge NaN rows with equal bits. `np.unique(axis=0)` makes each NaN row its own
pattern. Checked: `[[1,nan],[1,nan],[1,0]]` gives 2 patterns against 3. This cannot happen today,
because both designs are refused when non-finite (`effect_modification.py:590`,
`msm.py:2324`). Say "finite" in the docstring so nobody relies on it later.

### NIT 3: the memory witness's `tracemalloc.start()`/`stop()` would stop an outer tracemalloc session (`test_exact_hot_paths.py:377-383`)

Guard with `if tracemalloc.is_tracing(): pytest.skip(...)`, or only stop if this test started it.

### NIT 4: `_INFLUENCE_BLOCK` is defined after the function that reads it (`influence.py:5299`)

It works at run time, but readability is better with it next to `_SCORE_BLOCK`/`_PATTERN_BLOCK`
style, above its user.

## Verified correct

### Pattern scan

- **Order independence.** Cells and flags are permuted together, so `inv(PC) = C^{-1} P^T`
  permutes the columns of `reads` with `hit`, and the frozenset is over `j`.
- **msm early exit.** `len(cells) > terms` is monotone in the scan, so order does not change it.
- **Projection `limit` exit.** "code >= limit" is the same as `first.size > terms`.
- **Differential test.** 9,000 random projection and msm cases with injected `-0.0`, scaled
  columns and blocks of 1, 3 and 4096: 0 mismatches against `_cells_reference` (1,193 non-empty).
- **Signed zero.** `np.unique(axis=0)` merges `-0.0`/`0.0` and `+ 0.0` reproduces that; the first
  occurrence is the same.
- **Positions.** `positions` is equivalent to `subset`: `EffectModificationSet.subset` is
  `design[idx]`. An MSM's compact (row-constant) layout exists only on a continuous dose, which
  `_modifier_cells` returns early for.
- **Speed.** Faster than before: n=1e6, 8 terms, 0.30 s against 1.98 s; msm 0.42 s against 4.97 s.

### Elementwise changes

- **Influence.** `w*(obs*res + phi*factor)` equals the old order, by commutativity of IEEE
  multiplication. `unscale_influence` is elementwise (`utils/bounds.py:389`). The F-ordered result
  and the per-column `ascontiguousarray` views behave as before. The corrections refusal moved
  earlier (no cover).
- **Projection.** `abs(phi)` written into `weighted`, then `*= w`, matches `np.abs(phi)*w[:,None]`.
  `gram`, `moment` and `residual` are fresh arrays, so overwriting `weighted` affects none of them.
- **`score_scale`.** The zero rows stay in the mean, and `abs(w)[rows]` equals `abs(w[mask])`.
  Every caller passes a boolean mask and a 1-D weight: `one_step`, `iterative`, `mechanism`, and
  `longitudinal/sequential.py:4814`.
- **Submodel.** `observed *= keep[:, None]` acts on einsum's own output.
- **Caller arrays.** No in-place operation writes into an array a caller owns (all targets are
  fresh). `lu_factor` copies J (`overwrite_a=False`).

### Memory claim

tracemalloc peak of a whole `estimate()`, n=20,000, p=40, 30 modifiers (466 terms, 74.6 MB basis):

| branch | peak | basis copies |
| --- | --- | --- |
| main | 828 MB | 11.1 |
| branch | 502 MB | 6.7 |

This agrees with the evidence's 11.5 to about 6.

### Tests and CI budget

- `tests/unit/test_exact_hot_paths.py`: 41 passed in 3.7 s. The slowest new test is the memory
  witness: 2.6 s, with a +321 MiB RSS rise, under `LIMIT_MIB` = 1536. No `HEAVY` entry or tier
  change is needed, because the module already exists.
- The memory witness's thresholds (< 0.25x against > 1x the design) bracket a scan with no copy
  and the 5-copy reference.
- `test_conditional_contrast.py`, `test_projection_refutations.py` and `test_curve_assessment.py`:
  168 passed.
- ruff check and format, and mypy on all changed files: clean.

### Docs and repo rules

- Docstrings are numpydoc-complete (`_distinct_rows`, the `positions` parameter).
- No migration or compatibility code was added.
- `python -m tests.docs_impact --base origin/main` flags 4 routed pages as MISSING:
  - `technical-reference/conditional-effects.md`
  - `technical-reference/inference.md`
  - `technical-reference/point-treatment-tmle.md`
  - `user-guide/conditional-effects.md`

  None of them describes the scan, the solve or the copies, so the change makes nothing stale
  there. Waivers are justified ("internal memory layout; no documented behaviour changes"), but
  the PR body must carry them.
