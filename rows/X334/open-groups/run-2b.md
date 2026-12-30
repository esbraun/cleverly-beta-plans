# X334 open groups: second run of machine 2

`sdr-policy-k5-mix`, then `sdr-categorical-k5-mix`, taken over from machine 6. Run only: no code, seed, key, limit or
test changed, and no verdict read. Library `61b1a14a` without the pilot's patch, plans `fb801d81`. The hashes of
`open_groups.py`, `registered-margins.csv`, `se-length-refits.csv`, `audit-groups.csv`, `audit.py`, `pilot.py` and
`verdicts.py` matched the README. No hash is given for `cost-long-horizon-sdr.csv` or the `long_horizon_sdr` files.

## Commands

From the library checkout, one BLAS thread a process, four processes at once, for each `SET`:

```sh
python $G/open_groups.py fit SET --part 0 --of 4 --limit 1     # first key, then replay check
python $G/open_groups.py fit SET --part I --of 4               # I = 0..3
python $G/open_groups.py join SET --of 4
```

## Time and memory (2026-12-30, UTC)

| set | wall (four parts) | CPU-hours (sum of the per-key times) | first key, CPU-seconds (projected) |
|---|---|---|---|
| `sdr-policy-k5-mix` | 17:48:09 to 20:37:53 | 11.2 | 36.4 (57.5) |
| `sdr-categorical-k5-mix` | 20:38:28 to 22:48:42 | 8.6 | 27.0 (41.3) |

The first keys ran shortly before 17:48. Peak memory of a process: 1,232 MB on a first key, and 1,334 MB at the
highest seen in `ps` samples of the long run.

## Versions

Linux 6.18, 4 cores, 15 GB. Python 3.13.18, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0.

## Keys

- Both sets: 1,200 of 1,200 keys, none failed, and `join` accepted the replicates.
- The first key of each set replayed the committed estimate and standard error within 1e-16.

## Tables, in `../evidence/studies-build/`

| file | sha256 |
|---|---|
| `long-horizon-sdr-18e8bb90f6-0.parquet` | `5465dff636d369ab1bce1ae30a7839199ac3717dbce1a9d2bccc0dce4103da1c` |
| `long-horizon-sdr-18e8bb90f6-1.parquet` | `183770ff805558aff2ff647a1bd1f90a67c36588ca00b93c4bbf99d07d713d41` |
| `long-horizon-sdr-3807b9abee-0.parquet` | `707672b2facf3c1ee08f7005772a2598e7ec6a26c1672e00d7ba646f3ffd3d5d` |

## Unusual

Nothing.
