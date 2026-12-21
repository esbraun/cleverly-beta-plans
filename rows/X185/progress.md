# X185 progress

## Current state

Library `audit/x185` @ 4d650fb9234. Plans `audit/x185` @ 15b64d3e1c35 before this review.
The first source/test review of b74d0b604a8 found three major issues and one minor. See implementation-review.md. Fix zipper replication conditions and tests, bootstrap notes and full E-value duplication. Parent independently reproduced the zipper test failure with 51 companion tests passing. The provenance, support disposition, citation, measurement, capability sweep and plot matrix group passed 1,967 tests. Numerical and shared results in #1808.
No library PR. Fresh repeat review is required, plus docs, tutorial and complete change review. No study or decision pending.
Local serial notebook execution from 7ca5b95464c via $env:TEMP/X185tutorial/run.ps1 sampling-weights plots trial-with-external-data randomized-pilot collaborative-tmle cross-fitting point-treatment-tmle survey-nonresponse. See run.log there. Verify imports, outputs and each --check before copying and pushing to audit/x185. TWINS follows with --timeout 7200. Run fast and slow semantic checks after each affected tutorial. One heavy job at a time. No study job.
Scratch: %TEMP%/X185tutorial
Scratch: %TEMP%/X185witness
Scratch: %TEMP%/X185source
The temporary witness cache and source cleanup were denied by automatic review. Do not retry denied actions.
Scratch: %TEMP%/X185grid
Grid scratch cleanup also denied by automatic review.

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

Next step: Fix plots.
