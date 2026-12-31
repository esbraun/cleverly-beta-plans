# X334 open groups: run record of machine 12

A record of the run. It holds no verdict and no number of the results.

## Sets

| set | study | keys done | failed | table in `../evidence/studies-build/` | sha256 |
|---|---|---|---|---|---|
| `vector-calibration` | vector-mtp | 9,600 of 9,600 | 0 | `vector-mtp-8e02b37547-0.parquet` | `1d7f002ee682ce984789636efd4befbacaa67b4f515c13f854a5a55a30fda38a` |
| `bounds-p5-sdr-calibration` | mtp-boundaries | 26,400 of 26,400 | 0 | `mtp-boundaries-06167dfadc-0.parquet` | `24de028586118cc8acdac5f9a16cbd1a3488cf486d87bd84528cd3a31c2812ca` |

`dropout-competing` parts 4 to 7 of 8 were **not run here**. The coordinator moved them to another
machine on 2026-12-30 at 19:58 UTC, before any of them had started here.

## Commands

The library is a worktree at `61b1a14a8c32c4103160033fb8ba3a2fbd89c47b`, unchanged, with plans at
`fb801d81e203129e87c016edee25cfffe787c8aa` beside it. `PYTHONPATH` and the four BLAS thread
variables were set as in [README.md](README.md). For each set, with `I` from 0 to 3, four processes
at once:

```sh
python $G/open_groups.py fit SET --part 0 --of 4 --limit 1   # first key, then compared by hand
python $G/open_groups.py fit SET --part I --of 4
python $G/open_groups.py join SET --of 4
```

`join` wrote each table to `studies-build/` of this folder; it was then moved to
`rows/X334/evidence/studies-build/`.

## First key of each set

| set | seconds | projected seconds | committed row, estimate and standard error |
|---|---|---|---|
| `vector-calibration` | 8.0 | 17.9 | replayed within 1e-15 |
| `bounds-p5-sdr-calibration` | 7.2 | 5.4 | replayed within 1e-15 |

Only these keys were compared with their committed rows. `join` checked that every replicate of the
committed rows is present once.

## Time and memory

| set | start (UTC) | last key (UTC) | CPU-hours of the fits | peak memory of one process |
|---|---|---|---|---|
| `vector-calibration` | 2026-12-30 15:23 | 2026-12-30 20:13 | 19.2 | 1,001 MB |
| `bounds-p5-sdr-calibration` | 2026-12-30 20:21 | 2026-12-31 00:24 | 15.8 | 1,285 MB |

CPU-hours are the sum of the process seconds that the parts printed for each key. The machine had 4
cores and 15 GB.

## Versions

Linux, Python 3.13.14, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0,
narwhals 2.31.0, polars 2.2.0, joblib 1.6.0. The build ran on Python 3.13.7 on Windows.

## Anything unusual

The agent session that watched the run was restarted more than once. The fit processes were detached
from it and ran on; no part was restarted and no key was fitted twice.
