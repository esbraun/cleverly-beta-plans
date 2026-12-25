# X136 evidence from audit row X164 (SDR, repeated outcome)

Plan section 7. Cells in [external-review/library-audit-2026-12-06/evidence/X137/audit-evidence-X164.md](../X137/audit-evidence-X164.md)
(cleverly-tmle `7f92b9e2`, route `external-review/library-audit-2026-12-06/evidence/X136/probes/sdr_route.py:build` with `repeated=true`,
10 folds, 5 nodes, CatBoost 500 iterations at R1 = 100k x 100).

| X136 item | measured | reading |
| --- | --- | --- |
| `thread_limit(4)` with CatBoost on 4 threads | wall 3,885 s against R1's 3,608 s; learner 3,244 against 3,170 s; same peak (6.4 designs) | no gain. The host was slower (2.1 against 2.3 GHz), which covers the wall (+7.7%) and learner (+2.3%) differences but not the overhead's +46% (641 against 438 s); one cold fit each, so unresolved |
| `n_jobs=4`, CatBoost 1 thread | refused by the longitudinal memory guard before any learner: predicted 28.3 GiB against 12.4 GiB available, flagged by the guard as outside its calibrated range (414 design columns, censoring) | coverage gap: not measured. Estimate (not measured) from the serial cell: about 10 GB at four workers, so the guard may over-predict. Not a finding (no explicit `max_memory_bytes`); X136's worker-copy fix and the guard's calibration should add this shape |
| 1M x 100 serial extrapolation | 17.4 GB above the data | [X164-F6](../../findings/X164-F6.md), owner X137; X136 owns the `n_jobs` copies on top of it, as X163-F9 |
