# X168-F7 fix plan, rev 3: cut the drift loop's working set and guard `SurvivalDRTMLE`

Finding: [X168-F7](../../../../external-review/library-audit-2026-12-06/findings/X168-F7.md)
(major, memory). The work is based on cleverly-tmle `main` bcaa3232, and coding starts after a
rebase on current main. Owner: X168's fix thread. `drift.py` has no other open work. X137 (F5) is
changing the hazard nuisances that `SurvivalDRTMLE` starts from; its PR touches `hazard.py`,
`pooled_hazards.py` and `_memory_guard.py`. The guard part here adds one term beside F6's pooled
term, and is rebased on X137's PR if that merges first. Plan review 1 (Opus, medium,
`plan-review-1.md`) approved with changes, folded into rev 2; its re-review approved rev 2 with
changes R1 to R8, folded into rev 3.

## Problem (traced at n 30,000, 20 intervals, p 100; `probes/p22_drift_memory.py`)

- The whole fit peaks at 483 MB traced, which is 19.9 designs.
- About 124 MB is live when `run_drift` starts: the data container, the mechanism and the
  hazards. Hazard `LTMLE` holds the same arrays, so they belong to F5's scope.
- `target_drift` at horizon 20 adds up to 287 MB on top. Of that, 192 MB is `fit_coefficients`'s
  `r` and `l_terms` (`drift.py:510-513`): two lists of tau arrays of n x tau, or 2 n tau^2
  floats. Both are triangular:
  - `r[k]` is zero in columns before `k`;
  - `l[t - 1]` is zero in columns `t` and later. `clever_covariates` reads only `[:, :t]`.
- The rest of the 287 MB is about 20 arrays of n x tau: the state copies, the reductions, the
  covariates (`:652`, `:657`), the submodel stacks (`:791`, `:796`) and the bounds.
- Between calls, `run_drift` keeps the previous call's `DriftFit` bound (`fit`, `:1492`) while the
  next call runs. That is about 5 arrays of n x tau.

X106 J3 (comparison plan, "Assessed and not taken") rejected triangular storage. Dropping the
zero columns changes NumPy's pairwise grouping in `.sum(axis=1)` once tau >= 8, so the result
was not bitwise. The design below keeps the summed array full width, which avoids that.

## Change A: packed coefficients, bitwise

1. `_Coefficients.r[k]` becomes the `(n, tau - k)` block of columns `k..tau-1`, and
   `_Coefficients.l[t - 1]` the `(n, t)` block of columns `0..t-1`. `fit_coefficients` writes the
   same values into the packed blocks (`r[k][:, t - 1 - k]`, `l[t - 1][:, k]`).
2. `clever_covariates` keeps one C-contiguous `(n, tau)` scratch. For each `k` it writes the
   products with `out=`:
   - `np.multiply(r[k], weight[:, k:], out=scratch[:, k:])`;
   - `np.multiply(0.0, weight[:, :k], out=scratch[:, :k])`.

   The second write gives the old elements exactly, including signed zeros. `weight` is finite,
   since `pi` is bounded. `.sum(axis=1)` over the C-contiguous scratch therefore repeats the old
   reduction. `h_l` already reads `l[t - 1][:, :t]`, which is exactly the packed block, so it is
   unchanged.
3. `target_drift` binds `reductions.records` and then drops `reductions` after `release_all()`.
   `release_all()` already empties the regression cache. What dropping the object frees is its
   `c_g` / `pi`, `c_h` and `survival` arrays and the initial `_State` it references, about 24 MB
   at 30k.
4. The loop drops the previous `Covariates` before forming the next one, about 14 MB.
5. `run_drift` deletes `fit` once the `RegimenFit` is built. `base`, `clever`, `view` and `pairs`
   are left alone: `RegimenFit` and the fit cache hold them, so dropping the name saves nothing.

Expected at 30k with tau 20, measured by the review:

| part | before | after |
| --- | --- | --- |
| packing | | about 91 MB saved |
| `reductions` and the previous `Covariates` | | about 38 MB saved |
| `target_drift` peak above its start | 287 MB | about 155 MB |
| drift phase | | about 6.4 designs |
| drift phase at 1M | about 9.6 GB | about 5.2 GB |

The whole route stays over 8 designs until F5's residuals close: the base live at `run_drift`
is F5's. The finding's disposition records that split.

Assessed and not taken:

- `float32` storage changes the estimates.
- Recomputing the reductions each iteration multiplies the kernel fits, which are the slow part.
- Row-blocking the loop does not help: each submodel's epsilon is a logistic fit over all rows,
  so every iteration needs the covariates of every row.

## Change B: a memory guard for `SurvivalDRTMLE`

**Where the term sits.** `SurvivalDRTMLE` stays in the `hazard_one_node` family, and a separate
`drift_bytes` term is added, as F6 added `pooled_bytes`. `FitCounts` gains `drift: int = 0`, the
largest horizon. Horizons and arms do not enter: the arms and horizons run one after another and
each frees its working set. The field is set only when the
estimator is a `SurvivalDRTMLE` with `guard=("Q", "g")`. With `guard=()` the fit is hazard
`LTMLE`, so `drift` stays empty and the prediction equals `LTMLE`'s byte for byte. A pooled
`SurvivalDRTMLE` keeps F6's pooled term and stays in the pooled range.

**The term.**

    retained = c_ret_0 + 8 n (c_ret_w * width + c_ret_T * T + c_ret_wT * width * T)
    drift    = 8 n (tau (tau + 1) + c_drift * tau + c_view * T)      the run_drift phase peak

`retained` is the bytes live at `run_drift` entry. The `width * T` term is included because
the fit cache can hold per-node histories; the LP sets it to zero if nothing needs it. Here `tau`
is the largest horizon. The call's draw part becomes `max(draw, pooled, retained + drift)`,
composing with F6's merged pooled term.
`repeats` is forced to 1 and the bootstrap is refused (`BOOTSTRAP_REFUSAL`), so no other form is
reachable. The workers term keeps `draw`: `run_drift` runs in the parent after the fold workers
return, and only loky's `started` baselines persist.

**Calibration.** The J2d instrument is used as in F6, with scripts and records in `cal/` here and
records copied to `tests/diagnostics/x106_j2d_memory/drift/`. Each cell records the live bytes
at `run_drift` entry, the `run_drift` phase peak above it, and the whole traced peak. Two
separate LPs fit `retained` against the entry bytes and `drift` against the phase peak, each
with J2d's 3.5 ceiling. Fitted cells (one worker, 2 arms, folds 10 unless stated, about 20 cells):

- n 5,000, 20,000 and 100,000, crossed with T 4, 8 and 20 (horizons = the grid's checkpoints, so
  tau = T), at width 5 and 101;
- cells where the drift phase sets the peak: T and tau 40 and 60 at width 3 to 5, n 5,000 and
  20,000;
- tau < T: T 20 with horizons (4, 8);
- one horizon: T 20 with horizons (20,).

Check cells:

- T 12 at 50,000;
- in sample;
- a pooled hazard cell;
- a tau < T cell at another n;
- an uncensored cell (`censored=0`).

Pass: every check cell's `MARGIN` x prediction covers its traced peak, and none exceeds 3.5. The
whole-call over-prediction is reported for every cell. Run time is about 1.5 to 2 hours: the
100k x tau 20 x width 101 cells take about 5 to 10 minutes each under `tracemalloc`.

**Range.** `DRIFT_RANGE` holds the fitted bounds of n, T, tau, width and folds. For a drift fit,
its T bound replaces `FITTED["hazard_one_node"]`'s T bound in `outside_range`. Every other
`RANGE_FIELDS` field keeps the family's box. `tau` is not a `RANGE_FIELDS` field, so a separate
clause in `outside_range`, reading `counts.drift`, gates it against `DRIFT_RANGE["tau"]`. A fit outside the box is noted, not
refused, as everywhere in the guard.

**The keyword.**
- Remove the refusal in `DRTMLEMethod.estimator_kwargs` (`methods.py:2515-2516`) and the
  constructor's (`drift.py:1715`).
- Update the `memory_budget_refusal` text and the `Runtime` docstring.
- Set `_retention_guard = True`.

## Tests

- **Bitwise (Change A)** in `tests/unit/test_drift_retention.py`, which today assumes the
  full-width layout:
  - its baseline comparison, the `x[:, k]` read of `new.l`, the baseline swap and the `fixed`
    constant are reworked for the packed layout;
  - the comparison unpacks to full width and then compares bitwise, sign bits included;
  - a new verbatim copy of today's `clever_covariates`, compared on `Covariates` at tau 4, 9, 12
    and 20, on fixtures with nonzero products;
  - mutation control: skipping the leading-column write, or summing the packed block directly,
    fails at tau 9;
  - a whole-fit check that `psi` and the influence curve are byte-identical. It runs the fit
    twice, once as shipped and once with verbatim baseline copies of `fit_coefficients` and
    `clever_covariates` monkeypatched in. No digests are committed, so the test does not break
    when a library's rounding moves. A one-off digest comparison of main against the branch is
    in `cal/` as evidence only.
- **Memory witness.** At 2,000 units with tau 12, sum `nbytes` over the `_Coefficients` arrays
  (`a`, `c`, `r`, `l`). This is not `tracemalloc`.
  - It asserts equality with `8 n (tau (tau + 1) + 2 tau)`, which is 180n floats at tau 12,
    against 312n before the change.
  - It asserts that every block owns its data (`base is None`), so full-width views cannot pass.
- **Weakref tests.**
  - The first `DriftFit` is dead when the second `target_drift` call is entered.
  - The `_Reductions` is dead by the first `clever_covariates` call.
- **Guard.**
  - Arithmetic witnesses:
    - the drift term grows as `tau (tau + 1)`;
    - `guard=()` and hazard `LTMLE` predict byte for byte alike;
    - a pooled drift fit keeps its pooled term;
    - `n_jobs > 1` leaves the workers term at `draw`.
  - Refusal at `max_memory_bytes=1` names `SurvivalDRTMLE`. The preview and `planned_fits` carry
    the prediction.
  - Traced witness at a cell where the drift phase sets the peak (for example 2,000 units, T and
    tau 50, width 3):
    - it asserts `retained + drift > draw` at that cell, and `MARGIN * prediction >= peak`;
    - zeroing the drift term must fail it;
    - its run time is measured and must stay under 20 s, in the library tier (every
      interpreter), checked against `tests/ci-budget.json`.
  - Record replay from `drift/` within [1, 3.5].
  - Rewritten refusal tests: `test_longitudinal_memory_guard.py:1681` and
    `test_method_engine_options.py:609`, `:622`.
- **Harness rerun.** The R0 cell and the n ladder (10k to 300k) on the branch. Report the peak in
  designs, the 1M extrapolation, and the prediction against the measured RSS rise.

## Docs

- `docs/technical-reference/longitudinal-tmle.md` "Memory":
  - move `SurvivalDRTMLE` from the uncovered list into the covered one;
  - add a "Drift-corrected fits in the guard" subsection with the term and its generated table.
- The `SurvivalDRTMLE` docstring: drop "the memory guard ... does not check this fit".
- `docs/user-guide/run-time-and-memory.md`: the list of fits that refuse `max_memory_bytes=`.
- `docs/.../scope-and-refusals.md` (about line 812) and the prediction-counts table in the
  technical reference.
- Say in the docs that the drift term sets the prediction only at long horizons (T 40 and up on
  narrow designs). Elsewhere the nuisance draw dominates.
- Run `python -m tests.docs_impact`, `python -m tests.prose` and `nox -s docs`.

## Studies

None move. Change A is bitwise and the guard changes no estimate. The `SurvivalDRTMLE` study
artifacts are unaffected (the PR states "study moved: none").
