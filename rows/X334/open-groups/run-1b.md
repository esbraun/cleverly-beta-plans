# X334: run record, machine 1, further sets

Run only. No code, seed, key, limit or test was changed, no verdict was read and nothing was refitted.

## Sets

| set | what this machine ran | keys done | failed | state |
| --- | --- | ---: | ---: | --- |
| `cat-k5` | parts 4 to 7 of 8 | 1,000 of 1,000 | 0 | joined with machine 5's parts 0 to 3, 4 tables |
| `bin-k4` | parts 0 to 3 of 4 | 3,000 of 3,000 | 0 | joined, 1 table |
| `bin-k3` | parts 0 to 3 of 4 | 3,000 of 3,000 | 0 | joined, 1 table |
| `vector-mixed` | parts 0 to 3 of 4 | 1,000 of 1,000 | 0 | joined, 2 tables |

Machine 5's four part files of `cat-k5` came from `claude/x334-open-5` at 073364f8, `rows/X334/open-groups/checkpoints-5/`.
Their line counts and sha256 matched `run-5.md` there.

## Checkouts and commands

Library: the detached worktree of cleverly-tmle at 61b1a14a of `run-1.md` (a full checkout), never pushed.
Plans: branch `claude/x334-open-1b`, cut from fb801d81. From the library root, `PYTHONPATH="$PWD/src:$PWD"`,
`PYTHONDONTWRITEBYTECODE=1`, one BLAS thread a process, four processes:

    python $G/open_groups.py fit SET --part I --of N --limit 1   # first key of each set
    python $G/open_groups.py fit cat-k5 --part I --of 8          # I = 4..7
    python $G/open_groups.py fit SET --part I --of 4             # I = 0..3, for the other three
    python $G/open_groups.py join SET --of N

`open_groups.py`, `registered-margins.csv`, `se-length-refits.csv`, `audit-groups.csv`, `studies-build/audit.py` and
`studies-build/pilot.py` had the README's sha256. It gives none for the three studies' rows or cost tables here.

## First keys

Each set's first key replayed its committed rows within 2e-16 in estimate and standard error.
Process seconds: `cat-k5` 74.7, `bin-k4` 7.8, `bin-k3` 4.9, `vector-mixed` 9.0.

## Time, memory, versions (UTC, 2026-12-30 to 12-31)

- `bin-k4` started 17:46:17 and was stopped at about 17:53 to run `cat-k5` first; it resumed from its part files at 00:27:20.
- `cat-k5`: 17:58:34 to 00:27:20, 25.7 CPU-hours.
- `bin-k4`: ended 02:10:37, 7.3 CPU-hours (both stretches).
- `bin-k3`: 02:11:09 to 03:15:13, 4.2 CPU-hours.
- `vector-mixed`: 03:15:45 to 03:51:54, 2.4 CPU-hours.
- Largest process seen: 1.53 GB resident, sampled every 30 s.
- Linux x86_64, 4 CPUs, 15 GiB. Python 3.13.14, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0,
  pyarrow 27.0.0.

## Tables, in `rows/X334/evidence/studies-build/`

| file | sha256 |
| --- | --- |
| `long-horizon-categorical-ltmle-30cd1f607b-0.parquet` | `691db7ea3451dfae8e90545733bfb412b05157ce7a6ff7089514954698233c7b` |
| `long-horizon-categorical-ltmle-30cd1f607b-1.parquet` | `3a13514d97eb18c0f728f59406809596a46242dcee967a3b175484d032799dc0` |
| `long-horizon-categorical-ltmle-30cd1f607b-2.parquet` | `180d1961c1bd8da57b6fd1d7353a287a9a335743e746e43e82dd4040977963e6` |
| `long-horizon-categorical-ltmle-30cd1f607b-3.parquet` | `26683d98887f6566fb0884151b6b2fedc4ff90d2456edb01979d7db4afc89c88` |
| `long-horizon-ltmle-1fbd4f7e5f-0.parquet` | `e8873af0c83b94d50f4595cf23154a1b0cad2632e637ff4386512cf769fe96c3` |
| `long-horizon-ltmle-752739dde1-0.parquet` | `43b62b4e9d3eb6325f4dbe0fcabfabcb1472648da0cac00ef14bd7754674c6e4` |
| `vector-mtp-dbd5a8cbe5-0.parquet` | `2123ef6031263b584cce8abe8964128422a4898da36fdded089b4b227e54aaac` |
| `vector-mtp-dbd5a8cbe5-1.parquet` | `608f60a0148eb3641274328ca123762794d57409bbae6aaa6b7cf6f5b72cb4a1` |

## Unusual

- The session's worker process was restarted several times; the fit processes kept running.
- `join` writes to `open-groups/studies-build/`; the tables were moved to `evidence/studies-build/`.
- Checkpoints were pushed at least hourly while the session was running, and are removed in the last commit.
