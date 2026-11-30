# X94 PR A: neutrality record for the access hooks (plan 3.7.9)

A side: cleverly-tmle 3e31e7524 (PR A before the hooks), in a detached worktree. B side: PR A head
dc31df5d7. The two sides share the same `main` merge (0834ed8ce). Both ran in one environment
(`/home/user/x94/.venv`, CPU torch) with `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`, on
2026-11-30.

## Part 1: A/B replay

`replay --all` covers 205 studies, about 4 h per side on 4 cores. The shared edit in
`learners/library.py:_validate_learner` is a read-only walk that draws no random numbers, keeps no
state, and runs only when torch is imported. So the replay used one study per estimator family that
calls `_validate_learner`:

`canonical-tmle canonical-drtmle canonical-cvtmle stacked-mar-natural-course-cvtmle canonical-ltmle
point-survival-hazard continuous-time-survival full-refit-bootstrap-and-derived-contrasts
separable-effects shift-policies clustered-tmle weighted-tmle`

Command for each side: `python -m tests.canonical.replay_committed replay --studies <above>
--replicates 20 --jobs 4 --write <dir>`. The A side ran with
`PYTHONPATH=<worktree>/src:<worktree>`. The torch pair puts first on `PYTHONPATH` a directory whose
`sitecustomize.py` runs `import torch`, so the walk runs in every process, loky workers included.
Each pair was then compared with `compare A B --rtol 0`.

| pair | wall (A, B) | result |
| --- | --- | --- |
| A / B (torch absent) | 313 s, 297 s | `compare: equal` (every study's rows equal) |
| A_torch / B_torch (torch imported everywhere) | 308 s, 327 s | `compare: equal` |

## Part 4: digest witness

The script is `rows/X94/neutrality.py`. It fits the default MLP learners on the plumbing fixtures
and runs three cross-fitted `TMLE` fits on fixed seeds. It then hashes the predictions, estimates,
SEs and influence curves.

The `meta` record names both trees: A is 3e31e7524 and B is dc31df5d7, each with a clean diff (the
empty-diff hash `e3b0c442…`). Result: `EQUAL: 24 hashes compared, 0 differ`.
