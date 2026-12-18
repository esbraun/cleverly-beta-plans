# X141 part 3: review of the StructuralNestedMean worker term

Opus medium, 2026-12-18, read-only, on cleverly-tmle `claude/x141-p3` 68273d9e1a. This commit
added a worker term after tmle #1216 (X165) made `_regress` hand `n_jobs` to its cross-fits.
The fixes are 22a9bdc420 and 6c4dc48486. A confirmation pass found no blocker or major left.

## Findings and answers

| finding | answer |
| --- | --- |
| B1: `n_jobs=-1` and other negative values counted no workers. `structural.py` passed `self.n_jobs` unresolved, unlike BlipProjection. | Fixed. The counts now carry `_memory_guard.effective_jobs(self.n_jobs)`, and a `planned_fits` test with `n_jobs=-1` checks it. |
| M2: `min(jobs, folds)` undercounted the processes. loky starts all `n_jobs` processes once a regression has two or more folds. | Fixed for both guards. `started_workers` is now `jobs` when `jobs > 1` and `folds > 1`, and each started process counts its idle baseline. `busy_workers = min(started, folds)` carries the share. A new cell runs 6 workers on 5 folds (the floor of 5 folds rules out 3). The BlipProjection records all have jobs ≤ folds, so their constants are unchanged. |
| M3: the share was charged on the larger phase, so it grew with regimens, repeats and the band, which no worker holds. | Fixed. The share is now 7.3 × the widest history design's `8 n w` for each busy worker. Measured shares: 5.5 at 100k, 6.1 at 300k, 5.5 at width 102, 7.3 at 8 nodes. New cells cover 8 regimens with 3 repeats, 8 nodes at 100k, and 8 nodes at 300k (covered at 1.12). |
| m4: the refusal named the band when the workers set the peak, and listed `n_jobs=1` last. | Fixed. It now names "the n_jobs fold workers", and `n_jobs=1` comes first after the budget. |
| m5: the tests pinned the formula, not the plumbing. | Answered by the `n_jobs=-1` estimator test and the started and busy pins. |
| m6: the tree sampling interval is 50 ms. | Noted. Summing child resident sets and adding the parent's peak both err high, which is the conservative direction. |
| m7: doc wording ("up to `n_jobs` workers, at most one per fold"). | Fixed. All `n_jobs` processes are counted, and the busy workers are at most one a fold. |
| Confirmation pass: the record count was off by one, and the share had no headroom where it binds. | The J4T8-n300000 cell makes 65 records, 11 of them tree records, which matches the text. That cell is covered at 1.12 with the share unchanged. |

## Constants

The structural guard's constants after the fix:

| constant | value |
| --- | --- |
| margin | 1.35 |
| `WORKER_SHARE` | 7.3 (of `8 n w` for each busy worker) |
| factor | 1.75 |
| `jobs` range | 1 to 6 |

Fit from 65 records: 42 traced, 12 resident, 11 tree. The BlipProjection constants are unchanged.
