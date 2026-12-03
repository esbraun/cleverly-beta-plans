# X139 plan 5.2 performance acceptance (2026-12-03)

Cloud session, 4 vCPU (4 cores reported; a GIL-free numpy check scales 3.1x on 4 threads), 16 GB.
Base cleverly-tmle 628f4134, candidate b2072995; K5 rerun at ed99e875 (single-batch dispatch
and GIL-free Cox internals). Every BLAS pool pinned to one thread; one fresh subprocess per run; base and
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
| K5 nuisance stage n 10,000 p 50, n_jobs 1 vs 4 | >= 2.5x, identical results | at ed99e875: 2.69x, 2.53x, 3.08x (worst 2.53x, median 2.69x); whole fit bitwise identical at n_jobs 1 and 4 (`k5_cox_only.py`) and pinned by the n_jobs tests. At b2072995: worst 1.99x, median 2.30x | pass at ed99e875 |
| K6 longitudinal guard vs measured peak | upper bound within 1.5x | 1.02x to 1.23x (`test_the_memory_guard_bounds_the_measured_peak`, covariates 2 and 50) | pass |

## K5

All 30 nuisance jobs (10 folds x two Cox hazards and the treatment selection) run inside the
threaded section (cProfile: 32.8 of 32.9 s). At b2072995 four threads reached only 2.0-2.5x where
a GIL-free numpy workload reaches 3.1x on the same machine. Implementation review A3 asked for the
Cox-only stage (`k5_cox_only.py`: treatment selection replaced by a constant propensity): it
scaled 1.35-1.64x, so the loss was inside the Cox fits, not the scikit-learn treatment selection.
Two calls held the GIL at 9,000 training rows:

- SciPy's `dsyrk` wrapper copies a C-ordered block to Fortran order while holding the GIL (1.29x
  on 4 threads at 9,000 rows; NumPy's `block.T @ block` runs the same rank-k update in place and
  scales 3.45x at 80,000 rows, about 3x faster serially);
- `np.cumsum(axis=0)` on a 2-D block holds the GIL (1.1-1.2x); 1-D running sums over a
  transposed (q, m) C-contiguous block are bitwise the same sums, 1.7x faster serially and 2.2x on
  4 threads.

ed99e875 makes both changes. Likelihood and gradient stay bitwise identical to b2072995; the
information moves at rounding level (at most 4e-13 absolute on four test designs), so the 5.1
equivalence candidate moves to ed99e875 (base outputs stay valid). Records:
`runs-2026-12-03-ed99e875/` (n_jobs 1: 27.9, 26.8, 29.8 s whole; 4: 10.9, 11.3, 10.6 s). The
Cox-only stage now scales 2.03-2.28x (`k5_cox_only.txt`; at b2072995
`runs-2026-12-03/k5_cox_only_b2072995.txt`).

Earlier attempts, kept for the record: one-batch dispatch (no batch barriers) moved the 4-thread
time from 13.2-14.6 s to 12.6-13.7 s and stays; dispatching the treatment jobs first made it worse
(13.7-15.6 s) and was dropped. A process backend would avoid the GIL but copy the data per worker,
which the plan rejected for memory (A4).
