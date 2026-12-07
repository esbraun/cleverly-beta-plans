# X168-F7 fix plan, rev 1: cut the drift loop's working set and guard `SurvivalDRTMLE`

Finding: [X168-F7](../../../../external-review/library-audit-2026-12-06/findings/X168-F7.md)
(major, memory). The work is based on cleverly-tmle `main` bcaa3232, and coding starts after a
rebase on current main. Owner: X168's fix thread. `drift.py` has no other open work. X137 (F5) is
changing the hazard nuisances that `SurvivalDRTMLE` starts from; its PR touches `hazard.py`,
`pooled_hazards.py` and `_memory_guard.py`. The guard part here adds one new term and one family,
and is rebased on X137's PR if that merges first.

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
2. `clever_covariates` forms each product row in one reusable full-width `(n, tau)` scratch:
   - columns `k..` get `r[k] * weight[:, k:]`;
   - columns `..k` get `0.0 * weight[:, :k]`.

   That makes the same element values as before, signed zeros included. `.sum(axis=1)` over the
   scratch then repeats the old reduction exactly. `h_l` uses the same scratch over `:t`, where
   the old code already sliced to `[:, :t]`, so its sum is already full width over `t` columns and
   needs no scratch.
3. `run_drift` deletes `fit` (and the per-horizon `clever` view) once the `RegimenFit` is built.
   After each arm it drops `view`, `base` and `initial_survival`.

Expected at 30k with tau 20: about 96 MB less from the packing, plus about 24 MB less carried
between calls. `target_drift`'s peak above its start goes from 287 to about 196 MB, and the whole
fit from about 483 to about 365 MB (15 designs). Of what remains, about 124 MB plus the mechanism
and hazard transients is F5's. The drift-owned part extrapolates at 1M from about 9.6 GB to
about 6.5 GB, under the 8 GB line. The whole route stays over 8 designs until F5's residuals
close; the finding's disposition records that split.

Assessed and not taken:

- `float32` storage changes the estimates.
- Recomputing the reductions each iteration multiplies the kernel fits, which are the slow part.
- Row-blocking the loop does not help: each submodel's epsilon is a logistic fit over all rows,
  so every iteration needs the covariates of every row.

## Change B: a memory guard for `SurvivalDRTMLE`

- Set `_retention_guard = True` on `SurvivalDRTMLE`, and accept `max_memory_bytes=`: remove the
  refusal at `drift.py:1715` and its entry in `methods.memory_budget_refusal`.
- `fit_counts` gets the new family `"drift"`. Its draw is the `hazard_one_node` draw without the
  targeting walk, because the drift loop replaces it. A closed-form drift term is added:

      drift = 8 n (tau (tau + 1) + c_drift * tau + c_view * T)     bytes, tau = the largest horizon

  `tau (tau + 1)` counts the packed `r` and `l`. `c_drift` counts the loop's other n x tau
  arrays, and `c_view` the per-arm view and the `pairs` stacks. The call's prediction is
  `max(r * draw, (r - 1) * draw + retained + drift)`, where `retained` is the nuisance arrays live
  at `run_drift` (mechanism and hazards), as F6's pooled form does. Workers and bootstrap use
  `max(draw, retained + drift)`.
- Calibration uses the J2d instrument, the same way F6 did (`cal/` in this folder):
  - `tracemalloc` peak per phase, wrapping `fit_hazards`, `run_drift` and `target_drift`;
  - 18 fitted cells: n 5,000, 20,000 and 100,000, crossed with T and the largest horizon in
    (4, 8, 20) and width in (5, 101), with folds 10 and 2 arms;
  - 3 check cells: T 12 at 50,000 units, in-sample, and a known treatment mechanism.

  A linear program fits `c_drift`, `c_view` and the `retained` constants against the traced
  peaks, with J2d's 3.5 over-prediction ceiling. Pass: every check cell is covered, and none
  exceeds 3.5 with `MARGIN`.
- A range box (`DRIFT_RANGE`) is added, and `outside_range` notes cells outside it, as F6's
  pooled box does. The generator `tests/diagnostics/x106_j2d_memory/generate.py` gains a
  `drift/` records folder, literals and a reference table.

## Tests

- **Bitwise (Change A).** This follows `tests/unit/test_drift_retention.py`. Keep a verbatim
  copy of today's `fit_coefficients` and `clever_covariates`, and compare `Covariates` and the
  final curve against the packed code. The comparison is bitwise, including the sign bits. It
  runs on fixtures with nonzero products at tau 4, 9 and 12 (above 8, where X106 J3 saw the
  regrouping).
  - Mutation control: summing the packed blocks directly, without the full-width scratch, must
    fail the comparison at tau 9.
  - A whole-fit check that `psi` and the influence curve are byte-identical, on the existing
    `test_survival_drtmle.py` fixtures, at main against the branch.
- **Memory witness.** A `tracemalloc` test at 2,000 units with tau 12 asserts that
  `fit_coefficients` holds at most `n * tau * (tau + 1) + 4 n tau` floats. Today it holds
  `2 n tau^2 + 2 n tau`, so the test fails before the change, and its docstring records the
  pre-fix count. A second test asserts that the previous `fit` is released, by a weakref to the
  first `DriftFit` dying before the second `target_drift` returns.
- **Guard.**
  - Arithmetic witnesses: the drift term grows as `tau (tau + 1)`, and a node-wise hazard `LTMLE`
    call's prediction is unchanged.
  - The guard refuses at `max_memory_bytes=1`, the preview carries the prediction, and
    `planned_fits` carries it too.
  - A traced witness at 2,000 units, 12 nodes and width 50, asserting `MARGIN * prediction >=
    peak`. Zeroing the drift term must fail it.
  - Record replay from `drift/` within [1, 3.5].
  - The old refusal tests for `max_memory_bytes` on `SurvivalDRTMLE` are rewritten, because the
    keyword is now accepted.
- **Harness rerun.** The R0 cell and the n ladder (10k to 300k) on the branch: report peak
  designs and the 1M extrapolation against the finding's numbers, and the prediction against the
  measured RSS rise. This is in-thread, about 30 minutes for R0 plus the 30k and 100k cells. The
  300k cell runs once, about 15 minutes.

## Docs

- `docs/technical-reference/longitudinal-tmle.md` "Memory":
  - move `SurvivalDRTMLE` from the uncovered list into the covered one;
  - add a "Drift-corrected fits in the guard" subsection with the term and its generated table.
- The `SurvivalDRTMLE` docstring: drop "the memory guard ... does not check this fit".
- `docs/user-guide/run-time-and-memory.md`: the list of fits that refuse `max_memory_bytes=`.
- Run `python -m tests.docs_impact`, `python -m tests.prose` and `nox -s docs`.

## Studies

None move. Change A is bitwise and the guard changes no estimate. The `SurvivalDRTMLE` study
artifacts are unaffected (the PR states "study moved: none").
