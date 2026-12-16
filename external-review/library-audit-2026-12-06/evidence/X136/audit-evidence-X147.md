# X136 audit evidence from X147 (study API and data ingestion)

X147 measured the study entry (ingestion through `CausalStudy`) and the default point TMLE through
the study API with the X145 harness on cleverly-tmle `7fec4e78`, 4 cloud cores, about 15 GB.
Data: the harness point law (70% continuous, 20% binary, 10% categorical with 5 to 50 string
levels; 100 covariates expand to 355 design columns). Figures are warm medians of 3 unless marked.
Routes: `external-review/library-audit-2026-12-06/evidence/X147/probes/study_entry_route.py` (`entry`: study, identify, available_methods,
summary, planned_fits, no learner fits; `point_backend`: the default cross-fitted ATE TMLE with
the study built from a native frame).

## Chokepoints in scope

| X136 chokepoint | at 100k x 100 | ladder | verdict |
| --- | --- | --- | --- |
| `check_covariates` copies when nothing is dropped; `_encode_covariates` copies twice | entry peak 0.30 GB above data (1.04 designs) | 1M x 100: 6.10 GB above data (2.14 designs), 26.5 s; 100k x 1000: 2.48 GB (0.88 designs), 21.5 s | reproduced; below the plan's 8 GB at 1M x 100 for ingestion alone, so no audit finding on memory |
| `n_jobs > 1` memmaps designs to `/dev/shm` and adds copies | R0 peak above data 0.58 GB (n_jobs=1), 1.24 GB (2), 1.65 GB (4); `/dev/shm` growth 0.57 GB at 2 and 4 | not run | reproduced (about 1 design in `/dev/shm` plus about 0.35 design per extra worker); not a threshold breach at this size |

## Other measurements (not X136 chokepoints)

- Ingestion time is linear in n (2.1 s, 6.4 s, 26.5 s at 100k, 300k, 1M). cProfile at 1M x 100:
  17.5 s in `_encode_covariates` (object-array sort and one scan per level) and 7.7 s in
  `check_covariates` (per-column `ptp` on a row-major matrix). Filed as
  [X147-F12](../../findings/X147-F12.md) (minor, time);
  a codes-based encoding cut the categorical part from 15.2 s to 2.2 s in a prototype.
- Backends: entry 2.1 s (pandas), 2.0 s (polars), 1.8 s (pyarrow), 2.1 s (pandas with Arrow
  dtypes); R0 fit wall 6.4, 6.2, 6.1, 6.0 s. Input backend adds no cost after ingestion.
- R0 (L0) default point TMLE: wall 6.4 s, learner 0.9 s, overhead 5.5 s (about 2 s of it
  ingestion); n_jobs 2 and 4 cut overhead to 3.9 s and 2.8 s.
- R1 (CatBoost, 1 repeat): wall 130.3 s, learner 124.9 s, overhead 5.3 s, peak 1.52 GB
  (0.64 GB above data). Overhead is 4% of learner time, far below the major threshold.
- `planned_fits` equals counted fits (20 = 20, exact) on every cell, at L0 and L1, at n_jobs 1,
  2 and 4.
- A 1,000-level string covariate is refused at ingestion in 1.1 s with a named `DataError`
  (the 50-level cap), before any learner work.
