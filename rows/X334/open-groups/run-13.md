# X334 open groups: run record of machine 13

One set, `dropout-competing` (study longitudinal-incremental-dropout), all 8 parts, joined here. The brief's table gives this set to machines 11 and 12; the coordinator moved it to machine 13 and told both to leave it.

## Inputs

- Library `codex/x334` at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, a sparse worktree with `tests/canonical/longitudinal_incremental_dropout`. Not pushed, no file changed.
- Plans at fb801d81. `open_groups.py`, `studies-build/audit.py`, `checkpoint.py`, `ledger.py`, `pilot.py`, `table.py`, `verdicts.py`, `registered-margins.csv`, `se-length-refits.csv` and `audit-groups.csv` match the README's sha256.
- The README gives no hash for this study's files. Read here:
  - `replicates.parquet` `1f2b22c255d000a195f0ddb416ca6ca80c3c74ee85dc974b0b9ed0451a2d1359`
  - `property-replicates.parquet` `2d20d70de4a2412fb3eaf3005d19f7eab539cbf07e2506e58fe9df936c928280`
  - `studies-build/cost-longitudinal-incremental-dropout.csv` `c2e9b90a081c83a28d0efd392a52a68442d819bab7d5710fb4199e66fef3bd03`

## Commands

From the library checkout, with `PYTHONPATH="$PWD/src:$PWD"`, `PYTHONDONTWRITEBYTECODE=1` and one BLAS thread a process:

```sh
python ../plans/rows/X334/open-groups/open_groups.py fit dropout-competing --part I --of 8   # I = 0..7, four at once
python ../plans/rows/X334/open-groups/open_groups.py join dropout-competing --of 8
```

Key 0 ran first and alone (`--part 0 --of 8 --limit 1`). Parts 4 to 7 each started when one of parts 0 to 3 ended.

## Run

- Machine: Linux cloud container, 4 cores, 15 GB.
- Start 2026-12-30 about 20:06 UTC (first key), end of the last fit 2026-12-31 04:22 UTC, join 04:23 UTC.
- CPU-hours: 32.6 (sum of the per-key process times; mean 39.1 s a key).
- Peak memory: about 950 MB a process (947 MB on the first key; 970456 kB high-water mark of the last running process).
- Versions: Python 3.13.14, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0.
- Keys: 3,000 done, 0 failed, none retried with another seed.
- First key against its committed row: estimate and standard error differ by 0.

## Table

In `rows/X334/evidence/studies-build/`:

| file | rows | sha256 |
|---|---|---|
| `longitudinal-incremental-dropout-be0dda93bd-0.parquet` | 3,000 | `9ff33826c480f41f04473491a7d9ae0f8128a256abf95ef63ce599fb1538a24a` |

## Unusual

- The trial time in `open-2.md` is 55.5 s a key; here the first key took 46 s.
- `pytest` had to be installed beside the pinned libraries, because the registry imports `tests/conftest.py`.
- The session's worker process restarted twice. The fit processes ran on through both.
