# Runs of plan rev 2

Library at `83bee4ba`. Put this folder and [../groups](../groups/) on `PYTHONPATH`. `paired.py` also needs the library's checkout, whose path it holds in its first lines.

| script | output | what |
| --- | --- | --- |
| `rule2.py` | `dstar2.npy` | the table d*, the scan, the bias of limits, the half count |
| `sim2.py 500 2001 <0-3>` | `out-one2-*.txt` | one visit, 56 laws |
| `visits3.py 300 3001 <0-3>` | `out-vis3-*.txt` | several visits, 42 laws |
| `visits3.py 2500 3002 Y7,N4,V10` | `out-vis3-more.txt` | the three estimates that looked lowest on few silent draws |
| `paired.py 80 4001 <J>` | `out-paired-<J>.txt` | few clusters, 12 designs, counts and interval of the same fit |
| `paired.py 400 4002 20` | `out-paired-4002-20.txt` | the same at 20 clusters, more draws |
| `pairtab.py <seed> <J ...>` | in the plan | the cells of `paired.py` one by one |
| `folds2.py` | in the plan | uneven split of an arm over folds |

In `sim2.py`, `fire` uses the marks of the means, `own` the difference's own standard error, and `limit` the bias of the limits alone. `miss` is the share of all draws that miss with no mark.

The laws X1 to X5 and N1 to N8 were written before their first run, but they were not committed before it. The lines (1; 0.6 and 12) are those of rev 1 and did not move.
