# X334: run record, machine 10

Sets: `bounds-p4-calibration` parts 4 to 7 of 8, then `bounds-p2-calibration`. Run only. No code, seed, key, limit or test was changed.

## Commands

From the library checkout `tmle` (61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, lean, plus `tests/canonical/mtp_boundaries/**`), with `plans` at fb801d81 beside it, `PYTHONPATH="$PWD/src:$PWD"`, `PYTHONDONTWRITEBYTECODE=1` and one BLAS thread a process.

    python ../plans/rows/X334/open-groups/open_groups.py fit bounds-p4-calibration --part I --of 8    # I = 4..7
    python ../plans/rows/X334/open-groups/open_groups.py join bounds-p4-calibration --of 8
    python ../plans/rows/X334/open-groups/open_groups.py fit bounds-p2-calibration --part I --of 4    # I = 0..3
    python ../plans/rows/X334/open-groups/open_groups.py join bounds-p2-calibration --of 4

Parts 0 to 3 of `bounds-p4-calibration` are machine 9's checkpoint files (3,300 lines each) from `claude/x334-open-9` at ce22374b.

## Time and cost (UTC)

- Start: 2026-12-30 15:20:30. `bounds-p2-calibration` started 22:00:51, while part 7 of p4 was finishing.
- End of the last fit: 2026-12-31 02:46.
- CPU-hours, the sum of the per-key process seconds in the logs: 26.3 for p4 parts 4 to 7, 18.3 for p2, 44.6 in all.
- Peak memory: 1,330 MB for one process (first-key check). Four processes ran at once; resident size was about 0.9 GB each.
- Machine: 4 cores (Intel Xeon 2.10 GHz), 16 GB, Linux 6.18.44.
- Library versions: Python 3.13.14, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0.

## First key of each set

Both committed rows replayed within 1e-9.

| set | key position | seconds | seconds in `open-2.md` |
|---|---|---|---|
| `bounds-p4-calibration` | 4 (first of part 4) | 12.8 | 16.9 |
| `bounds-p2-calibration` | 0 | 9.2 | 5.0 |

## Keys

- Done: 13,200 of p4 (parts 4 to 7) and 26,400 of p2.
- Failed: none.

## Tables

In `rows/X334/evidence/studies-build/`, 26,400 rows each.

| file | sha256 |
|---|---|
| `mtp-boundaries-71ab8d0f70-0.parquet` | `1fec9b9c290dbe9223ce9fb648165dcf10ff60c58f2222ea4ae00baa858a92c8` |
| `mtp-boundaries-fe74c48982-0.parquet` | `94697bb4456067dad2948268bd999207d780dcf79235db6cf8aabbf6fb35daec` |

## Unusual

- The agent session that watched the run restarted several times. The fit processes ran on with the same process ids.
