## What this changes

Read src/cleverly/_support.py first. T21 matched a known density without checking its resolution. At +0.5 capped at 3, even three core bins gave the mean and contrast a supported label. X218 checks the fitted grid, original maps and actual reference when assigning support.

## Evidence

At 45e778060d3 the policy module passed all 157 tests, including both fitted-route regressions. A focused rerun passed 12 cases. The new route witnesses had four failures before the fix.

The primary shift-policies study covers five targets at 320 core bins. The 20-bin Python property evidence covers only the capped shift against natural course with both nuisances correct. Refinement preserves core boundaries. Lost quantiles, unavailable provenance and other grid sizes cannot establish these claims. The separate learned-density route retains its own grid and policies. On replay, changing a declaration cannot make a learned fit count as known or confer the 40-bin label on another resolution.

The shift-policies and point-shift-learned-density results stand. No numerical fitting, targeting or interval computation changes. Other density studies are unaffected because the extra diagnostic reports a count from existing quantiles. No artifact or study declaration was regenerated.

Shared test changes align the T21 positive in tests/studies/support_cases.py with the primary grid. The point density and tuned cap tests use a real matching oracle, retain the coarse negative and isolate the tuned-cap difference. Their entries in tests/tiers.py preserve every-interpreter coverage when importing that oracle. The unrefined-grid mutation in test_density_reconstruction.py disables refinement for both the oracle and the fit. The two-draw 0.05 gap threshold remains unchanged. No thresholds or floors changed.

## Docs

Updated the technical index, point-treatment TMLE, nuisance learners and the continuous modified treatment policy evidence page. Corrected the grid description in longitudinal TMLE and the policies and settings guides. DensityDiagnostics distinguishes requested, surviving and refined bin counts.

Docs-waiver: docs/development/pull-requests.md: The two oracle imports preserve the existing test tiers and change no CI jobs or PR requirements.
Docs-waiver: docs/development/testing-strategy.md: Two library tests using study fixtures join EVERY_WITH_STUDY_IMPORTS exactly as the existing tier rule requires.
Docs-waiver: docs/technical-reference/inference.md: Passing the estimate name to the support check leaves inference statuses, interval construction and standard errors unchanged.
Docs-waiver: docs/user-guide/estimands.md: The private policy record verifies cached arms without changing any policy definition, target or contrast.
Docs-waiver: docs/user-guide/methods-learners.md: The grid check changes no learner selection or validation advice and the examples make no T21 coverage claim.
Docs-waiver: docs/user-guide/results-assessment.md: Rebuilding support by estimate name preserves the existing per-estimate reason, result interface and saving instructions.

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
