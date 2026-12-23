## What this changes

Read `src/cleverly/learners/_fitting.py` first. Screening a pipeline added an outer step, and the fit passed weights only as far as the inner pipeline. The same failure occurred with nested pipelines without screening. Follow the final step through every layer for weights, groups and units. With scikit-learn metadata routing enabled, check requests and protect those vectors from transformation. Carry the caller's routing setting into each worker.

Before drawing folds, TMLE checks that every classifier needed to learn a discrete treatment mechanism with unequal weights explicitly accepts `sample_weight`. A classifier that only accepts arbitrary keywords can silently discard the weights. The generated lasso pipelines keep unweighted scaling and weighted fitting, including weighted validation log loss for classification.

With routing off, the preflight check accepts the installed scikit-learn pipeline's own `transform_input` default. With routing on, an unset validation weight request on a logistic cross-validation scorer fails before the ensemble fits its other candidates. A deliberate opt-out remains valid.

The assessment cache now keys the generated lasso scorer by its type, settings and score requests. Reading the requests separately avoids following the scorer's reference back to itself.

## Evidence

A 12-row reproduction on the base revision raised a pipeline argument error for both screened and nested fits, even with unit weights. Supplying the complete step path matched the reference probabilities exactly. The new tests compare vectors and predictions with direct fits on the same training rows, check failures before fitting, compare generated models with the previous routing-off defaults and exercise reused workers.

**Registered studies** — Unaffected. No registered caller was found using treatment screening or enabling metadata routing. The weighted TMLE oracle names the weight argument. The learned weighted TMLE study uses bare logistic regression and a deliberate omission control. Conditional projection and sparse arm support use bare, flat or generated learners. Their existing fits retain the same arguments and scoring. The failing nested calls produced no estimates. No study needs a rerun or a recorded-before note. All committed study artifacts are unchanged.

The `full-ci` label requests the dependency matrix because scikit-learn metadata requests, cloning and cross-validation scoring can vary across dependency releases.

## Shared test changes

The first full CI run exposed three failures in the known sample-law and replicate-weight checks. The test counters hid the original classifiers' named weight argument. The counting wrappers in `_planned_fits_support.py` and `test_planned_fits_refit.py` now preserve each wrapped signature with `functools.wraps`. The same three tests failed before this change and passed afterward. Their assertions, expected counts and production weight requirements are unchanged.

The fold tests use the installed logistic penalty parameter (`C` or its reciprocal `alpha`) for both the learner and the direct comparison. The refusal test explicitly leaves the scorer's weight request unset because named scorer defaults differ across releases.

The new regression in `test_assessment_cache_exact_keys.py` requires independent defaults and clones to share a key. Changing the metric settings or the weight request must change the key. Unknown callable settings and an unmarked replacement scorer must still raise `NoExactKey`. The existing default learner check and all thresholds stay in place.

## Docs

Updated the nuisance learner reference, the point-treatment TMLE weight discussion and the methods and learners guide, including a screened nested pipeline example and the distinction between routing errors and ordinary candidate failures.

Docs-waiver: docs/technical-reference/collaborative-tmle.md: C-TMLE forwards private draw options and skips ordinary treatment fitting. Its candidate selection, screening restrictions and per-arm checks are unchanged.
Docs-waiver: docs/user-guide/assessment.md: The generated scorer key preserves reuse for equivalent requests. The diagnostics calls, report contents and rules for including refits are unchanged.
Docs-waiver: docs/user-guide/run-time-and-memory.md: Passing the routing setting to each task leaves worker counts, backend selection, fit counts and memory estimates unchanged.

## Checks

GCP ran the 12 targeted modules at `5e81771c724` with 1,909 passes, including treatment and parallel routing, learner helpers, ensemble refits, known mechanisms, C-TMLE argument checks, sweep coverage and the plot result matrix. After mypy flagged an optional method, the routing helper retained the original exception boundary and added two descriptor cases. All 26 focused checks passed at `fa4324426d4`. The docs build passed before the guard adjustment. The prose report identified no new findings on the edited pages.

The full suite and package checks run in CI. This fix changes no registered artifacts or roadmap items.

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [ ] regenerated artifacts carry matching manifest hashes and line-feed endings
- [ ] `docs/roadmap.md` is updated: a delivered item leaves it with a row in `docs/roadmap-delivered.md`, and a new item takes a topic row and a tier
