# X136 evidence for X142: the binned density's peak on a point shift

From X136's B4 assessment (2026-12-16, cleverly-tmle main 443ce1d6). Probe
[`fitted_probe.py`](../../external-review/library-audit-2026-12-06/evidence/X136/B4/fitted_probe.py),
run with `python fitted_probe.py fixed 50000 100` (or `fitted` for a `FittedPolicy`).

- Cell: point `TMLE`, continuous treatment, binary outcome, policies `Shift(1.0, cap=median)` and
  `Shift(0.0)`, `density_bins=10`, 3 folds, `LogisticRegression(max_iter=200)` for both learners,
  `n_jobs=1`, n = 50,000, p = 100 (all numeric), tracemalloc from just before `fit`.
- Reading: peak 13.47 designs above the start (13.72 with a `FittedPolicy`), 2.09 kept after,
  43 s. The binned density's hazard table is the likely source (about `n x bins` rows of the
  design), the same mechanism as 9z (X158-F9).
- X136 B3 (cleverly-tmle #1172) refuses a `max_memory_bytes` budget on continuous treatments
  because this table is not modelled; the density's own check reads only available memory. A
  fix here could let B3's guard cover continuous treatments.
