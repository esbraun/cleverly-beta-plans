# X334 open groups: run of machine 1 (`sdr-mtp-up`)

Run only. No verdict was read and no code, seed, key, limit or test was changed.

## Checkouts and inputs

- Library: detached worktree of cleverly-tmle at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, never pushed.
- Plans: branch `claude/x334-open-1`, cut from b1a92068.
- The sha256 of `replicates.parquet` and `property-replicates.parquet` of `longitudinal_sdr`, of `open_groups.py`,
  `registered-margins.csv`, `se-length-refits.csv`, `audit-groups.csv`, `studies-build/audit.py`,
  `studies-build/checkpoint.py` and `studies-build/cost-longitudinal-sdr.csv` matched the README.

## Commands

Run from the library root with `PYTHONPATH="$PWD/src:$PWD"`, `PYTHONDONTWRITEBYTECODE=1` and one BLAS thread.

    python $G/open_groups.py fit sdr-mtp-up --part 0 --of 4 --limit 1   # timing trial
    python $G/open_groups.py fit sdr-mtp-up --part I --of 4             # I = 0..3, side by side
    python $G/open_groups.py join sdr-mtp-up --of 4

## Machine and libraries

Linux 6.18.44 x86_64 (glibc 2.39), 4 CPUs (Intel Xeon 2.80 GHz), 15 GiB.
Python 3.13.14, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0.
The build ran Python 3.13.7 on Windows.

## Time and memory (2026-12-30, UTC)

- Trial key 13:25:02. Four parts started 13:26:08 and the last one ended 17:41:44.
- CPU: 16.85 CPU-hours of fits (sum of the per-key process times; 15.2 s a key on average, 23.5 s at most).
  The first key took 12.9 s (README trial: 18.8 s).
- Memory: at most 0.93 GB resident per process where sampled (13:30) and about 3.6 GB used on the whole
  machine in samples every 10 minutes. The true peak was not recorded.

## Keys

4000 of 4000 done, 0 failed, none retried. No errors or warnings in the four logs.
The first key was compared with its committed row: estimate and standard error agree to 1.6e-15 or better.

## Table

In `rows/X334/evidence/studies-build/`:

| file | rows | sha256 |
|---|---|---|
| `longitudinal-sdr-9716f1a65c-0.parquet` | 4000 | `6528b44c63a6e3c8b24866ae7849f51cac3dbeb8cb07ee85d42b3354c92e3225` |

## Unusual

- The session's worker process was restarted around 16:41; the four fit processes kept running.
- `join` wrote the table to `open-groups/studies-build/`; it was moved to `evidence/studies-build/`.
- Checkpoints were pushed about every 48 minutes and are removed in the last commit.
