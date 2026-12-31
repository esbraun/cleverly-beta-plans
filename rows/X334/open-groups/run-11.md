# X334: run record, machine 11

Run only. No code, seed, key, limit or test was changed. No verdict is drawn here.

## Where

Cloud container: Linux 6.18.44 (Ubuntu 24.04.5), 4 cores, 16 GB. Library: a throwaway worktree of
cleverly-tmle at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, sparse, clean, never pushed. Plans at
fb801d81. Python 3.13.14, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0,
pyarrow 27.0.0, joblib 1.6.0; cleverly installed from the worktree with its `dev` extra. The build
ran on Python 3.13.7 on Windows. One BLAS thread a process, four processes at once.

## Commands

As in README.md, for each set: the first key with `open_groups.py fit SET --part 0 --of 4
--limit 1`, compared with its committed row; then `fit SET --part I --of 4` for I = 0 to 3; then
`join SET --of 4`.

## Sets (times in UTC, start on 2026-12-30)

| set | start | end | keys done / failed | CPU-hours | first key, CPU-seconds (timed fit of open-2.md) | first key, replay difference (estimate, SE) |
|---|---|---|---|---|---|---|
| `bounds-p5-calibration` | 12-30 15:19 | 12-30 19:41 | 26,400 / 0 | 16.9 | 7.3 (5.0) | 2.4e-15, 1.0e-17 |
| `bounds-p3-calibration` | 12-30 19:42 | 12-30 23:52 | 26,400 / 0 | 16.3 | 7.1 (4.9) | 4.4e-16, 8.7e-18 |
| `bounds-p4-sdr-calibration` | 12-30 23:53 | 12-31 01:15 | 3,000 / 0 | 5.2 | 10.5 (13.8) | 6.7e-15, 3.2e-16 |

Total: 38.4 CPU-hours of fits (the per-key times of the logs; process start-up is not in it).
Peak memory: 1,331 MB in one process (the first-key fit of `bounds-p5-calibration`); at least
12.4 GB of 16 stayed available in every reading.

## Tables, in `../evidence/studies-build/`

| file | rows | sha256 |
|---|---|---|
| `mtp-boundaries-9daad34e42-0.parquet` | 26,400 | `5b10878beed6a47e299243cc61cc34be16b01e5459a6aa00641787f602b11b62` |
| `mtp-boundaries-38f718fdd4-0.parquet` | 26,400 | `3ede475c1e3e67b7f9a5fc66f7839c3a3c7d6717db5b4c28635faf8f4e2ef879` |
| `mtp-boundaries-6082a5ccfd-0.parquet` | 3,000 | `b57544995fc00bdef80de8cde4a24ef8ed97172500f68ceb11ddb398b10581d6` |

## Not run here

`dropout-competing` parts 0 to 3 of 8 were moved to another machine by the coordinator before they
were begun. This machine wrote no part file of that set.

## Unusual

- The environment restarted the thread's worker process during the run. The fit processes were
  detached and ran on; no part was stopped or started twice.
