## What this changes

Read src/cleverly/_support.py first. T21 matched a known density without checking its resolution. At +0.5 capped at 3, even three core bins gave the mean and contrast a supported label. X218 checks the fitted grid, original maps and actual reference when assigning support.

## Evidence

The primary shift-policies study covers five targets at 320 core bins. The 20-bin Python property evidence covers only the capped shift against natural course with both nuisances correct. Refinement preserves core boundaries. Lost quantiles, unavailable provenance and other grid sizes cannot establish these claims. The separate learned-density route retains its own grid and policies.

The shift-policies and point-shift-learned-density results stand. No numerical fitting, targeting or interval computation changes. Other density studies are unaffected because the extra diagnostic reports a count from existing quantiles. No artifact or study declaration was regenerated.

Shared test changes align the T21 positive in tests/studies/support_cases.py with the primary grid. The point density and tuned cap tests use a real matching oracle, retain the coarse negative and isolate the tuned-cap difference. Their entries in tests/tiers.py preserve every-interpreter coverage when importing that oracle. No thresholds or floors changed.

## Docs

Updated the technical index, point-treatment TMLE, nuisance learners and the continuous modified treatment policy evidence page.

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
