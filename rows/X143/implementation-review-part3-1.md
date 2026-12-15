# Implementation review: X143 part 3 (branch claude/x143-part3, head d66d2c42), review 1

**Verdict: REVISE.** One major finding: a test is vacuous, and the validation docs cite it as a witness. The library code itself looks correct. I found no input where a returned value or an exception type differs from main.

Scope: `git diff 5535a74b..HEAD` (balance.py, _balance_bands.py, balance_time.py, test_balance_point_scale.py, `_balance_frozen_point/`, validation-methods.md). Plan: plan-part3.md rev 4.

## What was checked, and passed

- **Lint and types.** `ruff check` and `ruff format --check` pass on the changed source, the test and the frozen folder (36 files already formatted). `MYPYPATH=src mypy src/cleverly/sensitivity` reports no issues in 31 files.
- **Targeted tests.** `pytest -n 4` over test_balance_point_scale, test_balance_time_scale, test_covariate_balance_bands, test_balance_bands_designs and test_balance_redraw_pass: 292 passed in 48.7 s.
- **Frozen copy.** `tests/unit/_balance_frozen_point/{balance,_balance_bands}.py` differ from `git show 5535a74b:...` only in the header comment and the import rewrites, as diffed.
- **Oracle coverage.** I ran every (fit, call) pair of the oracle: all 48 return a table. None of them is a shared refusal that would make the comparison vacuous. Bands are built for the binary, three-arm, weighted, cluster, replicate and case-control fits. `missing` and `direct` carry the no-band notes, as the plan expects.
- **Edge inputs through the whole call** (probe `impl3/edge_probe.py`, live against frozen). Fits: binary ATE, three-arm ATT, binary ATC and direct. Edits made after the fit: a constant column, `inf` in 3 rows, NaN in 7 rows, a column times 1e153 (overflow), and zero data weights on one arm. Each was called with `draws=0` and `random_state=1`. Every returned table is byte-identical to the frozen one. The zero-weight arm raises `ZeroDivisionError` in both. Under `always`, both copies warn or both stay silent in every case.
- **Mutating the caller's data.** `_covariate_column_list` yields views of `data.covariates`. `_fill_table` only reads them, and the centring in place acts on the fresh `np.empty` table. The test checks the covariate bytes before and after each call.
- **The spread cache.** An arm's spread entries depend only on the treatment, `base` and the table. Each dict is local to one `null_form`, `design_form` or `influence` call, and the `lay` is fixed within that call. No code mutates the cached `mean` or `variance` arrays in place: `_influence_at`, `_centre` and `_residual_block` only read them. Mutation M2 below (the cache returns another arm's entry) fails 6 tests.
- **Callers.**
  - Nothing in src/ replaces a layout's `matrix`. The only `replace(lay, ...)` is balance.py:1000.
  - `tests/studies/_inverse_weight_laws.py` (`bands.influence`) and `test_inverse_weight_calibration_design.py` (`bands.layout`) build layouts without a `refill`, so they take the old path, and the cache does not move their values.
  - `balance_time` now imports `_block_moments` from `balance` at module level. There is no cycle: `balance` imports `balance_time` only lazily or under TYPE_CHECKING, and a fresh `import cleverly.sensitivity.balance_time` works.
  - test_balance_time_scale's monkeypatch of `bt._block_moments` still binds, because the name lives in balance_time's globals.
- **No pickling.** `Bands` and `CovariateBalance` do not hold the layout, so the `refill` closure never reaches a pickled result. No process pool touches the layout.
- **Gate.** `rows/X143/evidence/part3/README.md` records the gate as passed:
  - Two arms, p = 300: 1.06 copies, 10.87 s against main's 16.69 s.
  - Three arms, p = 300: 1.07 copies, 28.1 s against 40.0 s.
  - Two arms, p = 100: extrapolates to 3.2 GB at 1M.
  - The digests match main in every run.
- **Mutations** (scratch worktree, since removed; each run is the 71 tests of test_balance_point_scale):

| id | mutation | result |
| --- | --- | --- |
| M1 | drop the `try/finally` in `_moments` (refill only on success) | **71 passed**, not caught (see F1) |
| M2 | spread cache returns another arm's entry | 6 failed |
| M3 | drop the means-only spread division (the raise) | 1 failed |
| M4 | the refill reads `column[:n]` instead of `column[rows]` | 4 failed |
| M5 | compute a one-arm rest's moments again instead of reusing `by_arm` | 71 passed (value-neutral, as expected) |
| M6 | remove `check_clipped(probabilities)` | **71 passed**, not caught (see F3) |

## Findings

### Major

**F1. The "refilled after an error" test never raises, and validation-methods.md cites it as a witness.**

The test is `test_the_spread_pass_leaves_the_table_as_it_found_it` (test_balance_point_scale.py, the `spy`). It builds `broken = replace(lay, base=nan)` and calls `null_form(broken, ...)` expecting an error inside the product. But `null_form` skips every contrast whose spread arms have no row with `base > 0`, and `nan > 0` is False. So `_moments` is never entered, nothing raises, and `after_error` compares an untouched matrix with itself.

Evidence from a probe on the `3arm-ate` fit, with a counting wrapper on `bb._moments`:

```
null_form(broken, ...)  ->  "no exception raised", "_moments calls: 0"
```

Mutation M1 removes the `try/finally` (refill only after a successful product), and all 71 tests still pass.

The docs row added at docs/technical-reference/validation-methods.md:364 claims "the table's centring restored after each spread pass and after an error". Plan section 4 asks for "an exception raised inside the product still leaves it refilled". The code is right, but the witness the docs claim does not exist.

Fix: force the raise inside the `try`, then assert the matrix bytes. For example:

- monkeypatch `np.square` within `_balance_bands`; or
- pass a layout whose product raises, such as a `refill`-carrying layout whose `matrix` is wrapped to fail on `__matmul__`; or
- directly call `_moments` with a `weighted` that makes `@` raise.

Then confirm that M1 fails the test.

### Minor

**F2. Warning text, order and count differ from main. Values and exception types do not.**

Main ran `layout` and `smd` before the per-column moments. The head runs the moments first and, from inside them, warns once per block rather than once per column. In the edge probe under `warnings.simplefilter("error")`, both copies raise `RuntimeWarning`, but the messages differ:

- 1e153 column: head `overflow encountered in reduce` (moment pass), main `overflow encountered in matmul` (layout/smd).
- Zero-weight arm: head `invalid value encountered in divide`, main `invalid value encountered in scalar divide`.

Under `always`, the head emits fewer warnings: for example 4 against 8, or 7 against 15. The means-only passes also no longer form the weighted-group variances. In principle, that drops an overflow warning that only a weighted variance would hit. In every probe case `smd`'s own matmul still warned, so no case went from some warnings to none.

The plan accepts "once per block". The order change, and the message change under warnings-as-errors, are not recorded in it. Recommend one sentence in the plan or PR (the claim "every warning unchanged" would be false), or leave it as accepted. This does not block.

**F3. The ordering guard `check_clipped(probabilities)` at balance.py:964 is untested.**

Removing it (M6) passes everything. It matters only when a zero or unbounded probability and a moment-pass raise coincide: an empty or zero-weight arm together with a zero clipped score. There, main raises `ValueError` from `smd`, and the head without the guard would raise `ZeroDivisionError`. A two-line witness would catch it: a fitted result with one clipped column set to 0 and zero weights on one arm, compared with frozen through `_both`.

### Nits

- **N1.** `_refill` is annotated `-> Any` (balance.py, end of file). It could be `-> Callable[[FloatArray], None]`, which matches the `refill` field's type.
- **N2.** `python -m tests.docs_impact --base 5535a74b --body-file <empty>` lists `docs/user-guide/assessment.md` and `docs/user-guide/sensitivity.md` as MISSING. Neither states a memory or copy figure for `covariate_balance` (grep of docs/ and README found none), so the PR body needs `Docs-waiver:` lines with that reason.
- **N3.** Plan section 4 lists "a second call returns the same table". There is no explicit test. It is covered implicitly, because the cached fits are called repeatedly (bands, no-draws, functions, small blocks), each against frozen.
- **N4.** The representer path's means-only pass over a multi-arm "rest" (three-arm direct fits, `held != arm`) is not exercised through `covariate_balance`. `direct` is binary. If the direct engine accepts three arms, add a `direct-3arm` fit. If it does not, ignore this nit.
- **N5.** The plan's witnesses for a constant column and a one-row group are tested on `_group_moments` alone, not through the whole call. The edge probe above found the whole call identical for a constant column. Optional.

## Commands run

```
cd p3 && ruff check src/cleverly/sensitivity tests/unit/test_balance_point_scale.py tests/unit/_balance_frozen_point
ruff format --check (same paths + validation-methods.md)
MYPYPATH=src mypy src/cleverly/sensitivity
PYTHONPATH=$PWD/src:$PWD python -m pytest -q -n 4 tests/unit/test_balance_point_scale.py tests/unit/test_balance_time_scale.py \
   tests/unit/test_covariate_balance_bands.py tests/unit/test_balance_bands_designs.py tests/unit/test_balance_redraw_pass.py   # 292 passed
git worktree add --detach scratchpad/p3mut HEAD; mutations M1-M6 via scratchpad/mutate.py; pytest test_balance_point_scale.py each; worktree removed
python scratchpad/impl3/edge_probe.py      # values identical in all cases; only warning text differs under "error"
python -m tests.docs_impact --base 5535a74b --body-file <empty>
```

The p3 worktree was not edited. The scratch worktree is removed (`git worktree list` shows no p3mut).

## Remediation (code `58d1416c`)

| # | change |
| --- | --- |
| F1 | The error test now makes `np.square` fail after the in-place subtract, asserts the error and the table's bytes; with the `finally` removed it fails (checked on a scratch copy). |
| F2 | Accepted and recorded in plan item 7: warnings' order, count and text may differ; values, exception types and which calls warn are unchanged. |
| F3 | `test_the_clip_check_runs_before_the_moments`; fails with the guard removed (checked). |
| nits | `_refill` returns `Callable[[FloatArray], None]`; the PR body carries the two `Docs-waiver:` lines; N3-N5 covered by the oracle's repeated calls and the edge probe (`evidence/part3/impl1/`), no change. |
