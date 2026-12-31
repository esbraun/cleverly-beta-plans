# X334: run record, machine 5

Run only. No code, seed, key, limit or test was changed, and nothing was refitted.

## Sets

| set | what this machine ran | keys done | failed | state |
| --- | --- | ---: | ---: | --- |
| `cat-k5-crossfit` | parts 0 to 3 of 4 | 2,000 of 2,000 | 0 | joined, 4 tables pushed (commit 574a461c) |
| `cat-k5` | parts 0 to 3 of 8 | 1,000 of 1,000 | 0 | **not joined**: machine 1 runs parts 4 to 7 on `claude/x334-open-1b` and ends second |
| `cat-k4` | none | | | moved to machine 3 by the coordinator, 12-30 16:51 UTC |

The coordinator also split `cat-k5` between machines 5 and 1 (12-30 17:52 UTC, before it had started here).

## To join `cat-k5`

The four part files stay at the tip of this branch, in `rows/X334/open-groups/checkpoints-5/`, against the brief's "remove the checkpoints", because the join needs them. Copy them beside parts 4 to 7 in `../scratch/open-groups` and run `open_groups.py join cat-k5 --of 8`.

| part file (`long-horizon-categorical-ltmle-30cd1f607b.`) | lines | sha256 |
| --- | ---: | --- |
| `0of8.jsonl` | 250 | `ef99d5bc59386d97dced57bb4401fb5780cd9f64423c5b6b58ef9cdbdad05c09` |
| `1of8.jsonl` | 250 | `e3d643e86f39ad73a96c9e2a8bada653009f18531f04c438bd3257b4b67ab69c` |
| `2of8.jsonl` | 250 | `2e19a496fdd14b867ac79aa048ff831e35b44857d296bbf81817163a195cf041` |
| `3of8.jsonl` | 250 | `5cca93f3ee5a58148338f7e65385efba294f56fd14704bc2e3ebf3c4d2acb182` |

## Tables of `cat-k5-crossfit`, in `rows/X334/evidence/studies-build/`

| file | sha256 |
| --- | --- |
| `long-horizon-categorical-ltmle-ac87d0e16b-0.parquet` | `9a784e4a372cf556209bfbb443cce7afc5f3bb6daa81d9375fb57008047bf287` |
| `long-horizon-categorical-ltmle-ac87d0e16b-1.parquet` | `3212f8e81c8b44fc561e86e953ca6d613a72ec162af6338e0a0dcb42a926ecf9` |
| `long-horizon-categorical-ltmle-ac87d0e16b-2.parquet` | `50bd4b6ab06e0574beea46b2dc30527e7ec986729351b8dd647094732fe932a9` |
| `long-horizon-categorical-ltmle-ac87d0e16b-3.parquet` | `5d2be0b2ea50465a5262083680a5d5a4acc664a01d87308e649868399da6d49c` |

## Commands

Library: detached worktree of cleverly-tmle at 61b1a14a, clean at the end. It was a full checkout, so no sparse-checkout step was needed. Plans at fb801d81. From the library checkout, with `PYTHONPATH=src:.`, `PYTHONDONTWRITEBYTECODE=1` and one BLAS thread per process:

    python ../plans/rows/X334/open-groups/open_groups.py fit cat-k5-crossfit --part I --of 4    # I = 0..3
    python ../plans/rows/X334/open-groups/open_groups.py join cat-k5-crossfit --of 4
    python ../plans/rows/X334/open-groups/open_groups.py fit cat-k5 --part I --of 8             # I = 0..3

The first key of each set was fitted first (`--limit 1`) and compared with its committed row: estimate and standard error of all four groups agree within 1e-16. It took 27 s (`cat-k5-crossfit`, timed 30.9 s) and 74 s (`cat-k5`, timed 113.0 s).

## Time, memory, versions

- `cat-k5-crossfit`: 12-30 15:22 to 18:30 UTC, 12.4 CPU-hours, peak 1,292 MB per process.
- `cat-k5`: 12-30 18:33 to 12-31 00:03 UTC, 21.8 CPU-hours, peak 1,516 MB per process.
- Linux, 4 cores, 15 GB, four processes at once.
- Python 3.13.7, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0, narwhals 2.31.0, joblib 1.6.0, cloudpickle 3.1.3, threadpoolctl 3.8.0, pytest 9.2.0 (the study modules import it).
- Checked against README.md's hashes: `open_groups.py`, `registered-margins.csv`, `se-length-refits.csv`, `audit-groups.csv`, `studies-build/audit.py`, `studies-build/pilot.py`. README.md gives no hash for the cost table of this study.

## Unusual

- The runner's own checkpoint script used a gawk-only feature, so the first pushed checkpoint (15:23 UTC) held empty files and two later pushes it reported did nothing. Fixed and checked on the remote at 16:59 UTC. The part files on disk were never affected.
- The runner's session process restarted during the run. The fit processes were detached and went on.
