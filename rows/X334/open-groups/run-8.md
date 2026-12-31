# X334 further sets: run record of machine 8

Run only. No verdict was read and no code, seed, key, limit or test was changed.

## Sets

Five sets are complete. None failed and none was skipped by the first-key rule.

| set | keys done | failed | start (UTC) | end (UTC) | CPU-hours | peak MB of one process | first key, seconds (expected) |
|---|---|---|---|---|---|---|---|
| `bounds-boundaries-ltmle` | 1000 | 0 | 2026-12-30T15:21:57Z | 2026-12-30T16:26:30Z | 4.18 | 863 | 22.16 (38.81) |
| `bounds-boundaries-sdr` | 1000 | 0 | 2026-12-30T16:28:00Z | 2026-12-30T17:27:33Z | 3.91 | 863 | 18.95 (21.67) |
| `bounds-atom-ltmle` | 1000 | 0 | 2026-12-30T17:29:12Z | 2026-12-30T18:34:16Z | 4.30 | 863 | 15.22 (26.45) |
| `bounds-atom-sdr` | 1000 | 0 | 2026-12-30T18:35:46Z | 2026-12-30T19:38:49Z | 4.12 | 866 | 14.68 (20.11) |
| `dropout-survival` | 3000 | 0 | 2026-12-30T19:41:01Z | 2026-12-31T04:05:05Z | 33.08 | 943 | 37.67 (36.38) |

In all: 7,000 keys, 49.6 CPU-hours in the fit processes. The run started at 2026-12-30T15:20:54Z and its last push of tables was at 2026-12-31T04:05:43Z.

The first key of each set equalled its committed row (estimate and standard error) within 3e-16.

## Sets moved to other machines

The coordinator moved these while the run was going. No key of them was fitted here:

- `vector-both-correct`, `vector-outcome-correct`, `vector-outcome-wrong` (machine 4)
- `dropout-folds5`, `dropout-folds1` (the next free machines)

## Commands

Library at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, plans beside it from fb801d81, as in README.md, with the four
one-thread variables. For each set, one key was fitted and compared with its committed row (`audit.one` through
`open_groups.find`), then:

```sh
python $G/open_groups.py fit SET --part I --of 4    # I from 0 to 3, side by side
python $G/open_groups.py join SET --of 4
```

A small driver outside the checkouts ran these in order, copied the checkpoints and pushed. It was stopped when it
reached the first moved set.

## Machine and versions

Linux 6.18 x86_64, 4 cores of an Intel Xeon at 2.80 GHz, 15 GB. Python 3.13.14 (the build used 3.13.7 on
Windows), numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0.

## Tables

In `rows/X334/evidence/studies-build/`.

| table | rows | sha256 |
|---|---|---|
| `mtp-boundaries-6b32e00800-0.parquet` | 1000 | `8299554ddec0ebe6fc9e5b7d17b2a5682b9d2e50fda91752de257a1ed0b455ff` |
| `mtp-boundaries-6b32e00800-1.parquet` | 1000 | `5764c0e7fe5ec88e0daa527e1b539f1313c0ed836ac5f142b15a32e0808aadc3` |
| `mtp-boundaries-6b32e00800-2.parquet` | 1000 | `5d1e4ec0d452007b7ac5286eb93d245ec9a6277476b041bee6e36b6be5ad7061` |
| `mtp-boundaries-6b32e00800-3.parquet` | 1000 | `eef22db6b57039d730bb7f8d7a7bf1f0d2aebf6a15cb89e1690f07af78802172` |
| `mtp-boundaries-06cb3bbac3-0.parquet` | 1000 | `e049bc05105167aec601aefb81abeb197b6ac234026c5795cb106a15e073b2e3` |
| `mtp-boundaries-06cb3bbac3-1.parquet` | 1000 | `dcb763a16ab11c0f19036bff1a3a5c150b877424a6ab6794816288cbdddc0527` |
| `mtp-boundaries-06cb3bbac3-2.parquet` | 1000 | `5206304035cbe7f52e0605acf978c0260809aedcb6438c113edee06de003f524` |
| `mtp-boundaries-06cb3bbac3-3.parquet` | 1000 | `b31b820ba28a2371c46602971fa985bbcd10af8f0ab91afffb83664797096c5a` |
| `mtp-boundaries-0f9af6d30b-0.parquet` | 1000 | `5dab2ad3be6f69c844d7cde7f8e529a69cf1289513cf9a13fd2452ae5e7f0110` |
| `mtp-boundaries-5aa4b55764-0.parquet` | 1000 | `127205f0420466a4467664ef15fe75752adcff1a47b60cddfd9d761cd9ce0e97` |
| `longitudinal-incremental-dropout-d12d36217f-0.parquet` | 3000 | `d24a6e3ae3d355c19983d5645b5ebf48a6518d17b63ce6232307a4b1868ddd72` |
| `longitudinal-incremental-dropout-d12d36217f-1.parquet` | 3000 | `4a1d7f485a3b48aff3969a2d7bd8de00dc41d3fce3509c33a39e6e647c718ed2` |

## Unusual

- `dropout-survival` took about 40 CPU-seconds a key, more than the 36 projected. The other sets ran under their projection.
