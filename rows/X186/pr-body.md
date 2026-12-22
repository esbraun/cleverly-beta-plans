## What this changes

Start with `point_key` in `src/cleverly/_support.py`. Point TMLE used to cite the same validation row after a change to the logistic outcome bound. A fit that reads `submodel_alpha` now needs an exact match to the bound measured by its row. Ordinary T01.binary measured 0.9995. The five derivative C-TMLE rows measured 0.995. A mismatch leaves the estimate and interval available, marks support experimental and names the setting in both summaries.

## Evidence

On the seed 712 binary ATE example, the omitted and explicit 0.9995 fits give (0.04378624, 0.16498872). Tightening the bound to 0.65 gives (0.04356685, 0.16517895). The same intervals are available before and after the change. Only the last fit loses its T01.binary citation. This comparison measures a change in the reported interval and makes no claim about coverage loss.

**Study disposition — unaffected.** This applies to every registered study on the point support path, including `canonical-tmle`, `full-refit-bootstrap-and-derived-contrasts`, `band-t-reference`, `canonical-ctmle-sequences` and `ctmle-derivative`. The classifier reads settings after the estimator is configured and changes no nuisance fit, update, interval computation, study statistic or artifact. The canonical TMLE, full-refit bootstrap, t-reference band, collaborative sequence and derivative studies retain their measured configurations. No new public option or evidence row ships.

Shared tests in test_support_label, test_support_rows, test_support_key, test_summary_contract and test_observed_law_natural_course check public reports, exact numeric matching, study constructors, support propagation and paths that skip the bound. No threshold, floor or exemption changed.

## Docs

Updated the point and collaborative TMLE references, derivative evidence commentary, method settings and learner guide. The derivative page distinguishes the historical limit from the current Python result.

Docs-waiver: docs/technical-reference/index.md: The matrix links the same methods and studies and makes no claim about which logistic bound those studies cover.

## Checks

The local four-worker fast suite started on e45003a996b and passed 81,717 tests, with 2,827 skips and 11 expected failures. Review identified a spurious explanation for linear derivative fits during that run. The corrected head 643b4ae11e6 passed all 6,357 tests in the five changed modules, the assessment sweep and the plotting matrix. The linear controls fail under a mutation that forces the bound comparison. Full CI covers the final head across interpreter versions.

After #1236 merged, the cache wrapper and the bound-aware nearest-row rule conflicted in the support module. Merge 93f6b6c0441 keeps the rule in the underlying classifier. The merged tree passed 1,017 support and cache tests plus 5,498 plot, sweep, summary and natural course checks. Independent review compared warm cache hits with fresh classifications. Ruff, mypy, prose, docs impact and the warning-strict docs build passed again.

- [x] `ruff check .` and `ruff format --check .`
- [x] `mypy`
- [x] `pytest -q -n auto --dist loadgroup`
- [x] `python -m tests.docs_impact`
- [x] `python -m tests.prose`
- [x] `nox -s docs`
- [x] Distribution build, strict Twine, archive checks and clean installs

No evidence artifacts changed. This audit correction has no roadmap entry.
