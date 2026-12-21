## What this changes

Start with `point_key` in `src/cleverly/_support.py`. Point TMLE used to cite the same validation row after a change to the logistic outcome bound. A fit that reads `submodel_alpha` now needs an exact match to the bound measured by its row. Ordinary T01.binary measured 0.9995. The five derivative C-TMLE rows measured 0.995. A mismatch leaves the estimate and interval available, marks support experimental and names the setting in both summaries.

## Evidence

On the seed 712 binary ATE example, the omitted and explicit 0.9995 fits give (0.04378624, 0.16498872). Tightening the bound to 0.65 gives (0.04356685, 0.16517895). The same intervals are available before and after the change. Only the last fit loses its T01.binary citation. This comparison measures a change in the reported interval and makes no claim about coverage loss.

No study was regenerated. The classifier reads settings after the estimator is configured and changes no nuisance fit, update, interval computation, study statistic or artifact. The canonical TMLE, full-refit bootstrap, t-reference band, collaborative sequence and derivative studies retain their measured configurations. No new option or evidence row ships.

Shared tests in test_support_label, test_support_rows, test_support_key, test_summary_contract and test_observed_law_natural_course check public reports, exact numeric matching, study constructors, support propagation and paths that skip the bound. No threshold, floor or exemption changed.

## Docs

Updated the point and collaborative TMLE references, derivative evidence commentary, method settings and learner guide. The derivative page distinguishes the historical limit from the current Python result.

Docs-waiver: docs/technical-reference/index.md: The matrix links the same methods and studies and makes no claim about which logistic bound those studies cover.

## Checks

- [ ] `ruff check .` and `ruff format --check .`
- [ ] `mypy`
- [ ] `pytest -q -n auto --dist loadgroup`
- [ ] `python -m tests.docs_impact`
- [ ] `python -m tests.prose`
- [ ] `nox -s docs`
- [ ] Distribution build, strict Twine, archive checks and clean installs

No evidence artifacts changed. This audit correction has no roadmap entry.
