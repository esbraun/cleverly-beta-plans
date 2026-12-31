# X334 open groups: run record, machine 4, second batch

Sets `vector-both-correct`, `vector-outcome-correct` and `vector-outcome-wrong`, taken over from machine 8, on the same 4-vCPU Linux cloud container as `run-4.md`. Library `codex/x334` at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, scripts from plans fb801d81. No code, seed, key, limit or test was changed. No result was read.

## Input hashes

`open_groups.py`, `audit.py`, `pilot.py`, `registered-margins.csv` and `se-length-refits.csv` matched. README.md and open-2.md give no hash for the study's rows; those used are:

```text
a27c4e08156ae2efaebae7d7ee99253d63d8f8efef4973f5b8993ab1b6781e83  tests/canonical/vector_mtp/property-replicates.parquet
fadf2cb1f0f13708090780a618953cdc677da056b3f503c24a535c152803c16a  tests/canonical/vector_mtp/replicates.parquet
```

## Commands

One BLAS thread a process. From the library checkout:

```sh
python $G/open_groups.py fit SET --part 0 --of 4 --limit 1   # first key of all three sets, before the long run
python $G/open_groups.py fit SET --part I --of 4             # I = 0..3 at once, one set after the other
python $G/open_groups.py join SET --of 4                     # after each set, tables pushed at once
```

## Time, memory, keys

The long run started 2026-12-30 19:34:48 UTC and ended 2026-12-31 00:08:05 UTC.

| set | first key, CPU-seconds (open-2.md) | ended (UTC) | CPU-hours | peak MB a process | keys done | failed |
|---|---|---|---:|---:|---:|---:|
| `vector-both-correct` | 9.55 (18.4) | 12-30 21:12:08 | 6.42 | 752 | 2,000 | 0 |
| `vector-outcome-correct` | 8.96 (16.5) | 12-30 22:36:19 | 5.46 | 820 | 2,000 | 0 |
| `vector-outcome-wrong` | 9.59 (15.5) | 12-31 00:07:24 | 5.95 | 814 | 2,000 | 0 |

17.83 CPU-hours in total.

## Library versions

Python 3.13.18, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0, cleverly 0.2.12 (editable, from the checkout).

## Replay against the committed rows

The first key of each set replayed within 1e-9 before the long run. Over all keys, the largest absolute difference of the estimate and of the unadjusted standard error (`base`):

| set | estimate | standard error |
|---|---:|---:|
| `vector-both-correct` | 8.4e-15 | 4e-16 |
| `vector-outcome-correct` | 3e-14 | 7.9e-16 |
| `vector-outcome-wrong` | 1e-15 | 6.2e-17 |

## Unusual

The session's worker process restarted once during this batch. The fits kept running and no part was restarted.

## Tables, in `../evidence/studies-build/` (sha256)

```text
035f63d516573c199bf38536a1f5fd67c0cbdabb800649fa1915f745e8dd48f3  vector-mtp-0fa2b61cc2-0.parquet
2567c2b93228b0b2eaa95ce23b1a9612aa66bf7c6cbdf3478f62b3cac1408b7d  vector-mtp-4cdb8b19e7-0.parquet
42ccc7a4d776affdadca8a2380a9ab7e692027112d0f3e8c00727b26c813cdc0  vector-mtp-5bc37b702f-0.parquet
```
