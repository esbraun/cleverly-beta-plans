# X169-F2 fix plan: fit `SurvivalCTMLE`'s pooled censoring candidates without building the stack, and guard the fit

Rev 2 (plan review 1 applied: [plan-review-1.md](../plan-review-1.md)).
Finding: [X169-F2](../../../../external-review/library-audit-2026-12-06/findings/X169-F2.md).
Review: [findings review 1](../../findings-review-1.md). Pinned commit: cleverly-tmle `4b50873d`.
Paths below are under `src/cleverly/` (`longitudinal/collaborative.py` unless named).

## Problem

`_Mechanisms._fit_retention` (`:904`) fits each g2 censoring candidate as one pooled logistic over
every fitted node. At 100k x 100 the full-set candidate peaks 5.24 GB above the input (about 4.9
copies of the 1.06 GB stack: 1.11M rows x 119 columns). The copies:

1. the per-node block list (`:931`) and its `np.vstack` (`:935`), alive together;
2. `_newton`'s `np.column_stack` with the intercept (`:608`);
3. `_active_columns` (`learners/glm.py:610-633`, called at `:609`): `design[rows] * root[:, None]`
   and a Gram-Schmidt basis of about one more stack;
4. `x = full[:, active]` (`:610`), a copy even when every column is active;
5. the weighted copy for the information matrix in each Newton step (`:617`).

A tracemalloc trace puts the peak at 5.08 stacks. `_retention_guard = False` (`:1733`) and
`max_memory_bytes=` is refused, so a fit that cannot fit is never refused first. Every greedy path
ends at the full term set, and the full-set fit is cached per branch, so every fit makes it at
least once per branch.

The default is `hazard_pooling="node"`, so the audit judges it on the plain 1M line, 8 GB (the
8 GB + M_train amendment covers only `hazard_pooling="pooled"`, audit README:379-385). Any fix that
keeps a stack copy is about 1.3 x 10.6 GB = 14 GB at 1M and still crosses it. So the fix never
builds the stack.

## Change

1. **Generate the stack's row blocks on demand.** Each stack row is a baseline row plus a node
   indicator: at node k the columns are the intercept, the one-hot of k among the fitted nodes
   after the first, the baseline terms of the candidate, and the treatment term. A new
   `_StackedDesign` (in `collaborative.py`) holds only references: `baseline` (the input,
   n x w), the term column indices, `observed`, the fitted nodes, and per node the member mask
   `eligible[:, k] & fit_rows` (masks that already exist). It yields row blocks of at most 65,536
   rows, node by node in node order, each built into one reused float64 buffer of
   (block rows, 1 + indicators + terms). Targets, weights, `eta` and `mu` are O(stack rows)
   vectors, as now. No block list, no vstack, no stack copy.
2. **A Newton over blocks.** `_newton_blocked(design, target, weights)`:
   - aliasing by `_active_columns_blocked` (item 3), giving the active mask once per fit;
   - per Newton step, one pass over the blocks accumulates `xb.T @ (xb * (w mu(1-mu))_b[:, None])`,
     the score and the deviance on the active columns, and `eta` per block;
   - the same step rule, iteration cap and convergence test as `_newton` (`:607-660`).

   `_newton` keeps its body for every other caller. Prediction (`retention`, `:880+`) keeps
   `_g2_design` on the rows it predicts, which is O(n) per node, not the stack.
3. **Aliasing without stack-sized copies.** `_active_columns_blocked(blocks, weights, k)` in
   `learners/glm.py` drops rows with weight at most 0 before `sqrt`, exactly as
   `_active_columns` does, computes R of the weighted design by a blocked tall-skinny Householder
   QR (QR of each block's `sqrt(w) * xb`, the R factors stacked and re-factored), then runs the
   existing Gram-Schmidt loop of `_active_columns` with `_ALIAS_TOLERANCE` (1e-11,
   `learners/glm.py:54`) on the k x k R. Orthogonal transforms preserve the inner products the
   loop reads, so the decisions agree except inside a narrow band around the 1e-11 relative
   residual, where MGS over 1.1M rows and MGS on R can round differently. Equal masks are not
   guaranteed in that band; outside it they are. `GLM` keeps calling `_active_columns`.
   Memory: one block plus O(k^2).
4. **A SurvivalCTMLE memory guard.** Setting `_retention_guard = True` would call
   `_memory_guard.check_fit` (`estimator.py:8239-8253`), which predicts LTMLE's whole call,
   including mechanism learners SurvivalCTMLE never fits. So `SurvivalCTMLE` gets its own
   prediction, checked in preflight through `_memory_guard`'s existing refusal path
   (`MemoryLimitError`), before any learner fit:
   - the initial hazard fit's term, from the guard's hazard component only;
   - the g2 term: the O(stack rows) vectors (target, weights, `eta`, `mu`, about 4 x 8 bytes per
     stack row) plus one block buffer;
   - the selection state: the most positions alive at once times the bytes per position (each
     holds several n x T x L arrays and a `HazardState`; the implementer reads the exact set from
     the code and states it in the docstring of the prediction).

   A factor is calibrated on whole-fit tracemalloc peaks at n 2,000, 8,000 and 30,000 (w 20),
   rounded up to 0.25. Then the `max_memory_bytes=` refusal (`:1813`) is removed and the
   docstring sentence "The memory guard of LTMLE does not check this fit" and the refusal text in
   `scope-and-refusals.md` are updated. The refusal names the largest term and `horizons=` and
   fewer covariates as the levers.

## Witnesses and tests (targeted)

- **Same optimum.** For the full-set candidate and a random sample of greedy candidates on the
  20-interval law (n 2,000, w 5 and 20), `_newton_blocked` matches the old `_newton` on the old
  stack: same active mask, coefficients within 1e-10 relative, same `converged`. The old path is a
  test-only reference copied into the test.
- **Blocked equals dense.** With block size forced to 7 and stack rows not a multiple of 7, the
  blocked information matrix, score and deviance equal the dense ones within 1e-12 relative. This
  is the nonzero witness for the last partial block; a committed mutation that skips it fails.
- **Aliasing decisions.** `_active_columns_blocked` against `_active_columns` on: exact
  duplicates, a constant column, zero- and negative-weight rows, a column at relative residual
  1e-10 (kept by both) and 1e-12 (dropped by both), columns whose norms differ by about 1e6, a
  block boundary at size 7, and 200 random designs with planted collinearity at residuals outside
  [1e-12.5, 1e-10.5]: masks equal on every case. The band itself is documented, not tested for
  equality.
- **Whole fit unchanged.** `test_survival_ctmle.py` passes; the docstring example's risks equal
  the pre-change values within 1e-10; selection moves identical on the test laws.
- **Memory.** p04 on the fixed code at 10k and 30k: g2 peak above start at most 0.1 stack plus
  the O(rows) vectors (recorded in the row, not a test). A unit test checks the whole-fit guard
  estimate is within 1.5x of tracemalloc's measured whole-fit peak at n 2,000.
- **Guard.** `max_memory_bytes` below the estimate refuses with `MemoryLimitError` before any
  learner fit; above it, the fit runs and equals the unguarded one.

## Study impact

The information sums change order, so estimates can move at about 1e-12, and a near-tie in
`greedy_rule`'s strict `<` and argmin, in `_finite_argmin`, or a mask decision in the 1e-11 band
could flip a move. One seed cannot rule that out. Before the PR, a comparison script reruns the
selection of every replicate of the `survival-ctmle` study (1,600) with the old and new code and
compares moves, `selected` and `dropped_terms`. If any differ, the study regenerates (Opus design
review first, run in a runner thread). If none differ, the PR body states the rounding-only
judgment. No `provenance-revisions.md` row: it gates reference-source hashes, and library modules
are not in the study manifest (`survival_ctmle.py:322-333`). If the comparison takes over an hour
it runs as a runner job.

## Acceptance

- R0 (100k x 100) full-set g2 fit: peak above start at most the O(rows) vectors plus one block,
  about 0.4 GB, under 3 GB.
- 1M x 100: about 4 GB above the input (vectors for 11.1M stack rows plus the baseline gather),
  under the plain 8 GB line.
- At R0 the guard refuses with `max_memory_bytes` at half its estimate and admits at twice it,
  both in preflight with no fit run; the estimate is recorded in the row.
- Merged with the tests above; X140 evidence file updated with the after numbers.
