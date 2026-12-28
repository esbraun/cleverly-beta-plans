<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqBcH7Ar3tzGpvKbMi7yjfcQ)_

## What this changes

With `targeting_scheme="fold"`, a validation fold can hold no row of a rare feature that `msm=` or `effect_modification=` reads. That fold has no coefficients of its own. The fit then raised a bare `LinAlgError` or a misleading `DataError`, or reported noise in that fold's values, by axis and by how the feature was coded. The estimate itself projects the predictions of the whole sample and never read those values. It is now reported, the fold-evaluated report omits the coefficients, and a warning names the fold and the terms. Read `folds_without_projection` in `src/cleverly/estimators/_projection_rank.py` first.

**Fits that now report a number where they raised:**

- a contrast on either scale, or an `msm=` under any link, with a fold that misses the feature. Most such fits still withhold the interval, because few rows decide the coefficient.
- the same with a fold whose rows all have weight 0. That fold keeps its initial predictions.

**Numbers that can move:**

- `result.cv_targeting.fold_evaluated` and `variance` no longer hold the projection when some fold does not identify it. At some codings they held arbitrary values. Under `repeats=`, `fold_estimates` still describes the first draw.
- A bootstrap interval of a fold-targeted fit can move, because a replicate computes the reported estimate alone. A replicate with such a fold is now kept at every coding. Before, it was dropped at 0/1 and kept at other codings.

- The estimate of a fold-targeted fit with such a fold can move at codings other than 0/1. The fold's covariate columns are linearly dependent, and rounding made its Newton step about 1e14. Beside a second, continuous modifier the reported slopes then moved by up to 1.08 standard errors with the coding. The solver now steps in the whitened basis of PR 1349, built from the fold's weighted rows, which leaves out only what those rows do not see (`Submodel.singular`).

The log-ratio contrast projects such a fold on a basis of the directions its rows determine, and that fold's recorded coefficients are `NaN`. Fits whose folds all identify the projection and its update do not change.

One-step targeting, `step_bound=` and the declared stopping rules solve in the whitened basis of PR 1349, which already leaves out the direction such a fold does not see. The test of that fold now runs at four codings, both contrast scales and `msm=`, where the fold's own report raised at 0/1 before.

Row: X333

## Evidence

- `tests/unit/test_projection_fold_rank.py`: equal estimates and standard errors at codings 0/1, 1/0 and 37.2/41.9 for both contrast scales and for `msm=` with the identity and log links; a fold of weight 0 under each stopping rule and for the logit link; clusters, repeats, a controlled direct effect and a dose; a control that turns the fold check off and shows the fit raise.
- Beside a continuous modifier, 8 seeds, six codings, logistic and linear fluctuation, both contrast scales and `msm=` with identity and log links: the largest move is 2.4e-10 standard errors. The test of this fails when the solver change or the log-ratio basis is taken out.
- A fold that misses the feature and barely varies in the second modifier: the slope is the same with that modifier shifted by 1, at spreads 1e-5 and 1e-6 for every solver tested and at 1e-9 for the default one. An earlier version of this branch dropped that direction. The independent review found it.
- Replicates: none is lost to a fold that misses the feature, and the draws agree at codings 0/1 and 1/0.
- 32 fits whose folds all hold the feature gave the same bytes before and after: estimates, variances, fold values and bootstrap draws.
- No study is rerun: no registered cell targets a projection by fold.

## Docs

`docs/technical-reference/msm-projections.md` has a new section, "A validation fold without the feature". The CV-TMLE, conditional-effects, point-treatment and inference pages and the learner guide link to it.

Docs-waiver: docs/technical-reference/adaptive-iptw.md: AdaptiveIPTW only accepts two private arguments of an inherited method and ignores them
Docs-waiver: docs/user-guide/results-assessment.md: the page does not describe the fold-level report, whose docstring now names this omission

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
