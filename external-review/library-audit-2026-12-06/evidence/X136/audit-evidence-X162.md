# X136 evidence from audit row X162 (mediation)

Plan section 7. Cells in [external-review/library-audit-2026-12-06/evidence/X136/X162-scale/scale.md](X162-scale/scale.md) (cleverly-tmle `7f92b9e2`,
harness route `external-review/library-audit-2026-12-06/evidence/X136/X162-scale/mediation_route.py`, natural effects, five continuous
mediators, 10 folds).

| X136 chokepoint | measured at 100k x 100 | ladder | reading |
| --- | --- | --- | --- |
| "Mediation holds about twice point TMLE's copies and predicts every row in every fold" (`_mediation_nuisance.py`) | peak above data 1.03 GB (3.6 designs) at L0, 2.02 GB (7.1 designs) at L1 (CatBoost) | n 10k to 300k: 4.6, 3.9, 3.6, 3.6 designs, linear (10.2 kB per row); p 20 to 300: 6.2, 3.6, 3.2 designs | reproduced: about 1.7 times point TMLE's 2.0 to 2.2 designs at L0 (X150's evidence). Under the 3 GB and 8-design lines at R0 and R1, but the 1M x 100 extrapolation is 10.2 GB, over the 8 GB line: audit finding [X162-F2](../../findings/X162-F2.md) (major), owner X136 |
| saved size (`result.save()`) | 184 MB at R0 (L0), 203 MB at R1 (0.65 to 0.71 designs) | 18, 55, 184, 551 MB at 10k, 30k, 100k, 300k | linear in n; under one design, so not a breach; the per-fold models and `views` are in it |
| `n_jobs > 1` copies | not reachable: a mediation fit refuses `n_jobs` and `max_memory_bytes` by name | | N/A for mediation |

Pass line for the X136 mediation fix: the same n ladder's 1M x 100 extrapolation at or under
8 GB, with the R0 and R1 cells rerun.
