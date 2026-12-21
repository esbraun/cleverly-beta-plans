# X185 progress

## Current state

Library `audit/x185` @ 83eda3346f6. Plans `audit/x185` @ 56fc14baa060 before this checkpoint. All stage reviews clean through final-review.md. All 11 notebooks re-executed and verified. Production docs, docs impact without waivers, Ruff, mypy, prose, 4,316 integration checks, 102 fast tutorial tests and all 9 eligible slow tutorial tests passed. No study, user decision or library PR pending.
Local fast suite started 20:23 Pacific, 2026-12-20. Session 12481, `python -m pytest -q -n auto --dist loadgroup --tb=short -rfE --durations=25`, PYTEST_XDIST_AUTO_NUM_WORKERS=4, PYTHONUTF8=1, MPLBACKEND=Agg, OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1. Check process and %TEMP%/X185-fast.log. Resolve any failures, finish pr-body.md and check docs impact. Then PR, green CI, merge, check main CI, archive. Check concurrent X151 and X184 changes.
Scratch: %TEMP%/X185tutorial
Scratch: %TEMP%/X185grid
Scratch: %TEMP%/X185source
Scratch: %TEMP%/X185witness
Automatic review denied these temporary cleanup commands including the detached tutorial worktree. Do not retry denied actions.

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

Next step: Check run.
