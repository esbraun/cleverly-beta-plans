# X334: run record, machine 5, second run (`dropout-folds1`)

Run only. No code, seed, key, limit or test was changed, and nothing was refitted.

The coordinator moved `dropout-folds1`, all parts, from machine 8 to machine 5 (12-31 00:04 UTC). Keys done: 1,000 of 1,000, failed: 0, joined: 4 tables.

## Tables, in `rows/X334/evidence/studies-build/`

| file | sha256 |
| --- | --- |
| `longitudinal-incremental-dropout-f362b40854-1.parquet` | `d0f3e5f92d175889fccfaf819c8180093db931921544bc2efbb2629214facd7b` |
| `longitudinal-incremental-dropout-f362b40854-2.parquet` | `950e436f170ca5b071de2569a66b8019d1cc100d125b23bd45d226d85fccc7d3` |
| `longitudinal-incremental-dropout-f362b40854-4.parquet` | `331e8e8d3a838f9cc5657d5087e3a58f5622fa0edfabc367bc0f8c7eb73db644` |
| `longitudinal-incremental-dropout-f362b40854-5.parquet` | `dec7f8523f737b8e6d2fdb6feb8153af6e9fc50e10439a8136be4204cb85fdc0` |

## Commands

Library and environment as in `run-5.md` on branch `claude/x334-open-5` (cleverly-tmle at 61b1a14a, clean at the end; plans cut from fb801d81).

    python ../plans/rows/X334/open-groups/open_groups.py fit dropout-folds1 --part I --of 4    # I = 0..3
    python ../plans/rows/X334/open-groups/open_groups.py join dropout-folds1 --of 4

The first key was fitted first and compared with its committed row: estimate and standard error of all four groups agree exactly. It took 14 s (timed 18.3 s).

## Time, memory, versions

- 12-31 00:05 to 01:11 UTC, 4.3 CPU-hours, peak 807 MB per process. Linux, 4 cores, 15 GB, four processes at once.
- Python 3.13.7, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0, narwhals 2.31.0, joblib 1.6.0, cloudpickle 3.1.3, threadpoolctl 3.8.0, pytest 9.2.0.
