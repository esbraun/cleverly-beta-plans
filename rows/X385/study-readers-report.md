## Open questions

- Can CI reproduce the five auxiliary CSVs byte for byte? **All nine `summary.csv` files match exactly.** Five other tables differ in floating-point digits on both the repair and the unchanged base. Their two recomputations agree byte for byte.
- Full mypy and the tenth study’s historical replay remain open. The memory limit stopped mypy, and the tenth study’s row files are absent.

## Shared repair

The changes are relative to `ed1d27b3030825a8d7ecffc60b52ed516fdbde81`. No changes to `src`, committed evidence, laws, seeds, thresholds or gate criteria. No study run or commit.

- Under `tests/studies/evidence`, `schema.py:67,74` routes strict readers through `reported_inference`. It retains the finite estimate and `plugin_std_error`, writes two absent limits and leaves other unavailable statuses to raise.
- `properties.py:528,550,675` records and counts misses and non-rejections. `property_verdicts.py:1205` preserves them in derived rows. `simultaneous.py:494` counts both repeated-outcome joint claims as misses when a member withholds.
- `performance.py:32` counts paired absent limits in persisted primary rows. Coverage uses the full denominator. `document.py:243,257,370` shows withheld counts in accuracy and property tables. Historical inputs without withholding retain their published schemas.

## Reader and mutation tests

`tests/unit/test_study_withheld.py:143` supplies constructed `ParameterEstimate` objects at the fit or measurement boundary. It exercises study writers, Parquet round trips, validation, summaries, a coverage gate and the rendered accuracy table. One withheld draw leaves 59/60 covered and fails the gate. Property coverage is 2/3 where applicable.
`C` means `constant_node_plugin` and `constant_arm_cell_plugin` from the review. `D` means `few_deciding_units_plugin` for low degrees of freedom. `S` means `separated_score_plugin`. Counts show passing reader cases and failing tests after each mutation.

| Study | Statuses | `test_withheld_draw` | Drop caught | Cover caught | Exact CSVs |
| --- | --- | ---: | ---: | ---: | ---: |
| learned-regimen-ltmle | C D | 3 | 3 | 3 | 2/4 |
| learned-rule-compositions | C D | 3 | 3 | 3 | 4/4 |
| learned-rule-cvtmle | C D | 3 | 3 | 3 | 4/4 |
| learned-rule-cvtmle-boundary | C D | 3 | 3 | 3 | 5/5 |
| learned-rule-ep | C D | 3 | 3 | 3 | 4/4 |
| learned-rule-fold-covariance | C D S | 4 | 4 | 4 | 3/4 |
| learned-rule-optimal-compositions | C D | 3 | 3 | 3 | 4/4 |
| learned-rule-optimal-regret | C D S | 4 | 4 | 4 | 3/4 |
| longitudinal-repeated-outcome | C D | 3 | 3 | 3 | 3/4 |
| learned-rule-ep-declared (additional) | C D | 3 | 3 | 3 | unavailable |

`test_unexpected_status` at line 223 rejects `out_of_range_plugin` everywhere and S outside the two allowed studies. Line 232 tests incomplete joint bands. The tests also alter persisted records to check rejection of missing and falsely covered draws.

## Search and replay

The scan of `tests/studies` found the same refusal in `learned_rule_ep_declared.py`, formerly `require_interval` at line 465. Its fit and row now use the shared reader at lines 459 and 558. I left distinct reference, retry, shape and status checks in place, including the few-cluster, thin-node, projection, SNMM, g-formula, sequential-baseline and variable-importance studies. [Scan during repair](evidence/study-readers/scan.out) and [final inventory](evidence/study-readers/scan-final.out) list functions, accesses and raise sites, including incidental matches.

[Recomputed hashes](evidence/study-readers/summaries.out) show **32/37 exact** across nine summaries, nine equivalence tables, eight of nine performance tables, five of nine property tables and the boundary reading. The differences are `performance-tests.csv` for learned-regimen-ltmle and `properties.csv` for that study, fold covariance, optimal regret and repeated outcome. All five pass `rtol=1e-10, atol=1e-12` and [match base output](evidence/study-readers/base.out) exactly.

## Commands and last lines

`$E` denotes `rows/X385/evidence/study-readers` in the plans repository. Run from the library root with its own `src` and root on `PYTHONPATH`. Base comparisons use the base imports and the repaired checkout’s committed rows. [Test selection](evidence/study-readers/targets.txt) excludes registered draws, study loops and large cases. [Test output](evidence/study-readers/checks.out) lists failures.

- `python $E/base_readers.py` on base → `32 reader witnesses failed on base`. `python $E/mutations.py` → `64 mutations caught`.
- `python $E/summaries.py` → `Byte mismatches` for the five tables above. `python $E/summaries.py --base` on base → `Byte mismatches []`.
- Both pytest runs used `python -m pytest -q -n 3 --dist loadgroup -p no:cacheprovider --tb=short` and distinct temporary directories.
- `CLEVERLY_TEST_TIER=static` with `--basetemp=../tmp/readerStatic01 tests/unit --ignore=tests/unit/test_method_evidence.py` → `15 failed, 12384 passed, 1 skipped in 222.82s`. Known failures were 13 Bash launches in `test_ci_scope_sites.py` and two in `test_red_cell_ledger.py`.
- `--basetemp=../tmp/readerNamed01 "@$E/targets.txt"` → `19 failed, 630 passed, 16 warnings in 423.97s`. All failures were lean-checkout cases in `test_declared_run.py`.
- `python -m ruff check --no-cache --extend-exclude tests/canonical .` → `All checks passed!`. The same options with `ruff format --check` → `3460 files already formatted`.
- `python $E/types_check.py` runs `python -m mypy` with a temporary cache → `Stopped mypy at 650 MB`. An earlier unguarded attempt exceeded the requested memory budget before interruption.
- With `--follow-imports=skip --allow-untyped-defs --no-warn-unused-ignores --no-warn-redundant-casts` on changed study modules plus the new test → `Found 29 errors in 12 files (checked 43 source files)`. The same 29 file/message pairs occur on the 42 existing files at base.
- `git diff --check -- tests/studies tests/unit tests/tiers.py` produced no output. `python tools/plans_check.py` in plans → `plans-check: 0 error(s), 5 warning(s)` about archive commits.

## Checks left to a full checkout

All nine requested studies had their inputs. Under `tests/canonical`, `replicates.parquet` and `property-replicates.parquet` are absent for `learned_rule_ep_declared`, `multi_arm_drtmle`, `refuter_calibration_longitudinal` and `continuous_time_longitudinal`. The last also lacks `longitudinal-rows.csv.gz` and `secondary-rows.csv.gz`. Run `python $E/summaries.py learned_rule_ep_declared` and repeat the two pytest commands with fresh temporary directories there.

CI still needs the full mypy run, excluded test cases, `test_method_evidence.py` and the installed-package checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py`.
