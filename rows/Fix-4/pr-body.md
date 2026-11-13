## What this changes

Clustered intervals from cross-fitted point-treatment fits get three corrections, and five
registered studies are regenerated to measure them.

- **A fold-evaluated estimate takes $t_{J-V}$ at every cluster count.** Its variance centers the
  cluster totals inside each of the $V$ folds, so it has $J-V$ degrees of freedom, also at 40
  clusters or more, where it used to read the normal quantile. A clustered fold-evaluated fit at
  40+ clusters therefore carries no simultaneous band.
- **`cv_evaluation=True` refuses clusters of unequal mass.** When the clusters differ in a
  requested estimand's denominator (size, total weight, or treated or control count for
  att/atc), the equal $1/V$ fold average carries about $V$ times the ratio bias of the stacked
  report. The fit now refuses with a plain-language message and points to the default
  `cv_evaluation=False`, which estimates the same effect without that bias. Learned-rule targets
  are exempt, because their target is defined by the fold average.
- **The few-cluster IID control reads a paired, two-clause verdict.** It passes when the 99%
  upper endpoint of the mean IID SE over the mean cluster-robust SE of the same fits is below
  0.80, and the paired `t_reference` arm's SE-ratio upper endpoint is at most 1.20. A ratio to
  the empirical SD alone moved with any noise in the SE; the second clause stops a wide cluster SE
  from helping the control.

Read first: `docs/technical-reference/cv-tmle.md` ("Clusters of unequal mass"), then
`src/cleverly/estimators/tmle.py` (`fold_evaluated_cluster_refusal`) and
`tests/studies/evidence/property_verdicts.py` (`few_cluster_reference_verdicts`).

Roadmap: X54 parts (d), (f) and (g) are delivered and move to `docs/roadmap-delivered.md`. X54
returns to tier 3. The F28 red-cell owner row is removed, because every cell it held now passes.

## Evidence

Five declared runs, each from a clean pushed commit with one thread per numerical library. Zero
failed replicates in every study.

| study | regeneration | property cells | primary tests |
| --- | --- | --- | --- |
| `clustered-unequal-cvtmle` | `python -m tests.canonical.clustered_unequal_cvtmle.regenerate --output <dir> --jobs N` | 10/10 (13 rows) | 9/9 |
| `learned-rule-compositions` (gated) | `python -m tests.canonical.learned_rule_compositions.regenerate --output <dir> --jobs N` | 15/15 | 3/3 |
| `learned-rule-stacked` (gated) | `python -m tests.canonical.learned_rule_stacked.regenerate --output <dir> --jobs N` | 11/11 | 3/3 |
| `few-cluster-cross-fitted-ltmle` | `python -m tests.canonical.few_cluster_crossfit_ltmle.regenerate --output <dir> --jobs N` | 12/12 | 5/5 |
| `clustered-few-cluster-tmle` (with R `ltmle` 1.3-0) | `python -m tests.canonical.ltmle_few_cluster.regenerate --output <dir> --jobs N` | 50/50 (78 rows) | 6/6, 3/3 paired |

The cells that read red before:

- **Fold-evaluated covariate pair** (40 equal clusters in 10 folds, fresh stream, 4,000
  replications): $t_{30}$ coverage 0.9568 (99% interval 0.948 to 0.965), SE ratio 1.019 (0.991
  to 1.049). The reported normal-quantile arm on the same fits covers 0.9473 (0.938 to 0.956), so
  $t_{30}$ adds about one point of coverage. Its IID control passes (SE ratio upper endpoint
  0.369).
- **Four cross-fitted DR-TMLE IID controls**: all pass both clauses. The paired IID/cluster upper
  endpoints are 0.774, 0.738 and 0.731 at 10, 20 and 30 equal clusters and 0.693 at 10
  informative clusters. The `t_reference` arms read SE ratios of 1.069, 1.042, 1.021 (equal) and
  0.956, 0.980, 0.990 (informative), upper endpoints at most 1.106, coverage 0.933 to 0.954. The
  first run's DR-TMLE rows (SE ratios 1.19, 1.14, 1.12) were made at 0.1.2 and did not reproduce
  under the shipped `foldwise` reduced regressions.
- The three `tmle_cv_evaluation` cells at informative sizes left the grid, because the package now
  refuses that fit.

Every published table was regenerated with `python -m tests.studies.evidence.document`, and the
red-cell ledger with `python -m tests.studies.evidence.red_cells`. Hand-quoted numbers on the
learned-rule pages moved with their regenerated rows (clustered primary coverage 0.9445 to 0.9465,
fold-evaluated diagnostic coverage 0.9433 to 0.9451). Studies outside these five stayed as
committed; their pages were not re-rendered.

The table renderer now prints a reported clustered arm's point SE ratio when its row
carries no SE-ratio interval (the new normal-reference arm).

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (targeted runs below; CI runs the full suite)
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings
- [x] `docs/roadmap.md` is updated: a delivered item leaves it with a row in `docs/roadmap-delivered.md`, and a new item takes a topic row and a tier

Local runs at `-n 2` (the full suite is left to CI): support, cluster-status, refusal and
few-cluster tests 1,072 passed; `test_method_evidence.py` for the five studies, the grid and the
red-cell blocks 2,588 passed, 181 skipped; documentation, red-cell ledger and dispositions 4,950
passed. `python -m tests.prose` leaves the ledger unchanged (22 findings, 0 undecided).

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CjmBGaQxcwtpBbraqK
