# X382: scripts of the independent plan review

Run on cleverly-tmle main `fcae02df` with its locked environment, one numerical thread, and
`PROBES=<plans clone>/rows/X382/probes`. Each takes under two minutes.

| script | what it shows | output |
| --- | --- | --- |
| `routes.py` | the fault on every sequential route: all rows against the rows of weight 0 deleted | `routes.txt` |
| `simple.py` | the smaller repair (every call but `msm.py:718`, no flag): working models bit for bit, other routes against deletion, positive weights bit for bit | `simple.txt` |
| `cost.py` | the smaller repair on working models of a cost | `cost.txt` |
| `attack.py` | nine inputs the plan does not name, on four estimators | `attack.txt` |
| `cover.py` | coverage of an `SDR` working-model difference when visit 2 has no event under one regimen | below |

`cover.py <plain or zero> <rows> <share treated> <hazard 1> <hazard 2> <draws> <folds>`; `zero` gives a fifth of the rows weight 0.

| arguments | drawn / tried | interval shown | covers |
| --- | --- | --- | --- |
| `plain 600 .5 .2 .01 300 1` | 300 / 3,339 | 263 | 251 |
| `zero 600 .5 .2 .01 200 1` | 200 / 3,290 | 171 | 169 |
| `plain 2000 .5 .2 .002 200 1` | 200 / 1,036 | 200 | 190 |
| `plain 2000 .5 .2 .002 60 5` | 60 / 341 | 60 | 56 |
| `plain 600 .1 .1 .05 300 1` | 300 / 4,032 | 2 | 2 |
| `zero 600 .1 .1 .05 200 1` | 200 / 4,090 | 2 | 2 |

Every label is `experimental`. The last two designs are withheld already by `few_deciding_units_plugin` or `sparse_arm_plugin`.
