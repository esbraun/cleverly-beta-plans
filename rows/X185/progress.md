# X185 progress

## Current state

Library `audit/x185` @ 83eda3346f6. Plans `audit/x185` @ b1d180f9d7f1 before final-review.md. Independent review reconciled 77 files and cleared all stages. No library PR. Integration tests passed 4,316. The nox docs build, docs impact without waivers, and diff checks passed at this head. Final lint, typecheck, prose, tutorial runtime, fast suite, PR and main CI remain. Check new main for conflicts, especially X151 disclosures.
Local TWINS execution started 2026-12-20 18:34 Pacific, session 77524 in tutorials. In %TEMP%/X185tutorial, run.ps1 ranking-exposures twins-causal-inference runs scripts/execute_notebook.py --timeout 7200 and --check serially in tree @ 1fc0d9a4983. Check run.log, live kernel and git before resuming. First TWINS execution passed and is pushed. Verification started at 19:25 Pacific (kernel 28520). Nine other notebooks passed both commands. Recheck population-impact with ca751d56f99 after TWINS. Then run test.ps1 for the affected fast and slow tutorial cases, one at a time. No study or pending user decision. Run the local fast suite separately with PYTHONUTF8=1 and MPLBACKEND=Agg.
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

Next step: Check TWINS.
