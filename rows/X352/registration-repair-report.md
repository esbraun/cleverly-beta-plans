# X352 registration repair

## Open questions

None for this repair. The separate `mediation_incremental` rerun remains with the review thread.

## Findings

1. **Tilt refit** — `docs/technical-reference/method-evidence/missingness-tilt.md:9` and `tests/canonical/recorded-before.md:161` stand. `rows/X352/evidence-review/refits/out-tilt-verdicts.txt:1–29` reports that the rule reproduced all committed verdicts and none changed after the splice. For γ = −1, 1 and 2, bias was equivalent, coverage was .956, .956 and .954, and the 99% SE-ratio intervals were 1.003–1.044, .995–1.036 and .991–1.032, all inside .8–1.2.
2. **Verdicts** — `tests/unit/test_policy_ratio_interval_design.py:175–190` checks the full ordered schema, both label mappings, checks, all numeric fields at relative tolerance 1e-9 with zero absolute tolerance, and nullable verdicts including the six blanks. All 44 gated readings must also pass independently.
3. **CPU time** — `tests/canonical/policy_ratio_interval/run.json:9` records 6.11 CPU-hours for the kept shards. The 108 entries in `rows/X352/evidence-review/study/timing.txt:1–108` total 21,984.0052 CPU seconds.
4. **Coverage** — `docs/technical-reference/policy-ratio-interval.md:76,88–91` gives the measured `hidden_side` example (3,979 of 4,000) and puts “among 3,168 shown bounds” on the `tilt_few` row (3,083 covers).
5. **Refits** — `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-parametric-extensions.md:9–11`, `docs/technical-reference/method-evidence/missing-outcome-attributable-effects-tmle.md:12–14` and `tests/canonical/recorded-before.md:141,157` distinguish the interval change from other changes in the refits. The recomputed verdicts agree. The texts make no claim of universal containment.
6. **Archive** — `tests/canonical/policy_ratio_interval/run.json:10` records the SHA-256 of the committed Parquet bytes. `tests/unit/test_policy_ratio_interval_design.py:171–173` verifies it before scoring. Floats are unchanged. No page-table test or separate run-commit pin was added.

## Commands and last lines

The repair started from `3d3b88616388ee094b330a84c3abb75282c3b7d5`. After the commands below, two ledger rows got back the closing bar that the edit had dropped; `test_recorded_before.py` passed again (634). Python 3.13 resolved `cleverly` to `src/cleverly/__init__.py` in the working tree. Pytest ran serially with `-p no:cacheprovider`, a fresh `--basetemp` under `tmp` each time and one numerical thread.

| Command | Last line or result |
| --- | --- |
| `python -m pytest -q tests/unit/test_policy_ratio_interval_design.py::test_committed_verdicts --tb=short` | 1 passed in 2.44s |
| `python mutations.py` on scratch copies, restoring each edit | 7 rejected, restored copy passed |
| `python -m pytest -q --tb=line tests/unit/test_policy_ratio_interval_design.py tests/unit/test_policy_ratio_interval.py tests/unit/test_recorded_before.py` | 724 passed, 27 warnings in 67.89s (0:01:07) |
| `python -m ruff check --no-cache .` | All checks passed! |
| `python -m ruff format --check --no-cache .` | 4117 files already formatted |
| `python -m tests.prose --path <page>` on each changed page | No findings in the changed sentences |
| `CLEVERLY_TEST_TIER=static python -m pytest -q --tb=line tests/unit` | 15 failed, 12326 passed, 1 skipped in 219.76s (0:03:39) |
| `python -m pytest -q --tb=line tests/unit/test_recorded_before.py` after final ledger wording | 634 passed in 25.93s |
| `python -m ruff format --check --no-cache tests/canonical/recorded-before.md` | 1 file already formatted |
| `git diff --check` scoped to the six edited files | No output |
| `python tools/plans_check.py` in plans | 0 errors, 5 warnings about unavailable archive commits |

The first `passed=False` failed at line 185, 3,999 experimental labels at 183, erased subgroup coverage at 181 and deletion of the coverage column at 178. Filling a blank verdict failed at 185. An altered estimate and swapped draw indices each failed at 173.

Before and after the repair, both files matched `git show HEAD:tests/canonical/policy_ratio_interval/<file>` byte for byte. SHA-256 digests were

- `rows.parquet` — `44d4268f2dfa8cf09cd8323d794417035ca70a1bf4b05a72a6d0edf879a9e231`
- `verdicts.csv` — `a21746fb833d3d9a358f1b0be49952a8cbaca10f1cb9f3042b046dca33653ee9`

## What I could not check

`rows/X352/evidence-review/refits/tilt-rows.parquet` was absent. I checked the saved output and scoring script, without independently rescoring the splice. No registered fit or reserved draw ran.

The static failures match the known 13 Bash startup failures in `test_ci_scope_sites.py` and two `test_red_cell_ledger.py` cases missing `continuous_time_longitudinal/longitudinal-rows.csv.gz`. Git marks that file sparse. The lean checkout also skipped the size check. CI retains the full-data checks in `test_method_evidence.py` and installed-package checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py`.

Automatic approval review blocked deletion of the scratch script, pytest directories and logs by policy. I left them outside both repositories and did not retry.
