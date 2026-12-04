# X138 Built-in learner kernels and default-stack cost at wide p

Priority row from the 2026-12-03 wide-feature scaling review (Eric: 1M rows x several hundred
features; [review summary](../../external-review/scaling-review-2026-12-03/README.md)). Evidence: [infrastructure.md](../../external-review/scaling-review-2026-12-03/infrastructure.md) 1, 4, 5, 6; [point.md](../../external-review/scaling-review-2026-12-03/point.md) default learner stack. Figures at 1e6 x 500
are extrapolations from small single-thread benchmarks or source arithmetic, as labelled there.

## Chokepoints found

- Default SuperLearner: 360 candidate fits for a binary ATE (540 with missing outcomes); about 900-1,700 single-thread CPU-hours at 1e6 x 500, over 95% in the 300-tree random forests (about 40 CPU-h without them); about 6.7 copies of X (27 GB). Fits are candidate-major, so the same `x[train]` slab is gathered once per candidate. No cost gate before the first fit.
- Library `GLM`: `_active_columns` runs a Python Gram-Schmidt of about P^2/2 BLAS-1 operations and retains the basis; `_alias_relation` runs a full `lstsq` even when nothing is aliased (together 2.6x the Newton step); peak 4.1 copies; about 1,250 s and 16 GB at 1e6 x 500. `GLM(interactions=2)` builds C(p,2) columns in a Python loop.
- `ParametricOutcome("arm_interactions")` peaks at 6.1 copies.
- Outcome screen `screen_treatment=True`: 11.8 copies per screen (about 42 GB), per outer fold.
- L1 logistic path: O(np) matvecs and KKT sweeps per Newton step over 101 penalties, V+1 paths in `cv_penalty`; about 1,800 s per path and 14 GB.

## Candidate fixes (to assess)

- Fold-major SuperLearner loop with one reused gather buffer; `planned_fits` turned into a warning or refusal by cost.
- Pivoted QR or row-streamed weighted Cholesky for `GLM` rank detection; skip alias recovery when all columns are active; blocked Newton information.
- Blocked residualisation and X'X for the screener so the lasso needs p x p memory.
- Active-set gradients with periodic full KKT sweeps in the L1 path; `z` in row chunks.
- A smaller default stack or fewer folds is a user choice: document the cost and how to price it.

## First steps

1. Assess: confirm each diagnosis against current main with a bounded large cell or an
   allocation bound, and split exact (analysis-preserving) fixes from analysis changes, which are
   user choices.
2. Write the fix plan as a comparison plan under the
   [review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
   (baseline, fixtures, equivalence witnesses, improvement threshold, affected studies), then the
   usual plan review.
3. Group natural fixes into few PRs (Eric 2026-11-26).
