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

## J1 (redone after the acceptance review, finding M1)

Main refuses J1 (100k fixed 10, `n_jobs=3`) at its preflight ("the quadrature nodes need about
10.0 GB"; `pilot-J1-refused.jsonl`). The first packet recorded J1 as a completion; the review
asked for the planned paired claim instead. Both arms now run with `--bypass-preflight`, which
lifts main's `NODE_MEMORY_BUDGET` in the parent (the candidate passes its own preflight). Pilot 5
pairs (`pilot-J1.jsonl`), n = 7 by plan 2.2, 7 fresh pairs (`accept-J1.jsonl`) on candidate
`00716003` (the review fixes):

| cell | claim | threshold | n | mean ratio | 95% bound | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| J1 | `n_jobs=3` wall (cand / base) | <= 1.10 | 7 | 0.747 | 0.790 | PASS |

Medians: wall 49.6 s vs 36.2 s; parent peak RSS 2,528 vs 1,007 MiB; worker RSS sampled every
50 ms with psutil (descriptive): summed peak 2,759 vs 1,626 MiB, largest worker 1,299 vs 592 MiB.
The earlier "children 214 MiB" field was the `git rev-parse` child carrying the parent's RSS (the
review's finding); `cell.py` now reads HEAD and worktree cleanliness before its imports. Digests
equal across arms and equal to `n_jobs=1`.

## M1 recheck on the fixed candidate

The review fixes change `_target` (each cell's per-row arrays are rebuilt per stage), so M1 ran
again, 7 pairs, against main (`recheck-M1.jsonl`): traced post-nuisance peak 1,478 MiB vs 67 MiB,
ratio 21.93, bound 21.93 (threshold 5): PASS. Digests equal. The other cells' code paths are
unchanged in kind by the fixes (the whole-fit cells run the rebuilt `_target`, small O(n) work at
3 pairs) except the sparse density guard's count, which moves no measured cell.

## Notes on the statistics (review m2, m4)

- S1's incremental RSS had no pilot (the field was added for the acceptance pairs), so its n is
  S1's wall-sized 7; its bound 0.667 sits far inside 1.05.
- The 0.05 s and 20 MiB floors are plan 2.2's small-data floors; no verdict used them.
- `size.py` prints `REVISE(>30)` when the formula needs more than 30 pairs.
- Every record from the J1 rerun on carries `clean: true` (tracked files unmodified). The first
  packet's records predate the field; both worktrees were clean then (`git status` before the run).
- The identity digest covers psi, SE, influence curves and the quadrature shift, not the band
  or pair support; the review's own cross-arm check matched those (`acceptance-review.md`).

## Completion cells (candidate only, once)

| cell | request | status | wall | peak RSS |
| --- | --- | --- | --- | --- |
| C1 | 100k growing, lbfgs, 14 GiB address-space cap | ok at the default budget | 400.6 s | 8,044 MiB |
| C1s | 100k growing, liblinear | ok at the default budget | 215.5 s | 3,487 MiB |
| C3 | 300k fixed 10, lbfgs | ok at the default budget | 172.5 s | 1,801 MiB |
| C2 | 1m fixed 10, lbfgs | ok at the default budget (no fallback needed) | 652.0 s | 5,282 MiB |

`complete.jsonl` holds the estimates. The baseline refuses C1, C2 and C3 at its preflight.
