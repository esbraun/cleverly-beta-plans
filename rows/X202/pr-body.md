## What this changes

Read `src/cleverly/learners/_fitting.py` first. Screening a pipeline added an outer step, and the fit passed weights only as far as the inner pipeline. The same failure occurred with nested pipelines without screening. Follow the final step through every layer for weights, groups and units. With scikit-learn metadata routing enabled, check requests and protect those vectors from transformation. Carry the caller's routing setting into each worker.

Before drawing folds, TMLE checks that every classifier needed to learn a discrete treatment mechanism with unequal weights explicitly accepts `sample_weight`. A classifier that only accepts arbitrary keywords can silently discard the weights. The generated lasso pipelines keep unweighted scaling and weighted fitting, including weighted validation log loss for classification.

## Evidence

A 12-row reproduction on the base revision raised a pipeline argument error for both screened and nested fits, even with unit weights. Supplying the complete step path matched the reference probabilities exactly. The new tests compare vectors and predictions with direct fits on the same training rows, check failures before fitting, compare generated models with the previous routing-off defaults and exercise reused workers.

**Registered studies** — Unaffected. No registered caller was found using treatment screening or enabling metadata routing. The weighted TMLE oracle names the weight argument. The learned weighted TMLE study uses bare logistic regression and a deliberate omission control. Conditional projection and sparse arm support use bare, flat or generated learners. Their existing fits retain the same arguments and scoring. The failing nested calls produced no estimates. No study needs a rerun or a recorded-before note. All committed study artifacts are unchanged.

Use `full-ci` because scikit-learn metadata requests, cloning and cross-validation scoring can vary across dependency releases.

## Docs

Updated the nuisance learner reference, the point-treatment TMLE weight discussion and the methods and learners guide, including a screened nested pipeline example.

Docs-waiver: docs/technical-reference/collaborative-tmle.md: C-TMLE forwards private draw options and skips ordinary treatment fitting. Its candidate selection, screening restrictions and per-arm checks are unchanged.
Docs-waiver: docs/user-guide/run-time-and-memory.md: Passing the routing setting to each task leaves worker counts, backend selection, fit counts and memory estimates unchanged.

## Checks
- [ ] `ruff check .` and `ruff format --check .` pass
- [ ] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes
- [ ] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [ ] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [ ] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [ ] regenerated artifacts carry matching manifest hashes and line-feed endings
- [ ] `docs/roadmap.md` is updated: a delivered item leaves it with a row in `docs/roadmap-delivered.md`, and a new item takes a topic row and a tier
