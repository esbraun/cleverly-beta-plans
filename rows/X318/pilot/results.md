# X318 pilot

Run 2026-12-23 at cleverly-tmle `908fdb1e` on one cloud container. Scripts: [pilot.py](pilot.py) (one design, one seed),
[read.py](read.py), [skew_hull.py](skew_hull.py), [projection.py](projection.py). The raw rows were not kept: seed
`[318, s]`, `s` 1 and 2, 1,500 kept fits each, redraws them. The laws are those of `snmm-near-floor` with other
clusterings, so none of this is evidence for the declared study.

## Coverage of the thin estimates

3,000 kept fits a design, Monte Carlo SE about 0.004. 200 clusters of 10 unless stated. First blip, then
modifier (for `mirror`, modifier then regimen contrast).

| design | thin rows | today (normal) | moment df, floor 5 | Kish count less one | matrix Bell-McCaffrey | median df (moment, Kish, matrix) |
| --- | --- | --- | --- | --- | --- | --- |
| `equal` | 6 or more, scattered | .899, .896 | .938, .936 | .950, .950 | .950, .950 | 6.8, 5.35, 5.30 |
| `unequal`, 40 of 30 and 160 of 5 | same | .898, .895 | .939, .940 | .951, .951 | .951, .951 | 6.6, 5.33, 5.29 |
| `mirror`, A2 = 1 rare | same | .902, .900 | .942, .940 | .956, .953 | .956, .953 | 6.8, 5.36, 5.31 |
| `mid` | 15, scattered | .933, .930 | .953, .953 | .952, .951 | .952, .951 | 14.7, 16.0, 15.9 |
| `small`, 40 of 50 | 12, scattered | .916, .916 | .942, .944 | .949, .949 | .949, .949 | 12.4, 10.1, 10.1 |
| `five` | 12 in five clusters (4, 3, 2, 2, 1) | .872, .870 | .920, .918 | .954, .953 | .954, .953 | 5.7, 3.73, 3.70 |
| `four` | 12 in four clusters | .872, .871 | .920, .918 | .953, .947 | .954, .950 | 5.2, 3.48, 3.39 |
| `three` | 12 in three clusters | .830, .830 | .883, .882 | .953, .956 | .957, .960 | 4.6, 2.36, 2.27 |
| `conc3`, mostly two clusters | 6 or more, three a cluster | .745, .745 | .803, .807 | withheld in 98% of fits | | 4.4, 1.12, 1.07 |
| `wt`, lognormal weights | 6 or more, scattered | .889, .892 | .935, .939 | .966, .966 | .961, .960 | 6.3, 3.59, 3.84 |
| `skew`, exponential noise | 6 or more, scattered | .873, .875 | .918, .919 | .934, .935 | .934, .935 | 6.7, 5.35, 5.30 |

- `equal`, `unequal`, `mirror`, `skew` and `conc3` used the Kish count less one as the closed form. `four` and `three` used
  the closed form of plan section 2, listed in the Kish column. `mid`, `wt`, `small` and `five` used the Kish count. The two
  differ by less than 0.05 df on shares like these.
- The root-mean-square SE over the SD lay between 0.96 and 1.03 for every estimate and design above.
- The dense estimates of every design kept the normal reference at 200 clusters. In `small` (40 clusters) their count
  is about 39, so they read a t on 38 df and widen by 3%.
- The rows above drop fits the library refuses. `mirror` lost 4,519 attempts to `GLM` errors.

## Is the closed form right?

For random shares at K = 2, 3, 5, 6 and 30 (two draws each) it equals the trace formula on explicit matrices to
six decimals, and the variance estimate has expectation 1. At K = 2 it is 1 at any split, where the Kish count less one gave
0.94 and 0.50.

## A skew term on top

Fresh seed, 3,000 fits a design. The hull of the unclustered rule, with the acceleration of the cluster totals.

| design | estimate | t at the closed-form df | with the skew hull | extra width |
| --- | --- | --- | --- | --- |
| `equal` | first, modifier | .952, .953 | .956, .958 | 5.4% |
| `skew` | first, modifier | .930, .931 | .937, .937 | 6.5% |

It recovers a third of the shortfall under strong skew and widens a calibrated interval, so it is not adopted.

## Other clustered estimators

See [X319](../../X319/scope.md).
