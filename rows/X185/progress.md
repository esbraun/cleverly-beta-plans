# X185 progress

## Current state

Audit library `audit/x185` @ 0702408acf6, plans `audit/x185` @ 3c0f850567e8 (windows-plan.md). Get fresh numerical and memory plan review. Surface fixes passed 260 native tests. Before changes, Linux passed the remaining 27 selections (64 tests), confirming a platform-sensitive problem. WSL recheck 5792 uses /tmp/x185-portable.log. Review the surface and portability fixes, then complete all local and CI gates.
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

Next step: Review memory plan.
