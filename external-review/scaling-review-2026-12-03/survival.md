# Survival families at 1e6 x 500

Worker report from the 2026-12-03 wide-feature scaling review (cleverly-tmle main `628f4134`).
Scope: `survival/` (continuous-time engine, `_chunked.py`, `_memory.py`, `cox.py`, `data.py`,
`diagnostics.py`, `result.py`, continuous-time longitudinal), the discrete-time hazard routes
(`LTMLE(survival_model="hazard")`, `SurvivalCTMLE`, `SurvivalDRTMLE`), the survival bootstrap,
X131. Single thread, shared 4-core box, 3.5 GB cap. Labels: measured, source, extrapolated.

## Verdicts

| Family | Verdict at 1e6 x 500 |
| --- | --- |
| `ContinuousSurvivalTMLE` walk (`_chunked.py`, `_targeting.py`) | memory CLEAN PASS (under 3 GiB predicted at 1e6, M about 6e5, p-free); time C-1 (quadratic, about 300-700 CPU-h) |
| Cox hazard learner (`cox.py`), every continuous-time route | C-2 (O(n q^2) per Newton iteration in non-BLAS NumPy) and C-3 (8+ copies of n x q) |
| Continuous survival memory guard (`_memory.py:COX_FIT`) | C-4: stale; refuses fits needing about 100x less than predicted |
| Continuous survival nuisance phase | C-5: 16 Cox fits per fold per cause or censoring, serial |
| `ContinuousLongitudinalTMLE` | BLOCKER C-6: dense (rows x M) node arrays, not chunked; fails near n 4,000 |
| `LTMLE(survival_model="hazard")` | time CLEAN PASS (linear in n, about p^1.4 from the GLM); memory C-7 (about 11 copies) |
| `SurvivalDRTMLE` | as the hazard route; T^2.5 dependence independent of n is minor |
| `SurvivalCTMLE` | BLOCKER C-8: about 2p^2 candidate targeting solves per path, no guard |
| Survival bootstrap | inherits C-1 to C-5 times B (user choice) |
| `continuous_truncation_curve`, refuter replays | one nuisance refit plus 6 walks; minor |
| X131 survival calibration | not on main at `628f4134`; PASS by design per `rows/X131/progress.md`, unverified in code |
| `data.py`, `result.py`, `diagnostics.py`, family modules | CLEAN PASS apart from m-2 |

## X106 C2 status

Memory is fixed for the engine: `peak_bytes` at n 1e6, p 4, M 6e5 gives every phase under 3 GiB,
and the walk does not depend on p. Time is still O(n M): measured J 1, Cox treatment-only, no
cross-fit: 2,000 rows 4.1-5.6 s, 4,000 rows 16.3-23.7 s, 8,000 rows 64-68 s (3.8-4.2x per
doubling; 1.8 us per grid cell resident, 2.4 us not; at 1e6 nothing is resident). The walk is 94%
of the profile. Extrapolated about 300-390 CPU-h at 1e6 (500-670 h if the last horizon nears the
end of follow-up), in line with the C2 design's 200 h.

## Chokepoints

**C-1 walk time is quadratic (major to blocker; memory-safe).** `_chunked.py:run_walk`,
`_trial_rows`; `_targeting.py:evaluate_rows`, `_direction`, `conditional_risk`; `engine.py:2202`,
`engine.py:1461`. O(n G (J+Q)) per pass. `n_jobs=2` gave 1.5x. Fix directions (exact): a fused
compiled kernel (3-10x constant); use the Cox factorisation so plug-ins come from per-unit
scalars on a shared grid (needs derivation because the score integrates over t). A coarser grid is
an analysis change.

**C-2 Cox Newton step O(n q^2) per iteration without BLAS (blocker at 1e6 x 300-500).**
`cox.py:_loglik_parts` (about lines 180-215): Hessian rows as `_tail(rs[:, None, None] *
zs[:, rows, None] * zs[:, None, :], start)`. Measured seconds per Hessian: 5,000 x 21 0.038;
5,000 x 101 0.81; 20,000 x 101 4.3; 3,000 x 301 4.1-5.0 (1.5e-8 s per row x q^2); delayed entry
2.3x. Extrapolated one iteration 1.0-2.4 h (q 501) and 4.2-9.4 h (interactions, q 1001). Default
library (treatment, main, interaction), F 10, 5 inner folds: 320 Cox fits at J 1, roughly
2,700-6,100 CPU-h of Hessian work. At n 2,000 the nuisance phase already dominates the walk at
p 50. Fix (exact, prototyped): Breslow information `A - B` with
`A = Z^T diag(r_i H_i) Z` (H_i a prefix sum of d_e/s0_e) and `B = Zbar^T diag(d) Zbar` over event
rows: two gemms, O(n q) memory. Prototype relative difference about 1e-14; 36x at (2e4, 50), 49x at
(2e4, 100), 140x at (5e4, 200); about 50-100 s per Hessian at 1e6 x 501.

**C-3 Cox memory: 8+ n x q copies (blocker on 16 GB).** `cox.py:_BLOCK_BYTES = 32 MiB` (a block
row is itself n x q once 8nq exceeds the budget), `_design` (interaction hstack, n x 2p), `fit`.
Measured peak 7.8x (main) and 8.8x (interaction) of 8nq. Extrapolated 31 GB (main) and 70 GB
(interaction) at 1e6, plus `data.baseline` 4 GB, `column_stack([A, L])` 4 GB (`engine.py:1394`),
`X[train]` 3.6 GB (`engine.py:1544`), `X[rows]` 2.9 GB (`cox.py:select_hazard`). Fix: the gemm form;
sort once and slice views; one standardised time-sorted design shared across members and inner
folds.

**C-4 continuous survival memory guard stale for wide p (major).** `_memory.py:COX_FIT = 3 * F8`
times `train_size * design_width**2` models three (n, d, d) arrays that no longer exist. Predicts
7.3 TiB at (1e6, 300), 20 TiB at (1e6, 500). Measured: the default fit refuses at n 20,000, p 100
(16.5 GiB predicted) and n 5,000, p 300 (36.5 GiB predicted), while the real Cox fit at 3,000 x 300
peaked about 100x lower. At 1e6 only p up to 12 passes a 13 GiB budget. Fix: model the true working
set (about 8-9 n d plus the block); extend `tests/unit/test_continuous_survival_memory.py` to a
wide-p fixture.

**C-5 nuisance phase is serial; `n_jobs` ignored (4x).** `engine.py:1527-1560`,
`cox.py:select_hazard`; `map_parallel` covers only walk blocks and bootstrap. 10 x 2 x 16 = 320
independent fits at defaults. Fix: thread the `select_hazard` fits with draws taken first so
results do not depend on `n_jobs`.

**C-6 continuous-time longitudinal TMLE keeps dense (rows x M) node arrays (blocker).**
`longitudinal.py:_node_base` (1130-1240: `deaths (J,c,M)`, `exits`, `at_risk`, `events`,
`weight`), `_continuation_input` (1240-1268: `np.repeat(X[rows], U, axis=0)`), `_pass`. Not
covered by the C2 engine. Measured time 0.53 / 1.56 / 5.97 / 24.8 s at n 250 / 500 / 1,000 / 2,000
(exponent 2.0); n 4,000, p 2 raised `ArrayMemoryError` (970 MiB `Xr`) although the guard's formula
allowed the fit. The guard is p-insensitive (18.2 GiB at n 10k for p 4 and p 500). Extrapolated
about 1,700 CPU-h at 1e6 before memory. Fix (exact): port the C2 block pattern; evaluate main-terms
logistic continuations as broadcast (c,) + (U,) vectors instead of the (cU, d) repeat; add a p term
to the guard.

**C-7 discrete-time hazard routes hold about 11 copies of n x p (major, memory).**
`longitudinal/hazard.py:fit_hazards`, `longitudinal/estimator.py:_hazard_block`,
`data.py:history_design`, `estimators/_nuisance.py:fit_on_rows`. Time linear in n (about 40 min
projected at 1e6 x 500, T 5, cheap learners). Fit-phase peak 7.9-8.5x of 8np; about 45 GB with the
data at 1e6 x 500. Overlaps the longitudinal report's C1. Fix: fold views or indices; GLM
aliasing checks (shared with the infrastructure report); release the frame.

**C-8 `SurvivalCTMLE` greedy candidates (blocker for wide p).**
`longitudinal/collaborative.py:greedy_rule` (1069-1118), `_HazardSelector` (about 880-1250). The
loop always pops a move, so each path scores about 2p^2 candidates, each a k-term logistic refit
plus a hazard targeting solve; paths are arms x horizons x (1 + selection folds) plus one;
`_retention_guard = False`. Measured n 400: p 4 / 8 / 16 took 6.3 / 18.8 / 84.1 s. Extrapolated
about 4 years at 1e6 x 500, 4 horizons, 2 arms. Exact fixes are constant-factor (warm starts,
batched candidate Newton, cached designs) plus a memory guard; the p^2 count is the algorithm.

## Minor

- m-1 treatment propensity selection (`engine.py:382-415`): 21 logistic fits per outer fold,
  linear (about 4.6 h at F 10 at 1e6 x 500), serial.
- m-2 Python loops: `_longitudinal_data.py:270-277` (per column per unit `np.ptp`, about 0.3 h at
  1e6 x 500; a `reduceat` form measured about 40x faster); `longitudinal.py:1123` per-visit loop.
- m-3 bootstrap (`engine.py:1075`) copies `baseline[index]` per worker and inherits the stale Cox
  term; truncation curves rerun all nuisance fits; restricted-mean targets use the full grid.
- m-4 resident walk blocks grow to the memory budget by design.

## Checked and fine

Walk memory model; walk time per cell p-free; `HazardSource.add` copies are transient; walk
results independent of `n_jobs`; stratified Nelson-Aalen tables bounded; `data.py` builder;
`result.py` and `diagnostics.py` hold n x Q only; horizons add little (2 to 25 horizons 2.2x).
