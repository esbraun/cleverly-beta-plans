# X185 progress

## Current state

Library PR #1233 still at 5ffb24d4bb4. Fix ready on `audit/x185-workers` @ fcc4b2ba633 and local audit/x185. Plans `audit/x185` @ f672215dcc53 before review. Worker startup peak now included, fit growth independently checked. Fresh review clean. On Linux all 18 tests passed on both 3.11 and 3.13. On Windows 14 passed, four Linux-only checks skipped. Ruff, typecheck, prose, docs-impact and diff checks green. Monitor first CI for other failures to batch, update PR body and push audit/x185. Require green full CI on new head, then admin merge, post-merge verification and close.
Scratch: /home/esbraun/x185-py311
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

Next step: Push reviewed fix.
