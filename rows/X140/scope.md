# X140 Collaborative covariate searches at wide p

Priority row from the 2026-12-03 wide-feature scaling review (Eric: 1M rows x several hundred
features; [review summary](../../external-review/scaling-review-2026-12-03/README.md)). Evidence: [point.md](../../external-review/scaling-review-2026-12-03/point.md) C2, C3, C4; [survival.md](../../external-review/scaling-review-2026-12-03/survival.md) C-8; [longitudinal.md](../../external-review/scaling-review-2026-12-03/longitudinal.md) C4. Figures at 1e6 x 500
are extrapolations from small single-thread benchmarks or source arithmetic, as labelled there.

## Chokepoints found

- Greedy C-TMLE (the default strategy) scores every remaining covariate at each step: exactly p(p+1)/2+1 propensity fits per branch over 6 branches; `planned_fits` gives 2,254,518 at p 500. No refusal.
- Its propensity cache (`ctmle.py:4476-4480`) is never evicted and each `_Candidate` keeps several n-vectors: about 6 TB extrapolated for greedy at p 500, 137 GB for ordered.
- C-TMLE builds full per-arm counterfactual designs (+2.1 X; `ctmle.py:3934`, `_oat_stack.py:869`), and the lasso strategy retains all 101 grid candidates (about 27 GB at 1e6, p-independent).
- SurvivalCTMLE's greedy rule always pops a move, scoring about 2p^2 candidates per path, each a k-term logistic refit and hazard targeting solve; about 4 years extrapolated at 1e6 x 500; `_retention_guard = False`.

## Candidate fixes (to assess)

- A fit-count refusal from the existing `planned_fits` that names the cheaper strategies (the search itself is the analysis).
- Scalar candidate records and a bounded cache, as X106 part J did for SurvivalCTMLE's path cache.
- `counterfactual_rows` in C-TMLE builders; release rejected candidates.
- Warm starts and batched candidate Newton (same optimum within tolerance); a memory guard for SurvivalCTMLE.
- Pre-screening covariates is an analysis change for Eric to decide.

## First steps

1. Assess: confirm each diagnosis against current main with a bounded large cell or an
   allocation bound, and split exact (analysis-preserving) fixes from analysis changes, which are
   user choices.
2. Write the fix plan as a comparison plan under the
   [review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
   (baseline, fixtures, equivalence witnesses, improvement threshold, affected studies), then the
   usual plan review.
3. Group natural fixes into few PRs (Eric 2026-11-26).
