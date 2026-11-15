# X106 part A implementation review

Reviewed: `git diff ace81996 802a65cd` (branch `claude/x106-part-a`, one commit
`802a65cd Remove four hot-path scans without changing results`), against plan.md section 3.1
(rev 3) and comparison-plan.md rev 2.1. Code read from the candidate worktree; base worktree used
for old-code runs. 2026-11-14.

## Verdict

**Merge** (optionally after the two minors, which are test-strength gaps, not code defects).

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 2 |
| nit | 3 |

## What was checked

- **Bitwise equivalence, by reasoning and fuzz** (scratch scripts, candidate imports, references =
  the test file's copies, which are verbatim to the base code; see 2 below):
  - A1: in the contrast branch the old loop appended exactly one cell per pattern and skipped the
    `len(cells) > terms` check via `continue`, so `P > terms` always ended in
    `len(cells) != terms -> frozenset()`. The early exit returns the same value; the helper is the
    old closure with `members` passed in. The MSM branch only swaps the closure for the helper with
    the same `(arm,)` argument. The only conceivable difference is an exception the skipped loop
    could have raised, and the loop body (boolean indexing, `np.unique` of floats) raises on none
    of the inputs the caller builds. Fuzz: 2,000 contrast cases with `-0.0`, NaN outcomes, a third
    treatment code, zero-weight rows, n from 1: 0 mismatches.
  - A2: `np.unique` groups by sort-then-`!=`, the same equivalence classes as `time == t` for
    non-NaN floats (`0.0`/`-0.0` merge in both; `inf` counts in both). NaN: whether NumPy collapses
    NaNs or not, every NaN entry gets 0 in both forms. Empty events: both give a `(0,)` float64.
    Callers (`cox.py:182, 295`) pass float arrays. Fuzz: 3,000 cases over
    `{0, -0, 1, 2, inf, -inf, nan}` including n = 0 and no events, compared by dtype, shape and
    `tobytes()`: 0 mismatches.
  - A3a: the old inner loop compared to the block's first element, the new code compares
    neighbours; for floats these agree because `==` is transitive off NaN, and NaN (sorted last)
    is its own block in both. `below` and `block` are the same float64 operations in the same
    order, and `concordant` keeps the same `np.sum`. n = 0 and n = 1 never reach the block code
    (the one-class guard returns NaN first). The sole caller (`nuisance.py:1246`) passes clipped
    1-D float arrays, so 2-D weights and int inputs do not arise. Fuzz: 3,000 cases with
    `{0, -0, 0.25, 0.5, inf, -inf, nan}` predictions and `{0, 1, 2.5, 1e300}` weights: 0
    mismatches.
  - A4: a digest bucket lists every kept index with that digest, and a column is dropped iff its
    bytes equal one of them, which is exactly the old `bytes in dict` test; order of `dropped` and
    first-of-set retention are unchanged. `matrix` is native float64 (`np.asarray(w, dtype=float)`)
    and finite (checked above), so bytes are well defined. Checked on both arms: n = 0 and n = 1
    with `drop_constant=False` (the empty `memoryview(...).cast("B")` works), F-ordered int input:
    identical results.
- **Memory (A4)**: `tracemalloc` peak of `check_covariates` at n = 200k, p = 20, as the test runs
  it: base **2.125 x 8np**, candidate **1.175 x 8np** (deterministic over two runs), bound 1.4. The
  old code fails the bound by a wide margin and the candidate passes with about 7 MB headroom
  (remaining: the output copy 1.0, the `isfinite` mask 0.125, one column of scratch). The digest
  dict retains only 16-byte keys and index lists; the column bytes are created transiently and
  only on a digest match. The bound is meaningful.
- **Tests run** (single process): `tests/unit/test_exact_hot_paths.py` plus the two saturated
  witnesses in `test_small_sample_scale.py`: 26 passed.
- **Tooling**: `ruff check` and `ruff format --check` on the four sources and the test file:
  clean. `mypy` on the four sources: no issues.
- **Callers** (grep in candidate `src/`): `_risk_sets` at `cox.py:182, 295`; `_weighted_auc` at
  `nuisance.py:1246`; `check_covariates` at `causal_data.py:811`, `longitudinal/data.py:1870,
  1949`; `_coefficients_on_constant_cells` at `tmle.py:6527`. None depends on anything beyond the
  return value, which is unchanged. No other code uses the removed closure.
- **CLAUDE.md**: no compatibility shims, aliases or migration code. The new module-level helper
  `_pattern_has_constant_cell` has a full numpydoc docstring in `name : type` form. Comments state
  why, not what. No docs touched, so no prose ledger change is due. A3b's absence matches its
  withdrawal in comparison-plan rev 2.1.

## Findings

### 1. (minor) `test_working_model_check_is_unchanged` never reaches a non-empty answer

Evidence: re-running its 200 generated cases against the candidate gives 0 non-empty results
(and so 0 with `P > terms`). Its weights draw makes almost every case have more cells than terms,
so the function returns `frozenset()` on both sides. A wrong MSM-branch edit, such as passing
`contrast.pair` or the wrong `members` to the helper, applying the early exit to the MSM branch
too, or returning `frozenset()` there unconditionally, would pass this test. The suite is not
blind overall: `test_small_sample_scale.py::test_a_saturated_coefficient_that_reads_a_constant_modifier_cell_is_withheld`
fails if the MSM branch stops flagging `msm[a:V]`. But this test's name claims a differential
check it does not do, and the plan's mutation control "an exit at `P > q` applied to the MSM
branch" (the reason the branch was excluded) is not shown.

Remediation: add a saturated MSM case (for example `MSM.linear(modifiers=("V",),
interaction=True)` shape: 2 arms x 2 levels, weights all 1, so 4 cells = 4 terms with `P = 2`,
and one arm-level cell constant). Assert it is non-empty and equals the reference. Because
`P = 2 < terms = 4` there, it does not by itself catch an MSM early exit at `P > terms`; for that,
add a case with `P > terms` that still yields exactly `terms` cells (patterns whose weights are
zero at one arm, so each adds one cell), where the reference is non-empty. Alternatively make
some random draws saturated and add `assert nonempty > k` to the loop.

### 2. (minor) A2 test omits the plan's "no events" witness

Evidence: plan 3.1 A2 lists "ties, signed zero, one event, all events, no events (the existing
refusal)". The parametrization covers all but "no events". The fuzz above shows the candidate
matches on no-event inputs (both give an empty float64 `deaths`), so this is a coverage gap, not
a defect.

Remediation: add a `"no events"` case (`event[:] = 0.0`), which checks the empty-array dtype and
shape with `strict=True`.

### 3. (nit) Module docstring overstates the A4 tests

The docstring says "Each test keeps the plain form as a reference". The A4 tests use hard-coded
expected names plus the candidate with its real digest as the "reference", not the old dict-of-bytes
code. The expectations are right, so the check is sound. Either reword ("Each test compares with
the plain form or with its known answer") or add a five-line `_duplicates_reference` with the old
`dict[bytes, int]` loop.

### 4. (nit) A4 has no differential case without the monkeypatched digest

All duplicate witnesses go through the constant digest except the `reference` call, which is the
candidate itself. A real-digest run over a randomized matrix with planted duplicates against an
old-code reference (see 3) would close the gap between "collision path is right" and "normal path
is right". Low value since the real digest only partitions the same comparison.

### 5. (nit) A3a allocates a few more transient n-length arrays

The vectorized form builds `starts`, `stops`, the concatenated `cumulative`, `below`, `block` and
the repeated `ranks` (up to about 5 x 8n bytes at once, against one `ranks` array before). At 1m
this is about 40 MB of transient scratch, well under the guards, and the comparison plan already
measures the public `nuisance_models` stage for nonregression. No change needed; worth one line in
the acceptance packet if RSS is reported.

## Housekeeping

Importing the candidate test module for the mutation checks wrote `__pycache__` files under the
candidate worktree's `tests/` (gitignored bytecode only; no tracked file changed). Scratch
`/tmp/claude-0/x106-a-ir` deleted.
