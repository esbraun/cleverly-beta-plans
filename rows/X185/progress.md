# X185 progress

## Current state

The final nox docs build passed. Native Windows fast suite running at 5ffb24d4bb4 from 2026-12-21 00:52 Pacific in session 13556. Output %TEMP%/X185-fast2.log. Command python -m pytest -v -n auto --dist loadgroup --tb=short -rfE --durations=25 with PYTEST_XDIST_AUTO_NUM_WORKERS=4 PYTHONUTF8=1 MPLBACKEND=Agg OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1. Check actual log and process before any restart. Finalize pr-body.md with local results and open with full-ci, monitor every job, merge, check main and close.
Library `audit/x185` @ 5ffb24d4bb4. Plans `audit/x185` @ ee535ae3ff6b with final Windows review. All previous failures were corrected on targeted runs. Windows and Linux passed all 281 numerical module tests each. Four-worker memory tests passed 167. Earlier portability checks passed 107 on Windows and 108 on Linux including SIGKILL, plus 260 surface checks on Windows. Rerun the allocation and mutation witnesses from the library root with its Python and the two check_*.py scripts here. No registered study change. All independent reviews clean. Ruff, types, prose, docs impact (five reviewed waivers), diff checks passed.
Scratch: %TEMP%/X185alloc
Scratch: %TEMP%/X185oracle
Local Windows fast run at 83eda3346f6 on Dec 20–21 (log %TEMP%/X185-fast.log) had 81,586 passes, 2,826 skips, 11 expected failures, 30 failures and 9 errors. Twelve failing expectations in four test modules addressed in 4f67d566e23. X184 merged via ff7b47c71a6 to get the SIGALRM fix, verified on Windows. Other failures include native path ordering, newline, resource and fork assumptions, numerical witnesses and allocation checks. Correct the root causes under project upkeep, preserve validation strength and independently review every change. No study or user decision pending. No library PR.
Previous stage reviews clean through 83eda3346f6. All 11 notebooks and eligible runtime checks, nox docs, lint, types, prose, docs impact and 4,316 integration tests passed there. Complete targeted Windows and Linux rechecks, current docs review, final gates and PR, CI, merge, main verification, archive.
Scratch: /home/esbraun/x185-verify
Scratch: %TEMP%/X185tutorial
Scratch: %TEMP%/X185grid
Scratch: %TEMP%/X185source
Scratch: %TEMP%/X185witness
Automatic review denied the three agents' temporary grid, source and witness cleanup commands. Do not retry denied actions.

Reproduced EFA-001 at e42b72ba6b8 (base).
Plans claim #1800 merged at 91f8272e3571. No library PR, running studies or pending decisions.

## Reproduction

Read external-review/external-follow-up-audit/probes/E/main-{0,1,10}.json.
Coverage out of 500 was 478 Gaussian, 370 lognormal and 320 rare costs.
All carried support. None of the 180 samples without a treated shock covered +0.25.

Single regression witnesses using stress.fit(20261219, cell, rep) on main

| Cell, rep | Estimate | 95% interval |
| --- | --- | --- |
| 0, 0 | 0.255582 | [0.246553, 0.264620] |
| 1, 4 | -0.324767 | [-0.489481, -0.120827] |
| 10, 0 | -0.748260 | [-0.756970, -0.739552] |

All three returned T01.continuous support without inference warnings or limits.
The last has no treated shock and empirical curve skew -0.022.
The skew correction (inference/influence.py:2080-2096) cannot see the absent cost.
The canonical Beta outcome (tests/studies/canonical_tmle.py:122-160,247-261)
was fitted without declared bounds. The key (_support_rows.py:72,342)
also matches unbounded costs. No coverage experiment was rerun.

Next step: Check rerun.
