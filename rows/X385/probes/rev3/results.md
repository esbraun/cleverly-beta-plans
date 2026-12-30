# X385: what the probes of plan rev 3 showed

Library at cleverly-tmle `3447345d`, unchanged. Run from a checkout with `PYTHONPATH=<this folder>:<checkout>:<checkout>/src:<../rev1>` and one thread for the linear algebra. No study was run.

## 1. Coefficients that read only some people

`coefficients.py`, with the prototype `proto.py` of rev 3. One rule treats W > .5, V is a coin, and the treated with V = 1 have a cost of 10/p with probability p. For `IPSI` the tilt is 2 and all treated people with V = 1 have that cost.

| fit, columns, p | constant draws | second coefficient covers today | second shown with the rule | first shown | varying draws that lose one |
| --- | --- | --- | --- | --- | --- |
| `LTMLE`, 1−V and V, .01 | 75 | 0 | 0 | 75 | 0 |
| `LTMLE`, 1−V and V, .05 | 11 | 0 | 0 | 11 | 0 |
| `SDR`, 1−V and V, .01 | 29 | 0 | 0 | 29 | 0 |
| `IPSI`, 1−V and V, .01 | 13 | 0 | 0 | 13 | 0 |
| `LTMLE`, 1 and V, .01 | 44 | 0 | 0 | 44 | 0 |

The last line is the first model written another way. Its slope has a nonzero loading on everybody, so the rows of the loading alone would leave it shown. The saturated groups find it. This case is not in the second challenge.

Event curves of two visits, with one coefficient per visit and V and no event at visit 2 among the treated with V = 1: in 12 of 12 draws the coefficient of that group is shown today and withheld with the rule, and the other is shown, for the iterated means and for the hazard recursion.

## 2. The failing draws of the first challenge

[`failing.py`](../rev2/failing.py) with the prototype of rev 3 gives the answers of [rev 2](../rev2/results.md), section 2, again.

## 3. The floors

From the committed `property-timing.csv` and `point-floors.csv` of the two studies: CPU hours of the keys at or above the lowest floor under 40 of each family and design.

| study | entries under 40 | CPU hours |
| --- | --- | --- |
| designs, rule and stochastic plans | 190 | 1,920 |
| designs, rule only | 95 | 1,005 |
| working models | 120 | 593 |
