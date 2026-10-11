## What this changes

This change delivers roadmap row F4, multi-arm missing-outcome DR-TMLE, which closes X18 part (d). Read `src/cleverly/estimators/drtmle.py` and `docs/technical-reference/dr-tmle/theorem.md` first.

- `DRTMLE` with missing outcomes (`delta=`) now fits randomized trials with three or more arms.
  - Each arm's treatment column gets its own logistic tilt, with response `1(A=a)` and covariate `e_a/g_a`. This is the one-vs-rest step of Díaz and van der Laan (2017), Theorem 2, applied armwise.
  - The fit stacks the arms, and the default band is joint across arms.
- `treatment_probabilities=` accepts an `(n, K)` array or a mapping with one entry per level. An `(n,)` vector above two arms is refused before stacking.
- The two-arm path is unchanged. The registered `mar-drtmle` replicates refit bit for bit, and a CI pin holds them to 1e-12.
- F4 leaves `docs/roadmap.md`. The verdict page marks part (d) as shipped.

## Evidence

- The new registered study `multi-arm-mar-drtmle` ran with 16 jobs.
  - Accuracy against known truth passes 18/18.
  - All 9 pairings with R `drtmle` 1.1.2 are equivalent at the both-correct limit.
  - 20 of 22 property cells pass, including every drift and both-wrong control.
- Two cells from one set of 2,400 calibration fits are red: the SE-ratio interval ends at 0.9294 against a floor of 0.93, and the band joint coverage ends at 0.9196 against 0.92.
  - Pooled over 4,400 independent fits, SD/SE is 1.020 (99% CI 0.991–1.047), and Bartlett p is 0.20.
  - Both cells stay red under the `reporting` policy, which was declared before the run. The owner `F4-calibration-draws` does not gate the beta.
- Tests W1–W12 check the change on an exact three-W law. Mutations of the arm-mechanism swap, the sign and the column swaps fail them, and a test with a binding bound catches the bound mutation.
- pytest: 14,265 passed, 198 skipped.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

Regeneration: `python -m tests.canonical.drtmle_mar_multi_arm.regenerate --jobs 16`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
