# X142 Continuous-treatment densities and density checks at wide p

Priority row from the 2026-12-03 wide-feature scaling review (Eric: 1M rows x several hundred
features; [review summary](../../external-review/scaling-review-2026-12-03/README.md)). Evidence: [infrastructure.md](../../external-review/scaling-review-2026-12-03/infrastructure.md) 7, 8; [point.md](../../external-review/scaling-review-2026-12-03/point.md) C7; [longitudinal.md](../../external-review/scaling-review-2026-12-03/longitudinal.md) C6; [diagnostics.md](../../external-review/scaling-review-2026-12-03/diagnostics.md) C4. Figures at 1e6 x 500
are extrapolations from small single-thread benchmarks or source arithmetic, as labelled there.

## Chokepoints found

- The pooled binned-density hazard table has about n(K+1)/2 records and p + K columns: 453 GiB at 1e6 x 500 with the default K = 194, 36.5 GiB at K = 20, 18.5 GiB at 10 bins index-only. The X106 guard refuses cleanly, but no bin count fits at p 500. The sparse CSR route needs `records*(p+2) <= 2^31-1`, so it switches off above p about 22 at 1e6.
- The longitudinal memory guard has no p x B term and under-predicts the MTP route at wide p.
- Per-node `covariates[index]` gathers in dose quadrature (`causal_data.py:297-327`).
- The classifier density ratio stacks 2 x 0.9n rows per fold (3.3 copies with plain logistic), and `DoseSecondOrder` (3p features) peaks at 9.1x the stacked design: about 65 GB at 1e6 x 500.
- `learners()` density coverage test builds an n x (4p+1) spline design with a full SVD, a `pinv` and 199 null draws: 16 GB design, 80-90 GB peak at 1e6 x 500.

## Candidate fixes (to assess)

- Matrix-free or streaming IRLS for the pooled hazard fit when the learner is the library GLM or sklearn logistic (exact sufficient statistics); lift the sparse route's int32 limit (int64 indices).
- p x B term in the longitudinal guard; hoist per-node gathers.
- Build the stacked ratio design in one buffer; blocked `DoseSecondOrder` features with a streamed Gram.
- Blocked Gram and eigendecomposition for the coverage test, null draws in blocks.
- The classifier route or fewer bins is an analysis choice.

## First steps

1. Assess: confirm each diagnosis against current main with a bounded large cell or an
   allocation bound, and split exact (analysis-preserving) fixes from analysis changes, which are
   user choices.
2. Write the fix plan as a comparison plan under the
   [review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
   (baseline, fixtures, equivalence witnesses, improvement threshold, affected studies), then the
   usual plan review.
3. Group natural fixes into few PRs (Eric 2026-11-26).
