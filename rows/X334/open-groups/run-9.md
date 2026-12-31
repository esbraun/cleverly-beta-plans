# X334: run of machine 9

Run only. No code, seed, key, limit or test was changed, and no replay was repeated.

## Sets

| set | part of the set run here | keys done | keys failed |
|---|---|---|---|
| `bounds-p4-calibration` | parts 0 to 3 of 8 | 13,200 | 0 |
| `bounds-p1-calibration` | all, parts 0 to 3 of 4 | 26,400 | 0 |

## Commands

Library `codex/x334` at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b in a lean worktree with `tests/canonical/mtp_boundaries`; plans at fb801d81 beside it. One BLAS thread a process.

```sh
export PYTHONPATH="$PWD/src:$PWD" PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python $G/open_groups.py fit bounds-p4-calibration --part I --of 8    # I = 0 to 3, side by side
python $G/open_groups.py fit bounds-p1-calibration --part I --of 4    # I = 0 to 3, each after p4 part I ended
python $G/open_groups.py join bounds-p1-calibration --of 4
```

Before the long run of each set, key 0 was fitted with `--limit 1` and compared with its committed row: estimate and standard error agree within 1e-9. It took 9.0 s (p4) and 6.0 s (p1) of process time.

## Time, memory, libraries

- Start 2026-12-30 15:20:19Z (p4), 21:02:23Z (p1). End 2026-12-31 00:30:38Z.
- CPU time, summed from the per-key process times: p4 22.8 hours, p1 13.4 hours, 36.2 in all.
- Peak resident memory: about 1.3 GB a process, four processes. The machine has 4 cores and 15 GB.
- Python 3.13.14, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0, joblib 1.6.0, pytest 9.2.0, Linux x86_64.

## Tables

| file in `../evidence/studies-build/` | rows | sha256 |
|---|---|---|
| `mtp-boundaries-d4148c9503-0.parquet` | 26,400 | `9cd67804bc5697f85538bd12b167fd65871349e0a53282b272126060563d5489` |

`bounds-p4-calibration` was not joined here. Machine 10 finished its parts 4 to 7 second, and its branch `claude/x334-open-10` holds `mtp-boundaries-71ab8d0f70-0.parquet`. This run's four part files are in the history of this branch, in `checkpoints-9/`.

## Unusual

- Python is 3.13.14 here; the build ran 3.13.7, on Windows.
- `tests/studies` imports `pytest`, which the listed libraries do not name. It was installed.
- The thread's controlling process restarted several times. The fit processes were detached and ran without a break.
