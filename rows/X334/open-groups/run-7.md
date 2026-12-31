# X334: run record, machine 7

Run only. No code, seed, key, limit or test was changed.

## Sets

| set | keys | done | failed | CPU-hours | peak memory per process |
|---|---|---|---|---|---|
| `cat-k5-mix` | 2,000 | 2,000 | 0 | 29.7 | 1,301 MB |
| `bin-k5` | 3,000 | 3,000 | 0 | 35.3 | 1,179 MB |

`bin-k4`, `bin-k3` and `vector-mixed` were moved to machine 1 by the coordinator (note of 2026-12-30 17:42 UTC) and were not run here. The driver was stopped about 2 seconds into the `bin-k4` trial; it wrote no key.

First key of each set against its committed row: `cat-k5-mix` 36.97 s (projected 54.6), largest difference in estimate and SE 1.4e-17; `bin-k5` 38.57 s (projected 52.1), 9.5e-17.

## Time

Start 2026-12-30T15:19:29Z, end 2026-12-31T07:49:56Z. About 65.0 CPU-hours. Four processes on a 4-core Linux cloud machine with 15 GB, one BLAS thread each.

## Commands

Library `cleverly-tmle` at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, plans at fb801d81, run from the library checkout with `PYTHONPATH=$PWD/src:$PWD`, `PYTHONDONTWRITEBYTECODE=1` and the four thread variables set to 1:

    python $G/open_groups.py fit SET --part 0 --of 4 --limit 1     # trial, then compare with the committed row
    python $G/open_groups.py fit SET --part I --of 4               # I = 0..3, side by side
    python $G/open_groups.py join SET --of 4

A shell script of the runner called these in turn and pushed the checkpoints.

## Versions

Python 3.13.18, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0, joblib 1.6.0, cleverly 0.2.12 (editable, at the commit above). The five numerical libraries were pinned to the versions of the build.

## Tables, in `rows/X334/evidence/studies-build/` (sha256)

    719f634627cfccca5f13662e120392bff25d1191878707a3b41715b12faedc60  long-horizon-categorical-ltmle-002a0ee9fb-0.parquet
    a5e63c6e9e987c7c4ae8b14e81a85986d57c23944c1bd78a396b742ad7684d4e  long-horizon-ltmle-93de8bfbe8-0.parquet
    1e2e509ff423cd71b3bf98638607937290de78d67d1f1ef24034f0bf495db48a  long-horizon-ltmle-93de8bfbe8-1.parquet
    63c6a3980cfd895ca550049bf94dd68a92e5a0d8aac3793cb28352780cb792da  long-horizon-ltmle-93de8bfbe8-2.parquet
    6dfc22cdcd5307a7b70f4366b9cf0da12129c24e567e8f5ee683d274a3139e3c  long-horizon-ltmle-93de8bfbe8-3.parquet

## Unusual

- The library worktree was a full checkout, not a lean one. It was never pushed.
- The runner's own session restarted several times. The fit processes ran on unaffected.
