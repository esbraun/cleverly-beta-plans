<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqBcH7Ar3tzGpvKbMi7yjfcQ)_

## What this changes

A working-model fit (`msm=` or `effect_modification=`) on a rare feature could report a number that depended on how the feature is coded, such as 0/1 or 37.2/41.9. It happened when the rows of a targeting update did not identify a prediction the projection reads, in the default pooled scheme too. This change refuses those fits before any learner. Read `src/cleverly/estimators/_projection_rank.py` first.

**Fits that are now refused with `DataError`:**

- `TMLE`, `CTMLE` and `DRTMLE` fits whose rows do not identify a targeting update, in the sample or in a stratum. Examples: a point-treatment `msm=` with an arm-by-feature term when one arm never holds the feature, and a projection of a contrast when every row with the feature received a third arm or has a missing outcome. In a three-arm `DRTMLE` fit of this kind, the coefficient was -0.18, -0.50, -0.31 or 33.89 by the coding alone.
- The same, inside a validation fold, under `targeting_scheme="fold"`. This is common for an arm-by-feature term on a small sample. By cell counts it refuses 89% of fits at 300 rows, a 5% feature and 5 folds, 78% at 1,000 rows and 10 folds, and 12% at 2,000 rows and 10 folds. The message advises pooled targeting when that runs.
- `msm=` fits whose terms only rows of weight 0 identify, at any coding. Some codings were refused before.

An `msm=` fit on discrete arms with an empty arm-by-feature cell used to keep its estimates and withhold only the intervals that read the cell. It is now refused, because those estimates are arbitrary. A projection of a two-arm contrast keeps the earlier behaviour.

**Bootstrap and refits:**

- A replicate that fails these rules is dropped and counted in `BootstrapResult.n_unidentified`. When more than half of the requested replicates are lost this way, the interval and standard error are withheld with a reason. Half is a reporting policy and not a calibrated limit.
- A replicate-weight or jackknife refit that the rules refuse fails for every coefficient. Before, it failed only for the coefficients that read the empty cell.

**Log ratio:** the alternation between the fluctuation and the projection stops on the shift of the fitted log ratio, not of the coefficients, whose size depends on the units of the feature.

**Coefficient table:** `coefficients()` raised `KeyError` when one coefficient had no interval, on point-treatment and longitudinal fits. It now leaves that entry empty.

Not in this change: a validation fold that holds no row of the feature still raises the singular-matrix error under `targeting_scheme="fold"`. The row stays open for it.

Row: X333

## Evidence

- `tests/unit/test_projection_fold_rank.py`: the refusals before any learner, at three codings except for a dose, each beside a fit that must run; `TMLE` fits with pooled targeting and with an additive model that give one answer at three codings; controls that turn the check off and show the estimate move; the interval reported at 100 of 200 lost replicates and withheld at 101.
- Stopping rule, four codings, 60 seeds at 150 and 300 rows, pooled and by fold: the largest spread over the codings fell from 2.6e-4 to 9.9e-11 standard errors. At a 0/1 coding no estimate moved by more than 1e-10 standard errors.
- No study is rerun. In 40 draws of the registered cell `pooled_crr_4k` the new stopping rule moved an estimate by at most 7.1e-11 standard errors, in 4 draws. The ten thin study cells with an interaction hold no empty arm-by-feature cell in their 234,000 registered draws, so none is newly refused.
- Existing tests edited: `test_projection_deciding_units.py` and `test_replicate_projection_fits.py` expected estimates from the `msm=` fits that are now refused, and `test_msm_deferred_arrays.py` counts one more precheck.

## Docs

The rule is in `docs/technical-reference/msm-projections.md`, "Rows that identify a point-treatment model". The refusal tables, the bootstrap section of `inference.md`, the replicate-weight, CV-TMLE, C-TMLE, DR-TMLE and conditional-effects pages and two user guides link to it.

Docs-waiver: docs/api/plotting.md: the bootstrap plot raises for a withheld interval as it already did for survival fits, and its docstring says so
Docs-waiver: docs/user-guide/plots.md: the page lists which figure reads which object, and neither changed
Docs-waiver: docs/technical-reference/longitudinal-tmle.md: the only change is that coefficients() no longer raises when an interval is withheld, and the page never said that it does
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the only change is that coefficients() no longer raises when an interval is withheld, and the page never said that it does
Docs-waiver: docs/user-guide/longitudinal-plans.md: the only change is that coefficients() no longer raises when an interval is withheld, and the page never said that it does
Docs-waiver: docs/user-guide/longitudinal.md: the only change is that coefficients() no longer raises when an interval is withheld, and the page never said that it does

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup`: the static tier and the related modules ran locally; CI runs the suite
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks: left to CI
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings: none regenerated
- [x] `docs/roadmap.md` is updated: no public roadmap item covers this

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4aVyVfxsYcBKoBSitm
