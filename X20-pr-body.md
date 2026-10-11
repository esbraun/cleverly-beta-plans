## What this changes

This change delivers roadmap row X20, contrast and test conveniences, for parity with the pinned comparators. Read `src/cleverly/results/` (`ratio`, `wald_test`, `Transform`) and `LongitudinalResult.rmst` first.

- `ratio(num, den, kind="rr"|"or")` works on point-treatment and longitudinal results, including `view="survival"`. It uses the delta method on the log scale.
- `ParameterEstimate.wald_test(null=)` is new, and `pvalue` reuses it.
- `contrast(..., transform=Transform.log()/logit())` maps the interval back through the inverse transform.
- The change fixes a defect: `contrast(scale="ratio")` reported the plain-scale SE under a log-scale label, and `ci`, `pvalue` and `to_dict` raised.
- `LongitudinalResult.rmst` and `rmtl` give `E[min(T, tau)]` in node units, with an optional `versus=`.
- `logistic_plugin(result)` reports R `ctmle`'s `calc_varIC(ICg=TRUE)` interval as a diagnostic. `plugin_interval` is not R's interval.
- LTMLE `n_bootstrap=` is now accepted. The bootstrap resamples whole trajectories or whole clusters, refits each replicate in full, and uses its own random stream, so the point fit stays bit-identical. Derived outputs carry the replicate draws.
- The bootstrap is inferential only for the measured design kinds in `LICENSED_BOOTSTRAP_DESIGNS`: `end_of_study/in_sample` and `survival/in_sample`. Every other kind is a diagnostic.
- X20 leaves `docs/roadmap.md`.

## Evidence

- The new registered study `full-refit-bootstrap-and-derived-contrasts` ran at R=4000 and B=200. The committed design test gives each cell a pass power of at least 0.976.
- 20 of 23 property cells pass, and so do all ratio and RMST cells and the in-sample bootstrap cells.
- Three bootstrap cells are red: the cross-fit `ey` and `ate` cells over-cover (SE ratio 1.23 and 1.27), and the clustered `ate` cell covers 0.924.
- The red cells follow the routing rules declared before the run, and their kinds stay diagnostic. The red-cell owner `X20-bootstrap` holds them and does not gate the beta.
- A follow-up probe showed that the cross-fit shortfall does not come from copies split across folds.
- Exact-law tests check each new output, and mutation controls fail as expected. An R witness runs `calc_varIC` in the pinned image.
- pytest: 14021 passed, 195 skipped.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

Regeneration: `python -m tests.canonical.full_refit_bootstrap.regenerate --jobs 16` (about 5 h).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
