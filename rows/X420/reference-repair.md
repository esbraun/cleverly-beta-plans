# X420 · Interval reference repair

All three findings are addressed. No internal caller reaches the new refusal.

## Replay and callers

- `src/cleverly/inference/influence.py:5284` raises `ValueError` before rebuilding an endpoint when `components` accompany a true `_split_added`. The message says to call `interval_reference` without components.
- At `:5219`, the inference-scale SE excludes hidden variance added separately for one split and includes additions already pooled for a median. At `:5239` the docstring explains the refusal.
- Before editing, I searched for `interval_reference` and `bound_limits` in source, docs, README and notebooks. Only `src/cleverly/sensitivity/_limits.py:50,54` call the rule. They forward options from `_limits.py:170`, `marginal.py:1646` and `omitted_variable.py:4090`. None passes components. No documentation or notebook call supplies them.
- [Single-split check](evidence/reference-repair/check.py) and [output](evidence/reference-repair/output.txt) confirm the existing path is correct. Given the original arms, a bare difference, a fitted pair and a smooth contrast each add H = 0.0006583829 once, including with SE 0.08. Changing the policy mass gives H/4 on the bare difference. The fitted skew rule keeps H and drops the records at `influence.py:5312–5314`.
- Three identical ratios replay with pooled log SE 0.125256 and limits [1.776270, 2.952070].

## Regressions in `tests/unit/test_policy_ratio_interval.py`

- `:218–229` keeps the original check and tests both limits at point 0.33 and SE 0.08 against [0.158487, 0.496812]. Clearing the contrast only at the original point without a supplied SE failed with [0.150666, 0.504418].
- `:232–242` checks three identical differences. Replay without arms preserves variance 0.0034478783 and limits [0.404914, 0.635086]. Reattaching matching arms must raise. Disabling the guard returned variance 0.0041062612 and [0.389182, 0.647232], failing the test.

## Commands and limits

- `python $check` from the library root, with the script linked above, ended `checks complete`. Both mutations ran in memory. The script and pytest checked `cleverly.__file__` against the active tree.
- All pytest runs used `python -m pytest -q -n 3 --dist loadgroup -p no:cacheprovider --basetemp=<fresh tmp child> --tb=line --disable-warnings`.
- Callers from `rg -l 'interval_reference|bound_limits' tests/unit -g 'test*.py'` plus `test_learned_rule_bound_limits.py` ended `4 failed, 1296 passed, 142 warnings in 249.77s (0:04:09)`. To avoid registered draws I selected only the two limit tests at `test_ovb_limit_plain_design.py:188,209` and test definitions at `test_sensitivity_limit_causes.py:343–389,408–496,572–655,696`.
- `CLEVERLY_TEST_TIER=static` on `tests/unit` ended `15 failed, 12367 passed, 1 skipped in 279.00s (0:04:38)`.
- Rerunning only failed node IDs on `base` with its own import paths ended `19 failed in 73.62s (0:01:13)`. Bash failed in 13 cases of `test_ci_scope_sites.py`. For four in `test_asymmetric_audit.py` and two in `test_red_cell_ledger.py`, `git ls-files -t` confirmed S under `tests/canonical` for `tmle3_stratified/interval-audit.parquet`, `ltmle/property-replicates.parquet` and `continuous_time_longitudinal/longitudinal-rows.csv.gz`.
- `python -m ruff check --no-cache . $check` ended `All checks passed!`. `python -m ruff format --check --no-cache . $check` ended `4133 files already formatted`.
- `python -m mypy --cache-dir=<tmp cache>` on both edits ended `Found 63 errors in 1 file (checked 2 source files)` after a cached retry within the memory limit. All were missing test annotations. The test alone on `base` ended `Found 63 errors in 1 file (checked 1 source file)` with matching diagnostics. An initial `--follow-imports=skip` check gave 64 errors on both trees.
- In plans, `python tools/plans_check.py` ended `plans-check: 0 error(s), 5 warning(s)`. Five archive commits were unavailable.

No open questions. Full study data, the remaining draw-dependent cases, `test_method_evidence.py`, installation checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py`, the full suite and the networked docs build remain for CI.

Automatic approval review blocked cleanup of temporary files from this run by policy. They remain in `tmp`.
