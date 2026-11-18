# R7 follow-up: memory creep under threads, 16k (2026-11-18)

Why: the R7 pilot at #713 `c3d8a8e` (`../r7-summary.md`) read four-thread final-pass peaks of
1.14 to 1.33 times the `walk_prediction` marker, while one thread read 1.08. One-thread walk and
final readings, and four-thread walk readings, were within 1.08.

Machine: cloud 4 vCPU, 15 GB. `bench.py` from `../` at `--n 16000`, run directly (thread
variables 1, `PYTHONPATH` the #713 worktree). `tab.py` prints each run's pass peaks above the
`walk_prediction` marker's RSS, in GB, and the last pass over the `off_grid` phase prediction
(`table.txt`). Every run's output hash is `7a7cff7299...`.

| run | code | setting | peaks over passes | last / prediction |
| --- | --- | --- | --- | --- |
| plain-1 | `6afeada` | one thread | flat 7.36 to 7.40 | 1.086 |
| nj4-1 | `6afeada` | four threads | creeps 7.14 to 7.94 | 1.160 |
| nj4arena2-1 | `6afeada` | four threads, `MALLOC_ARENA_MAX=2` | flat 7.40 to 7.44 | 1.085 |
| copy-1, copy-2 | steps written into kept arrays after the first | four threads | one jump at the first step (7.05 to 7.7, 7.9), then flat | 1.129, 1.162 |
| copy0-1, copy0-2 | `4e6e0cf`: every step written into kept arrays | four threads | flat 7.01 to 7.09 | 1.035, 1.033 |

Reading: glibc gives each thread its own malloc arena. A step replayed on a kept block allocated
its new arrays in the replaying thread's arena and freed the old ones in another's, so the kept
set spread over the arenas and RSS crept with every accepted step. Capping the arenas removed
it; so does writing each step into the kept block's existing arrays (#713 `4e6e0cf`, witness
`test_a_kept_block_takes_each_step_in_its_own_arrays` with a mutation control). Reusing one
joblib pool across a pass's batches was also tried and did not help (last pass 1.64 and 1.76
of the prediction, two runs; files not kept). Walls here are single runs and not a timing
comparison.
