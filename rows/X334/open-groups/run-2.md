# X334 open groups: run of machine 2

`ipsi-crossfit`, then boundary pilot shards 2 to 7. Run only: no code, seed, key, limit or test changed, and no verdict read.
Library `61b1a14a` (branch `codex/x334`), plans `b1a92068`. The hashes of `open_groups.py`, `boundary-pilot.patch`,
the pilot checkpoints, `audit.py`, `registered-margins.csv`, `se-length-refits.csv`, `audit-groups.csv`,
`cost-longitudinal-repeated-ipsi.csv` and both `ipsi_repeated` replicate files matched the README.

## Commands

From the library checkout, one BLAS thread a process, four processes at once:

```sh
python $G/open_groups.py fit ipsi-crossfit --part 0 --of 4 --limit 1     # timing
python $G/open_groups.py fit ipsi-crossfit --part I --of 4               # I = 0..3
python $G/open_groups.py join ipsi-crossfit --of 4
git apply $G/boundary-pilot.patch                                        # not committed
timeout 110 python -m tests.studies.mtp_boundary_pilot boundaries_ltmle_p4 ../scratch/pilot --shard 2   # draws 373, 374; exit 0
python -m tests.studies.mtp_boundary_pilot boundaries_ltmle_p4 ../scratch/pilot --shard J                # J = 3..7
python -m tests.studies.mtp_boundary_pilot boundaries_ltmle_p4 ../scratch/pilot                          # complete file
```

## Time and memory (2026-12-30, UTC)

| part | wall | CPU-hours | peak memory a process |
|---|---|---|---|
| `ipsi-crossfit` | 13:25:39 to 17:04:21 | 14.4 (sum of the per-key times) | 744 MB (highest seen in `ps` samples) |
| pilot, draws 373 to 999 | 17:04:36 to 17:38:09, and two draws near 13:29 | 1.44 | 661 MB |

The first key took 6.8 CPU-seconds (README trial: 8.3); pilot draws 373 and 374 took 11.7 and 7.6 (trial: 24.4).
The pilot script's own total over all 1000 draws is 3.97 CPU-hours.

## Versions

Linux 6.18, 4 cores, 15 GB. Python 3.13.18, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0.

## Keys and draws

- `ipsi-crossfit`: 6,800 of 6,800 keys, none failed. `join` accepted the replicates of both groups.
- Pilot: 627 of 627 draws, none ended in an error. With draws 0 to 372 the complete file holds all 1,000.

## Tables, in `../evidence/studies-build/`

| file | sha256 |
|---|---|
| `longitudinal-repeated-ipsi-c4d242a862-0.parquet` | `b76a654fde806b295df8c8da3ae7a35983dbbfd3b792665319528b12c9071c7d` |
| `longitudinal-repeated-ipsi-c4d242a862-1.parquet` | `431f2ed4e2f8c05783ea7cc050102a941cf237174e6d844e59e1680739dd5c4f` |
| `boundaries_ltmle_p4-complete.parquet` | `4400e08864f8976e9ba228238033c91f184d6e815fcabe08bcb3e6c955384217` |

## Unusual

- The pilot's complete file mixes draws 0 to 372 from the build's Windows machine with draws 373 to 999 from Linux.
- The timing run of draws 373 and 374 printed `SparseInfluenceWarning` lines, with diagnostics of single draws, to the
  runner's screen. No pilot table or column of results was opened.
