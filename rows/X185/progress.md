# X185 progress

## Current state

Staged `audit/x185-workers` @ 235c2b49d6d reproduced and stabilized loky restarts. Linux 3.11 and 3.13 passed the module, but worker-review.md requires charging transient import peaks. Fix and re-review before updating the library PR. Plans `audit/x185` @ e7c3575c4c73 before review. Scratch: /home/esbraun/x185-py311
Library PR #1233 head `audit/x185` @ 5ffb24d4bb4. Plans `audit/x185` @ 14a6cbb9e2cb before this update. CI run 50805474058 job 156790967847 failed on Linux Python 3.11. A worker shut down during the ATMLE many-row memory test, invalidating /proc sampling. Verify stable import and PID coverage on Linux, independently review the worker tests, preserve every peak bound. Stage fixes on audit/x185-workers before one push to the open PR. Inspect all outstanding current jobs (including full run 50805500570) and require green on the updated head. No study, new library API or user decision.
All local gates passed including the Windows fast suite (81,692 passed, 2,827 skipped, 11 xfailed, %TEMP%/X185-fast2.log) and nox docs. The reviews and final body are in this directory. Monitor PR and full workflow_dispatch on the head, verification and docs impact. Merge only after all applicable jobs finish green. Check post-merge CI, cancel leftover PR runs, notify coordinator and archive. No study, user decision or local job outstanding.
Previous failures were corrected on targeted runs. Windows and Linux passed all 281 numerical module tests each. Four-worker memory tests passed 167. Earlier portability checks passed 107 on Windows and 108 on Linux including SIGKILL, plus 260 surface checks on Windows. Rerun the allocation and mutation witnesses from the library root with its Python and the two check_*.py scripts here. No registered study change. All independent reviews clean. Ruff, types, prose, docs impact (five reviewed waivers), diff checks passed.

Scratch: %TEMP%/X185alloc
Scratch: %TEMP%/X185oracle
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

Next step: Preserve worker peaks.
