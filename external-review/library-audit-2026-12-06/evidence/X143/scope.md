# X143 Sensitivity, balance and refutation at wide p

Priority row from the 2026-12-03 wide-feature scaling review (Eric: 1M rows x several hundred
features; [review summary](../../external-review/scaling-review-2026-12-03/README.md)). Evidence: [diagnostics.md](../../external-review/scaling-review-2026-12-03/diagnostics.md) C1, C2, C3, C5, C6, C7, C9, C10, C11, C12, C13, C14. Figures at 1e6 x 500
are extrapolations from small single-thread benchmarks or source arithmetic, as labelled there.

## Chokepoints found

- `simulated_confounding(benchmark_covariates=)`: per covariate and role two or three X copies, a dense Konis separation LP (n x K(p+1) `A_ub`) and an unpenalized logistic fit, all independent of the covariate and so repeated k times; about 50 copies of X (190 GB per covariate at 1e6 x 500).
- `omitted_confounding(nu2_estimator="plugin")`: materializes (n, P) with P = F(K-1)(p+1)+1 (20 GB at P 2,506), a `jvp` per column, an eigen loop of up to P directional derivatives, per-fold design copies and SVDs.
- `marginal_bounds` continuous outcome: default `QuantileRegressor(highs)` candidate scales roughly n^2 p (about 1e8 s per fit at 1e6 x 500) on fancy-indexed X copies per Gamma, arm, side, repeat and fold.
- `covariate_balance`: three X copies and four masked moment passes per covariate (about 63 s and +7.6 GB); a blocked `w @ X` prototype matched to 1e-16 and ran 6x faster with half the memory. Over time: full-length masks per stratum and covariate.
- `refute()`: each noise draw hstacks n x (p+1), each subset draw copies 0.7n rows (about 24 GB per noise draw with cheap learners); `sample_limit` duplicate check keeps every column's bytes; pre-treatment negative-control checks fit on copied X twice; plasmode gathers X twice per draw; policy refuters rebuild a dataframe per draw.
- `plotting.balance` draws every flagged covariate (about 135 in tall at p 500 with weak weighting).

## Candidate fixes (to assess)

- Hoist the separation LP, logistic fit and baseline prediction out of the covariate loop; row-generation separation test.
- Stream the plugin stack in row blocks with closed-form Gram blocks.
- Interior-point quantile regression, row indices instead of copies, one fit shared across Gamma values with the same tau.
- Blocked weighted column reductions for balance; segment reductions over strata.
- Add the noise column inside the learner design; pass subset indices into the refit; digest-keyed duplicate checks; blocked normal equations; build policy frames once.
- Default `page=1` for long balance plots is a display change.

## First steps

1. Assess: confirm each diagnosis against current main with a bounded large cell or an
   allocation bound, and split exact (analysis-preserving) fixes from analysis changes, which are
   user choices.
2. Write the fix plan as a comparison plan under the
   [review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
   (baseline, fixtures, equivalence witnesses, improvement threshold, affected studies), then the
   usual plan review.
3. Group natural fixes into few PRs (Eric 2026-11-26).
