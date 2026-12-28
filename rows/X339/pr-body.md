<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq6Krjeoi7RgzWKRTPGXkZ6M)_

## What this changes

A coefficient of a point working model (`msm=`) or of a projection (`cate_projection`,
`log_crr_projection`) reads a few-cluster floor that `few-cluster-point-estimands` measured. That
study ran one model, $(1, a, W_1, a W_1)$, and one projection, on $(1, W_1)$, on two arms with equal
projection weights and a covariate drawn by row. The package gave the same floor to a model with
unequal weights, a site-level covariate, a third arm, a dose, or another number of terms.

Such a coefficient now reads 40 with the reason `"outside the measured magnitudes"` and takes
`unmeasured_estimand_plugin` below 40 effective clusters. It keeps its entry when the model has the
measured number of terms and two arms, the projection weights are equal, no combination of the terms
over both arms together varies only between clusters, and at least 0.75 of the clusters decide the
coefficient. These coefficients already read `experimental`, so the floor, its reason and the status
move. No estimate, standard error, interval, p-value or degree of freedom moves.

Read `src/cleverly/_model_scope.py` first. It holds the checks that `TMLE`, `DRTMLE` and `LTMLE`
share, and `estimators/_estimand_kinds.py` (`point_model_scope`) applies them to a point fit.

Two readings of `LTMLE` can move. A model with an unequal projection weight only on rows of
observation weight zero gains its entry. A model with a nearly collinear site-level term loses it,
because the check now reads singular values and not the eigenvalues of the cross-product, which lose
that direction.

The two floor statuses, `unmeasured_estimand_plugin` and `few_cluster_estimand_plugin`, outrank
`sparse_arm_plugin`. For every projection or working-model coefficient under either one, the summary now
names the few deciding rows, or the sparse arm, before the floor's sentence, so that no warning is lost.

Row: X339

## Evidence

- `TestThePointModelScope` and `TestTheSharedModelChecks` in `tests/unit/test_estimand_floors.py` fit
  real models at 32 clusters, in sample, stacked and `DRTMLE`, and compare the floor, reason and
  status of every coefficient. A fit with its checks patched out gives every number exactly.
- 27 deliberate mutations of the checks, the call and the summary each fail a test.
- On 1,000 draws of each of two study laws at five counts, at most 10% of any coefficient of the
  study's own model leave the entry.
- `few-cluster-point-estimands` **stands**. Its gates read the declared `kind`, so no verdict moves.
  Its audit column `package_kind` would be empty on up to about 9% of draws of a later run, most at the lowest counts, and its row in
  `reruns-pending.md` says so. `few-cluster-longitudinal-msm` is **unaffected**: its designs are not
  nearly collinear and its projection weights are equal. No other study reads the changed code.
- A census of 1,746 tests in the unit files that fit projections and working models found no asserted status that moves.

Shared-test edits: `kind_of` and the stubs of `test_estimand_floors.py` pass a scope, and
`tests/docs_map.py` lists the new module.

## Docs

Updated: `inference.md`, `msm-projections.md`, `conditional-effects.md` and the study's page.

Docs-waiver: docs/technical-reference/point-treatment-tmle.md: it states no cluster floor and links inference.md, which now lists the conditions

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (CI)
- [x] `python -m tests.docs_impact` passes
- [x] `python -m tests.prose` findings are fixed or accepted
- [x] `nox -s docs` passes

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YGcmiuqEBzmZyZHZK
