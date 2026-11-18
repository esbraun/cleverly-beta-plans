# Stage 0 records

Run at baseline `b2cc2573` (`PYTHONPATH=/tmp/claude-0/wt/base/src`, thread variables at 1) on
2026-11-15, environment in `../environment.json`.

`records.jsonl`, in order (the `prof.py` rows carry no `simultaneous` field; it is `SIM` below):

| line | script | arguments | `simultaneous` |
| --- | --- | --- | --- |
| 1 | `prof.py` | 1m, `ate` | on |
| 2 | `prof.py` | 1m, `ate` | off |
| 3 | `prof.py` | 1m, 7 targets | on |
| 4 | `prof.py` | 1m, 7 targets | off |
| 5 | `prof.py` | 1m, 10 targets | off |
| 6 | `prof.py` (`mem`) | 1m, `ate`, `tracemalloc` | off |
| 7 | `prof2.py` (`m`) | 300k, p = 50, `ate`, `tracemalloc` | off |
| 8 | `fill_kernels.py` | per-block kernels, 40 x 100k | n/a |

`quick-records.jsonl`: `quick.py 100000 4 <7 targets> 1` (bands on), first line the baseline
worktree, second the candidate (both K1a and K1c); the digests must match. The 100k profile of
`ate, att` (the 9.31 s / 8.04 s split) was a one-off `prof.py ... prof` run whose output is not
kept; the band-stage figures of the acceptance runs supersede it. `memtrace*.py` produced the
peak snapshot cited in the plan (not kept).
