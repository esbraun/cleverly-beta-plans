# X137 audit evidence from X168 (discrete-time survival and competing risks)

X168 measured `TimeToEvent` survival fits through the study API with the X145 harness on
cleverly-tmle `7fec4e78`, 4 cloud cores, 16 GB, no other load. Data: the harness
`discrete_survival` family, 20 intervals, one cause, binary treatment, covariates as numeric
codes; the design is n x 101 float64 (80.8 MB at 100k x 100). The fit is the library default
(cross-fitted, 10 folds) for a `RegimeContrast` at grid times 5, 10, 15 and 20, on the iterated
mean (the default model) and on the hazard model with one-step targeting. L0 is the cheap learner;
figures are warm medians of 3. Tables: [`external-review/library-audit-2026-12-06/evidence/X168/scale/L0-results.md`](../../external-review/library-audit-2026-12-06/evidence/X168/scale/L0-results.md).
CatBoost (R1, R2), thread and default cells are with a runner and land in
`external-review/library-audit-2026-12-06/evidence/X168/scale/R1-results.md`.

## Chokepoints in scope

| X137 chokepoint | at 100k x 100 (L0) | ladder | verdict |
| --- | --- | --- | --- |
| discrete-time hazard routes hold about 11 copies (`survival.md` C-7) | hazard one step: 1.17 GB above data (14.5 designs); iterated mean 1.05 GB (13.0) | n 10k to 300k: 14.2 to 16.6 designs (hazard), 11.2 to 16.2 (iterated mean); p 20 to 300: 70 to 8.2 (hazard), 39 to 7.4 (iterated mean) | reproduced and somewhat worse at 20 intervals: over the 8-design line on both models, about 11.4 GB (hazard) and 8.5 GB (iterated mean) above data extrapolated at 1M x 100. The p ladder splits the peak into a part flat in p (about 1.2 GB hazard, 0.6 GB iterated mean per 100k rows: n x T working arrays) and 5 to 6 marginal copies of the covariates. Filed as major [X168-F5](../../external-review/library-audit-2026-12-06/findings/X168-F5.md) with X137 as owner |
| histories rebuilt per (fold, regimen, node) with a `nan_to_num` double copy (`longitudinal.md` C1) | profile at 30k x 100 (cProfile, iterated mean): `LongitudinalData.covariate_history` (`data.py:3373`) called 4,320 times, each an `np.hstack` plus `np.nan_to_num` (about half the profiled time) | not run | reproduced on a baseline-only survival design, where every node's history is the same `W` |
| pooled stacks hold R+1 designs of n x T rows | `hazard_pooling="pooled"`: iterated mean 7.08 GiB peak (7.11 GB above data), hazard one step 9.80 GiB (9.86 GB), against 1.44 and 1.59 GiB node-wise | R0 only | reproduced: 4.4 and 6.0 times the full n x 20 x 102 stack bound, over the 3 GB line at R0, about 70 GB or more at 1M by linear scaling. Part of X168-F5. The guard predicts these calls as node-wise: [X168-F6](../../external-review/library-audit-2026-12-06/findings/X168-F6.md) (owner X168) |
| hazard one-step walk time grows about T^3.9 | at T = 20 the walk's `direction` and `_score_parts` (`hazard.py:2845`, `2665`) lead the hazard profile; overhead 169.9 s at R0 | T ladder not run (the family fixes 20 intervals) | consistent; no T ladder here |

## Memory guard against measured peak (R0, one worker)

| route | prediction | measured peak |
| --- | --- | --- |
| iterated mean | 1.39 GiB | 1.44 GiB |
| hazard one step | 3.04 GiB | 1.59 GiB |
| iterated mean, pooled | 1.39 GiB | 7.08 GiB |
| hazard one step, pooled | 3.04 GiB | 9.80 GiB |
| hazard one step, 8 intervals (in the calibrated range) | 1.47 GiB | 1.07 GiB |
| hazard one step, 8 intervals, pooled | 1.47 GiB | 4.30 GiB |

Measured peaks are process RSS; against the prediction, compare the peak above the plan-stage
baseline (interpreter and frame, about 0.5 GB): 0.70 and 0.36 of the prediction node-wise, 4.75
and 3.02 pooled; at 8 intervals 0.43 node-wise and 2.62 pooled. The pooled predictions are the node-wise ones, byte for byte (X168-F6).

## Other measurements (not X137 chokepoints)

- Library overhead (wall minus learner time) at R0: 171.6 s iterated mean (1,200 fits), 169.9 s
  hazard (400 fits), 155.2 s and 220.8 s pooled. Exponent of overhead in n: 1.20 (iterated mean,
  local 1.25, 1.29, 1.00) and 1.12 (hazard); in p: 0.89 and 0.29. At 1M x 100 that projects to
  roughly 27 to 43 minutes of overhead with cheap learners. The verdict against the plan's
  threshold (max of 2 minutes and half the R1 learner time) waits on the R1 cells.
- `planned_fits` equals the counted fits on every cell (1,200, 400, 1,020 pooled iterated mean,
  30 pooled hazard).
