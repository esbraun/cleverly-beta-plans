# X106 part D comparison plan: binned density and dose-response quadrature

Rev 1, 2026-11-25 (cloud thread "Cut dose-response memory"). Plan section: [`../plan.md`](../plan.md)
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
  `_STACKED_ROWS // fold size` nodes per call; the fold slabs all return at once and are stacked
  into per-node arrays (`:2120` area, `np.stack`), so the outcome stage peaks near `2 K n 8`.
- **The targeting** (D2). Each `_target` call (`dose_response.py:1160-1271`) runs once per rule
  (coarse, then refined) and builds `q_nodes` by `column_stack` of the held predictions (a copy),
  `g_nodes` by `K` calls of `density_at` over all rows, and per pair `h_nodes`; `target_pair`
  (`dose_response.py:516-620`) adds the clipped, logit and expit temporaries of
  `_fluctuate(q_nodes, h_nodes, ...)`. Measured: refined `_target` 514 MiB at 10k and 1,476 MiB at
  100k fixed 10, about `6 K_rule n 8`, on top of the held `K n 8`. The fluctuation's Newton loop
  reads only the observed dose (`q_obs`, `h_obs`), so `epsilon` is the same for both rules and the
  nodes enter only in the final plug-in `targeted_nodes @ pair_weights` (`:613-616`).
- **The preflight** (D3). `_preflight_memory` (`dose_response.py:1147-1158`) predicts
  `K n 8 (p + 3) (1 + n_jobs if n_jobs > 1)` against the fixed `NODE_MEMORY_BUDGET` of 4 GiB and
  raises `DataError`. It counts no density or targeting buffer.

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
`(records, p + width)` design once and fills the covariate rows, the bin index and the indicator
block in place (`np.take(..., out=)`, a boolean write per indicator column or a scatter of ones),
so the build peaks at one table plus the `rows`/`index` integer vectors. Values, column order and
memory order are identical, so every learner sees the same bytes. The density guard keeps its
formula (it already counts one table).

**D1b, sparse design for learners that accept it (E per learner).** The indicator block is one
nonzero per record at most, so a CSR design holds about `records (p + 2)` nonzeros (12 bytes each)
instead of `records (p + K - 1)` dense floats: 8.0x smaller at 10k growing, 12.1x at 30k growing
(`probe_sparse.py`, `probe-sparse.txt`). The fit takes the CSR design when the hazard learner is

- a bare `sklearn.linear_model.LogisticRegression` (any solver; not inside a pipeline), or
- any learner that declares `bin_design = "sparse"` (new declaration beside `"index"`; it
  promises the learner's `fit` takes a SciPy CSR matrix).

Every other learner (pipelines, the default Super Learner library, whose histogram boosting and
centring scaler refuse sparse input, the studies' `HazardDesign` pipeline, `bin_design="index"`
learners) keeps today's dense or index route byte for byte. Prediction (`_hazard_matrix`) stays
dense on every route, so a learner fitted on CSR predicts from the same dense per-bin designs.

Probe (`LogisticRegression(max_iter=1000)` on the long table of the assessment law, dense against
CSR, same rows; `probe_sparse.py`):

| n | bins | solver | dense | CSR | fit time dense / CSR | max abs coefficient change | max relative probability change |
| ---: | ---: | --- | ---: | ---: | --- | ---: | ---: |
| 10k | 72 | lbfgs | 208 MiB | 26 MiB | 2.64 / 0.55 s | 1.3e-8 | 1.3e-7 |
| 10k | 72 | newton-cholesky | 208 MiB | 26 MiB | 1.94 / 0.48 s | 2.4e-12 | 2.0e-12 |
| 10k | 72 | liblinear | 208 MiB | 26 MiB | 0.86 / 0.68 s | 0 | 0 |
| 30k | 111 | lbfgs | 1,487 MiB | 123 MiB | 10.3 / 2.1 s | 2.3e-10 | 8.0e-10 |
| 30k | 111 | newton-cholesky | 1,487 MiB | 123 MiB | 15.8 / 3.2 s | 5.9e-12 | 6.3e-12 |
| 30k | 111 | liblinear | 1,487 MiB | 123 MiB | 6.6 / 5.7 s | 0 | 0 |

Per-learner contract (plan m6): liblinear is bitwise (it converts a dense design to sparse
itself); newton-cholesky, newton-cg, sag and saga, and lbfgs change their solver path, so their
route is declared **non-bitwise**: the density at every row and node within `1e-6` relative of
the dense route (lbfgs stops on `tol = 1e-4` of the gradient, so its path moves at the 1e-7 level
measured above), estimates and standard errors within `1e-4` of the standard error, and every
status, refusal and selection exact, checked by the replay of section 7. **Fallback, declared
now:** if the replay moves any decision, or a solver misses its tolerance on a replayed key, that
solver leaves the automatic list and reaches CSR only through `bin_design="sparse"`; no study is
regenerated for D1b.

**Guards.** `_table_size`, `hazard_design_bytes` and `_refuse_unaffordable` (with
`preflight_conditional_densities` and `_table_at`) count the CSR bytes on the sparse route (data,
indices and indptr, plus the dense covariate block the CSR is built from) and the dense table
elsewhere, so the advice ("pass density_bins=k") stays true on each route. The longitudinal memory
guard's binned family (J2d, `longitudinal/_memory_guard.py`) keeps its fitted dense constants; on
the sparse route it over-predicts, which can only refuse less than today's dense route would need,
never more. This is recorded, not changed, in D.

**What stays expensive.** Records still grow as `n K / 2`, so the CSR design grows as
`n^(4/3)` at the default bins (3.2 GiB at 300k growing, 15.8 GiB at 1m growing). Prediction still
builds `K - 1` dense per-bin designs per fold; that is time (`n K (p + K)`), not held memory. The
default library stays dense: its candidates do not accept sparse input, and replacing them is an
analysis change (plan 1.2).

### 2.2 D2: tiled quadrature (E, bitwise on the reference BLAS)

- **D2a, constant node designs.** A scalar dose's treatment block becomes a read-only broadcast
  view `np.broadcast_to(dose, (n, 1))` instead of `np.full`, so a node's `RowDesign` holds 8 bytes,
  not `8 n`. `RowDesign.rows(index)` returns the same values in the same memory order (fancy
  indexing of a broadcast view allocates a fresh contiguous array), so every prediction is
  bitwise. This removes `K n 8` from the parent and from every worker of the outcome fit.
- **D2b, one node-prediction array.** The outcome fit writes each fold's stacked predictions
  straight into one C-ordered `(n, K)` array as the fold results are taken, and releases each slab
  after its copy, instead of keeping the slabs and stacking per-node arrays. Same prediction
  calls, same chunks (`_STACKED_ROWS // fold size`), so the values are bitwise. The outcome stage
  holds `K n 8` plus the fold slabs the parallel backend returns, not twice that.
  `InitialFit.arms` for the dose path becomes a read-only column view per node (same values),
  and `DoseResponseTMLE` reads blocks of that array.
- **D2c, observed quantities once, row tiles for the nodes.** `epsilon` is solved once per pair
  from the observed dose (the Newton loop never reads a node), and `q_obs`, `g_obs`, `h_obs` and
  the weights are computed once for both rules. The node pass then walks row tiles of 64-row
  multiples (tile height from a fixed 64 MiB working-set target, at least 64 rows), and per tile
  and rule takes the `(rows, K_rule)` block of the held predictions, reads the density at the
  nodes for those rows (`ConditionalDensity.subset(rows).density_at`), forms each pair's clever
  covariate, the fluctuated block and the per-row plug-in `block @ pair_weights`, and the support
  minimum. Pair support (Kish, loaded rows, smallest density, largest covariate) reduces exactly
  across tiles (sums over rows in row order, minima, maxima).
  **Bitwise argument.** Every elementwise step reads the same inputs. The per-row plug-in is the
  same `gemv` on a row slice of a C-ordered block; on OpenBLAS the kernel groups rows from the
  slice start, so slices that start at a multiple of 64 and keep the array's tail give identical
  rows (probe: 252 of 252 combinations of n in {1,000 ... 100,001}, `K` in {24 ... 3,600} and
  tiles of 64 to 4,096 rows, bitwise; `probe_gemv_tiles.py`). The Kish sums keep their row order only if computed on the
  whole `h_obs` as today, which D2c does (they need no node). On a BLAS whose `gemv` groups rows
  otherwise the plug-in can move in the last bits; the contract there is plan 2.1's `1e-12`
  relative, and the CI witnesses run on the reference build.
  **Refusals in today's order.** Today the fit refuses at the first failing pair in the order
  (coarse rule, then refined; within a rule, pair by pair: zero density at an observed dose, then
  zero density at a used node, then a non-converged fluctuation). D2c computes every pair's
  observed check and `epsilon` first and the node checks in the pass, records each failure, and
  raises the first in that same order with the same message, so the refusal set and text are
  unchanged (witness W8).
  **Study hook.** `tests/studies/dose_response.py:fit_with_initials` patches `target_pair` and
  reads `q_nodes @ pair_weights` for the untargeted plug-in. The node pass computes the untargeted
  plug-in per pair and rule only when a private observer asks for it (a test-only hook), with the
  same `gemv` on the same tiles; the study helper moves to the hook (shared study code, no hash
  gate) and its value is bitwise to today's (witness W9).

**What stays expensive.** The held predictions `K n 8` remain (2.54 GiB at 100k growing,
3.58 GiB at 1m fixed 10, 10.7 GiB at 300k growing). Predicting nodes on demand from retained fold
models would remove them but was **rejected** for D: a fold model of the default library (300
trees) can exceed the slab it replaces, and predicting on row tiles changes the stacked `gemv`
shapes of the prediction call, so the predictions themselves would stop being bitwise. Work is
unchanged: every node is still predicted on every row once and read by every pair.

### 2.3 D3: the node guard (G), with D2

D3 keeps the fixed 4 GiB `NODE_MEMORY_BUDGET`, the `DataError` and the message's advice (plan 2.1
R2), appends the override to the message, and adds `max_memory_bytes: int | None = None` to
`DoseResponseTMLE` (`None` = 4 GiB; an explicit value overrides in both directions; validated by
the existing `utils.memory.check_max_memory_bytes`).

The prediction is the peak of the guarded section, which D3 defines as everything the fit
allocates from the outcome fit's start to the band's end, excluding the density fit (its own
guard, section 2.1) and the learners' training memory:

`needed = K n 8 (held predictions) + S_fold (fold slabs in flight: K n_f 8 per concurrent fold) + T (tile working set, at most the 64 MiB target times the measured temporaries factor) + n 8 c_P (P S) (per-pair observed arrays, plug-ins for both rules and the two influence curves) + B_band (the band's IC matrix and draw chunks)`,

with the constants `c_P` and the temporaries factor fixed from the stage-0 measurement on the
candidate and declared in the docstring, and a declared over-prediction factor `k = 1.5` (plan
2.1 G: predicted at least the measured tracemalloc peak, at most k times it).

**R2 list (requests whose outcome changes).** The new prediction is below today's for every
request: today's is `K n 8 (p + 3)(1 + n_jobs [n_jobs > 1])`, the new one is
`K n 8 (1 + 1/folds)` plus terms in `n P` and a constant, and `K >= 24` nodes per rule piece
with `p >= 1`. Implementation adds a sweep test over `n` in {500 ... 1m}, bins, support widths,
pairs and strata that asserts `new <= old` wherever `old <= 4 GiB`, so no request that passes the
preflight today is refused after D3. Requests that are refused today and pass after:

| request | today | after D (predicted) | completes on the 15 GiB machine? |
| --- | --- | --- | --- |
| 100k growing (3,408 nodes) | refused, 17.8 GiB | about 2.9 GiB | to be measured (acceptance cell C1; needs D1b's sparse route for the lbfgs hazard learner) |
| 300k fixed 10 (480 nodes) | refused, 7.5 GiB | about 1.3 GiB | completed with the preflight bypassed (6.81 GiB peak RSS); after D, measured (C3) |
| 1m fixed 10 (480 nodes) | refused, 25.0 GiB | about 3.9 GiB | to be measured (C2) |
| 300k growing (4,800 nodes) | refused, 52 GiB | about 11.5 GiB | still refused at 4 GiB; with `max_memory_bytes=` the density's CSR table (3.2 GiB) and the held predictions would need about 15 GiB, so it stays out of D's claims |
| 1m growing | refused | 53 GiB | still refused |

Every registered cell is below 0.25 of the budget today (section 1.2) and lower after.

### 2.4 Lower-priority: density integration and drift smoothing

Profiled after D2 at 100k fixed 10 on the candidate (cProfile, unprofiled re-time). Stage-0
pointers: `ConditionalDensity.integrated()` (diagnostic, once per fit) 2.86 s of 51 s;
`_Knots.take` 4.2 s over 489 `density_at` calls (each gathers the whole knot table); D2c reads
the density per tile, so this moves. A fix is planned under E only if one item is at least 5% of
the post-D2 fit and is a repeated allocation, in its own plan revision. Drift smoothing is not on
the dose path; J3a (cleverly-tmle #715) already shares the survival drift's bin index and
bandwidth scan, so D records it as covered and does not profile it again.

## 3. Mode

D1a E bitwise; D1b E per learner (liblinear bitwise, other LogisticRegression solvers
non-bitwise with replay, section 2.1); D2a, D2b, D2c E bitwise on the reference build; D3 G;
section 2.4 information only.

## 4. Library alternatives

SciPy CSR and scikit-learn's own sparse support for `LogisticRegression` (D1b); NumPy broadcast
views, `np.take(out=)` and BLAS `gemv` (D1a, D2). No new dependency, no native code. A matrix-free
logistic hazard solver would be a new estimator path (not equivalent to the declared learner) and
is out of scope.

## 5. Witnesses and CI guards (fast tier)

- W1 (D1a): the preallocated long design equals `np.column_stack` of today's blocks bitwise
  (values, dtype, C order) on dense and index routes, with `K` in {3, 4, 30} and empty bins.
- W2 (D1a): a `tracemalloc` bound on `_long_expansion` at a small n below 1.3 tables (today's
  build is about 2).
- W3 (D1b): on the CSR route the learner receives a `scipy.sparse.csr_matrix` whose dense form
  equals the dense design bitwise; a pipeline, the default library and an index learner receive
  the dense or index design (route table pinned); `bin_design="sparse"` reaches CSR.
- W4 (D1b): liblinear densities bitwise between the routes; lbfgs and newton-cholesky within the
  declared `1e-6` on a fixture, with a mutation control (dropping the indicator nonzeros) that
  fails it.
- W5 (D1b guards): the density guard's bytes on the sparse route are at least the measured
  tracemalloc peak of the table build and at most 1.5 times it; refusal one byte below and
  completion one byte above; a mutation that drops the indptr term fails "predicted >= measured".
- W6 (D2a): `RowDesign.rows` of a broadcast block equals today's bitwise, the block is read-only,
  and the node designs of a dose fit hold `O(K)` bytes (deterministic size check).
- W7 (D2b, D2c): a dose-response fit equals the local-base fit bitwise (estimates, influence
  curves, band, pair support, quadrature shift, warnings) on binary and Gaussian outcomes, strata,
  weights, clusters, in-sample and cross-fitted, `n_jobs` 1 and 2, `n` not a multiple of 64, and a
  tile height forced to 64 so a small fixture crosses many tiles. Nonzero witnesses for the node
  terms (CLAUDE.md "Scientific changes"): a mutation that skips one tile's plug-in, or reads the
  coarse block for the refined rule, must fail W7.
- W8 (D2c): each refusal (zero density at an observed dose, at a node, a non-converged
  fluctuation; first failure in a later pair while an earlier pair also fails) raises the same
  error class and message as the local base.
- W9 (D2c): the study's untargeted plug-ins through the new hook equal today's `target_pair`
  observer values bitwise on a `dose_response` fixture.
- W10 (D3, plan M3): predicted bytes at least the tracemalloc peak of the guarded section and at
  most 1.5 times it at three small configurations; refusal with `max_memory_bytes` one byte below
  the prediction, completion one byte above; the default is 4 GiB; a mutation that drops the held
  predictions term fails "predicted >= measured"; the R2 sweep (`new <= old` where `old <= 4 GiB`).
- CI guard (D2): a `tracemalloc` peak of the post-nuisance section at a small n below
  `2 K n 8` (today about `7 K n 8`).

## 6. Benchmark (after Fix-9 merges; cloud 4-core, thread variables 1, plan 2.2 harness)

Baseline main after Fix-9, candidate the rebased branch, each in its own worktree with
`PYTHONPATH=<arm>/src`, `cleverly.__file__` and HEAD recorded, sentinel read back
(`DoseResponseTMLE` has `max_memory_bytes` only on the candidate). Pilot 5 alternating pairs per
claim cell to size `n` by plan 2.2 (REVISE above 30 pairs).

| cell | request | claim | threshold (fixed now) |
| --- | --- | --- | --- |
| M1 | 100k fixed 10, whole fit | peak RSS (D1 + D2) | at least 2.0x lower, lower bound |
| M2 | 100k fixed 10, post-nuisance section | tracemalloc peak above section start (D2) | at least 5x lower |
| M3 | 30k growing, density fit | tracemalloc peak (D1a + D1b, lbfgs) | at least 4x lower |
| M4 | 30k growing, density fit, `Pipeline(StandardScaler, LogisticRegression)` | tracemalloc peak (D1a alone, dense route) | at least 1.5x lower |
| T1 | 100k fixed 10, whole fit | wall time (D1b removes most of the lbfgs cost) | at least 1.5x faster |
| T2 | 100k fixed 10, dense-route learner (pipeline) | wall time | not worse: upper bound at most 1.05 |
| S1 | 10k growing, whole fit, default pipeline learner | plan 2.2 small-data nonregression | wall 1.10 (0.05 s floor), incremental RSS 1.05 (20 MiB floor) |
| C1 | 100k growing (assessment request) | completes at the default budget | completion, peak RSS and wall recorded |
| C2 | 1m fixed 10 (assessment request) | completes at the default budget | completion, peak RSS and wall recorded |
| C3 | 300k fixed 10 | completes at the default budget | completion; baseline refused, bypassed run recorded above |
| J1 | 100k fixed 10, `n_jobs=3` | wall time | upper bound at most 1.10 (descriptive RSS of parent and workers) |

C1 and C2 run once on the candidate (the baseline refuses them before fitting), each under
90 minutes in the thread; anything longer goes to a runner brief. Identity is checked in every
timed pair: estimates, SEs and band bitwise against the baseline on dense-route cells (M4, T2,
S1); on the lbfgs cells (M1 to M3, T1) within D1b's declared tolerance.

## 7. Studies, registered cells and replay

- D1a, D2 and D3 are bitwise on the reference build, so no study moves (plan 2.4); W7 and W9
  carry the claim, and D3 refuses no registered cell (section 1.2, after-D prediction lower).
- D1b moves only fits whose hazard learner is a bare `LogisticRegression` (or declares
  `"sparse"`, which no study learner does). Before the run, a census instruments
  `fit_conditional_density` and fits replicate 0 of every registered study that reaches a binned
  density (dose response, MTP, `HazardMTP`, longitudinal MTP and SDR, policy and vector MTP,
  stratified incremental MSM) and lists the cells whose hazard learner takes the CSR route. For
  each listed study, a replay of declared committed keys (at least 50 per cell, plus every key
  whose status or refusal sits near a threshold) runs both arms under the plan 2.2 isolation rule
  and requires exact statuses, refusals and selections and estimates and SEs within `1e-4` of the
  SE. If the census lists no cell, D1b moves no study and the replay is recorded as empty. The
  section 2.1 fallback applies on any miss.

## 8. Option table rows (plan M11)

| option | where it applies | elsewhere | pinned by | docs |
| --- | --- | --- | --- | --- |
| `DoseResponseTMLE(max_memory_bytes=)` | the node, targeting and band buffers of a dose-response fit | no other estimator takes it in D (dose response is not on the `CausalStudy` facade) | W10; `test_sweep_coverage.py` is unaffected (no new estimator) | dose-response technical reference, resource section |
| `bin_design = "sparse"` (learner declaration) | every binned-density route (point and longitudinal MTP, `HazardMTP`, dose response) | the classifier ratio route reads no bin design, as for `"index"` today; the ratio-route rule (`_ratio_route.py`) treats it like any declared bin design | W3; the ratio-route table test | binned-density section of the technical reference, beside `"index"` |

## 9. Owner, review, rollback, order

Owner: this thread (plan, implementation, acceptance). Reviews: Opus medium design review of this
plan, implementation review on the branch, acceptance review of the packet. Order: D1a, D2a and
D2b first (bitwise, independent), then D2c with D3, then D1b with its census and replay, then the
section 2.4 profile. One cleverly-tmle PR for D, or D1b split to its own PR if its replay is not
ready when the rest is (plan 2.5). Rollback: a component whose cell fails is reverted from the
PR and recorded as REVISE; D1b falls back as section 2.1 says; D3 cannot land without D2c (plan
2.1 G).

## 10. Open questions for the design review

1. D1b's automatic list: is auto-routing every `LogisticRegression` solver to CSR (with the
   replay and the declared fallback) right, or should the non-bitwise solvers be declaration-only
   from the start?
2. D2c's bitwise claim rests on OpenBLAS's `gemv` row grouping. Is "bitwise on the reference
   build, `1e-12` elsewhere" an acceptable E contract, given the baseline's own plug-in is not
   reproducible across BLAS builds?
3. D3's guarded section excludes the density fit and the learners' training memory. Is that the
   right boundary for "no guard refuses a request that completes today"?
