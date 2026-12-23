## What this changes

Start with `src/cleverly/validation/_interpretation.py`. The PJ1 and LJ1 band-rank placebo rules allowed a verdict even when the fit used conditional densities. Both study designs estimated the density ratio with a classifier. A verdict now requires that method in the original fit and every contributing placebo refit, including draws restored from checkpoints. Automatic selection uses the method the fit actually chose. Conditional densities and missing or unrecognized methods leave the reading descriptive, with the reason shown.

## Evidence

The tests in `tests/unit/test_refuter_calibration_band_registry.py` check both designs, explicit and automatic choices, 20 and 19 refits, and original and refit mismatches. The registry check uses the classifier setting in the study declaration because the historical table omitted it. The tests challenge both size and power coverage and check that the classifier and draw count occur together. No threshold, exemption or learner requirement changed. Fixed examples check the public decision only.

The registered `refuter-calibration-band` study is unaffected. Its primary, size and power fits specify the classifier, and the additional configuration field changes no measured statistic or eligible decision. All other refuter studies and parent estimator studies are unaffected because only these two placebo rules changed eligibility. No studies reran. All committed study artifacts remain byte-identical.

## Docs

Updated `docs/user-guide/refutation.md`, `docs/technical-reference/validation-methods.md` and `docs/technical-reference/method-evidence/refuter-calibration-band.md`. The API index links to the conditions and lists unchanged calls. There is no corresponding library roadmap item.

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

<!-- If implementation behavior changed, name every affected validation study and its
     regeneration command. State which artifacts moved and which stayed byte-identical. -->

<!-- CI runs all of these except the prose report. Running them locally first saves a round trip,
     and `nox -s docs` is the slowest one to learn about from a runner. -->

