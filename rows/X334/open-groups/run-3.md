# X334 open groups: run record, machine 3 of 4

Sets `mtp-crossfit`, then `mtp-n8000`, of longitudinal-mtp. Run only: no code, seed, key, limit or test was changed, and no result was read.

## Where and with what

- Library `codex/x334` at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, detached worktree, never committed. Plans from b1a92068.
- Linux, 4 cores (Intel(R) Xeon(R) Processor @ 2.10GHz), 15 GiB. One BLAS thread a process.
- Python 3.13.14 (the build used 3.13.7), numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0 (all as the build).
- Checked sha256 before the run, all equal to the README: `open_groups.py`, `registered-margins.csv`, `se-length-refits.csv`, `audit-groups.csv`, the files of `studies-build/`, and both Parquet files of `tests/canonical/longitudinal_mtp`.

## Commands

From the library root, with the exports of the README, for SET in the two sets and I from 0 to 3, four processes at once:

```sh
python $G/open_groups.py fit SET --part I --of 4
python $G/open_groups.py join SET --of 4
```

The trial was `fit SET --part 0 --of 4 --limit 1`. The run resumed from its checkpoint, so that key was fitted once.

## Time and memory

| set | start (UTC, 2026-12-30) | end | CPU-hours, four processes | peak memory, one process | keys done | keys failed |
|---|---|---|---:|---:|---:|---:|
| `mtp-crossfit` | 13:28:39 | 16:09:29 | 10.64 | 876 MB | 10,000 | 0 |
| `mtp-n8000` | 16:09:29 | 16:43:30 | 2.20 | 1,150 MB | 600 | 0 |

First-key trial: 3.6 s for `mtp-crossfit` and 11.6 s for `mtp-n8000`, below the README's 5.4 s and 25.5 s.

## Tables

Both joins passed, so the replicates are those of the committed rows. In `rows/X334/evidence/studies-build/`:

| file | rows | sha256 |
|---|---:|---|
| `longitudinal-mtp-b46db99a8a-0.parquet` | 10,000 | `5dbbcfde096634ae6d506a8bdfce1d6049af501d680b2a406e9fdcb69dada274` |
| `longitudinal-mtp-3ed8958f1a-0.parquet` | 600 | `00757ab50ab62f73d6201bad482ff114c1ccfc233642859373f97eaaccc6bc4c` |

## Unusual

- `join` wrote the tables to `open-groups/studies-build/`, beside the copy of `audit.py` (its `out` is its own folder). They were moved, unchanged, to `evidence/studies-build/`.
- The cloud session's worker process restarted near 16:40 UTC. The four fit processes were detached and ran on.
