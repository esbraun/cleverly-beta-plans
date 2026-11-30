# X7 pilot, runner A

- cleverly-tmle commit: `385d0baf0becf9ac5328af8b65ab543ea260b9ca` (branch `claude/project-thread-w0dhq8`), `git status -s` empty before and after.
- Python 3.13.14, scikit-learn 1.9.1, NumPy 2.5.4. `nproc --all` = 4, all five thread variables 1.
- Design tests before the run: two-phase 28 passed, 7 skipped; case-control 22 passed, 6 skipped.
- Started 2026-11-29 23:21Z, last line written 2026-11-30 00:32Z. Total wall about 72.6 min (4,355 s to the final check). CPU time was not metered separately; with 4 jobs it is about 4x wall, near 4.8 CPU-h, below the 6 CPU-h and 3 h wall budgets.

| stage | draws | finished (Z) | wall |
| --- | --- | --- | --- |
| S1 shift | 0-499 | 00:21:14 | about 60 min |
| S1 case-cohort | 0-1,999 | 00:25:52 | about 4.6 min |
| S2 design I, J=1 | 0-1,999 | 00:26:59 | about 1.1 min |
| S2 design I, J=3 | 0-1,999 | 00:28:25 | about 1.4 min |
| S2 design II, J=2 | 0-1,999 | 00:32:40 | about 4.3 min |

- Lines per file: shift 500; case-cohort, design_i_j1, design_i_j3, design_ii_j2 2,000 each. `--count`: S1 2,500, S2 6,000.
- Failed arms (`"failed": true`): case-cohort 1, all other files 0. It is draw 743, arm `augmented_booster`, `CapabilityError`: "The sampling tilt did not solve its score equations in 25 steps (largest score 1.79 times its tolerance)...". Kept as a result, not rerun.
- Restarts: none. Nothing reused. No traceback. `run.log` is empty (the pilot prints nothing).
