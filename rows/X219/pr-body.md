## What this changes

Start with `_x76_adjustment_rows()` in `src/cleverly/_support_rows.py`. Both T54 rows accepted the ratio family (P2), and the stacked row allowed Wald intervals for every arm mean. The restricted treatment study measured neither ratio intervals nor stacked arm mean intervals.

For binary point TMLE with a valid treatment restriction, both rows now match P1 alone. The in-sample row cites the primary coverage results for both arm means. Stacked Wald support is limited to the ATE, which stays supported alongside experimental arm mean intervals. Requesting either ratio adds P2 to the requested families, so even a jointly requested ATE reads experimental. Post-fit ratios and contrasts also read experimental. Request `ate` directly for the supported difference.

## Evidence

The regression witness exposed 18 failures before the fix, including 12 direct ratio cases, three stacked mean cases, two derived cases and the registry check. The revised witness passed all 49 tests. The focused run passed 850 tests.

The shared test in `tests/unit/test_option_adjustment_witness.py` used to require support for both stacked mean intervals. It now checks each target, fitting mode, evidence record and row limit, retaining the ATE and invalid-restriction controls and adding ATT, ATC and unrestricted fits. It also checks repeats, retargeting and reported labels. No threshold, tolerance, exemption or accepted failure changed.

Only support metadata and its presentation change. Estimates, standard errors, interval calculations and learner rules are unchanged. No study needs regeneration. All recorded artifacts and verdicts for `option-treatment-adjustment` remain byte-identical, and its canonical README now describes the corrected labels. The implementation and statistical claim reviews found no outstanding issues.

## Docs

Updated the point TMLE reference, scope and refusals, evidence overview, treatment adjustment evidence page, validation grid, data design guide and learner guide. The guides distinguish learner validation from interval support. The general explanation of per-estimate labels in `reading-output.md` still applies.

Docs-waiver: docs/technical-reference/inference.md: Passing the estimate name changes the evidence label only. The inference status, arm leverage correction and interval calculation are unchanged.

Docs-waiver: docs/technical-reference/index.md: The index links to the same T54 study without listing targets or fitting modes.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] CI verifies the fast suite in a full checkout. After the variance changes the lean checkout passed 298 targeted checks with 13 skips, plus 25 prose checks.
- [ ] `python -m tests.docs_impact` passes against main with this body
- [x] `python -m tests.prose` findings are resolved or recorded
- [x] Strict Sphinx HTML build passed with warnings treated as errors (equivalent to `nox -s docs`)
- [ ] Build, strict Twine validation, archive and clean install checks pass
- Artifact and roadmap checks do not apply. No regenerated artifacts or roadmap changes.

Evidence grid pytest: 2,235 passed, 26 skipped, 1 failed on the X217 per-arm study's five-limit count. Recheck after X217 lands.
