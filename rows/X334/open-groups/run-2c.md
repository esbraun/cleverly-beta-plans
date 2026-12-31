# X334 open groups: third run of machine 2

`dropout-folds5`, all parts, taken over from machine 8. Run only: no code, seed, key, limit or test changed, and no
verdict read. Library `61b1a14a` without the pilot's patch, plans `fb801d81`. The hash of `open_groups.py` matched
the README. No hash is given for `cost-longitudinal-incremental-dropout.csv` or the study's files; the ones read were
`c2e9b90a` (cost table), `1f2b22c2` (`replicates.parquet`) and `2d20d70d` (`property-replicates.parquet`).

## Commands

From the library checkout, one BLAS thread a process, four processes at once:

```sh
python $G/open_groups.py fit dropout-folds5 --part 0 --of 4 --limit 1     # first key, then replay check
python $G/open_groups.py fit dropout-folds5 --part I --of 4               # I = 0..3
python $G/open_groups.py join dropout-folds5 --of 4
```

## Time and memory (UTC)

- Four parts: 2026-12-30 22:57:17 to 2026-12-31 01:04:04; the first key ran shortly before.
- CPU-hours: 8.3 (sum of the per-key times).
- Peak memory of a process: 829 MB on the first key, 834 MB at the highest seen in `ps` samples.
- First key: 32.5 CPU-seconds (projected 43.5).

## Versions

Linux 6.18, 4 cores, 15 GB. Python 3.13.18, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0.

## Keys

- 1,000 of 1,000 keys, none failed, and `join` accepted the replicates.
- The first key replayed the committed estimate and standard error of all four groups with no difference.

## Tables, in `../evidence/studies-build/`

| file | sha256 |
|---|---|
| `longitudinal-incremental-dropout-09d93906e9-1.parquet` | `69b4eeaf426ce0e89e989884ecc2a61668685d3c015f236cff4ed90b4eaeda85` |
| `longitudinal-incremental-dropout-09d93906e9-2.parquet` | `8a15ecb7109c79679fda271233e6e4fc48d63df42198984a6e49bf875cb363de` |
| `longitudinal-incremental-dropout-09d93906e9-4.parquet` | `bd434e898796789bad6ef25d17d4b6368b762a00141ac9e269ee99facbf83255` |
| `longitudinal-incremental-dropout-09d93906e9-5.parquet` | `fee92574323d98cb4cb5ee93ae9f2ace4207b2a8eba7d2f543834d1e766c2f18` |

## Unusual

Nothing.
