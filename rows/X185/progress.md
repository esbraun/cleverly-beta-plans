# X185 progress

## Current state

Library `audit/x185` @ 83219102720 includes support, summary, plot, sensitivity and regression changes. 16 witnesses and 1,001 shared/grid checks passed. Original probe verified with one warning and experimental at all three fixed inputs. Check truncation summaries, docs and tutorial updates, then final lint, types, tests, nox, docs review and implementation review. Plans `audit/x185` @ 895cc0075810. No library PR yet.
Local serial notebook execution from 7ca5b95464c via $env:TEMP/X185tutorial/run.ps1 sampling-weights plots trial-with-external-data randomized-pilot collaborative-tmle cross-fitting point-treatment-tmle survey-nonresponse. See run.log there. Verify imports, outputs and each --check before copying and pushing to audit/x185. TWINS follows with --timeout 7200. Run fast and slow semantic checks after each affected tutorial. One heavy job at a time. No study job.
Scratch: %TEMP%/X185tutorial
Scratch: %TEMP%/X185witness
Scratch: %TEMP%/X185source
The temporary witness cache and source cleanup were denied by automatic review. Do not retry denied actions.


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

Next step: Verify.
