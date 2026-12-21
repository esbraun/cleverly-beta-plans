# X185 progress

## Current state

Library `audit/x185` @ b9a9088cd1e addresses all four findings from #1809. Plans `audit/x185` @ 1c723a23d309 before the remediation table. Review 23b552ed81c and b9a9088cd1e against implementation-review.md. Also review docs and tutorials. No library PR yet. No registered results moved. No user decisions pending.
The nine remediation modules passed 419 tests. The earlier provenance, support disposition, citation, measurement, sweep and plot matrix group passed 1,967 tests. Recheck the final diff. Verify docs impact against pr-body.md, prose, nox, lint, types, fast and affected slow tests before PR.
Local serial notebook execution from 7ca5b95464c via $env:TEMP/X185tutorial/run.ps1 sampling-weights plots trial-with-external-data randomized-pilot collaborative-tmle cross-fitting point-treatment-tmle survey-nonresponse. See run.log there. Verify imports, outputs and each --check before copying and pushing to audit/x185. TWINS follows with --timeout 7200. Run fast and slow semantic checks after each affected tutorial. One heavy job at a time. No study job.
Scratch: %TEMP%/X185tutorial
Scratch: %TEMP%/X185witness
Scratch: %TEMP%/X185source
The temporary witness cache and source cleanup were denied by automatic review. Do not retry denied actions.
Scratch: %TEMP%/X185grid
Automatic review denied grid scratch cleanup as well. The first nine X185 log entries moved verbatim to archive/tracker-history.md for tracker space.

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

Next step: Recheck fixes.
