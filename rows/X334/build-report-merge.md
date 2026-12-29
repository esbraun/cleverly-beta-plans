# X334 merge report

## Open questions

One numerical discrepancy remains in `tests/unit/test_hazard_walk_blocks.py:202`. The same test fails on incoming main with exactly the same result. It needs separate investigation if this platform must reproduce the golden values.

There are no outstanding merge decisions.

## Merge state

| Revision | Commit |
|---|---|
| Merge base | `7a2fd5a9` |
| Branch HEAD | `16d65a6b` |
| Incoming main | `3447345d` |

All four conflicts are resolved in the working files. The Git index remains unmerged as requested. Nothing was staged, committed, pushed, reset or aborted.

The section 3, item 7 flag was **not implemented**. No test or threshold was changed.

## Conflict resolutions

| File and lines | Resolution |
|---|---|
| `src/cleverly/inference/influence.py:2433–2440` | Combined the branch’s interval-selection documentation with main’s requirement that each longitudinal contrast component retain its own sparse-history label on replay. |
| `src/cleverly/longitudinal/_memory_guard.py:432–433` | Retained both `record_bytes` and `outcome_blocks`. The prediction includes working-model outcome storage at line 1562 and policy-record storage at line 2121, with both counts populated at lines 3037–3045. |
| `src/cleverly/longitudinal/hazard.py:739–757` | Retained the branch’s treatment paths alongside main’s follower limits and limit construction. |
| `src/cleverly/longitudinal/hazard.py:5928–6030` | Kept both initial-prediction reconstruction and main’s boundary-cell calculation. |
| `src/cleverly/longitudinal/hazard.py:6090–6120` | Preserved per-target predictions and residuals alongside constant-node detection, boundary cells and the excluded-limit status. |
| `src/cleverly/longitudinal/hazard_backward.py:1782–1820` | Preserved the backwards pass’s prediction and residual records while retaining main’s treatment of follower limits and excluded bounds. |

## Clashes outside the conflict markers

### Withheld differences

**Fixed at `src/cleverly/inference/influence.py:2814–2837`.**

The branch already checked whether inference was available before adding hidden variance. Its missing-record and identical-policy branches could still assign an experimental reason to a withheld difference.

The constructor now returns before any of those operations when the estimate withholds inference. This preserves main’s withholding status, prevents a hidden variance addition and prevents a new branch-specific support reason.

### Automatically merged files

I checked the overlapping changes and found no additional correction necessary.

| Area | Finding |
|---|---|
| Point estimates | `src/cleverly/estimators/tmle.py:11817,12001,12262` retains the received-treatment design for working-model decisions, policy records and the deciding records of embedded strata. |
| Longitudinal replay | `src/cleverly/longitudinal/estimator.py:2285,2332,5558,16138` preserves component-specific support during fitting, reporting and replay. The record builders at lines 6697 and 7033 remain connected. |
| Hazard status | `src/cleverly/longitudinal/sequential.py:1317–1320,1342` retains the policy records and excluded-limit field. `src/cleverly/longitudinal/estimator.py:7399` reads the latter when determining withholding. |
| Changed arguments | `src/cleverly/longitudinal/estimator.py:9107–9110,10077–10082,10237` uses main’s updated tuned-declaration result and report-name checks. |
| Summaries | `src/cleverly/_summary/_estimates.py:591,656,710,832` retains the inference checks before displaying intervals and the branch’s explanation of skew intervals. Main’s constant-outcome explanation remains available. |
| Study and test registration | The automatically merged audit, tier declarations, fitted-policy tests, method-evidence declarations and clause bindings retain both sides’ additions. |

## Checks

All pytest runs used at most four workers, separate temporary directories, disabled bytecode writes and the requested repository import paths.

### Static analysis

| Check | Last line |
|---|---|
| `ruff check .` | `All checks passed!` |
| `ruff format --check .` | `4043 files already formatted` |
| `mypy` | `Success: no issues found in 413 source files` |
| `git diff --check -- src` | No findings |

All four edited files have LF line endings and contain no conflict markers.

### Pytest

| Run | Last line |
|---|---|
| Static tier, `CLEVERLY_TEST_TIER=static pytest -q -n 4 --dist loadgroup tests/unit` | `15 failed, 12109 passed, 1 skipped in 167.86s (0:02:47)` |
| Targeted checks, 118 selections | `13 failed, 10035 passed, 16 skipped, 1420 warnings in 1275.76s (0:21:15)` |
| `tests/unit/test_method_evidence.py` | `2699 failed, 10398 passed, 2634 skipped, 3 warnings, 2460 errors in 657.80s (0:10:57)` |

The targeted run included the correlated-contrast tests, hidden-variance rebuilds, memory modules, hazard and backwards-targeting tests, longitudinal replay, fitted policies, inference and summary tests, working-model withholding tests, and relevant end-to-end tests.

**The correlated-contrast, hazard-limit, silent-outcome and sparse-history replay tests passed.** No memory test failed.

An additional check exercised withheld differences with ordinary, identical and missing policy records, together with fitted and derived hazard differences under both targeting algorithms.

```text
12 component/status cases and 8 fitted or derived hazard differences passed
```

## Failures classified separately

### Existing numerical discrepancy

`tests/unit/test_hazard_walk_blocks.py:202`, `test_the_one_block_fits_are_the_golden_fits`

The competing-risk estimate for `always, relapse @ t=1` differed from the golden record.

| Reading | Value |
|---|---:|
| Golden | 0.08182591960040923 |
| Incoming main | 0.08182591973346844 |
| Merged worktree | 0.08182591973346844 |
| Relative difference | 1.62612535e-09 |
| Existing tolerance | 1e-09 |

I reran the test with the incoming library source loaded directly from Git and then with the merged source.

```text
Incoming main: 1 failed in 6.23s
Merged source: 1 failed in 6.25s
```

The merge did not introduce this discrepancy.

### Bash access denied

All 13 expected failures occurred in `tests/unit/test_ci_scope_sites.py`.

- `test_an_event_decides_the_profile` at line 91 — ten cases covering library changes, labelled drafts, drafts, schedules, study changes, labels, existing scheduled runs, pushes, pushes without recent full runs and manual dispatch.
- `test_the_differential_check_passes_only_when_every_part_did` at line 123 — three cases.

The Bash subprocesses returned access-denied errors.

### Missing study data

The other two static failures were in `tests/unit/test_red_cell_ledger.py`, both requiring the absent `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz`.

Twelve targeted failures came from absent study inputs.

| Test module | Failures | Missing input |
|---|---:|---|
| `tests/unit/test_projection_thin_cells_design.py` | 2 | Property replicate table |
| `tests/unit/test_working_model_few_events_design.py` | 2 | Property replicate table |
| `tests/unit/test_hazard_msm_study_design.py` | 4 | Calibration pilot `pilot.csv.gz` |
| `tests/unit/test_asymmetric_audit.py` | 4 | Stratified audit records and canonical longitudinal `settle.csv` |

The separate method-evidence run produced the following breakdown.

| Cause | Failures | Setup errors |
|---|---:|---:|
| Missing row or harness files | 1,825 | 458 |
| Missing replicate frames | 840 | 2,002 |
| Incomplete manifest file sets | 17 | 0 |
| Incomplete property-failure file sets | 13 | 0 |
| Explicit lean-checkout refusals | 4 | 0 |
| **Total** | **2,699** | **2,460** |

These failures prevent verification of the affected committed study evidence. No study data was fetched or regenerated.

## What could not be checked

- The missing canonical study records prevent complete evidence and calibration verification.
- The Torch-dependent joint memory tests were skipped because Torch is unavailable.
- Platform-specific memory checks requiring `sysconf` or glibc were skipped.
- The Bash-dependent CI checks remain blocked by the sandbox.
- The full test suite and study reruns were outside the requested scope.

**The working-file resolutions are complete and remain unstaged.** The only non-data, non-sandbox failure reproduced identically on incoming main.