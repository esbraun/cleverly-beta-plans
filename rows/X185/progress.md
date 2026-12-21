# X185 progress

## Current state

Library `audit/x185` @ fcc4b2ba633, PR #1233. Plans `audit/x185` @ 302c34c015c5 before CI update. The initial PR worker failure was the only independent red. The reviewed fix from audit/x185-workers is now included. The new head runs full CI 50820245452, verification 50820245527 and docs impact 50820245529. Check live GitHub results; merge only on finished green, verify main, cancel leftover PR runs and archive.
Linux 3.11 and 3.13 passed 18 worker tests each, Windows 14 plus four /proc skips. Earlier full Windows suite at 5ffb24d4bb4 and all other gates passed. The only subsequent edit is that Linux worker test, independently reviewed in worker-review-2.md. Ruff, formatting, types, prose and docs impact rechecked on fcc4b2ba633. No user decision, local run or study outstanding.
Scratch: /home/esbraun/x185-py311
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

Next step: Check full CI.
