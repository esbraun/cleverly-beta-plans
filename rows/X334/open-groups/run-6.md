# X334 run machine 6

Run only, per the brief for the 35 further sets. No verdict was read and no result is quoted.

- Library: cleverly-tmle 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, throwaway worktree, clean, not pushed.
- Plans: fb801d81e203129e87c016edee25cfffe787c8aa, branch `claude/x334-open-6`.
- Linux 6.18.44, 4 vCPUs, 15 GB. Python 3.13.14, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0, joblib 1.6.0, narwhals 2.31.0.
- One BLAS thread a process, 4 processes, `--of 4`.

## Commands

For each set, with `G=../plans/rows/X334/open-groups`: `open_groups.py fit SET --part 0 --of 4 --limit 1` (first key, timed and compared with its committed row), then `fit SET --part I --of 4` for I = 0 to 3, then `join SET --of 4`. A wrapper that calls the script unchanged recorded peak memory.

## Sets (UTC)

| set | start | joined | keys done | failed | CPU-hours | first key, s (open-2.md) | peak per process, MB |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: |
| `sdr-categorical-k5-crossfit` | 12-30 15:26 | 12-30 18:19 | 1,200 | 0 | 11.3 | 27.6 (24.8) | 1,498 |
| `sdr-categorical-k5` | 12-30 18:22 | 12-31 02:25 | 1,200 | 0 | 31.9 | 84.8 (80.8) | 1,517 |
| `sdr-policy-k5` | 12-31 02:27 | 12-31 05:17 | 1,200 | 0 | 11.2 | 28.6 (33.1) | 999 |

Total 54.4 CPU-hours. In all three sets the first key's estimate and standard error matched the committed rows within 1e-15.

## Not run here

Moved by the coordinator before any of them started:

- To machine 3: `sdr-binary-k5`, `sdr-binary-k4`, `cat-k3`.
- To machine 2: `sdr-policy-k5-mix`, `sdr-categorical-k5-mix`.

## Tables, in `rows/X334/evidence/studies-build/` (rows, sha256)

```
long-horizon-sdr-2d7dc1aded-0.parquet 1200 0055dee95ecc42e3aba76e1dc178e13bb21cf24093c390a8114163a9f2a16bba
long-horizon-sdr-2d7dc1aded-1.parquet 1200 38f7758459e492be261965853083cea0f46137608a15731c7364bb3f87c8c643
long-horizon-sdr-2d7dc1aded-2.parquet 1200 488c4a9b7c00bf5381f01c58ed5834c90fe958579a4a3c91a7311c635a2d5939
long-horizon-sdr-2d7dc1aded-3.parquet 1200 cbf782a2d43890a368627cfa2114d1635127735be0dd068485cb28028bc14edb
long-horizon-sdr-759ab1c17a-0.parquet 1200 d4735ffdc7a882f8e62d7588b1714dc414a0a40c4e1344ccc1d8450f36015f66
long-horizon-sdr-759ab1c17a-1.parquet 1200 b86e1785335edd01a286c5d13c9715035ae0cd7f81ae63f51f504dddaead0606
long-horizon-sdr-759ab1c17a-2.parquet 1200 c59a60d1c278325f8de4dfb2d3ff228d42f3d9e0a6e6c96e883a0e21ee2ca4b8
long-horizon-sdr-759ab1c17a-3.parquet 1200 cd5a3dd83bf49c5fc35cb1992f4a18ea588acbd07861f44ec9b789a4ff53099f
long-horizon-sdr-fd4f216921-0.parquet 1200 48485833751ec442191931387623c54c84b503514498f4115247267ff24550fb
long-horizon-sdr-fd4f216921-1.parquet 1200 30f15488be5615f8c3f92ec093117c5a28f023fac4c40c9dac7aa66c3fc1da66
```

## Unusual

- Under four processes a key took about 34, 96 and 34 CPU-seconds on average in the three sets. The projections are 24.8, 80.8 and 33.1.
- The agent's own worker process restarted several times. The four fit processes were detached and ran through each restart without a stop.
