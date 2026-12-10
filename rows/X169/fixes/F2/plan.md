# X169-F2 fix plan: fit `SurvivalCTMLE`'s pooled censoring candidates from one stack copy, and guard the fit

Finding: [X169-F2](../../../../external-review/library-audit-2026-12-06/findings/X169-F2.md).
Review: [findings review 1](../../findings-review-1.md). Pinned commit: cleverly-tmle `4b50873d`.

## Problem

`_Mechanisms._fit_retention` (`collaborative.py:904`) fits each g2 censoring candidate as one
pooled logistic over every fitted node. At 100k x 100 the full-set candidate peaks 5.24 GB above
the input (about 4.9 copies of the 1.06 GB stack: 1.11M rows x 119 columns). The copies:

1. the per-node block list (`:931`) and its `np.vstack` (`:935`), alive together;
2. `_newton`'s `np.column_stack` with the intercept (`:608`);
3. `_active_columns` (`glm.py:610-633`, called at `:609`): `design[rows] * root[:, None]` and a
   Gram-Schmidt basis of about one more stack;
4. `x = full[:, active]` (`:610`), a copy even when every column is active;
5. the weighted copy for the information matrix in each Newton step (`:617`).

A tracemalloc trace puts the peak at 5.08 stacks, tied between item 3 and the Newton loop, so
fixing only items 1, 2, 4 and 5 leaves about 3 stacks (about 3.2 GB at R0, still over the 3 GB
line). `_retention_guard = False` (`:1733`) and `max_memory_bytes=` is refused, so a fit that
cannot fit is never refused first. Every greedy path ends at the full term set, so every fit
makes this fit at least once per branch.

## Change

1. **One preallocated stack.** `_fit_retention` counts each fitted node's members first, allocates
   one Fortran-order float64 array of (total rows, 1 + indicators + terms), and writes the
   intercept, the node indicators and each term's values for each node's rows into their slice.
   `_g2_design` gains an `out=` slice argument for this; prediction calls keep the current path.
   Targets and weights are the O(rows) vectors they are now. No block list, no vstack.
2. **A Newton that reads the stack in place.** A new `_newton_stacked(full, target, weights)`
   (the stack already holds the intercept):
   - aliasing by the new `_active_columns_blocked` (item 3), then, when columns drop, the kept
     columns are moved left inside the same buffer and the fit reads the view `full[:, :k]`
     (contiguous in Fortran order); when none drop, no move;
   - the information matrix accumulated over row blocks of at most 65,536 rows,
     `xb.T @ (xb * w_b[:, None])`, so the weighted temporary is one block;
   - score, deviance and `mu` as now (O(rows) vectors).

   `_newton` keeps its current body for every other caller.
3. **Aliasing without stack-sized copies.** `_active_columns_blocked(full, weights)` in
   `learners/glm.py` computes R of the weighted design by a blocked tall-skinny QR (QR of each
   row block's `sqrt(w) * xb`, stacked R factors re-factored), then runs the existing
   `_active_columns` Gram-Schmidt loop on the k x k R. Orthogonal transforms preserve every
   inner product the loop reads, so the decisions are the same up to the QR's rounding
   (about 1e-15 relative), far inside the 1e-7 tolerance. `GLM` keeps calling `_active_columns`
   unchanged; whether `GLM` adopts the blocked form is the scaling review's GLM item, outside
   this fix. Memory: one block plus O(k^2).
4. **A memory guard.** `SurvivalCTMLE` gets a guard term: the full-set stack bytes, computed in
   preflight from the at-risk counts per node and the column count, times a factor calibrated
   after items 1-3 (probe p04 at 10k, 30k, 100k on the fixed code; factor = measured peak /
   stack bytes, rounded up to 0.25, expected about 1.3), plus the initial hazard fit's term from
   the existing LTMLE guard. With that, `_retention_guard` is set to True, the `max_memory_bytes=`
   refusal is removed, and the fit refuses before any learner when the estimate passes the
   limit, naming the stack size and `horizons=` / fewer covariates as the levers. The docstring
   sentence "The memory guard of LTMLE does not check this fit" and the refusal text in
   `scope-and-refusals.md` are updated.

## Witnesses and tests (targeted)

- **Same optimum.** For the full-set candidate and a random sample of greedy candidates on the
  20-interval law (n 2,000, w 5 and 20), `_newton_stacked` matches the old `_newton` on the old
  stack: same active mask, coefficients within 1e-10 relative, same `converged`. The old path is
  kept as a test-only reference (copied into the test, not left in the library).
- **Aliasing decisions identical.** `_active_columns_blocked` against `_active_columns` on:
  exact duplicates, a constant column, a column at relative residual 1e-6 and 1e-8 (either side
  of the tolerance), zero-weight rows, and 200 random designs with planted collinearity; masks
  equal on every case, including at a block boundary (block size forced to 7 in a test).
- **Mutation control.** Forcing the block accumulation to skip the last partial block makes the
  same-optimum test fail (checked once, by hand, in review).
- **Whole fit unchanged.** `test_survival_ctmle.py` passes; the docstring example's risks equal
  the pre-change values within 1e-10; selection paths (moves) identical on the test laws.
- **Memory.** p04 on the fixed code: peak above start at most 1.5 stacks at 10k and 30k (a test-free
  probe, recorded in the row). A unit test with a small design checks the guard's estimate is
  within 1.5x of tracemalloc's measured peak of the stacked fit.
- **Guard.** `max_memory_bytes` set below the estimate refuses with `MemoryLimitError` (the LTMLE
  guard's error) before any learner fit; above it, the fit runs and matches the unguarded one.

## Study impact

The arithmetic order of the information sums changes, so estimates can move at about 1e-12.
That is a result-neutral rounding change, not an analysis change: the G50 verdicts recompute from
committed artifacts unchanged, and the change is declared in
`tests/canonical/provenance-revisions.md` instead of regenerating G50. If the same-optimum test
shows any path (move sequence) change on the G50 law at its seed, that would be result-moving and
G50 regenerates (Opus design review first); the plan expects none, since risks differ at 1e-12
against gaps between candidates many orders larger, and the check is run before the PR.

## Acceptance

- R0 (100k x 100) full-set g2 candidate peak above start at or under 1.5 stacks, about 1.6 GB,
  under 3 GB; with 10-fold selection about 1.4 GB.
- 1M x 100 extrapolation: about 1.3 stacks of 10.6 GB, about 14 GB, under the pooled 1M line of
  8 GB + M_train (about 17.0 GB). The default `hazard_pooling="node"` hazard fit is X168-F5's
  (X137); this entry covers the g2 fit, which is pooled whatever `hazard_pooling` says.
- The guard refuses an R0 fit with `max_memory_bytes=1e9` and admits it at `4e9`.
- Merged with the tests above; X140 evidence file updated with the after numbers.
