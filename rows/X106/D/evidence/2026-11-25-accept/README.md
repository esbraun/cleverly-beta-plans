# X106 part D acceptance (plan rev 3 section 6)

Run 2026-11-25 on the cloud 4-core machine (numpy 2.5.5, scikit-learn 1.9.1, scipy 1.18.1),
thread variables 1, each cell in a fresh process with `sys.path` set to its arm (`cell.py`
refuses if `cleverly` comes from elsewhere; HEAD, `cleverly.__file__` and the
`max_memory_bytes` sentinel are recorded per record).

- Baseline: main `6e5779da` (after Fix-9), worktree `/home/user/x106-d-base`.
- Candidate: `claude/x106-part-d` at `d0710026` (rebased onto `6e5779da`).

Order ABAB in `pairs.py`. Pilot: 5 pairs per cell (`pilot-*.jsonl`); `size.py pilot` sizes n by
plan 2.2 (`pilot-sizing.out`). Acceptance pairs are fresh (`accept-*.jsonl`); pilot pairs do not
count. `size.py accept` gives the verdicts (`accept-verdicts.out`).

## Claims

| cell | claim | threshold | n | mean ratio | 95% bound | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | post-nuisance traced peak (base / cand) | >= 5 | 7 | 18.74 | 18.74 | PASS |
| M2 | whole-fit peak RSS (base / cand) | >= 1.5 | 8 | 3.159 | 3.150 | PASS |
| T2 | whole-fit wall (cand / base) | <= 1.05 | 8 | 0.810 | 0.836 | PASS |
| M3 | lbfgs density-fit traced peak (base / cand) | >= 1.5 | 7 | 1.854 | 1.854 | PASS |
| M4 | liblinear density-fit RSS (dense / sparse, candidate) | >= 2 | 7 | 2.436 | 2.435 | PASS |
| M5 | pipeline density-fit traced peak (cand / base) | <= 1.02 | 7 | 1.000 | 1.000 | PASS |
| S1 | 10k growing wall (cand / base) | <= 1.10 | 7 | 0.882 | 0.924 | PASS |
| S1 | 10k incremental RSS (cand / base) | <= 1.05 | 7 | 0.667 | 0.667 | PASS |

Medians: M2 base 2,382 MiB 63.4 s, cand 752 MiB 50.9 s; M1 traced 1,478 MiB vs 79 MiB; M3
1,934 MiB vs 1,043 MiB; M4 dense 1,443 MiB 33.8 s, sparse 592 MiB 23.4 s; M5 traced equal, wall
45.9 s vs 48.9 s (not a claim; the column-wise fill, plan rev 3 section 0); S1 977 vs 725 MiB.
Base walls in the acceptance pairs ran higher than in the pilot (M2 63 s vs 54 s); the pairs
alternate, so the ratio absorbs the drift.

Identity: every pair's digest (psi, SE, influence curve of each estimate, quadrature shift; the
density on density cells) is the same in both arms on every cell, and dense against sparse on M4.

## J1: deviation

The baseline refuses J1 (100k fixed 10, `n_jobs=3`) at its preflight on main ("the quadrature nodes
need about 10.0 GB"), so no paired wall ratio exists. J1 is recorded as a completion: the candidate
completed all 5 pilot runs (wall 35.7 to 36.7 s, parent RSS 1,006 to 1,015 MiB, children 214 MiB)
with a digest equal to the `n_jobs=1` digest. No acceptance pairs were run.

## Completion cells (candidate only, once)

| cell | request | status | wall | peak RSS |
| --- | --- | --- | --- | --- |
| C1 | 100k growing, lbfgs, 14 GiB address-space cap | ok at the default budget | 400.6 s | 8,044 MiB |
| C1s | 100k growing, liblinear | ok at the default budget | 215.5 s | 3,487 MiB |
| C3 | 300k fixed 10, lbfgs | ok at the default budget | 172.5 s | 1,801 MiB |
| C2 | 1m fixed 10, lbfgs | ok at the default budget (no fallback needed) | 652.0 s | 5,282 MiB |

`complete.jsonl` holds the estimates. The baseline refuses C1, C2 and C3 at its preflight.
