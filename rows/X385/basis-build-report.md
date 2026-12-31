# X385 basis build

**All 5,000 seeded designs matched `91437cd3` byte for byte.** The guard passed with essentially unchanged peak memory. The static tier had 15 environment-related failures.

## Changes

Restored `src/cleverly/_model_scope.py` from `91437cd3` and replaced only the pivoted QR step. The code keeps the float64 conversion and scaling, checks finiteness, calls `dgeqp3(a.T, lwork=3 * len(a) + 1)`, and subtracts one from the first `terms` pivots. A nonzero `info` raises `ValueError` inside the existing refusal handler. Only LAPACK receives `lwork`.

In `tests/unit/test_constant_level.py`, removed `test_basis_rows` and `test_weak_link_order`. Restored the original weight test’s checks that pivoting and conditioning see the same scaled design under all three weight settings. The new `test_partition_pivots` compares the ordered rows passed to the inverse with those selected by SciPy QR on distinct rows, including tied norms and rank loss. Removing `- 1` in memory made **25 of 25 entries differ** on the first design.

## Comparisons

Used Python 3.13, NumPy 2.5.5 and **SciPy 1.18.1**, with one numerical thread and serial pytest runs. Each checkout’s source and root came first on `PYTHONPATH`. I verified `cleverly.__file__` against the intended checkout.

Seed 385 gave 5,000 exact matches each for partition labels, loading masks and unresolved terms. Of those designs, 426 had multiple groups, 4,097 had a nonzero loading and 904 had an unresolved term.

All 34 additional cases matched across integer, float32 and float64 inputs in C and Fortran order. Regular designs and one row with one term resolved. Empty designs, fewer rows than terms and floating-point NaNs produced the same refusal. Inputs stayed unchanged. Injected `info` values of −8 and 1 both produced a refusal.

| Guard run | Traced peak in bytes | Forecast in bytes |
|---|---:|---:|
| Reference `91437cd3` | 397,189,951 | 447,372,367 |
| Before `830b94d61c45` | 397,185,118 | 447,372,367 |
| After | 397,188,819 | 447,372,367 |

The 100,000-row fit peaked 3,701 bytes above the starting branch and 1,132 bytes below the reference. These are single-run `tracemalloc` readings. They show no meaningful change in the full fit’s peak.

## Commands and last lines

Scripts and output are in `rows/X385/evidence/basis-build/`. The comparison used the same temporary file for both runs. Each pytest run used a fresh `--basetemp`, omitted below.

| Command | Last line |
|---|---|
| `python compare.py write FILE` on the reference | `float64 F nan refused` |
| `python compare.py read FILE` after the change | `info 1 refused` |
| `python peak.py` on each revision | `guard passed` |
| `python mutation.py` | `1 failed in 1.98s` (expected) |
| `python -m pytest -q --tb=short tests/unit/test_constant_level.py` | `155 passed, 425 warnings in 65.90s (0:01:05)` |
| `python -m pytest -q --tb=short tests/unit/test_longitudinal_memory_guard.py::test_the_prediction_holds_the_rows_that_show_a_working_model_its_outcome` | `1 passed in 22.60s` |
| `CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short tests/unit` | `15 failed, 12297 passed, 1 skipped in 341.40s (0:05:41)` |
| `python -m ruff check .` | `All checks passed!` |
| `python -m ruff format --check .` | `4113 files already formatted` |
| `python -m mypy` | `Success: no issues found in 415 source files` |
| `python tools/plans_check.py` | `plans-check: 0 error(s), 5 warning(s)` |

## Limits

Bash returned access denied in 13 tests in `tests/unit/test_ci_scope_sites.py`. The missing `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two red-cell ledger checks covering a clean study hook and detection of a failed probe row. One checkout-size test skipped because the omitted files were unavailable. I left the full suite and `test_method_evidence.py` to CI. The five plans warnings concern archive commits unavailable in the checkout.

Automatic review blocked cleanup under the deletion policy. Temporary files and caches remain. I did not retry the deletion.
