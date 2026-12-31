# X334 open groups: run record, machine 3 (second list)

Sets `cat-k4` (from machine 5), `sdr-binary-k5`, `sdr-binary-k4` and `cat-k3` (from machine 6). Run only: no code, seed, key, limit or test was changed, and no verdict or number of a result was read.

## Where and with what

- Library `codex/x334` at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, detached worktree, never committed. Plans from fb801d81.
- The same machine as `run-3.md`: Linux, 4 cores, 15 GiB, one BLAS thread a process, four processes.
- Python 3.13.14 (the build used 3.13.7), numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0.
- Checked sha256 before the run: `open_groups.py` equals the README at fb801d81; `registered-margins.csv`, `se-length-refits.csv`, `studies-build/audit.py` and `pilot.py` equal the README. No hash is given there for the two cost tables or for the Parquet files of these studies.

## Commands

From the library root, with the exports of the README, for each set and I from 0 to 3:

```sh
python $G/open_groups.py fit SET --part I --of 4
python $G/open_groups.py join SET --of 4
```

## First keys

Each set's first key replays its committed row: estimate and standard error differ by less than 1e-15 in every group. Each was fitted once; the full run resumed from it.

| set | seconds, first key | seconds in open-2.md |
|---|---:|---:|
| `sdr-binary-k5` | 19.9 | 25.6 |
| `sdr-binary-k4` | 7.3 | 10.2 |
| `cat-k3` | 13.5 | 18.4 |
| `cat-k4` | 39.6 (beside the four processes of `sdr-binary-k5`) | 59.9 |

## Time and memory

| set | start (UTC) | end (UTC) | CPU-hours, four processes | peak memory, one process | keys done | keys failed |
|---|---|---|---:|---:|---:|---:|
| `sdr-binary-k5` | 12-30 16:49:57 | 12-30 18:44:40 | 7.52 | 1,219 MB | 1,200 | 0 |
| `cat-k4` | 12-30 18:45:12 | 12-31 00:26:07 | 22.60 | 1,466 MB | 2,000 | 0 |
| `sdr-binary-k4` | 12-31 00:26:38 | 12-31 01:06:05 | 2.57 | 835 MB | 1,200 | 0 |
| `cat-k3` | 12-31 01:06:36 | 12-31 02:37:05 | 5.98 | 835 MB | 2,000 | 0 |

## Tables

All four joins passed, so the replicates are those of the committed rows. In `rows/X334/evidence/studies-build/`:

| file | rows | sha256 |
|---|---:|---|
| `long-horizon-categorical-ltmle-22472d2485-0.parquet` | 2000 | `9fe4fb3cd09354ddc91ac718d4e73c6fc6b95e76a1470512a6b43f5fd0e8d0b0` |
| `long-horizon-categorical-ltmle-22472d2485-1.parquet` | 2000 | `bcf05d868cc99782bab87dbee156bf9efb0cb6dc56f6fe9b5242d311bddde863` |
| `long-horizon-categorical-ltmle-22472d2485-2.parquet` | 2000 | `b2e7cc558c4a1b582e68de2c9ff9422a2e4f9e5ee035ae024b0dbaedc0a3db33` |
| `long-horizon-categorical-ltmle-22472d2485-3.parquet` | 2000 | `0061d5f5f4017964ce634bb3421abc330c4f0ac098c1673b495770fa5e408a72` |
| `long-horizon-categorical-ltmle-b39f75c05d-0.parquet` | 2000 | `dcd5ff5770e010b9a16001363aa6d998f7162d1b6e03ad30980c708be4842737` |
| `long-horizon-categorical-ltmle-b39f75c05d-1.parquet` | 2000 | `00c1144e57bffd2d1298f29d4436153318fa02334f392c283e546ef45ff94ac6` |
| `long-horizon-categorical-ltmle-b39f75c05d-2.parquet` | 2000 | `6752d58801813b5ba38ffb0aed9c986492b3004824ca74fcae95d6c733fb3181` |
| `long-horizon-categorical-ltmle-b39f75c05d-3.parquet` | 2000 | `8849d60e6af285ffaaa7077a355db133c55aceebf149898c8c8180b455a2384b` |
| `long-horizon-sdr-1672949032-0.parquet` | 1200 | `85b0241840f3ca123919be1adc91061587ec7c01b3be6c0729be5c29236af984` |
| `long-horizon-sdr-1672949032-1.parquet` | 1200 | `dedd9dac0303fd8183745d07da26479f111abe52eac3585878c1f9271768cfbb` |
| `long-horizon-sdr-e8157eae23-0.parquet` | 1200 | `e225d4500fb8f9999bd8896814204b342bb6e774b4fd5726d6c02f64a24a7d46` |
| `long-horizon-sdr-e8157eae23-1.parquet` | 1200 | `b8c94c13ee4aefa7c6a915e44eefe13201cc3d6dc11d32f8851ce138f768c3b5` |

## Unusual

- `join` wrote the tables to `open-groups/studies-build/`. They were moved, unchanged, to `evidence/studies-build/`.
- `cat-k4` was added while `sdr-binary-k5` was running. The script that queues the sets was replaced; the running fit processes were not touched.
- The cloud session's worker process restarted several times. The fit processes were detached and ran on.
