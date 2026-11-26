# X106 D design review: comparison plan rev 1

Plan-review stage (review procedure, "Review the plan before implementation"). A READY here permits
implementation of the reviewed proposal only; it accepts no optimization claim.

Reviewer: Opus design review, 2026-11-25. Code at cleverly-tmle `f733ac21` (branch
`claude/x106-part-d`, worktree `/home/user/x106-d`), plan rev 1, evidence
`evidence/2026-11-25-profile/`. Machine: cloud container, 4 vCPU, NumPy 2.5.5 with
`libscipy_openblas64_` 0.3.34 (SkylakeX kernels, pthreads, 4 threads by default). Probe scripts are
in `/tmp/claude-0/x106d-review/`; every number below gives its command and output.

## Verdicts

| component | verdict | why |
| --- | --- | --- |
| D1a single materialization | **REVISE** | code design sound and bitwise; its measurement cell M4 cannot show the claim (finding 7). Implementation may start; rev 2 fixes the cells before any run |
| D1b sparse design | **REVISE** | the declared `1e-6` density tolerance fails for lbfgs, newton-cg, sag and saga (finding 2); guard calibration and M1 contract gaps (findings 5, 6) |
| D2a constant node designs | **REVISE** | the broadcast is re-materialized by `atom_block` and by pickling to workers (finding 4) |
| D2b one node-prediction array | **REVISE** | `map_parallel` returns every fold's slabs at once, so the outcome stage still peaks at `2 K n 8` (finding 3) |
| D2c tiled targeting | **REVISE** | bitwise only with one BLAS thread (finding 1); second study hook and unit mutations missed (finding 9); knot recompute per tile (finding 10); CI guard cannot show tiling at small n (finding 11) |
| D3 node guard | **REVISE** | the R2 table is wrong by the plan's own formula, so C2 is refused at the default budget (finding 3); "new <= old" is false (finding 8) |
| 2.4 integration item | **READY** | information only; numbers verified in the cProfile listing |

Counts: blocker 3, major 8, minor 7, nit 2.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `fit_conditional_density` at `learners/density.py:1878`; `_bin_block` `:1427-1448`; `_long_expansion` `:1451-1470`; `_refuse_unaffordable` `:212-297` | verified |
| `_long_expansion` builds covariates, bin block (itself a `column_stack`) and an outer `column_stack`, so the build is about twice the table | verified: tracemalloc build peak 2.04 tables at n 8,000, 67 bins (`m4.py`, finding 7) |
| the density guard counts one table over all fitted rows (`density.py:250-252`, `_table_size` `:1613-1623`) | verified |
| `_preflight_memory` `dose_response.py:1147-1158`, formula `K n 8 (p+3) (1 + n_jobs if n_jobs > 1)`, fixed `NODE_MEMORY_BUDGET` 4 GiB (`:60`), `DataError` | verified |
| `_target` `dose_response.py:1160-1271`: `q_nodes` by `column_stack`, `g_nodes` by K `density_at` calls, per-cell `h_nodes` | verified |
| `target_pair` "`dose_response.py:516-620`" | file is `src/cleverly/dose_response.py`, `:516-612`; `pair_support` `:615-634` (finding 12) |
| the Newton loop reads only `q_obs`, `h_obs`, `y`, `omega`, so `epsilon` and `converged` are the same for both rules | verified (`dose_response.py:576-604`) |
| node predictions are "stacked into per-node arrays (`:2120` area, `np.stack`)" | wrong locator: they are scattered into K `(n,)` arrays at `_nuisance.py:1305-1319`; the `np.stack` at `:1333` is the companion slabs (finding 12) |
| treatment block `np.full` at `causal_data.py:1442-1445` | verified, but `treatment_block` -> `atom_block` copies it again (`validate.py:337-342`, finding 4) |
| `RowDesign.rows` keeps memory order with a broadcast block | verified for C and F covariates, index and `None` (hstack strides `(32, 8)` / `(8, 56)` identical for `np.full` and `broadcast_to`) |
| `fit_learner` passes `x` untouched, weights by signature, `groups` only to a learner naming it (`_fitting.py:239-280`) | verified; a bare `LogisticRegression` accepts CSR, weights; no groups or screening |
| 1.1 table sizes (100k growing 10.87 GiB table, 2.54 GiB held, 17.8 GiB preflight) | verified arithmetically (`3408 x 1e5 x 8 = 2.54 GiB`, x7 = 17.8) |
| 1.2 census of registered cells | verified against `census-cells.jsonl` (11 cells, same numbers) |
| D1b probe numbers (`probe-sparse.txt`) | reproduced as recorded, but the probe is one in-sample fit on training records; cross-fitted densities fail the contract (finding 2) |
| gemv tiles: 0 of 252 differ | verified at one BLAS thread on SkylakeX, Haswell, Sandybridge and Katmai kernels; **false at 4 threads** (finding 1) |
| `density.subset(rows).density_at` equals the full reading row for row | verified bitwise (tiles 64, 1,024, 4,096; `knots_tile.py`) |
| strided column-range blocks of one `(n, K)` array give the same gemv rows as a contiguous block | verified, 0 of 9 differ at one thread |
| W9 hook covers the study's `target_pair` observer | incomplete: `dose_response_npcausal.py:305-338` has a second one (finding 9) |
| 2.4: `integrated()` 2.86 s, `_Knots.take` 4.2 s over 489 calls, lbfgs 388 evaluations | verified in `cprof-fixed10-100000.txt` lines 27-45 |
| `check_max_memory_bytes` exists (`utils/memory.py:197`) | verified |
| ratio-route rule treats any declared `bin_design` alike (`_ratio_route.py:89-90, 115, 168`) | verified (finding 17 on its documentation) |

## Findings

### 1. D2c is bitwise only with a single-threaded BLAS (blocker)

`_target` runs outside `thread_limit()` (only `learners/_fitting.py:281-372` and
`longitudinal/policy_variance.py:394` limit threads), so the plug-in `gemv` runs on OpenBLAS's
default pool: 4 threads here (`threadpoolctl.threadpool_info()` -> `"num_threads": 4,
"architecture": "SkylakeX"`), and the runner's core count in CI (`ci.yml:127` sets no thread
variable). OpenBLAS splits a large gemv's rows across threads, so a tile's split points differ from
the whole array's.

```
$ OPENBLAS_NUM_THREADS=1 python gemv_threads.py 64,256,4096
1 [64, 256, 4096] 0 of 75 []
$ OPENBLAS_NUM_THREADS=4 python gemv_threads.py 64,256,4096
4 [64, 256, 4096] 35 of 75 [(1000, 560, 64, 4), (1000, 560, 256, 4), (1000, 1777, 64, 7), ...]
$ OPENBLAS_CORETYPE={Haswell,Zen,SandyBridge,Prescott,Cooperlake} OPENBLAS_NUM_THREADS=1 ...
0 of 75 for every kernel
```

The plan's evidence ran at threads 1 only. W7 at a small n (whole `(n, K)` above OpenBLAS's
threading threshold of about 9,216 elements) would fail in CI, or pass only where the runner
happens to have one core. The quadrature-shift warning (`dose_response.py:1093-1098`) is a
threshold decision fed by these floats (plan 2.1 M1).

Remediation: declare D2c as "bitwise when the BLAS runs one thread (the registered studies' and the
witnesses' setting); `1e-12` relative otherwise, including default multithreaded runs on the same
build". Run W7, W8 and W9 inside an explicit `thread_limit(1)` (or threadpoolctl) block, and
compare against an in-process untiled reference (tile height = n), never stored arrays, since
libraries float. Add the M1 (b) line for the quadrature-shift threshold (decision-equivalent except
within δ, counted by a witness). The studies statement in section 7 then holds for the studies'
thread setting; say so.

### 2. D1b's declared tolerance fails for lbfgs, newton-cg, sag and saga (blocker)

The contract is "density at every row and node within `1e-6` relative". A cross-fitted density
(3 folds, growing bins, the assessment law) with a `LogisticRegression` subclass that only converts
`X` to CSR before `super().fit`:

```
$ PYTHONPATH=src python sparse_density2.py 3000,10000      # max_iter=1000, unweighted
3000 44 lbfgs           max_rel 1.91e-01 at g=2.976e-09; q50 5.9e-03 q99 5.0e-02 q999 8.7e-02; max_rel_obs 1.40e-01
3000 44 newton-cholesky max_rel 2.84e-14 ...
3000 44 liblinear       max_rel 0.00e+00 ...
10000 73 lbfgs           max_rel 9.34e-04 at g=1.631e-05; q50 1.1e-07 q99 1.6e-04 q999 3.9e-04; max_rel_obs 6.66e-04
10000 73 newton-cholesky max_rel 7.05e-13 ...
10000 73 liblinear       max_rel 0.00e+00 ...
$ PYTHONPATH=src python sparse_density.py 3000             # max_iter=100 and other solvers
lbfgs     max_iter=100  weighted=True  max_rel_density=2.43e-01 convergence_warnings dense/csr=[3, 2]
newton-cg max_iter=100  weighted=True  max_rel_density=3.07e-04
sag       max_iter=100  weighted=False max_rel_density=5.56e+01
saga      max_iter=100  weighted=False max_rel_density=1.30e+02
```

lbfgs stops at `tol=1e-4` on a path the sparse matvec changes, so its own optimization error, not
`1e-7`, sets the difference; the plan's probe (one in-sample fit, hazards on training records, one
seed) missed it. The ConvergenceWarning count also differs (3 vs 2), a public-warning change W7's
style of check would see. Downstream, one dose fit at n 3,000 moved estimates by up to `5.1e-5` SE
and Kish sizes at the sixth significant figure (`dose_csr.py`: `dpsi/se=5.09e-05`; Kish
`192.785247` vs `192.785841`), so the replay's discrete decisions near the support floor can move.
The registered study `stratified-incremental-msm-properties` (`fit_dose`,
`tests/studies/stratified_incremental_msm_properties.py:360-369`: bare
`LogisticRegression(C=1e6, solver="lbfgs")`, `density_bins=6`) is on the auto route as written.

Remediation: auto-route only `liblinear` (bitwise, measured 0) and `newton-cholesky` (`7.05e-13`,
inside plan 2.1's `1e-12`; still declared non-bitwise with the replay). Make lbfgs, newton-cg, sag
and saga declaration-only (`bin_design="sparse"`). Rescope every claim that credits D1b on the
assessment's lbfgs learner: M1, M3, T1 and C1 (100k growing) must be restated without D1b, or run
with a declared sparse learner as a separate, labelled cell. Re-run the probe in rev 2 cross-fitted,
weighted, with `max_iter` 100 and 1000, several seeds, and record warning parity.

### 3. D2b does not remove the second copy, so D3's R2 table and C2 are wrong (blocker)

`map_parallel` collects every task's result before returning, on the serial path too
(`utils/parallel.py:153-170`), and `cross_fit_companion` iterates that list
(`_nuisance.py:1297-1319`). So when the parent starts copying, all fold slabs (`K n 8` in total)
coexist with the destination. Writing into one `(n, K)` array and "releasing each slab after its
copy" leaves the peak at `2 K n 8`, today's value. D3's `S_fold = K n_f 8 per concurrent fold` is
therefore an under-count of `K n 8 (1 - 1/F)`, and W10's "predicted >= measured" fails.

Even with the plan's own `S_fold`, its R2 table is inconsistent:

| request | `K n 8` | `K n 8 (1 + 1/3)` | plan's "after D" |
| --- | ---: | ---: | ---: |
| 100k growing, 3,408 nodes | 2.54 GiB | 3.39 GiB | about 2.9 GiB |
| 300k fixed 10, 480 nodes | 1.07 GiB | 1.43 GiB | about 1.3 GiB |
| 1m fixed 10, 480 nodes | 3.58 GiB | **4.77 GiB** | about 3.9 GiB |

(`480 x 1e6 x 8 = 3.84e9 B = 3.58 GiB`; the table omits the slab term.) So C2 is refused at the
default 4 GiB budget by D3's own formula, and with the actual list return the 100k growing request
predicts about 5.1 GiB plus tiles, also refused (C1).

Remediation: give `cross_fit_companion(stack_predictions=True)` a sink: on the serial path write
each chunk's predictions into `out[test, chunk]` inside the fold loop, so `S_fold` is one chunk
(`_STACKED_ROWS` rows); for `n_jobs > 1` consume results in job order (joblib `return_as="generator"`,
merging each task's warning records in task order as `map_parallel` does now) and count one slab per
worker. Recompute the R2 table from the corrected formula, and restate C1 and C2: either they
complete at 4 GiB under the corrected prediction, or they become `max_memory_bytes=` cells.

### 4. D2a's broadcast is re-materialized in two places (major)

(a) `_counterfactual_blocks` passes the values through `treatment_block` -> `atom_block`, which ends
in `np.column_stack(columns)` (`data/validate.py:337-342`). Replacing the `np.full` at
`causal_data.py:1445` with a broadcast view still stores a fresh `(n, 1)` array. (b) A broadcast
view pickles at full size:

```
$ python -c "import numpy as np, pickle; b=np.broadcast_to(np.array(2.5),(1_000_000,1)); print(len(pickle.dumps(b)))"
8000165
```

The designs reach loky workers through `run_fold`'s closure, so "removes `K n 8` from every worker"
does not hold without a reducer.

Remediation: build the broadcast after the block is encoded (for a dose without atoms, return
`np.broadcast_to(value, (n, 1))` in place of `atom_block`; with atoms, the indicator columns are
constant too), and give `RowDesign` a `__reduce__` that ships the scalar and `n`. Extend W6 to the
pickled size of a dose fit's designs and to the continuous MSM path (`_nuisance.py:2763-2766`),
the other scalar-dose consumer.

### 5. D1b invalidates the longitudinal guard's documented over-prediction bound (major)

The J2d binned families (`ltmle_continuous`, `sdr_continuous`) were calibrated on fits whose
treatment learner is a bare `LogisticRegression(max_iter=1000)`
(`tests/unit/_longitudinal_memory_guard_support.py:109-117`). On the CSR route the true peak falls,
so the documented "can exceed the true peak by up to 3.5 times" (`FACTOR`, asserted at
`tests/unit/test_longitudinal_memory_guard.py:83`; message in
`docs/technical-reference/scope-and-refusals.md:722`) becomes unsupported for those fits. The plan's
sentence "it over-predicts, which can only refuse less than today's dense route would need" has the
direction backwards: the refusal set is unchanged because the prediction is unchanged; what moves is
the over-prediction factor.

Remediation: for each solver left on the auto list, measure the binned family's traced peak on the
sparse route at the J2d small cells; if the factor exceeds 3.5, add a `_sparse` family suffix to
`density_route` (like `_index`) or state the larger factor in the message and docs.

### 6. D1b's decision contract and route rule are under-specified (major)

The plan says "every status, refusal and selection exact, checked by the replay". Plan 2.1 M1
rejects that: a non-bitwise float that feeds an exact comparison needs a "decision-equivalent
except within δ" contract with a witness counting decisions within δ. On the binned-density routes
these include the Kish floor (`dose_response.py:1238`), the quadrature-shift tolerance, MTP ratio
trimming and caps, and tuned-cap selection by minimum risk. Separately, "a bare
`LogisticRegression`" must be an exact-type rule: `LogisticRegressionCV` subclasses
`LogisticRegression`, and user subclasses (such as the tests' `_Refusing`, `_IndexLogistic`) may
read `X` densely.

Remediation: route on `type(learner) is LogisticRegression` and `bin_design is None`; list the
comparisons each binned route feeds and declare δ per comparison with a counting witness; keep the
replay as the study gate.

### 7. Cell M4 cannot show its claim, and D1a has no cell of its own (major)

With `Pipeline(StandardScaler, LogisticRegression)` the fit itself holds a scaled copy:

```
$ PYTHONPATH=src python m4.py      # n 8,000, 67 bins
pipeline fit peak above held design: 1.14 tables
bare fit peak above held design: 0.09 tables
bins 67 build peak 2.04 tables
```

Today the density fit's peak on that route is `max(2.04, 1 + 1.14) = 2.14` tables; after D1a it is
still 2.14, so "at least 1.5x lower" cannot pass. M3 credits D1a and D1b jointly, so no cell
isolates D1a.

Remediation: measure D1a alone on a learner that does not copy (bare lbfgs `LogisticRegression` with
the sparse route off, or an index learner): expected about 2.04 -> 1.1 tables. Restate M4 as a
not-worse cell for copying pipelines. Give D1b its own cell (sparse against dense after D1a).

### 8. D3's "new <= old" argument is false; R2 needs a different rule (major)

(a) For registered cells the new prediction can exceed the old under the plan's own `T`. At the
binary cell, `K n 8 = 63.7 MiB` (`census-cells.jsonl`), below the 64 MiB tile target, so one tile is
the whole block and `T` is the measured temporaries factor (about 6, from "refined `_target` about
`6 K_rule n 8`") times it: `2 x 63.7 + 6 x 63.7 = 510 MiB` against today's 382 MiB. The sweep
asserting `new <= old` will fail, and section 2.3's "lower after" is false, although every cell
stays far below 4 GiB. (b) The per-cell term `n 8 c_P (P S)` is not bounded by `K (p + 3)`: nodes
are shared across strata, so at today's boundary (`old = 4 GiB`) the cell term is
`4 GiB x c_P P S / (K (p + 3))`. With `c_P` about 6 and `p = 1`, the term alone reaches 4 GiB at
about 16 strata when `K` is at its floor of `24 P` (one piece per pair), and at about 107 strata for
the 480-node fixed-10 rule with 3 pairs. Today's preflight passes such a request, and today's code
holds the same per-cell arrays, so it is not refused now (whether it completes is not measured
here). (c) Section
10 Q3's boundary is fine, but the boundary alone does not deliver R2.

Remediation: restate the sweep as "`new <= 4 GiB` wherever `old <= 4 GiB`" over n, bins, support
widths, pairs up to 200, strata up to large counts and `nodes_per_piece=2`. At the default budget,
refuse only when the old prediction also exceeds 4 GiB (an explicit `max_memory_bytes=` reads the
new prediction alone), or list the strata requests whose outcome changes, as R2 requires.

### 9. W9 misses the second study hook and the unit mutations through `target_pair` (major)

`tests/studies/dose_response_npcausal.py:305-338` patches `dose_engine.target_pair` in the same
way, for the registered `dose-response-npcausal` study. `tests/unit/test_dose_response.py:652-700`
mutates through a `target_pair` wrapper (`drop_inverse_density`, `untargeted_nodes`) and forces an
unsolved fluctuation, and `_exact_target` calls `estimator._target(data, _Nuisance(...), rule,
offset, ...)` directly (`:620`). D2c's restructure breaks all of these; if they are ported loosely,
the CLAUDE.md nonzero witnesses for the node terms are lost.

Remediation: the private observer serves both study helpers (W9 on both studies' fixtures); port the
three mutations to the node pass and keep them failing; keep a test seam for `_target`'s exact-law
witness.

### 10. Per-tile `subset()` recomputes the knots (major)

`ConditionalDensity.subset` returns a new instance through `replace` (`density.py:1248-1271`), whose
knot cache is empty, so every tile recomputes the knot iteration. Values agree, time does not:

```
$ PYTHONPATH=src python knots_tile.py      # n 20,003, 30 bins, 240 nodes
tile 64 bitwise True time full 1.59s tiled 7.64s
tile 1024 bitwise True time full 1.59s tiled 1.75s
tile 4096 bitwise True time full 1.59s tiled 1.41s
knots once 1.09s
```

At least one extra knot pass over all rows (per rule, if subset is called per rule) on a 49 s fit
threatens T2's 1.05 limit. (The 100k-scale cost is an extrapolation of the 1.09 s above, not a
measurement.)

Remediation: read tiles from a row slice of the cached `_Knots` (row-wise, as `_knots_by_block`
already relies on), computed once per tile for both rules.

### 11. The D2 CI guard cannot show tiling at a small n (major)

At small n the 64 MiB target covers every row, so the post-nuisance section is one tile with today's
temporaries (finding 8a) and stays above `2 K n 8`. The guard would then fail, or be loosened until
it shows nothing.

Remediation: force the tile height (64 rows) in the CI guard as W7 does, and state the bound as a
function of the tile height. W10's `n_jobs > 1` configurations measure only the parent, so declare
the worker terms separately and cover them with J1's descriptive worker RSS.

### 12. Locators (minor)

`target_pair` is in `src/cleverly/dose_response.py:516-612`, not the estimator module; the node
predictions are scattered, not stacked (finding 3 table row). Fix both in rev 2.

### 13. D3 message and docs (minor)

Plan 2.1 G requires the refusal to name the budget as well as the predicted bytes and the override.
Today's message names no budget (`dose_response.py:1154-1158`). The pages that state the refusal are
`docs/technical-reference/scope-and-refusals.md:288` and `docs/technical-reference/dose-response.md:164`;
the option row names only a "resource section". Remediation: add the budget, list both pages.

### 14. Refusal order and pre-solve guards in D2c (minor)

Cells are stratum-major (`dose_response.py:1192-1196`), not "pair by pair". Solving `epsilon` for a
pair whose observed check fails divides by a zero density (`np.divide(..., where=weight_obs != 0)`
at `:1214-1216`), which raises a RuntimeWarning that pytest turns into a failure and users see.
Remediation: W8 adds a strata case; skip the solve for a pair that fails its observed check.

### 15. W2's 1.3-table bound needs a fixture with many bins (minor)

`np.take(..., out=design[:, :p])` buffers the whole covariate block:

```
$ python -c "...np.take(W,rows,axis=0,out=D[:,:4],mode=m)..."
raise peak MiB 61.03572082519531 covariate block MiB 61.03515625 True
clip peak MiB 61.03595447540283 covariate block MiB 61.03515625 True
```

With `rows`, `offsets`, `index` and `target` (about 32 B per record), at `p = 4`, `K = 10` the
extras exceed 0.3 of a 104 B/record table. Remediation: fill column by column, and fix W2's `K`
large relative to `p`.

### 16. `T` and the CSR byte count (minor)

`T` is "the 64 MiB target times the temporaries factor", and the D2c reading of `(rows, K)` values
at once builds about ten `rows x K` temporaries in `_Knots.take` (`density.py:710-739`). Remediation:
define the tile height by the whole working set. On the sparse route, `nnz > 2^31` gives int64
indices (16 B per nonzero) that liblinear, sag and saga refuse (`accept_large_sparse=False`).
Remediation: have the guard count the actual index dtype.

### 17. `"sparse"` documentation (minor)

A learner declaring any `bin_design` changes the default MTP ratio route from classifier to density
and refuses `ratio="classifier"` (`_ratio_route.py:115, 168`). The option row's "elsewhere" column
should say so, as for `"index"`. The pages that describe `bin_design` also include the guard's
density-route table (`docs/technical-reference/longitudinal-tmle.md:3434`) and the ratio-route text
(`point-treatment-tmle.md:2655`).

### 18. Nits

- The refusal says "GB" and divides by `1024**3` (GiB).
- `tests/canonical/replay_committed.py` already replays committed keys with thread variables
  recorded; D1b's replay can use it instead of a new key-list option.

## Answers to section 10

1. **Auto-routing every solver: no.** Auto-route `liblinear` (bitwise) and `newton-cholesky`
   (`7.05e-13` relative density at 10k, within plan 2.1's `1e-12`, with the replay). Make lbfgs,
   newton-cg, sag and saga declaration-only: measured cross-fitted density changes of `1.9e-1`,
   `3.1e-4`, `5.6e1` and `1.3e2` (finding 2). D's lbfgs capacity and time claims then stand on D1a
   and D2 alone.
2. **"Bitwise on the reference build, `1e-12` elsewhere": not as worded.** The same build differs at
   4 threads (finding 1). An acceptable E contract is "bitwise with one BLAS thread, `1e-12` relative
   otherwise", with the witnesses pinned to one thread and an M1 line for the quadrature-shift
   threshold. The baseline is itself thread-dependent, so this costs nothing real.
3. **The boundary is defensible.** The density fit has its own guard that runs before its learners,
   and learners' training memory is not predictable. The held density and its knots are allocated
   before the section and should be named as outside it. The boundary does not by itself keep "no
   guard refuses a request that completes today": that needs finding 8's default-budget rule and
   finding 3's corrected slab term.
