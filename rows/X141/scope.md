# X141 Wide dictionaries: adaptive TMLE, Riesz representer, blip projection

Priority row from the 2026-12-03 wide-feature scaling review (Eric: 1M rows x several hundred
features; [review summary](../../external-review/scaling-review-2026-12-03/README.md)). Evidence: [point.md](../../external-review/scaling-review-2026-12-03/point.md) C5, C8; [longitudinal.md](../../external-review/scaling-review-2026-12-03/longitudinal.md) C5. Figures at 1e6 x 500
are extrapolations from small single-thread benchmarks or source arithmetic, as labelled there.

## Chokepoints found

- Adaptive TMLE's default working dictionary has 6p + p(p-1)/2 + 1 columns (311 at p 20, 6,051 at p 100, 128,251 at p 500), built densely with about 13 (n, q) copies, and a Python feature-sign solver that is 97% of the fit at p 20 (this revises X106 part E's p = 4 profile). About 32 GB at p 20, 160 GB at p 50; at p 500 the Gram alone is 131 GB.
- Riesz direct representer: tensor-cosine dictionary 1 + L J^d with J = 15 at 1e6 (3,375 columns at d = 3, 27 GB dense, 54 GB with the weighted Gram temporary); the 4,096-column refusal has no n term.
- `BlipProjection` with censoring builds a dense n x q^2 kron design (`_prefix.py:621`), q about d^2/2: 125 GB at d = 8 and 1e6 rows, independent of p.

## Candidate fixes (to assess)

- Build dictionary columns and Gram/cross-products in row blocks from raw covariates (exact up to summation order).
- A compiled path solver on the precomputed Gram keeping the lambda grid, scaling and KKT acceptance.
- Byte-based refusals beside the column limits.
- Blocked or structured (Kronecker-aware) blip design.
- A screened or additive dictionary is an analysis change, and the Riesz refusal says it has no reviewed rate.

## First steps

1. Assess: confirm each diagnosis against current main with a bounded large cell or an
   allocation bound, and split exact (analysis-preserving) fixes from analysis changes, which are
   user choices.
2. Write the fix plan as a comparison plan under the
   [review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
   (baseline, fixtures, equivalence witnesses, improvement threshold, affected studies), then the
   usual plan review.
3. Group natural fixes into few PRs (Eric 2026-11-26).
