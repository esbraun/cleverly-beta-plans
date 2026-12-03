# X139 plan 5.2 performance acceptance (2026-12-03)

Cloud session, 4 vCPU (4 cores reported; a GIL-free numpy check scales 3.1x on 4 threads), 16 GB.
Base cleverly-tmle 628f4134, candidate b2072995 (K5 also with the single-batch dispatch that
follows it). Every BLAS pool pinned to one thread; one fresh subprocess per run; base and
candidate alternate. Times are the fit's own stage (`stages.fit`, or `stages.nuisance` for K3 and
K5); "fit traced peak" is the tracemalloc peak above what the process held when the fit started.
Raw records: `runs-2026-12-03/`; table: `summary.txt` (`summarize.py`); driver: `run_all.sh`,
`perf.py`, `k4.py`.

| cell | acceptance | measured | verdict |
| --- | --- | --- | --- |
| K1 (20,000, 101) | worst paired time ratio >= 10x; traced peak <= half; hazards within the pilot tolerance | worst 34x (median 54x); 57 vs 162 MiB (35%); hazards 8.4e-16 | pass |
| K1 (5,000, 301) | same | worst 104x (median 129x); 42 vs 121 MiB (35%); hazards 1.4e-15 | pass |
| K1 (100,000, 201) | same | worst 111x (base 434-454 s, candidate 2.8-4.0 s); 376 vs 1,054 MiB (36%); hazards 1.4e-15 | pass |
| K1b (300,000, 501), (1,000,000, 101) | completes in 30 min and 14 GB | 26 s and 19 s; fit traced peak 2.5 GiB, RSS 4.0 and 2.8 GiB | pass |
| K2 (100,000, 1) | candidate no slower than 1.2x base | 3.3x faster | pass; base did not converge (the stall fixed in b093ba00), so its hazards sit 2.3e-7 from the converged fit |
| K2 control (1,000, 5) | same, 5 ms floor | 1.5 vs 2.0 ms, both under the floor | pass |
| K3 default library n 2,000 p 50, nuisance stage | >= 3x | worst 25x (161-184 s vs 6.0-6.8 s) | pass |
| K4 measured fit n 20,000 p 100, cross-fit off, two Cox members | admitted at 13 GiB; every phase at or below its prediction | peaks/prediction: nuisance 0.42, initial 0.48, walk 0.68, final 0.89, estimates 0.49; admission at 13 GiB pinned by `test_wide_default_fits_are_not_refused_far_before_their_need` | pass |
| K5 nuisance stage n 10,000 p 50, n_jobs 1 vs 4 | >= 2.5x, identical results | 1.99x, 2.30x, 2.52x (worst 1.99x, median 2.30x); identical results pinned by the n_jobs tests | **short of 2.5x** |
| K6 longitudinal guard vs measured peak | upper bound within 1.5x | 1.02x to 1.23x (`test_the_memory_guard_bounds_the_measured_peak`, covariates 2 and 50) | pass |

## K5

All 30 nuisance jobs (10 folds x two Cox hazards and the treatment selection) run inside the
threaded section (cProfile: 32.8 of 32.9 s). Four threads reach 2.0-2.5x where a GIL-free numpy
workload reaches 3.1x on the same machine, so the remaining loss is work that holds the GIL:
scikit-learn's logistic-regression cross-validation for the treatment model (about 45% of the
serial time) and the many small NumPy calls of the Cox Newton loops at 9,000 rows. Dispatching all
jobs as one batch (no batch barriers) moved the 4-thread time from 13.2-14.6 s to 12.6-13.7 s;
dispatching the treatment jobs first made it worse (13.7-15.6 s), consistent with the treatment
selections contending for the GIL. A process backend would avoid the GIL but copy the data per
worker, which the plan rejected for memory (A4). The phase is already 25x faster single-threaded
(K3); threads add about 2.3x on top. The shortfall is recorded for the implementation review; no
result depends on it.
