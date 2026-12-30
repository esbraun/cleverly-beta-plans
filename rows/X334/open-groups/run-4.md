# X334 open groups: run record, machine 4 of 4

Sets `ipsi-folds5`, `ipsi-in-sample` and `categorical-crossfit`, run on a 4-vCPU Linux cloud container, 2026-12-30. Library `codex/x334` at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b, scripts from plans b1a92068. All hashes of the input files of the three sets matched the README. No code, seed, key, limit or test was changed. No result was read.

## Commands

One BLAS thread a process, environment as in the README. From the library checkout:

```sh
python $G/open_groups.py fit SET --part 0 --of 4 --limit 1   # timing, one set after the other
python $G/open_groups.py fit SET --part I --of 4             # I = 0..3 at once, sets in the order above
python $G/open_groups.py join SET --of 4
```

## Time, memory, keys

Timing keys started 13:23:47 UTC. The long run started 13:26:31 and ended 19:27:52.

| set | first key, CPU-seconds (README trial) | ended (UTC) | CPU-hours | peak MB a process | keys done | failed |
|---|---|---|---:|---:|---:|---:|
| `ipsi-folds5` | 8.70 (8.3) | 15:26:01 | 7.89 | 814 | 2,400 | 0 |
| `ipsi-in-sample` | 4.23 (4.1) | 18:09:12 | 10.70 | 1,045 | 6,800 | 0 |
| `categorical-crossfit` | 0.52 (0.34) | 19:27:52 | 5.07 | 789 | 40,000 | 0 |

The CPU-hours are those of the four processes of the long run of each set: 23.66 in total.

## Library versions

Python 3.13.18, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0, cleverly 0.2.12 (editable, from the checkout).

## Replay against the committed rows

Largest absolute difference over all keys and groups of a set, estimate and standard error:

| set | estimate | standard error |
|---|---:|---:|
| `ipsi-folds5` | 9.7e-17 | 1e-16 |
| `ipsi-in-sample` | 0 | 0 |
| `categorical-crossfit` | 2.2e-4 | 4.8e-5 |

**Unusual:** the `categorical-crossfit` differences are larger than the README's trial over nine keys found (6e-5 and 3.3e-5). The cause was not traced.

Also: the session's worker process restarted twice. The fits kept running and no part was restarted.

## Tables, in `../evidence/studies-build/` (sha256)

```text
ed6ea9c7741715337ef321268f4c1f70e7b99cecb2259489a3c45d38b73c18c7  longitudinal-repeated-ipsi-f6d4a365ce-1.parquet
1eecdc230117b786cd9f747601e7c115e29661da43554b6a22ebbf6796b5135d  longitudinal-repeated-ipsi-f6d4a365ce-2.parquet
195bb3445fe35a0a4e0502dbbc4a3b0a92ccdfa4b449df96ca6c8d2e147b8ce5  longitudinal-repeated-ipsi-f6d4a365ce-4.parquet
e36cb4efd7ac6a367e6f5be493bc99a257ee0fb33dd64af74fd90971f9fb7833  longitudinal-repeated-ipsi-f6d4a365ce-5.parquet
d2eff557de23b858446a2308fcaa8b9e6f7b2495eaae2ad994083c93236dcecb  longitudinal-repeated-ipsi-da255c71d2-1.parquet
f755135a9a382039ddf319f88257bdb1b0745e52a893723d4aa8b447f758caf0  longitudinal-repeated-ipsi-da255c71d2-2.parquet
481cf1d6e6af50b5fe85a25bc6b021a82e1ec1960b2cb6a37f8c208b33e81dde  longitudinal-repeated-ipsi-da255c71d2-4.parquet
dc2ffd52af50df98fd64259235c153c9135a70618a53d0998da853c3a097295a  longitudinal-repeated-ipsi-da255c71d2-5.parquet
686a3d9373aec21270c651cb3f2488ed7d26422ef1c8ae959d69f078e872c84e  stochastic-categorical-ltmle-09d7581f58-0.parquet
```
