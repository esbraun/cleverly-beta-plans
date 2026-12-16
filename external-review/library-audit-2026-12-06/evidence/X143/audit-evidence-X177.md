# X177 audit evidence for X143: positivity, truncation curve and covariate balance at scale

Audit row X177, measured with the X145 harness on cleverly-tmle main `4e57880a`, 4 cloud cores,
BLAS and OpenMP on one thread, no other load (no record flagged `LOADED`). Routes:
`external-review/library-audit-2026-12-06/evidence/X143/X177-probes/scale_route.py` (point TMLE through the study API, ATE, binary outcome) and
`scale_route_long.py` (LTMLE always against never, 5 nodes, 10 time-varying covariates per node).
L0 learners. The fit runs one cold and one warm repeat; each diagnostic runs once in the report
stage (its own wall time in the `diag` column) and, where it draws, once in the plot stage.
Peaks are whole-process RSS. Design is the harness's `design_bytes` (point: the encoded
covariates; the longitudinal route records the point formula, an undercount).

| cell | family | n | p | diagnostic | fit s | diag s | plot s | fit peak GB | report peak GB | design MB | rows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X177-positivity-p100 | point | 100k | 100 | `support()` + summary | 8.7 | 0.1 | 0.25 | 1.28 | (below fit) | 285 | 27 |
| X177-positivity-p300 | point | 100k | 300 | same | 42.8 | 0.1 | 0.28 | 3.08 | 1.42 | 842 | 27 |
| X177-curve-p100 | point | 100k | 100 | default `truncation_curve()` | 8.4 | 0.7 | 0.58 | 1.28 | 0.70 | 285 | 8 |
| X177-curve-p300 | point | 100k | 300 | same | 25.6 | 0.8 | 0.52 | 3.08 | 1.42 | 842 | 8 |
| X177-balance-p100 | point | 100k | 100 | `covariate_balance` (large-call normal reference) | 8.1 | 12.0 | 0.75 | 1.28 | 1.60 | 285 | 365 |
| X177-balance0-p100 | point | 100k | 100 | same, `draws=0` | 8.2 | 5.2 | | 1.28 | 1.60 | 285 | 365 |
| X177-balance-p300 | point | 100k | 300 | `covariate_balance` (normal reference) | 23.3 | 35.3 | 0.88 | 3.02 | 4.01 | 842 | 1081 |
| X177-balance0-p300 | point | 100k | 300 | same, `draws=0` | 26.3 | 16.7 | | 3.02 | 4.01 | 842 | 1081 |
| X177-balance-redraw-p5 | point | 100k | 5 | `covariate_balance` (redraws, B = 8,800 at the cap) | 1.2 | 61.6 | | 0.33 | 0.59 | 9 | 11 |
| X177-sensitivity-p100 | point | 100k | 100 | `sensitivity.run_all()` | 9.2 | 0.3 | | 1.28 | 0.71 | 285 | 10 |
| X177L-support | longitudinal | 100k | 100 | `support()` | 19.8 | 0.1 | | 1.27 | 0.70 | | |
| X177L-node_weights | longitudinal | 100k | 100 | `node_weights` both regimens + `to_frame` | 21.3 | 1.0 | | 1.25 | 0.84 | | 1,000,000 |
| X177L-curve | longitudinal | 100k | 100 | `truncation_curve(bounds=[0.005, 0.02])` | 19.7 | 8.6 | | 1.27 | 1.10 | | 2 |
| X177L-balance | longitudinal, in sample | 100k | 100 | balance over time (no bands in sample) | 22.2 | 32.3 | | 1.27 | 0.79 | | 13,430 |
| X177L-balance0 | longitudinal, in sample | 100k | 100 | same, `draws=0` | 19.8 | 32.9 | | 1.23 | 0.79 | | 13,430 |
| X177L-balance-xfit | longitudinal, cross-fitted | 100k | 100 | balance over time with bands | 55.3 | 62.2 | | 1.26 | 2.12 | | 13,430 |

Warm timing of the redraw cell, in process (`external-review/library-audit-2026-12-06/evidence/X143/X177-probes/p07_redraw_timing.py`, n = 100k,
11 covariates): one thread 61.5, 60.3, 59.2 s; default threads 51.1, 50.1, 54.0 s.

## Against X143's scoped chokepoints

- `covariate_balance` copies and masked moment passes: at 100k x 100 the SMD table alone
  (`draws=0`) costs 5.2 s and the call stays under 1.6 GB; at p = 300 16.7 s and +1.8 GB over the
  plan-stage RSS (about 2.1 copies of the 842 MB design). Reproduced as a cost that grows linearly
  in p, not worse than scoped, below every section 4 threshold at this size.
- Balance over time, full-length masks per stratum: reproduced. The in-sample table (no bands)
  costs 32 s against a 20 s fit whatever `draws` is; the cross-fitted call with bands 62 s against
  a 55 s fit, over the 60 s line of a no-refit diagnostic. X181 measured the same chokepoint at
  141 s on its configuration and filed it as X181-F4 (pointing here); X177 adds no finding for it.
- Not in X143's scope: the point redraw engine. At the work cap it costs 60 s on one thread,
  twice the documented 30 s: finding [X177-F4](../../external-review/library-audit-2026-12-06/findings/X177-F4.md).
- `positivity_report`, the point truncation curve (retargets) and `node_weights`: no chokepoint
  at 100k, p = 100 or 300.
- R1 (CatBoost) cells: not run. None of these diagnostics calls a learner (the point curve
  retargets cached predictions; the longitudinal curve refits only the L0 outcome regressions
  here), so their cost does not depend on the learner except through the longitudinal curve's
  outcome refits, which X137 and X163 time.
