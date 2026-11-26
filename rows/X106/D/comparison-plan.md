# X106 part D comparison plan: binned density and dose-response quadrature

Rev 3, 2026-11-25 (cloud thread "Cut dose-response memory"). Rev 3 adopts [design review 2](design-review-2.md)
(2 blockers, 6 majors, 10 minors, 2 nits) and records the implementation on `claude/x106-part-d`;
section 0 lists what changed and supersedes the text below where they differ. Rev 2 adopted every
finding of [design review 1](design-review.md); section 11 maps them. Rev 1 and rev 2 are in git history (plans `claude/project-thread-o48jot`). Plan section: [`../plan.md`](../plan.md)
section 3.4 (D1 to D3 and the lower-priority integration item), under section 2 (modes, evidence,
witnesses, studies) and the [review procedure](../../../external-review/scaling-assessment-2026-11-14/review-procedure.md).

**Prep mode.** Fix-9 rewrites the shared density grid and reading that D builds on, so D is
designed and implemented on a local base and measured only after Fix-9's cleverly-tmle PR merges:

- local base `f733ac21` on cleverly-tmle branch `claude/x106-part-d`: the Fix-9 landing branch
  `fix9/landing` at `a9cd3fbc` (Fix-9 code frozen at `58538bfa`; later commits there change only
  `_support_rows.py` records and study artifacts) merged with main `a5d13ce6`. The one conflict was
  the generated red-cell total, which is left stale on this local base;
- after Fix-9 merges, the branch is rebased onto main and every pilot and acceptance pair runs
  with baseline = that main commit and candidate = the rebased head (plan 2.2). The profile below
  is stage-0 evidence for the design, not a baseline for any claim.

Evidence for this revision: [`evidence/2026-11-25-profile/`](evidence/2026-11-25-profile/)
(`profile_dose.py`, `census_cells.py`, the JSON records, the cProfile listing). Machine: cloud
container, 4 cores, 15 GiB, thread variables at 1, Python 3.13, NumPy 2.5.5 on OpenBLAS.

## 0a. Rev 4: acceptance review dispositions (`acceptance-review.md`, ACCEPT WITH FIXES)

Candidate `claude/x106-part-d` at `00716003` (on main `6e5779da`).

| finding | disposition |
| --- | --- |
| M1 J1 turned into a completion | redone as planned: both arms with main's preflight lifted (`--bypass-preflight`), pilot 5, n 7, wall ratio 0.747, bound 0.790 <= 1.10, PASS. Worker RSS now sampled with psutil (summed 2,759 vs 1,626 MiB); the bogus children field is fixed (HEAD read before imports). |
| M2 vacuous D3 sweep | `_preflight_memory` is now called directly: both counts at the budget pass, both one node above refuse, only one above passes (each way), explicit budget at and one byte above, and the held term `K n 8` checked by difference. The sweep stays as a property check of `node_memory`. |
| M3 sparse guard undercount | `_record_columns` counts the build's record vectors and per-covariate mask (`p + 84` bytes a record beside the CSR arrays); measured build peaks 0.85 to 0.94 of the count. W5 added: peak <= count <= 1.5 peak on three fixtures, a CSR-only mutation that falls below the peak, and a liblinear fit that completes at the count and refuses one byte below. |
| M4 many-cell regression | fixed rather than documented: `_CellRows` rebuilds mask, weights, clever covariate and omega per stage. 600 cells at n 20k: 417.5 MiB vs main 417.2 (was 828 in the review's setup); 3 x 4: 63 vs 196; 40 x 4: 148 vs 247; digests equal (`evidence/2026-11-25-fixes/`). `_CELL_ARRAYS` comment corrected (measured 3.9, counted 8). M1 rerun on the fix: ratio 21.93, PASS. |
| M5 missing witnesses | added: per-fold node predictions against the separately predicted observed outcome at rows whose dose is a node (cross-fitted, `n_jobs=2`, in sample, logistic), with position and fold-swap mutations; W9 observer test (bitwise per rule and cell in report order); per-stratum support minimum with a rare stratum hitting the all/mixed/none tile branches, and without strata. |
| M6 W10 not tight | W10 forces 256 KiB tiles, and a mutation that gathers the whole `(n, K)` matrix during the node pass pushes the measured peak above the count (198 vs 152 MB). |
| m1 docs | dose-response.md names 4 GiB, `max_memory_bytes=` and the refusal table; the refusal row describes `node_memory`'s three-way max with the margin. |
| m2, m4, m5 | README notes; `size.py` prints `REVISE(>30)`; records carry `clean`. |
| m3 | the review's cross-arm band and pair-support match stands; stated in the README. |
| m6, m7 | superseded by the J2d recalibration inside part D (coordinator relaying Eric's standing rule, 11-25): the binned continuous families are refitted on the candidate (`evidence/2026-11-25-j2d-recal/`), and the over-count text goes with it. |
| m8 | "today's count" renamed "the untiled count"; one-level assumption now raises. |
| m9 | `sphinx-build -W --keep-going` passed locally on the fixed branch. |
| re-review N1 (few bins: sparse count above dense) | the sparse route also needs its count below the dense table's (`_sparse_route` takes `n_hazards`); route-table test covers few bins; the bitwise liblinear test asserts its fixture takes the sparse route (40 bins). Commit after `00716003`. |
| re-review N2 | README says "unchanged in kind"; no rerun (margins wide, M1 rechecked). |

## 0. Rev 3: changes after design review 2 and implementation

Implementation: cleverly-tmle `claude/x106-part-d` at `3363cf41` (on the local base `f733ac21`).
Commits: D1a in-place table, column-wise covariate fill; D2a one-row constant counterfactual and
one-row pickling; D2b/D2c per-fold `NodePredictions` and the tiled node pass; tail-tile fix; D3
`node_memory` and `max_memory_bytes`; D1b liblinear CSR route; the refusal-table row.

| finding (review 2) | disposition |
| --- | --- |
| B1: newton-cholesky splits from dense when unpenalized (bin index collinear with the indicators) | adopted. The automatic sparse route is exact-type `LogisticRegression(solver="liblinear")` only, and the `bin_design="sparse"` declaration is dropped (it would also change the ratio route, `_ratio_route.py`). Bitwise density on both designs for default, `C=1e10`, `l1` and `dual` (W4, `test_density_long_design.py`). No studies use liblinear densities, so the census and replay for D1b are dropped. T1 is dropped, C1s and M4 move to liblinear, and M4 reads RSS (M5 of review 2). |
| B2: D3's `S` omitted the stacked prediction design and fold training | adopted. `node_memory` = held `K n 8` + 1.25 x max(outcome stage: `_STACKED_ROWS 8 (3w+2)` + `2 n 8 (w+1)`, plus per worker `2 K n_f 8` + the same at `n_jobs > 1`; tile `20 K_rule 8 max(height, 127)` + cells `8 n 8 C`; band `2 r n 8 + 2 n 8 C` + cells). Measured tracemalloc peaks from the outcome fit's start to the band's end were 0.73 to 0.94 of the prediction over 8 configurations (n 2k to 100k, fixed and growing bins, 3 to 200 pairs, strata, linear and logistic outcome learners); W10 asserts measured <= predicted <= 1.5 measured on two of them. Worker memory at `n_jobs > 1` is outside tracemalloc and stays J1's descriptive RSS. |
| M1: W7's reference shared the candidate's path | partly adopted: the unit witness compares against `target_pair` on whole matrices plus deliberate row mix-up, refusal-order and `n mod 64 = 1` witnesses; the end-to-end check fit 4 configurations (strata, weights, in-sample, binomial/gaussian, 64-row tiles) on base `f733ac21` and candidate in separate processes at one thread: every psi, SE, influence-curve byte, support row, score and quadrature shift equal. Before acceptance: a test-only copy of base `_target` as the in-process reference. |
| M2: cell M1's section undefined | the section is `_target` entry to band exit (both rules and the band), measured above its start; the candidate measured 63 MiB (`_target`) and 54 MiB (band) at 100k fixed 10 against 1,476 MiB for the base refined `_target` alone. Threshold stays at least 5x. |
| M3: C2 sits near 4 GiB | `node_memory` predicts 3.93 GiB for 1m fixed 10 (width 5, 3 pairs), so it passes the default by 0.07 GiB. Declared fallback now: if C2 is refused at the default, it runs with `max_memory_bytes=6 * 1024**3` and the R2 row reads "passes with an explicit budget". |
| M4: W7b vacuous on one core | adopted: W7b forces `threadpool_limits(4)`. |
| M5: tracemalloc misses liblinear's copy | adopted: M4 and the J2d re-measure read RSS. Measured: 30k growing density fit, liblinear, dense 1,464 MiB RSS 27.7 s, sparse 592 MiB 18.9 s. |
| M6: T1 unprofiled | T1 dropped (B1). |
| tail tile (implementation) | a one-row final tile goes to a dot product and moved one influence-curve entry by 1 ulp at `n mod 64 = 1`. The final tile now holds the last `64 + n mod 64` rows in order (every row when fewer); witness at n = 1,025. |
| 200-pair tile (implementation) | holding every pair's clever covariate per tile cost 1.3 GB at 200 pairs; the pass now holds one pair's at a time (158 MB). |
| R2 300k growing row | 75.1 GiB today; `node_memory` 10.9 GiB, refused at the default. Updated rows: 100k growing 2.64 GiB (passes), 300k fixed 10 1.23 GiB (passes), 1m fixed 10 3.93 GiB (passes, M3), 300k growing 10.9 (refused), 1m growing 62.9 (refused). |
| C1 memory cap | C1 runs under `prlimit --as` at 14 GiB so a dense-table OOM is a recorded failure, not a killed container. |
| gemv unit witness on CI's kernel | added before acceptance: `n mod 64` in {1, 63}, odd K, permuted tiles; the bitwise contract is stated for OpenBLAS, MKL and Accelerate under the `1e-12` clause. |
| locator line 76, `.venv` symlink | the stage-0 locator now says the base scatters fold slabs into per-node arrays; the symlink was removed from the branch history before the first push. |
| D1a fill speed (1.3 to 1.7x slower build) | kept: the build is a small share of the density fit (the 100k fixed 10 density fit went from 28.3 s to 31.4 s with lbfgs, within noise of the learner); T2 bounds the whole fit. |

J2d re-measure (done, `evidence/2026-11-25-impl/j2d.py`): with a liblinear treatment learner the
binned family reads 7.62 at 200 bins and 13.99 at 320 on an LTMLE cell (lbfgs 3.52 at 200), above
the stated 3.5. A calibrated `_sparse` family would need the J2d calibration rerun on its own
cells; since no refusal moves (the prediction is the dense one) the guard keeps the binned family
and its refusal and the reference now say "more with n_jobs > 1 or a liblinear treatment learner"
with the measured readings. A `_sparse` family stays a follow-up for the acceptance review to
weigh. Done since: the in-process reference writes the clever covariates out independently, the CI
gemv witness (`n mod 64 = 1`, odd K, permuted folds) and W7b at four threads are in
`tests/unit/test_dose_response_tiles.py`. Still open: the `nox -s docs` build.

Candidate stage-0 profile at 100k fixed 10 (one thread, lbfgs): whole fit 46 s and 755 MiB peak
RSS (base 48.7 s and 2.37 GiB); `_target` peak 63 MiB above its start.

## 1. Entry points, configurations, baseline, bottleneck

Public entry point: `DoseResponseTMLE(curve, ...).fit(...)` (`estimators/dose_response.py:886`),
and through it the shared binned density `fit_conditional_density` (`learners/density.py:1878`)
that every binned-density route uses (point MTP, `HazardMTP`, the longitudinal MTP density route).

Requests (the assessment's, `longitudinal/probe.py` cases `dose` and `dose_fixed`): 4 normal
covariates, Gaussian dose, binary outcome, `DoseResponse.spanning((1, 4), 3, fractions=(0.25,))`
(3 pairs), 3 folds, outcome `GLM(family="binomial")`, hazard learner bare
`LogisticRegression(max_iter=1000)` (lbfgs), default 10,000 band draws; growing bins
(`max(20, ceil(2 n^(1/3)))` core bins) or `density_bins=10`.

### 1.1 Stage profile at the local base

Fix-9's refined grid has more bins than the core count and the dose-response rule breaks at every
edge and centre, so node counts doubled against the assessment's revision:

| n | core bins | bins (refined) | nodes (coarse + fine) | dense hazard table, all rows | held node predictions `K n 8` |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10k | 44 | 72 | 1,680 | 0.21 GiB | 0.13 GiB |
| 100k | 10 | 26 | 480 | 0.30 GiB | 0.36 GiB |
| 100k | 93 | 168 | 3,408 | 10.87 GiB | 2.54 GiB |
| 300k | 10 | 28 | 480 | 1.04 GiB | 1.07 GiB |
| 300k | 134 | 249 | 4,800 | 70.96 GiB | 10.73 GiB |
| 1m | 10 | 30 | 480 | 3.93 GiB | 3.58 GiB |
| 1m | 200 | 378 | 7,152 | 536.5 GiB | 53.3 GiB |

Measured (one run each, `profile_dose.py`; traced = tracemalloc peak above the stage's start):

| request | outcome | fit | peak RSS | density fit | outcome at all nodes | coarse `_target` | refined `_target` | band |
| --- | --- | ---: | ---: | --- | --- | --- | --- | --- |
| 10k growing | ok | 12.7 s | 1.18 GiB | 5.7 s, 294 MiB | 1.6 s, 258 MiB (128 held) | 1.6 s, 257 MiB | 3.2 s, 514 MiB | 0.35 s |
| 100k fixed 10 | ok | 48.7 s | 2.37 GiB | 28.3 s, 457 MiB | 4.5 s, 739 MiB (367 held) | 3.9 s, 743 MiB | 7.9 s, 1,476 MiB | 3.7 s |
| 300k fixed 10, preflight bypassed | ok | 170 s | 6.80 GiB | 95.9 s | 14.0 s | 14.3 s | 33.7 s | 12.0 s |
| 100k growing | refused by the preflight (3,408 nodes, 17.8 GiB predicted against 4 GiB); with the preflight bypassed, killed for memory inside the density fit on the 15 GiB machine | | | | | | | |
| 1m fixed 10 | refused by the preflight (480 nodes, 25.0 GiB); not run bypassed: the refined `_target` alone would need about 6 x 2.4 GiB | | | | | | | |

Locators at the local base:

- **The binned density's long design** (D1). `_long_expansion` (`learners/density.py:1451-1470`)
  builds `covariates[rows]`, the bin index, a dense float64 indicator block `(records, K - 2)`
  (`_bin_block`, `:1427-1448`) and then a `column_stack` copy of all three, so the transient is
  about twice the table. At 100k growing a fold's table is 7.25 GiB, so the build needs about
  14.5 GiB; the density guard (`_refuse_unaffordable`, `:212-297`) counts the table once over all
  rows (10.87 GiB) against `available_memory()` (about 15 GiB here), passes, and the fit is killed.
  At 100k fixed 10 the lbfgs fit on the dense table is 25 of 51 s (cProfile:
  `_linear_loss.loss_gradient` and `weight_intercept_raw`, 388 evaluations over 3 folds).
- **The node predictions** (D2). `fit_nuisances(dose_nodes=...)` builds one `RowDesign` per node
  whose treatment block is a full `(n, 1)` array (`causal_data.py:1442-1445`, `np.full`), so the
  parent holds `K n 8` bytes of constant columns, shipped to every worker when `n_jobs > 1`.
  `cross_fit_companion(stack_predictions=True)` (`_nuisance.py:1233-1251`) predicts chunks of
  `_STACKED_ROWS // fold size` nodes per call; the fold slabs all return at once and are scattered
  into per-node `(n,)` arrays (`out[name][test] = values`), so the outcome stage peaks near `2 K n 8`.
- **The targeting** (D2). Each `_target` call (`dose_response.py:1160-1271`) runs once per rule
  (coarse, then refined) and builds `q_nodes` by `column_stack` of the held predictions (a copy),
  `g_nodes` by `K` calls of `density_at` over all rows, and per pair `h_nodes`; `target_pair`
  (`src/cleverly/dose_response.py:516-612`, the public module) adds the clipped, logit and expit temporaries of
  `_fluctuate(q_nodes, h_nodes, ...)`. Measured: refined `_target` 514 MiB at 10k and 1,476 MiB at
  100k fixed 10, about `6 K_rule n 8`, on top of the held `K n 8`. The fluctuation's Newton loop
  reads only the observed dose (`q_obs`, `h_obs`), so `epsilon` is the same for both rules and the
  nodes enter only in the final plug-in `targeted_nodes @ pair_weights` (`:613-616`).
- **The preflight** (D3). `_preflight_memory` (`dose_response.py:1147-1158`) predicts
  `K n 8 (p + 3) (1 + n_jobs if n_jobs > 1)` against the fixed `NODE_MEMORY_BUDGET` of 4 GiB and
  raises `DataError` with a message that names the bytes in "GB" (computed in GiB) and no budget.
  It counts no density or targeting buffer.
- **Threads.** `_target` runs outside `thread_limit()` (only `learners/_fitting.py:281-372` and
  `longitudinal/policy_variance.py:394` limit threads), so its `gemv` uses OpenBLAS's default pool
  (4 threads here); the registered studies run with every thread variable at 1.

### 1.2 Registered cells (census at the preflight, replicate 0, `census_cells.py`)

| cell | n | bins | nodes | pairs | preflight today | share of 4 GiB | dense hazard table |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dose-response / binary | 4,000 | 49 | 2,088 | 15 | 382 MiB | 0.093 | 40 MiB |
| dose-response / strata | 8,000 | 66 | 2,208 | 3 x 2 strata | 943 MiB | 0.230 | 141 MiB |
| dose-response / gaussian | 4,000 | 48 | 1,848 | 5 | 338 MiB | 0.083 | 37 MiB |
| dose-response / tail | 1,000 | 27 | 1,152 | 1 | 53 MiB | 0.013 | 3 MiB |
| properties / calibration, the three robustness cells | 4,000 | 49 | 1,776 | 1 | 325 MiB | 0.079 | 40 MiB |
| properties / band | 4,000 | 49 | 2,088 | 15 | 382 MiB | 0.093 | 40 MiB |
| dose-response-npcausal / primary | 4,000 | 49 | 2,544 | 6 | 466 MiB | 0.114 | 38 MiB |
| dose-response-npcausal / pilot curve | 4,000 | 49 | 2,616 | 12 | 479 MiB | 0.117 | 38 MiB |

Every cell fits with `n_jobs=1` inside the estimator (the drivers parallelize replicates,
`STUDY_JOBS = 2`). Their hazard learner is `Pipeline(HazardDesign, StandardScaler, LogisticRegression(C=100))`,
which D1b does not touch (section 2.1).

## 2. Proposed change and what stays expensive

### 2.1 D1: the binned density's training design (E per learner)

**D1a, single materialization (E, bitwise).** `_long_expansion` preallocates the
`(records, p + width)` design once and fills it column by column: each covariate column
(`design[:, j] = covariates[rows, j]`, a one-column temporary), the bin index, and each indicator
column (`np.equal(index, b, out=..., casting="unsafe")`), so the build peaks at one table plus the
integer vectors `rows` and `index` and one column. Values, column order, dtype and C order are
identical, so every learner sees the same bytes. The density guard keeps its formula (it already
counts one table). Learners that copy their input (a `StandardScaler` pipeline holds a scaled copy,
1.14 tables, review finding 7) keep that copy; D1a removes only the build's second table.

**D1b, sparse design for learners that accept it (E per learner).** The indicator block is one
nonzero per record at most, so a CSR design holds about `records (p + 2)` nonzeros instead of
`records (p + K - 1)` dense floats: 8.0x smaller at 10k growing, 12.1x at 30k growing
(`probe_sparse.py`, `probe-sparse.txt`). The fit builds the CSR design directly (no dense
intermediate) when, and only when,

- `type(learner) is sklearn.linear_model.LogisticRegression` (exact type: `LogisticRegressionCV`
  and user subclasses are excluded), `bin_design` is unset, and `solver` is `"liblinear"` or
  `"newton-cholesky"`; or
- the learner's class declares `bin_design = "sparse"` (new declaration beside `"index"`; it
  promises that `fit` takes a SciPy CSR matrix and that the learner owns the numerical
  consequences).

Every other learner (lbfgs, newton-cg, sag and saga logistic regressions, pipelines, the default
Super Learner library, the studies' `HazardDesign` pipeline, `bin_design="index"` learners) keeps
today's dense or index route byte for byte. Prediction (`_hazard_matrix`) stays dense on every
route. A declaration on an sklearn instance does not survive `clone`, so `"sparse"` is a class
attribute of a custom learner; for sklearn's own model the route is the solver choice.

Per-solver contract (review finding 2 measured the cross-fitted density, 3 folds, growing bins):

| solver | auto route | measured max relative density change, cross-fitted | contract |
| --- | --- | --- | --- |
| liblinear | yes | 0 (n 3k and 10k) | bitwise |
| newton-cholesky | yes | 2.8e-14 (3k), 7.05e-13 (10k) | `1e-12` relative density; decisions per the δ contract below; replay |
| lbfgs | no | 1.9e-1 (3k), 9.3e-4 (10k); warning counts differ | declaration only |
| newton-cg, sag, saga | no | 3.1e-4, 5.6e1, 1.3e2 | declaration only |

Before implementation closes, the probe is re-run cross-fitted, weighted and unweighted, with
`max_iter` 100 and 1000, at 5 seeds and n in {3k, 10k, 30k}, recording ConvergenceWarning parity;
a solver that misses `1e-12` or warning parity on any of them leaves the auto list (the declared
fallback; no study is regenerated for D1b).

**δ contract (plan 2.1 M1 (b)) for newton-cholesky.** The binned-density floats feed these exact
comparisons: the dose-response Kish floor (`dose_response.py:1238`), the quadrature-shift tolerance
(`:1093-1098`), the zero-density refusals, MTP ratio trimming and caps, and tuned-cap selection by
minimum risk. Contract: decision-equivalent except where the compared quantity lies within
`δ = 1e-9` relative of its threshold. W4b counts, on its fixtures, the decisions within δ (expected
zero) and asserts every decision outside δ agrees; the replay (section 7) does the same on committed
keys.

**Guards.** `_table_size`, `hazard_design_bytes`, `_table_at`, `_refuse_unaffordable` and
`preflight_conditional_densities` count the CSR bytes on the sparse route (data, indices with their
actual dtype, int64 once `nnz >= 2^31`, and indptr) and the dense table elsewhere, so the advice
("pass density_bins=k") stays true on each route. liblinear refuses int64-indexed sparse input
(`accept_large_sparse=False`), so a request whose `nnz` reaches `2^31` stays on the dense route
for liblinear (W3).

**The longitudinal guard (J2d).** Its binned families were calibrated on bare lbfgs
`LogisticRegression` fits, which stay dense, so their calibration is untouched. For the auto-routed
solvers the guard still predicts the dense family. Before implementation closes, the J2d small
cells are re-measured with liblinear and newton-cholesky on the sparse route; if the documented
over-prediction factor (3.5, `tests/unit/test_longitudinal_memory_guard.py:83`,
`docs/technical-reference/scope-and-refusals.md:722`) is exceeded, the guard gets a `_sparse`
density-route family (beside `_index`) whose table term is the CSR byte count, with its own measured
cells, rather than a larger stated factor. The refusal set for those requests does not move either
way (the prediction does not grow).

**What stays expensive.** Records still grow as `n K / 2`, so the CSR design grows as `n^(4/3)` at
the default bins (3.2 GiB at 300k growing, 15.8 GiB at 1m growing). Prediction still builds `K - 1`
dense per-bin designs per fold (time, not held memory). The assessment's lbfgs learner and the
default library stay dense: D1b cannot route them without a change beyond `1e-12` or a different
learner (plan 1.2).

### 2.2 D2: tiled quadrature (E: bitwise with one BLAS thread)

**Contract (review finding 1).** D2 is bitwise against the baseline when BLAS runs one thread,
which is the registered studies' setting and the witnesses' (they run inside `thread_limit(1)`).
With a multithreaded BLAS the baseline's own plug-in depends on the thread count (OpenBLAS splits
a large `gemv` across threads), and D2's plug-in is within `1e-12` relative of it; the
quadrature-shift warning is then decision-equivalent except within `δ = 1e-9` relative of
`QUADRATURE_TOLERANCE`, counted by W7b.

- **D2a, constant node designs.** For one value for everybody, `counterfactual_rows` encodes the
  treatment block on one row (the same checks, the same encoding path, `atom_block` included) and
  broadcasts that row to `n` rows read-only. `RowDesign.rows(index)` returns the same values and
  memory order (fancy indexing of a broadcast view allocates a fresh contiguous array; `rows(None)`
  materializes the block in C order before stacking, matching the full design's layout).
  `RowDesign.__reduce__` ships the one row and `n` for a broadcast block, so a worker receives
  `O(width)` bytes per design (review finding 4). This applies to every scalar counterfactual value
  (arms, doses, the continuous MSM's dose values), all bitwise.
- **D2b, node predictions kept per fold.** In stacked mode, each fold worker writes its chunks of
  node predictions (same chunks, same calls) into one C-ordered `(n_f, K)` matrix for its test
  rows, and returns that matrix with the observed predictions. The parent keeps the fold matrices as
  the storage (no scatter into `(n,)` arrays, no `(n, K)` assembly), in a private `NodePredictions`
  record on `NuisanceEstimates` (fold test rows, fold matrices, node order); the dose path's
  `InitialFit.arms` is empty. The outcome stage then holds `K n 8` plus, at `n_jobs = 1`, one chunk
  (`_STACKED_ROWS` values) and, at `n_jobs > 1`, one fold slab in transfer (joblib's result
  pickling) per worker (review finding 3). Values bitwise: every prediction call is unchanged.
- **D2c, observed quantities once, row tiles for the nodes.** `epsilon` is solved once per cell
  from the observed dose (the Newton loop never reads a node), and `q_obs`, `g_obs`, `h_obs` and
  the weights are computed once for both rules. A cell whose observed check fails is not solved (no
  division by a zero density, review finding 14). The node pass streams the rows in fold order and
  cuts tiles of `64 j` rows (`j` from the working-set target below), with the last `n mod 64`
  global rows held out into one final tile. Per tile and rule it gathers the `(rows, K_rule)` block
  from the fold matrices into a fresh C-ordered array, reads the density at the nodes for those rows
  from the full density's cached knots (`_Knots.take` with the tile's row indices; no `subset()`,
  so no knot recomputation, review finding 10), forms each cell's clever covariate, the fluctuated
  block and the per-row plug-in `block @ pair_weights`, writes the plug-ins at the tile's global
  rows, and reduces the support minimum. Kish sizes, loaded rows and largest covariates read the
  observed arrays whole, as today.
  **Bitwise argument (one thread).** Elementwise steps read the same inputs. The plug-in is one
  `gemv` per row block; a row's value depends only on whether the kernel treats it in a group or in
  the matrix's tail. Tiles of 64-row multiples put every row in a group, and the final tile holds
  exactly the global tail rows in its own tail, for any group size dividing 64 (probe:
  `probe_gemv_tiles.py`, 252 of 252 bitwise at one thread; the review confirmed 0 of 75 across five
  OpenBLAS core types at one thread). W7 checks it against an in-process untiled reference.
  **Working set.** The tile height is set so the tile's whole working set (gathered prediction
  block, the density reading's temporaries in `_Knots.take`, about ten `rows x K` arrays, the
  clever covariate and the fluctuation temporaries) stays under 64 MiB, at least 64 rows; the
  factor is measured in implementation and written next to the constant.
  **Refusals in today's order.** Today's cells are stratum-major (`dose_response.py:1192-1196`):
  for each stratum, for each pair, zero density at an observed dose, then at a used node, then a
  non-converged fluctuation; coarse rule first, then refined. D2c records each failure and raises
  the first in that order with the same message (W8, strata case included).
  **Test seams.** Both study helpers that patch `target_pair`
  (`tests/studies/dose_response.py:fit_with_initials`, `tests/studies/dose_response_npcausal.py:305-338`)
  move to a private observer the node pass calls with each cell's untargeted plug-in (same tiles,
  same `gemv`); the unit mutations in `tests/unit/test_dose_response.py:652-700`
  (`drop_inverse_density`, `untargeted_nodes`, forced unsolved fluctuation) are ported to the node
  pass and must still fail; `_exact_target`'s direct call (`:620`) keeps a seam on the new targeting
  function (review finding 9).

**What stays expensive.** The held predictions `K n 8` remain (2.54 GiB at 100k growing,
3.58 GiB at 1m fixed 10, 10.7 GiB at 300k growing). Predicting nodes on demand from retained fold
models is out of D (accepted in review 1). Work is unchanged: every node is still predicted on
every row once and read by every cell.

### 2.3 D3: the node guard (G), with D2

D3 keeps the fixed 4 GiB `NODE_MEMORY_BUDGET`, the `DataError` and the message's advice (plan 2.1
R2), makes the message name the predicted bytes in GiB, the budget and the override, and adds
`max_memory_bytes: int | None = None` to `DoseResponseTMLE` (validated by
`utils.memory.check_max_memory_bytes`).

**Prediction.** The guarded section is the outcome fit's start to the band's end. The held density
and its knots, and the fold models, are allocated before or outside it and are named as outside;
the density fit has its own guard, and learners' training memory is not predictable. Inside:

`new = K n 8 (fold matrices) + S (n_jobs = 1: one chunk of _STACKED_ROWS x 8 bytes; n_jobs > 1: one fold slab K n_f 8 per worker) + T (the tile working set, at most the 64 MiB target) + n 8 c_P (P S_strata) (per-cell observed arrays, plug-ins for both rules and the two influence curves) + B_band`,

with `c_P` and the band term measured on the candidate and written in the docstring, and a declared
over-prediction factor `k = 1.5` (predicted at least the tracemalloc peak of the section, at most k
times it). Worker terms at `n_jobs > 1` are declared separately and covered by J1's descriptive
worker RSS (review finding 11).

**Refusal rule (review finding 8).** With `max_memory_bytes=None`, the fit refuses only when both
`new` and today's prediction `old = K n 8 (p + 3)(1 + n_jobs [n_jobs > 1])` exceed 4 GiB, so no
request that passes today's preflight is refused. With an explicit `max_memory_bytes`, it refuses
when `new` exceeds that budget. The sweep test asserts the default rule over n in {500 ... 1m},
bins, support widths, `nodes_per_piece` 2 and 8, pairs up to 200 and strata up to 256: no
configuration with `old <= 4 GiB` refuses.

**R2 list (requests whose outcome changes at the default budget).** Only requests refused today
can change, and only toward completion:

| request | today | after D: `new` | default rule | completes on the 15 GiB machine? |
| --- | --- | --- | --- | --- |
| 100k growing (3,408 nodes) | refused, 17.8 GiB | about 2.6 GiB | passes | measured in C1 (lbfgs, D1a only: dense table 7.25 GiB per fold) |
| 300k fixed 10 (480 nodes) | refused, 7.5 GiB | about 1.2 GiB | passes | baseline completed bypassed at 6.80 GiB; measured in C3 |
| 1m fixed 10 (480 nodes) | refused, 25.0 GiB | about 3.7 GiB | passes | measured in C2 |
| 300k growing (4,800 nodes) | refused, 52 GiB | about 10.8 GiB | refused | not claimed |
| 1m growing | refused | about 53.5 GiB | refused | not claimed |

(`new` here is `K n 8` plus a chunk, a 64 MiB tile and the per-cell term at 3 pairs; the
implementation recomputes it from the measured constants and updates this table before
acceptance.) Every registered cell is below 0.25 of the budget today (section 1.2) and passes
under either rule.

### 2.4 Lower-priority: density integration and drift smoothing

Profiled after D2 at 100k fixed 10 on the candidate (cProfile, unprofiled re-time). Stage-0
pointers: `ConditionalDensity.integrated()` (diagnostic, once per fit) 2.86 s of 51 s;
`_Knots.take` 4.2 s over 489 `density_at` calls. A fix is planned under E only if one item is at
least 5% of the post-D2 fit and is a repeated allocation, in its own plan revision. Drift
smoothing is not on the dose path; J3a (cleverly-tmle #715) already shares the survival drift's bin
index and bandwidth scan, so D records it as covered and does not profile it again.

## 3. Mode

D1a E bitwise; D1b E per learner (liblinear bitwise; newton-cholesky `1e-12` with the δ contract
and replay; other solvers declaration-only); D2a, D2b E bitwise; D2c E bitwise with one BLAS thread,
`1e-12` otherwise; D3 G; section 2.4 information only.

## 4. Library alternatives

SciPy CSR and scikit-learn's own sparse support for `LogisticRegression` (D1b); NumPy broadcast
views and BLAS `gemv` (D1a, D2). No new dependency, no native code. A matrix-free logistic hazard
solver would be a new estimator path (not equivalent to the declared learner) and is out of scope.

## 5. Witnesses and CI guards (fast tier)

Every bitwise witness runs inside `thread_limit(1)` and compares against an in-process reference,
never stored arrays.

- W1 (D1a): the in-place design equals `np.column_stack` of the blocks bitwise (values, dtype, C
  order) on dense and index routes, with `K` in {3, 4, 30}, empty bins and a one-row input.
- W2 (D1a): a `tracemalloc` bound on `_long_expansion` below 1.3 tables on a fixture with `K`
  large relative to `p` (p = 4, K = 60); a second fixture at p = 4, K = 10 asserts below 1.6 tables
  (the integer vectors weigh more against a narrow table).
- W3 (D1b routes): the route table is pinned: liblinear and newton-cholesky `LogisticRegression`
  get `scipy.sparse.csr_matrix` whose dense form equals the dense design bitwise; lbfgs, newton-cg,
  sag, saga, `LogisticRegressionCV`, a `LogisticRegression` subclass, a pipeline, the default
  library and an index learner get the dense or index design; a class with `bin_design="sparse"`
  gets CSR; liblinear at `nnz >= 2^31` (simulated through the threshold constant) stays dense.
- W4 (D1b values): liblinear densities bitwise between the routes; newton-cholesky within `1e-12`
  relative and warning parity, cross-fitted and weighted; a mutation control (dropping the indicator
  nonzeros) fails it. W4b counts decisions within δ on dose-response and MTP fixtures (Kish floor,
  quadrature shift, trimming, cap selection) and asserts agreement outside δ.
- W5 (D1b guards): the density guard's bytes on the sparse route are at least the tracemalloc peak
  of the CSR build and at most 1.5 times it; refusal one byte below and completion one byte above;
  a mutation that drops the indptr term fails "predicted >= measured".
- W6 (D2a): `RowDesign.rows` of a broadcast block equals today's bitwise (existing
  `test_counterfactual_row_designs.py` cases plus a constant dose with atoms); the block is
  read-only with stride 0; the pickled size of a dose fit's node designs is `O(K width)`; the
  continuous MSM path takes the same route.
- W7 (D2): a dose-response fit equals an in-process run of the untiled path (tile height = n)
  bitwise (estimates, influence curves, band, pair support, quadrature shift, warnings) on binary and
  Gaussian outcomes, strata, weights, clusters, in-sample and cross-fitted, `n_jobs` 1 and 2, `n`
  not a multiple of 64, with the tile height forced to 64; and equals the local-base fit bitwise on
  a small fixture (one thread). Mutations that skip one tile's plug-in, drop the global tail tile,
  or read the coarse block for the refined rule must fail. W7b (multithreaded): at the default
  thread pool the fit is within `1e-12` relative of the one-thread fit and the quadrature-shift
  decisions within δ are counted.
- W8 (D2c): each refusal (zero density at an observed dose, at a node, a non-converged fluctuation;
  first failure in a later cell while an earlier cell also fails; strata) raises the same error
  class and message as the local base, and no RuntimeWarning is raised.
- W9 (D2c): both study helpers' untargeted plug-ins through the observer equal today's
  `target_pair` observer values bitwise on `dose_response` and `dose_response_npcausal` fixtures;
  the three ported unit mutations still fail; `_exact_target` passes through its seam.
- W10 (D3, plan M3): predicted bytes at least the tracemalloc peak of the guarded section and at
  most 1.5 times it at three small configurations with the tile height forced to 64; refusal with
  `max_memory_bytes` one byte below the prediction, completion one byte above; the default rule
  (both predictions over 4 GiB) with a request where only `new` exceeds and one where only `old`
  exceeds; a mutation that drops the held predictions term fails "predicted >= measured"; the
  sweep of section 2.3.
- CI guard (D2): a `tracemalloc` peak of the post-nuisance section below
  `K n 8 + c T_64` with the tile height forced to 64 rows (today about `7 K n 8`).

## 6. Benchmark (after Fix-9 merges; cloud 4-core, thread variables 1, plan 2.2 harness)

Baseline main after Fix-9, candidate the rebased branch, each in its own worktree with
`PYTHONPATH=<arm>/src`, `cleverly.__file__` and HEAD recorded, sentinel read back
(`DoseResponseTMLE` has `max_memory_bytes` only on the candidate). Pilot 5 alternating pairs per
claim cell to size `n` by plan 2.2 (REVISE above 30 pairs). Each claim credits one component.

| cell | request | component | claim | threshold (fixed now) |
| --- | --- | --- | --- | --- |
| M1 | 100k fixed 10, assessment learner (lbfgs), post-nuisance section | D2 | tracemalloc peak above section start | at least 5x lower |
| M2 | 100k fixed 10, assessment learner (lbfgs), whole fit | D1a + D2 | peak RSS | at least 1.5x lower, lower bound |
| M3 | 30k growing, density fit, bare lbfgs `LogisticRegression` (dense route) | D1a | tracemalloc peak of the density fit | at least 1.5x lower (expected about 2.04 to 1.1 tables) |
| M4 | 30k growing, density fit, liblinear, candidate sparse against candidate dense (route forced) | D1b | peak RSS of the density fit (separate processes) | at least 2x lower |
| M5 | 30k growing, density fit, `Pipeline(StandardScaler, LogisticRegression)` | D1a | tracemalloc peak | not worse: ratio upper bound at most 1.02 |
| T2 | 100k fixed 10, assessment learner (lbfgs), whole fit | D1a + D2 | wall time | not worse: upper bound at most 1.05 |
| S1 | 10k growing, whole fit, the studies' `HazardDesign` pipeline | all | plan 2.2 small-data nonregression | wall 1.10 (0.05 s floor), incremental RSS 1.05 (20 MiB floor) |
| C1 | 100k growing, assessment learner (lbfgs) | D1a + D2 + D3 | completes at the default budget | completion, peak RSS and wall recorded |
| C1s | 100k growing, liblinear hazard learner | D1b + D2 + D3 | completes at the default budget | completion, peak RSS and wall recorded |
| C2 | 1m fixed 10, assessment learner | D2 + D3 | completes at the default budget | completion, peak RSS and wall recorded |
| C3 | 300k fixed 10, assessment learner | D2 + D3 | completes at the default budget | completion; baseline refused, bypassed run recorded above |
| J1 | 100k fixed 10, `n_jobs=3` | D2a, D2b | wall time; parent and worker RSS | wall upper bound at most 1.10; RSS descriptive |

C1, C1s, C2 and C3 run once on the candidate (the baseline refuses them before fitting), each under
90 minutes in the thread; anything longer goes to a runner brief. If C1 cannot complete with the
lbfgs learner's dense table (7.25 GiB per fold plus the fit's own memory on a 15 GiB machine), it is
recorded as a failed completion, not re-run with another learner. Identity is checked in every timed
pair: estimates, SEs and band bitwise against the baseline on lbfgs and pipeline cells (one thread);
on newton-cholesky cells within D1b's contract.

## 7. Studies, registered cells and replay

- D1a, D2a, D2b, D2c and D3 are bitwise at one BLAS thread, the registered studies' setting, so no
  study moves (plan 2.4); W7 and W9 carry the claim, and D3 refuses no registered cell.
- D1b moves only fits whose hazard learner is an exact-type `LogisticRegression` with solver
  liblinear (bitwise, no move) or newton-cholesky. Before the run, a census instruments
  `fit_conditional_density` and fits replicate 0 of every registered study that reaches a binned
  density (dose response, MTP, `HazardMTP`, longitudinal MTP and SDR, policy and vector MTP,
  stratified incremental MSM) and lists the cells that take the newton-cholesky sparse route. For
  each, `tests/canonical/replay_committed.py` replays declared committed keys (at least 50 per cell,
  plus every key whose compared quantity lies within δ of a threshold) on both arms under the plan
  2.2 isolation rule, and requires the δ contract on every decision and estimates and SEs within
  `1e-9` of the SE. An empty census is recorded as such. The section 2.1 fallback applies on any
  miss. (`stratified-incremental-msm-properties` uses lbfgs, `tests/studies/stratified_incremental_msm_properties.py:360-369`,
  so it stays on the dense route.)

## 8. Option table rows (plan M11)

| option | where it applies | elsewhere | pinned by | docs |
| --- | --- | --- | --- | --- |
| `DoseResponseTMLE(max_memory_bytes=)` | the node, targeting and band buffers of a dose-response fit | no other estimator takes it in D (dose response is not on the `CausalStudy` facade) | W10 | `docs/technical-reference/dose-response.md` (near line 164) and `docs/technical-reference/scope-and-refusals.md` (near line 288) |
| `bin_design = "sparse"` (learner class declaration) | every binned-density route (point and longitudinal MTP, `HazardMTP`, dose response) | like any declared `bin_design`, it makes the density route the MTP default and refuses `ratio="classifier"` (`_ratio_route.py:115, 168`) | W3; the ratio-route table test | beside `"index"` in `docs/technical-reference/point-treatment-tmle.md` (ratio-route text near line 2655) and `docs/technical-reference/longitudinal-tmle.md` (the guard's density-route table near line 3434) |

## 9. Owner, review, rollback, order

Owner: this thread (plan, implementation, acceptance). Reviews: Opus medium design review of this
revision, implementation review on the branch, acceptance review of the packet. Order: D1a and D2a
(implemented on the local branch before this revision, bitwise witnesses passing), then D2b, D2c
with D3, then D1b with its probe re-run, census and replay, then the section 2.4 profile. One
cleverly-tmle PR for D, or D1b split to its own PR if its replay is not ready when the rest is
(plan 2.5). Rollback: a component whose cell fails is reverted from the PR and recorded as REVISE;
D1b falls back as section 2.1 says; D3 cannot land without D2c (plan 2.1 G).

## 10. Open questions for design review 2

1. The default-budget rule (refuse only when both predictions exceed 4 GiB) keeps R2 by
   construction. Is that an acceptable reading of plan 2.1 G's "existing guards" rule, or should D3
   instead move the default to `available_memory()` and list every request whose outcome changes?
2. D2c's tail-tile construction rests on the `gemv` kernel treating group rows and tail rows
   differently and nothing else. Is the one-thread witness set (W7 with forced tiles, odd `n`, the
   tail mutation) enough to certify it on CI's runners?

## 11. Review 1 findings and where they land

| finding | severity | landed |
| --- | --- | --- |
| 1 one-thread bitwise | blocker | 2.2 contract, W7/W7b, section 7 |
| 2 D1b tolerance | blocker | 2.1 solver table (liblinear, newton-cholesky only), probe re-run, cells M3, M4, T1, C1, C1s |
| 3 second copy, R2 table | blocker | 2.2 D2b (fold matrices as storage), 2.3 formula and table |
| 4 broadcast re-materialized | major | 2.2 D2a (one-row encoding, `__reduce__`), W6 |
| 5 longitudinal guard bound | major | 2.1 "The longitudinal guard" |
| 6 δ contract, exact type | major | 2.1 route rule and δ contract, W3, W4b |
| 7 M4 cannot show D1a | major | 6 cells M3, M5 |
| 8 new <= old false | major | 2.3 refusal rule and sweep |
| 9 second study hook, unit mutations | major | 2.2 test seams, W9 |
| 10 knots per tile | major | 2.2 D2c (cached knots) |
| 11 CI guard at small n | major | 5 CI guard and W10 forced tiles; worker terms in 2.3 |
| 12 locators | minor | 1.1 |
| 13 message and docs | minor | 2.3, 8 |
| 14 order and pre-solve | minor | 2.2 D2c, W8 |
| 15 W2 fixture | minor | 2.1 D1a column fill, W2 |
| 16 `T`, CSR bytes | minor | 2.2 working set, 2.1 guards |
| 17 `"sparse"` docs | minor | 8 |
| 18 nits | nit | GiB in 2.3; `replay_committed.py` in 7 |
