# X139 Cox hazard learner and continuous-time survival engines at 1M rows

Priority row from the 2026-12-03 wide-feature scaling review (Eric: 1M rows x several hundred
features; [review summary](../../external-review/scaling-review-2026-12-03/README.md)). Evidence: [survival.md](../../external-review/scaling-review-2026-12-03/survival.md) C-1 to C-6, m-1 to m-3. Figures at 1e6 x 500
are extrapolations from small single-thread benchmarks or source arithmetic, as labelled there.

## Chokepoints found

- `CoxHazard` Newton Hessian (`cox.py:_loglik_parts`, about line 213) builds (n, b, q) products and reversed cumsums with no BLAS: O(n q^2) elementwise work per iteration. About 1-2.4 h per iteration at 1e6 x 500 main terms; the default library (treatment, main, interaction; F 10, 5 inner folds) is 320 Cox fits and roughly 2,700-6,100 CPU-h of Hessian work. An exact two-gemm Breslow form was prototyped at relative difference 1e-14 and 36-140x faster.
- Cox working memory 8-9 copies of n x q (31 GB main, 70 GB interaction at 1e6) plus standing design copies in `engine.py`.
- The continuous-survival memory guard (`_memory.py` `COX_FIT = 3 * F8` x n x d^2) models arrays that no longer exist: it refuses default fits at n 20,000, p 100 and n 5,000, p 300, about 100x before real need.
- The nuisance phase runs its 320 independent fits serially; `n_jobs` reaches only the walk and bootstrap.
- Walk time stays O(n M): about 300-700 CPU-h at 1e6 (memory is fixed by X106 C2).
- `ContinuousLongitudinalTMLE` keeps dense (rows x M) node arrays and a (cU, d) repeat (`longitudinal.py:1130-1268`); it fails near n 4,000 although its guard allows the fit, and the guard has no p term.
- Minor: per-column per-unit `np.ptp` loop in `_longitudinal_data.py:270-277`; bootstrap and truncation-curve multipliers.

## Candidate fixes (to assess)

- Two-gemm Hessian (exact algebra), one sorted standardised design shared across members and inner folds.
- Rebuild the guard's nuisance term from the measured working set; wide-p fixture in `tests/unit/test_continuous_survival_memory.py`.
- Thread the independent nuisance fits with draws taken first (results independent of `n_jobs`).
- Walk: fused kernel, or a Cox-factorised evaluation (needs derivation).
- Port the C2 block pattern to the continuous-time longitudinal engine; broadcast main-terms continuations; p term in its guard.
- Vectorise the `ptp` loop.

## First steps

1. Assess: confirm each diagnosis against current main with a bounded large cell or an
   allocation bound, and split exact (analysis-preserving) fixes from analysis changes, which are
   user choices.
2. Write the fix plan as a comparison plan under the
   [review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
   (baseline, fixtures, equivalence witnesses, improvement threshold, affected studies), then the
   usual plan review.
3. Group natural fixes into few PRs (Eric 2026-11-26).
