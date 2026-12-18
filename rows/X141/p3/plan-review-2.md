# X141 part 3 plan review, round 2

Plan: `rows/X141/p3/plan.md` rev 2 (branch `claude/x141-p3-plan`). Code read at `/tmp/main-wt`
(`f1be1d38`); probes ran on an archive of it, nothing in either repository changed.

Probes (all in `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/p3r2/`):

- `prefprobe.py <src> 20000 5`: law Q sampled to n = 20,000, K = 5, GLM learners, J = 1, traced
  per phase (each stage-A `inner.fit`, each `target_prefix`), plus the bytes of every slim fit
  and `PrefixFit` and the shipped `ltmle` prediction of each node's stage A.
- `stagea.py <src> 20000 5 {0,1}`: the stage-A traced peak over the shipped `ltmle` draw, with
  `_fold_first` off and on.
- `sums.py`, `sums2.py`: bitwise checks of the reductions the mirror relies on.

## Verdict: REVISE

The stacked solver is sound, and so are its retained-field decision, its layout and its
alternatives. Most round-1 findings are closed. The composed `BlipProjection` guard is not yet
sound. Its stage-A part rests on `ltmle` constants that this configuration lies outside of and
that underpredict it. Its own term list also leaves out most of what the fit holds. Calibration
would fit constants to a misspecified model, and the grid leaves out the default `n_folds=10`.

## Round-1 findings

| finding | status |
| --- | --- |
| B1 | resolved: `None`, docstring, test. No consumer reads the field on `prefix_fits` (`blip.py` has no `fluctuations`; `assessment.py:4232`, `positivity.py:1177` use `getattr`). |
| M1 | partly. Turning the inner check off is right. The composition that replaces it is unsound (B1, B2 below). |
| M2 | resolved. Order and test are stated; details in m1 and m2 below. |
| M3 | partly. Programs, cells, cost and placement are concrete. The terms are incomplete (B2), and K = 10 is missing (M1). |
| M4 | mostly. The 1M cell, time protocol and censored baseline are fixed. The phase-peak bar is ambiguous (M5). |
| M5 | resolved: studies and subsets are named. The near-tie rule is too narrow (M4). |
| m1-m8, n1-n5 | resolved (m4 by dropping the claim). |

---

## Blockers

### B1. Stage A is outside the `ltmle` calibration, and the draw underpredicts it

- `FITTED["ltmle"]` has `censored (0, 0)`, `T (2, 8)` and `levels (2, 2)` (`_memory_guard.py:709-723`).
  Every prefixed node's stage A is censored. The last declared node's sub-panel has T = 1. A
  three-level cell has `levels` 3. `outside_range` on the probe's stage-A counts returns
  "censoring with 5 folds, a working model" at nodes 1-2 and "1 node, censoring" at node 3.
- The blip sets `inner._fold_first = True` (`blip.py:1429`). That keeps `(K, n_t, cells)`
  fold-first arrays per slot (`msm.py:837-840`, `sequential.py:6231-6270`), which the `ltmle`
  calibration never ran.
- Measured stage-A traced peak over the unmargined `ltmle` draw (`stagea.py`): 1.67, 1.43 and
  1.18 at nodes 1-3 with `_fold_first` on, and 1.52 and 1.25 with it off. At node 1 the peak is
  1.24 times the margined prediction.

So "those constants are already calibrated and pinned" (plan.md:228-231) fails for the case the
guard exists for. The conjunctive in-range predicate (plan.md:265-268) would also label every
censored blip fit, including the centre cells, an extrapolation.

**Fix.** Make stage A a fitted blip term, for example `a_A * ltmle_draw(counts_t) + c_ff * K *
levels * slots`, with `a_A` and `c_ff` fitted on the blip cells. Or fit stage A's arrays directly
on stage-A counts. Base the in-range predicate on `BLIP_RANGE` alone, over the stage-A counts,
not on `ltmle`'s `FITTED`.

### B2. The `R_t` and `P_t` tables leave out most of the resident and phase arrays

All measurements are from `prefprobe.py`, in units of `8 n`, at n = 20,000 and K = 5.

- **`slim` is far too small.** The plan counts `levels_s * horizons_s` per earlier node (2 here).
  The measured slim fits are 103.5, 70.3 and 36.6. A slim fit is the whole `LTMLE` result minus
  `data` (`blip.py:1995-1999`): `msm_fits`, per-plan `steps`, `mechanism`, `replay_recipe`, the
  MSM design and influence curves. That is about 0.55 to 0.77 of that node's `ltmle` draw.
- **The current node's stage-A result is resident during `P_t`.** `fit` is not slimmed until
  after `_read_node` (`blip.py:1176-1191`). `_read_node` also holds `_slot_values` (raw,
  residual, and fold-first `(K, n_t, levels)` per slot), `targeted` and `fold_targets`
  (`K n_t q_t`) (`blip.py:650-690`). Entry-resident at node 2's prefix was 365.6. The formula
  `max(A_t, P_t) + R_t` drops all of it.
- **`target_prefix` holds more than `(K + 2)(t - 1) q_t`.**
  - The local `outcomes` list, `K (t - 1) q`, stays alive beside the stacked `fold_initial`
    (`_prefix.py:572-578`).
  - `pool` is `(K + 1) q`, kept to return (`:547-549`).
  - `jobs` builds all K `(n, q)` targets before `map_parallel` (`:566-571`): `K q`, not
    `min(J, K) q`.
  - Measured increments above entry were 497.9 (node 2, q = 9) and 282.2 (node 3, q = 5). The
    plan's `P_t` is about 85 and 79, and the kron part is about 290 and 60.
- **The retained part of a `PrefixFit` is missing `Fluctuation.targeted`.** Each earlier node
  keeps `targeted.observed`, `r_s n` (`map_arms` keeps one array for both arms,
  `iterative.py:214-234`), so `(s - 1) r_s` per `PrefixFit`. Measured: 140.3 = 81 (plan `kept`)
  + 51 (`absolute_score_weights`) + 8.
- **`msm` is mis-shaped and misplaced.** `_node_design` builds `levels * H` cells, each
  `(n_t, levels * k * H)` (`blip.py:486-507`). That is `levels^2 k H^2`, not
  `levels * horizons * q_t`. The table puts it in `P_t` (plan.md:254), but the formula adds it to
  `A_t` (plan.md:259).
- **No band term.** `simultaneous=True` is the default for both estimators (`blip.py:944`,
  `structural.py:1469`). Add `band_bytes` as J2d does (`_memory_guard.py:1805-1826`).
- **Smaller omissions.** Every node's `phis` and `node_weights` are alive from `_evaluate`. The
  final phase (`_estimates` copies curves, the bands, `NodeFits`) is not a term.

**Fix.** Rewrite both tables from the code, so that every array above maps to a declared term,
with the composition `max(A_t, A_t_res + P_t) + R_t`. Count `slim` as a fitted fraction of each
earlier node's stage-A draw. Make the pilot phase-instrumented (as `prefprobe.py` does), and
reconcile each phase against its terms before the grid runs.

---

## Majors

### M1. The grid leaves out the default `n_folds=10`, and the range list is partial

Both estimators default to `n_folds=10` (`blip.py:935`, `structural.py:1463`). The grid has
K ∈ {2, 5}, and `kept` is linear in K. Section 3's "outside the grid" list leaves out several
axes:

- for `BlipProjection`: K, T (fitted 2-3) and width;
- for SNMM: K, T, width, levels and n.

It also says "more than three causes", while only 2 are measured.

**Fix.** Put the centre at K = 10, or add K = 10 fitted cells at all three `n`. Derive the range
list from the fitted bounds of every field.

### M2. The SNMM terms leave out the regimens

Each declared static regimen keeps a level curve and two estimate curves. `_regimen_inputs`
builds `n x p_t` per node for every regimen, inside one dict comprehension
(`structural.py:768-806`, `:2620-2634`). R can be `2^T`.

**Fix.** Add `R` and `R * sum p` terms and a regimens cell. Also add a cell for
`continuous_treatment`, or mark it outside the range. Fit a per-worker share for the J = 2 and
J = 4 cells (as `WORKER_SHARE` does), not only the shared baseline.

### M3. Two exactness claims are false as written, and one exact route is available

- **`quasi_loglik` on `(r, n_obs)` is not "the same doubles in the same order"**
  (plan.md:133-135). NumPy reduces a 2-D array row by row. `sums2.py` found the elementwise
  values bit-equal in 50/50 trials, but `np.sum(2-D) != np.sum(ravel)` in 15/50.
- **`total_weight = r * sum(loss[mask])` differs from the flat sum** in 18/50 trials
  (plan.md:163).
- **Fix for both.** Pass ravelled C-contiguous views with a materialized flat weight
  (`np.tile(loss[mask], r)`, O(n r)), and sum `total_weight` over that flat vector.
- **An exact route for the scores.** The kron `score_columns` and `score_scale` are sequential
  axis-0 reductions. `np.cumsum(c, axis=1)[:, -1] / (n r)` reproduces both bit for bit
  (`sums.py`: 0/50 mismatches), while the planned `sum(axis=1)` does not. Using it leaves the
  BLAS gradient and Hessian sums as the only rounding difference, which makes C1's near ties
  rarer.

### M4. C1's near-tie rule is too narrow and incomplete

- **(a) The band is narrower than the score's own rounding.** A band of `1 +/- 1e-8` of `tol`
  sits below that rounding: the kron score is a sequential sum over `N = n r` rows, whose
  rounding error relative to the scale can approach `tol = 1e-10` at N of about 7e5. Either
  derive the band from the measured gap between the two paths' traces at that iteration (times
  4), or adopt M3's exact scores.
- **(b) Missing tie statistics.**
  - the line-search acceptance margin (`iterative.py:1478-1487`);
  - the inner step test (`:1490`);
  - the condition threshold `1/_ILL_CONDITIONED` (`:176-181`), whose `singular_hessian` is
    sticky;
  - `_classify`'s pinned share of 0.01 and its separation threshold (`:1346-1356`).
- **(c) The run needs a second fit.** Comparing estimates, standard errors and intervals needs a
  second full fit per replicate; a per-solve hook gives only solve-level gaps. Say so, double
  the cost estimate, and state what bound the estimates get on a replicate with a recorded near
  tie.

### M5. The C2 prefix-phase bar can fail while the fix works

"Reset the peak, read it after" gives an absolute peak, and that includes 365 to 526 units
already resident (probe). At k = 4 the ratio of 50% is then out of reach.

**Fix.** Define the bar on the increment above `tracemalloc` current at entry. Make
`c2-predictions.md` use the full B2 terms, not only `3.75 D + 0.85 D`.

---

## Minors

- **m1. The guard must build its own counts.** With `_check_memory = False`, `_preflight`
  computes no counts (`estimator.py:8582-8597`), so the guard must rebuild the `fit_counts`
  keyword arguments. Factor one helper that both paths call. In the pre-pass:
  - use the declared weight without kappa, as `_plan_prepared` does (`blip.py:1888-1891`), and
    state why the refusals don't change (kappa is finite and positive);
  - wrap each node in `_at_node`, so the messages match;
  - use `preview=False`.
- **m2. The pre-pass cost is not stated.** With the default learners, each node's sub-panel is
  now built three times: in the cost-check preview (`_cost_check.py:373-382`), in the pre-pass
  and in the fit. The blip's `planned_fits` should skip its prediction under a preview inside a
  fit, as `estimator.py:8583` does. C2's R0 bars cover the time.
- **m3. J > 1 needs a process-tree measurement.** `tracemalloc` and `RUSAGE_SELF` (the precedent
  in `x169_f2_memory/p06.py:47`) don't see loky workers. Specify how the J > 1 cells measure the
  whole process tree, for example a cgroup `memory.peak` or psutil sampling.
- **m4. One fixture can't be reached.** The "all-zero design" fixture is unreachable: `mask.any()`
  is required and `r >= 1` under `if active` (`_prefix.py:614`, `iterative.py:701`). Assert the
  precondition instead.
- **m5. The 1M fallback trusts an extrapolated prediction.** Gate the run on the measured 300k
  peak scaled by n as well. Run it under a memory cap so that an out-of-memory kill can't take
  the shared container down.
- **m6. The `VmHWM` bar needs a tolerance.** "Whole-fit `VmHWM` candidate <= main" needs one
  (for example 1% or 20 MB) where the prefix phase does not set the peak.
