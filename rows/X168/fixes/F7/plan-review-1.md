# X168-F7 fix plan, review 1 (2026-12-07)

Reviewed: `plan.md` rev 1 against cleverly-tmle `main` bcaa3232 (`drift.py`, `_memory_guard.py`,
`estimator.py:8035`, `methods.py`, `tests/unit/test_drift_retention.py`,
`tests/unit/test_longitudinal_memory_guard.py`, `tests/unit/test_method_engine_options.py`), the
finding and its review, and the F6 plan's pattern. Two checks were run: a NumPy 2.5.5 script
comparing the old product sum with the packed product written into a full-width scratch, and
`_memory_guard.predict` on the finding's cells with today's `hazard_one_node` constants. No test
suite was run.

## 1. Change A: is it bitwise?

**Yes, as designed.** Checked by script at tau 4, 9, 12 and 20, n 2,000. The script used random
triangular `r`, weights with `inf`, `NaN` and negative rows, and a reused `np.empty` `(n, tau)`
scratch filled with `np.multiply(0.0, w[:, :k], out=scratch[:, :k])` and
`np.multiply(packed[k], w[:, k:], out=scratch[:, k:])`. `scratch.sum(axis=1)` matched the old
`(r[k] * w).sum(axis=1)` byte for byte at every tau. Summing the packed product directly differed
at every tau. At tau 4 it differed only because of the injected non-finite rows: on finite inputs
below tau 8 the sum is sequential, and leading `+0.0` terms change nothing.

- Elementwise multiplication is exact and does not depend on layout. The old product is a fresh
  C-contiguous `(n, tau)` array, and a full-width C-contiguous scratch reduces with the same
  pairwise grouping. The plan should require that the scratch is a C-contiguous `(n, tau)` array,
  not a column view of a wider buffer, and that it is written with `out=`. Without `out=`, two
  temporaries are allocated per `k`.
- Signed zeros and NaN: `0.0 * w` reproduces `(+0.0) * w`, including `-0.0` for a negative `w` and
  `NaN` for an infinite `w`. On reachable inputs this does not matter. `resolve_cumulative_g_bounds`
  enforces `0 < lower`, so `pi > 0`, and `raw` is in [0, 1], so `weight` is finite and nonnegative.
  `0.0 * w` is then always `+0.0`, and filling with `0.0` would be equivalent. Keep the multiply,
  which is robust and cheap. But the plan's "signed zeros included" is not something a fixture can
  witness, so do not list it as tested.
- A reused scratch must have its leading columns rewritten for every `k`, because the previous
  `k` left nonzero products there. The bitwise test catches a missed reset on a nonzero fixture.
  Name it as a second mutation control: skipping the `:k` write must fail.
- **h_l claim: correct.** The old code reads `l[t - 1][:, :t]`, a strided view. The product with
  `_ratio(...)` is a fresh C-contiguous `(n, t)` array, exactly what the packed `(n, t)` block
  gives. No scratch is needed.
- Index mapping `r[k][:, t - 1 - k]` and `l[t - 1][:, k]`: correct. The `drift=False` early return
  and the skipped `e_R(k) == 0` branches stay zeros in the packed form.

**Readers of `_Coefficients.r` / `.l` that the plan misses.** In `src` the only reader is
`clever_covariates`, and `test_survival_drtmle.py:198` calls the pair consistently. But
`tests/unit/test_drift_retention.py` breaks:

- `_baseline_fit_coefficients` (pre-J3a) returns full-width `r`/`l`.
- `_assert_same` compares `r` and `l` bytes, so every `test_carried_products_*`,
  `test_held_factors_*` and `test_another_e_a_index_*` case fails.
- `test_held_factors_skip_the_same_branches` reads `x[:, k]` on `new.l`. That is an IndexError
  once `l[t - 1]` has `t` columns and `k >= t`.
- `_with_baseline` patches only `fit_coefficients`, so the packed `clever_covariates` would receive
  full-width blocks. `r[k] * weight[:, k:]` then raises a broadcast error in
  `test_target_drift_is_the_baseline_target_drift` and `test_the_public_fit_is_the_baseline_fit`.
- `test_regressions_are_released_after_the_products` hardcodes `fixed = 2 * tau * tau * array`
  and says so in its docstring. It would still pass, but it would no longer describe the code.

The plan must say how this module changes. Options are to pack the baseline's output in
`_assert_same` (compare `old.r[k][:, k:]` and `old.l[t - 1][:, :t]`, and assert that the dropped
columns are exactly zero), add a baseline `clever_covariates` to `_with_baseline`, and fix
`fixed`. The new bitwise tests belong in this module, not in a new file. A new module would also
need a `tests/tiers.py` entry.

## 2. Memory arithmetic, and what else is cheap

- **Packing saves 91 MB, not 96, at 30k and tau 20.** Packed storage is `n tau (tau + 1)` floats,
  100.8 MB against 192 MB. The diagonal stays, so the saving is not exactly half. The plan's
  downstream numbers already use 91: 287 - 91 = 196. Correct the headline.
- 483 → about 365 MB whole fit, and drift-owned 196 MB × 33 ≈ 6.5 GB at 1M: plausible.
- **196 MB is still 8.0 designs** (a design is 24 MB at 30k × 100). The drift phase alone sits on
  the 8-copy line. It clears the 8 GB line but not the 8-copy line, so do not claim it is "under".
- **Cheap cuts the plan misses, each result-neutral:**
  1. `target_drift` keeps `reductions` alive for the whole loop, but only `reductions.records` is
     read after `fit_coefficients`. The object holds `c_g`/`pi` and `c_h`, which are `n × (tau + 1)`
     each. It also holds `survival` through the view `s_tau = survival[:, tau]`, and the initial
     `_State` (`g_r` and `h` copies, `n × (T + 1)` each). That is about 5 `n × tau` arrays, about
     24 MB at 30k and tau 20. Take `records` and drop `reductions` right after `release_all()`.
  2. In the loop, the previous `Covariates` (`h_r`, `h_l`, `z`, 3 `n × tau` arrays, about 14 MB)
     stays bound while `clever_covariates` builds the next one. Delete it after `fluctuate_once`.

  Together these bring the drift phase to about 158 MB (6.5 designs) and the whole fit to about
  325 MB.
- **Two of the plan's cuts save nothing.** Dropping `base` and `clever` is a no-op: every
  `RegimenFit` keeps `hazard_clever = base[:, :t]`, a view, so `base` lives as long as the fits.
  The `view` and `initial_survival` drops only shorten an overlap during the next arm's
  `paper_view`. The plan should not count them. `pairs` cannot be freed either:
  `cumulative_with_unbounded` returns `cached(...)` arrays, so `del pairs` releases nothing.
  `c_view` must therefore count `pairs`, `base` (plans × T) and the per-fit influence curves
  (plans × horizons × n).

## 3. Change B: the guard

**(a) A new family `"drift"` is the wrong shape.** `CONSTANTS`, `WORKER_SHARE`, `FITTED`,
`EXTENSIONS` and `POOLED_FAMILIES` are all keyed by family. A new family therefore needs a whole
J2d draw calibration over every term. It would also put a `hazard_pooling="pooled"`
`SurvivalDRTMLE` fit outside range, because `"drift"` is not in `POOLED_FAMILIES`.

"The `hazard_one_node` draw without the targeting walk" cannot be built from the existing
constants. The LP fitted whole-draw peaks to count terms, and no term belongs to the targeting
phase.

Do it the F6 way instead:

- keep `family="hazard_one_node"`, whose full draw is a conservative bound on the nuisance phase;
- add a `FitCounts.drift` field (the largest horizon, 0 when `guard=()`) and a `drift_bytes`
  term beside `pooled_bytes`;
- record the guarded phase in `Prediction`.

`guard=()` (hazard LTMLE) must predict exactly what `LTMLE` predicts. It becomes guarded for the
first time, so add a test for it.

**(b) The drift term never binds in the proposed grid.** `predict` with today's constants at n 30k,
T 20, width 101, 10 folds and horizons (5, 10, 15, 20) gives `draw` = 707 MB and a prediction of
954 MB. The finding measured 483 MB pre-fix, and the fix gives about 365 MB. At width 6 the draw
is 349 MB. So `max(draw, retained + drift)` equals `draw` throughout a grid capped at tau 20.

In units of 8n bytes, the draw's T terms are about 67 per node, against
`tau² + (1 + c_drift) tau + c_view T` for the drift phase. The drift phase passes the draw only
at T ≥ about 45 on narrow designs.

Consequences:

- an LP on whole-call peaks leaves `c_drift` and `c_view` unconstrained (zero fits);
- the traced witness at 2,000 units, T 12, width 50 cannot fail when the drift term is zeroed
  (draw 22 MB against a drift phase of about 10 MB);
- the guard turned on as it stands would already cover every measured cell.

The plan must:

1. fit the drift-phase constants against the **`run_drift` phase's own traced peak**, and
   `retained` against the live bytes at `run_drift` entry, as two separate fits. The instrument
   already wraps `run_drift`.
2. add fitted cells where the phase binds: T and tau of 40 and 60 at width 3–5, small n.
3. move the witness and its zero-the-term mutation to such a cell, or assert the phase prediction
   against the phase peak directly.
4. report the whole-call over-prediction ratio at the finding's cells. With MARGIN it is about 2.6
   at 30k and p 100 after the fix, which is near the 3.5 ceiling at small widths.

**(c) Identifiability.** The grid sets T = largest horizon and always reports every horizon, so
`c_drift · tau` and `c_view · T` are collinear, and the horizon count, which drives the per-fit
curves, is never varied. Add cells with tau < T (for example T 20, horizons (4, 8)) and with one
horizon against all.

**(d) Phases and the max form.** The max form is right for the parent process: the nuisances are
retained, and the mechanism and hazard transients end before `run_drift`. With `repeats == 1`
forced and the bootstrap refused (`BOOTSTRAP_REFUSAL`), the general `r` form and the bootstrap
clause are dead code. State `max(draw, retained + drift)` and drop the rest.

The worker clause is wrong. `run_drift` runs in the parent after the fold workers return, so the
workers term must use `draw`, not `max(draw, retained + drift)`. Only the `started` baselines
(loky keeps its workers alive) persist into the drift phase. As written, `n_jobs > 1` at large
tau over-counts by `j · w · drift`.

**(e) Range box.** `FITTED["hazard_one_node"]` covers T 2–8 and horizons 1–8. Every drift fit at
T 12–20, inside the new calibration, would therefore be noted as out of range by the family box.
Define the rule for `outside_range` on a drift fit: the `DRIFT_RANGE` fields replace the family's
T and horizons bounds, and the other fields keep the family's.

**(f) Check cells.** T 12 at 50k and in-sample each move only the nuisance side, and both lie
inside the fitted box on every axis. Keep them. Add a pooled-hazard cell (`POOLED` composes with
the drift phase), a tau < T cell, and a held-censoring or uncensored cell (`censored=0`). The RSS
harness rerun is the out-of-box check (300k). Give the calibration's run time; the 100k × tau 20
× width 101 cells are about 5–10 minutes each under tracemalloc.

**(g) Accepting `max_memory_bytes=`.** This is correct once `_retention_guard = True`:
`check_fit` reads `estimator.max_memory_bytes`. The old comment's reason ("read by nothing")
stops holding, and the path limit stays unreachable for static arms. The plan names the wrong
place to change, though. `methods.memory_budget_refusal` has no per-estimator entry. The refusal
lives in `DRTMLEMethod.estimator_kwargs(longitudinal=True)` (`methods.py:2515-2516`:
`_refuse_unguarded_memory` and `del kwargs["max_memory_bytes"]`), and both lines must go so that
the budget passes through. Also update:

- the `memory_budget_refusal` text (`methods.py:1513`) and the `Runtime.max_memory_bytes`
  docstring (`methods.py:1154`), which list the guarded fits;
- the `_retention_guard` class comment.

Note in the PR that a `SurvivalDRTMLE` fit is now refused by default against the memory
available.

## 4. Tests and docs

Tests to add or change:

- the `test_drift_retention.py` rework above;
- `test_longitudinal_memory_guard.py:1681-1685`, which asserts
  `not SurvivalDRTMLE._retention_guard`;
- `test_method_engine_options.py:609-613` and `:622-627`, the engine and `DRTMLEMethod` refusal
  cases; the latter remains for `CollaborativeTMLEMethod` only;
- the 1.5 retention test.

The weakref test is right. Assert at the second call's entry, through a spy, that the first
`DriftFit` is dead.

Specify whether the `fit_coefficients` memory witness measures retained or peak bytes. Measured
retained with `reductions` alive, the `e_L`, `e_R`, `e_A` and `q` cache adds `(2 tau + 2) n`, and
`n tau (tau + 1) + 4 n tau` fails at tau 12: 206 > 204. Measure after `release_all()`, or bound
`+ 6 n tau`.

Add a whole-fit byte check that runs `test_survival_drtmle.py`'s exact-law drift-identity tests
unchanged. "At main against the branch" is a one-off and not a committed test. The committed
comparison is the verbatim-baseline monkeypatch.

Docs the plan misses:

- `docs/technical-reference/scope-and-refusals.md:812`, the `max_memory_bytes=` refusal row,
  which names `SurvivalDRTMLE`;
- the "What the prediction counts" table in `longitudinal-tmle.md`, which needs a drift row;
- `tests/docs_map.py` and `tests/tiers.py`, if a new test module or a generator output lands.

## 5. Scope

Nothing needs refusing. Change A is result-neutral and needs no study rerun; "study moved: none"
holds. Keep the rebase note on X137, since both touch `_memory_guard.py`. If (b) shows that the
drift term binds only at T ≥ 40, say so in the docs rather than implying that the term drives
typical predictions.

## Verdict: approve with changes

Required changes:

1. Rework `tests/unit/test_drift_retention.py` for the packed layout: compare packed against
   sliced baseline output with a zero check on the dropped columns, add a baseline
   `clever_covariates` to `_with_baseline`, fix the `x[:, k]` read and `fixed`. Put the new
   bitwise tests there. Require a C-contiguous `(n, tau)` scratch written with `out=`, and add the
   skip-the-`:k`-write mutation control.
2. Correct the packing saving to about 91 MB, and say that the drift phase stays at about 8.0
   designs. Add the two cheap cuts: drop `reductions` after `release_all()` (about 24 MB), and
   drop the previous `Covariates` in the loop (about 14 MB). Remove the claimed savings from
   `base`, `clever`, `view` and `pairs`, which are held by `RegimenFit` or the fit cache.
3. Replace the `"drift"` family with a separate `drift_bytes` term on the `hazard_one_node`
   family, F6-style. `guard=()` predicts exactly as `LTMLE`. A pooled fit stays in range.
4. Fit `retained` on the live bytes at `run_drift` entry and `drift` on the `run_drift` phase
   peak, separately. Add fitted cells at T and tau 40–60 on narrow designs where the phase binds,
   and cells with tau < T and with fewer horizons. Report the whole-call over-prediction at the
   finding's cells.
5. Move the traced witness and its zero-the-term mutation to a cell where the drift phase binds.
6. Use `max(draw, retained + drift)` with `draw` alone in the worker term (plus `started`). Drop
   the repeats and bootstrap generality, which the refusals make unreachable.
7. Define how `DRIFT_RANGE` and `FITTED["hazard_one_node"]` combine in `outside_range`.
8. Remove the refusal in `DRTMLEMethod.estimator_kwargs` (`methods.py:2515-2516`). Update the
   `memory_budget_refusal` text, the `Runtime` docstring, `scope-and-refusals.md:812`, the
   prediction-counts table, and the tests at `test_longitudinal_memory_guard.py:1681` and
   `test_method_engine_options.py:609,622`.
9. Say whether the `fit_coefficients` witness measures retained or peak bytes, and where, so that
   its bound holds with the `e_*` cache.

## Re-review (rev 2)

Checked against cleverly-tmle `main` 90ae450c (bcaa3232 plus the F6 merge; `methods.py`'s
refusal is now at `:2540-2541`). No tests were run.

**Review 1's changes.** Items 1, 2, 3, 4, 5, 8 and 9 are addressed. Items 6 and 7 are addressed
in part (R5 and R7 below). The packing arithmetic holds. `a` and `c` are `n x tau` each, and
packed `r` and `l` are each `n tau (tau + 1) / 2`, so the witness value
`n (tau (tau + 1) + 2 tau)` is exact: 180 n floats against 312 n before the change at tau 12.

**Required changes.**

- **R1.** The whole-fit check must not compare against "digests recorded at main". Committed
  float digests break whenever a library changes its rounding, which CLAUDE.md forbids. Use the
  verbatim-baseline monkeypatch: `_with_baseline` with the baseline `fit_coefficients` and
  `clever_covariates`, in `test_the_public_fit_is_the_baseline_fit`.
- **R2.** The coefficients witness is an `nbytes` sum, not a `tracemalloc` measurement. Assert
  that it equals `8 n (tau (tau + 1) + 2 tau)`. Also assert that every `r[k]` and `l[t - 1]` owns
  its data (`base is None`). Without that, column views of full-width arrays pass the witness
  while still retaining `2 n tau^2`.
- **R3.** The rationale for Change A.3 is wrong. `release_all()` already empties the `e_*` and
  `q` cache, and `(2 tau + 2) n` comes to about 10 MB, not 24. Dropping `reductions` frees
  `c_g`/`pi`, `c_h`, `survival` (held through `s_tau`) and the initial `_State` copies, which
  are `n x (T + 1)`, full T. `DriftRecord` is built after the loop from `reductions.records`, so
  bind `records = tuple(reductions.records)` before the drop.
- **R4.** The weakref test must assert the death of each object at a point where a late
  release would still be caught:
  - the previous `DriftFit` dead at the second `target_drift`'s entry, through a spy;
  - `_Reductions` dead at the first `clever_covariates` call.

  "Before the next `target_drift` returns" cannot fail.
- **R5.** F6 is merged. State the composed form: `kept = max(draw, pooled, retained + drift)`,
  with `Prediction.drift` added and the worker and bootstrap terms kept at `max(draw, pooled)`.
- **R6.** `FitCounts.drift` carries horizons and arms that the term never reads. Make it the
  largest horizon, or add the terms that read those counts:
  - `plans * T` for `base`;
  - `plans * len(horizons)` for the influence curves.

  At a fixed 2 arms, `c_view` silently absorbs both. `retained` has no `T * width` term, but the
  draw has `Tp` and the data container holds node designs. Add the term, or show that the LP
  needs none by crossing width with T in the grid.
- **R7.** `tau` is not in `RANGE_FIELDS`. Say that tau is checked against `DRIFT_RANGE["tau"]`,
  and either drop n, width and folds from `DRIFT_RANGE` or say what they gate.
- **R8.** The traced witness must assert its precondition, `retained + drift > draw`, at its
  cell. T 50 sits near the crossover of about 45. Also give its run time: tau 50 means about
  5,000 kernel fits per arm. Then place it in a tier and within `ci-budget.json`.

Not blocking: the 1.5 to 2 hours excludes the cost of the T 40 and T 60 cells.

**Verdict: approve with changes (R1–R8).**
