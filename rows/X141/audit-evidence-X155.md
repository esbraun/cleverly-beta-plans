# X141 audit evidence from X155 (Riesz-representer TMLE)

Pinned cleverly-tmle main `4e57880a` plus the X155-F1 fix (branch `claude/project-thread-qmmow1`,
dictionary sizing only). Cloud session, 4 cores; harness of X145, route
`rows/X155/probes/route_riesz.py:riesz`, point law, binary outcome, L0. Other probes shared the
machine during some cells, so wall times are indicative; memory is per process.

## The chokepoint as scoped: default tensor dictionary at large n

Not reproduced at 100k x 100: the default direct representer refuses (R-D4) before any learner,
because 70 continuous columns give `1 + L 4^{70}` columns. With X155-F1 the refusal is instant
(2.0 GB peak is the harness's data). At p = 100 the default direct route is therefore never usable;
the R-D4 text names `DirectRiesz(dictionary=...)` and `AnalyticRepresenter()`. The scoped
1M-row figure (J = 15, 3,375 columns at d = 3) stands untested here: it needs a history of at most
three continuous columns.

## Worse than scoped: a declared dictionary's categorical levels (X155-F5, major)

`DirectRiesz(dictionary=Linear(<70 continuous columns>))`, 72 columns:

| cell | wall s | overhead s | peak GB | designs above data |
| --- | --- | --- | --- | --- |
| n = 10k | 6.8 | 6.8 | 1.40 | 24.6 |
| n = 30k | 25.2 | 25.0 | 3.66 | 30.9 |
| R0 (n = 100k, p = 100) | 95.2 | 94.7 | 11.47 | 30.6 |
| n = 300k | - | - | stopped at 13 GB | - |
| p = 20, n = 100k | 19.2 | 18.6 | 0.68 | 3.2 |

n exponent of overhead 1.15 (local 1.19, 1.14). The memory is the per-fold Python tuples of every
training row's joint categorical levels (`riesz/dictionary.py:435-439`), not the solver:
`fit_direct` on a captured fold holds 0.02 GB. Exact fix in X155-F5.

## Analytic representer (reference)

| cell | wall s | overhead s | peak GB | designs above data |
| --- | --- | --- | --- | --- |
| R0 | 8.7 | 7.6 | 1.19 | 2.2 |
| n = 300k | 25.7 | 22.6 | 2.92 | 2.1 |
| p = 300, n = 100k | 23.0 | 22.0 | 2.87 | 2.0 |

n exponent of overhead 1.15. No threshold breached.

## Not yet measured

R1 (CatBoost) cells: the default direct route refuses at p = 100, and the analytic route's
learner work is the point TMLE's (X150 / X136); a runner brief follows only if a verdict needs it.
