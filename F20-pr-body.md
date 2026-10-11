## What this changes

Ordinary TMLE now estimates PAR and PAF when outcomes are missing at random. Before this change,
`delta=` with `par` or `paf` raised the F20 refusal. Read
`docs/technical-reference/point-treatment-tmle.md`, section "PAR and PAF with missing outcomes",
first.

The fit is a fixed-dimension stack of two shipped estimators on the same rows:

| part | what it is |
| --- | --- |
| natural-course mean | the shipped `ey_obs` fluctuation, Díaz, Carone and van der Laan (2016) |
| reference-arm mean | the shipped missing-outcome arm-mean fluctuation, Díaz and van der Laan (2017) |
| PAR | linearity: the difference of the two curves |
| PAF | the delta method, with the shipped `_paf` curve |

The fit solves the two fluctuations separately from one initial fit. A new
`TargetContext.natural_course` hook passes the natural-course mean to the `mean` context, which
reports every estimate under one covariance rule. Each coordinate equals the shipped estimator
bit for bit.

| scope | result |
| --- | --- |
| admitted | in sample with two or more arms, fixed `weights=`, and `id=`; stacked CV-TMLE for a binary outcome; `ey_obs` beside any arm target |
| refused, with a named reason | `DRTMLE` and `CTMLE` (F5), baseline strata (X8), `n_bootstrap` (F2), stacked weights, clusters, or a continuous outcome (F21) |
| unchanged | `estimands="all"` still drops `ey_obs`, `par` and `paf` |

This PR also changes the following:

- **Bootstrap fix.** Bootstrap replicates now read the point fit's resolved estimands. Before, a
  `delta=` fit with `"all"` raised the false error "all replicates failed".
- **CausalStudy.** It identifies `PopulationAttributableRisk` and `PopulationAttributableFraction`
  with `missingness=`.
- **Post-fit readers.** Each one keeps a target-specific reason: the E-value, the missingness
  tilt, `tipping_gamma`, the omitted-variable pointer, and simulated confounding.
- **Roadmap.** F20 leaves the roadmap. F5 records the DR-TMLE follow-up.

## Evidence

| evidence | result |
| --- | --- |
| exact finite law (`tests/discrete_law_mar.py`) | the curves equal the Gateaux derivative at all 18 support points to `1e-12`, also under fixed weights. The remainder is $R_{\mathrm{nc}}-R_{a_0}$ to `1e-12`, including the product-only case |
| deliberate mutations | ten mutations, each failing a named test: cross-covariance, sign, complete case, both $1/\pi$ terms, the PAF term, wrong path, wrong reference, copied targets, and the covariance rule |
| new study `mar-attributable-tmle` | registered and gated. Seven scenarios at 800 x n=2,000 |
| study results | 62/62 truth tests, 31/31 paired comparisons with a composed R `tmle` 2.1.1, and 32/32 property cells. The R parity is within 4.3e-9 |
| bands | five default-band cells cover 0.942 to 0.953 |
| study inputs | no other study moves. The scalar `ey_obs` and the arm-only fits are bit-identical (pinned) |
| regeneration | `python -m tests.canonical.tmle_mar_attributable.regenerate --jobs 16 --reference-jobs 16` |

pytest: 14884 passed, 204 skipped.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)
