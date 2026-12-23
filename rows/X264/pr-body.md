## What this changes

Start with `src/cleverly/validation/_interpretation.py`. The PJ1 and LJ1 band-rank placebo rules allowed a verdict even when the fit used conditional densities. Both study designs estimated the density ratio with a classifier. A verdict now requires that method in the original fit and every contributing placebo refit, including draws restored from checkpoints. Automatic selection uses the method the fit actually chose. Conditional densities and missing or unrecognized methods leave the reading descriptive, with the reason shown.

## Evidence

The tests in `tests/unit/test_refuter_calibration_band_registry.py` check both designs, explicit and automatic choices, 20 and 19 refits, and original and refit mismatches. The registry check uses the classifier setting in the study declaration because the historical table omitted it. The tests challenge both size and power coverage and check that the classifier and draw count occur together. No threshold, exemption or learner requirement changed. Fixed examples check the public decision only.

The registered `refuter-calibration-band` study is unaffected. Its primary, size and power fits specify the classifier, and the additional configuration field changes no measured statistic or eligible decision. All other refuter studies and parent estimator studies are unaffected because only these two placebo rules changed eligibility. No studies reran. All committed study artifacts remain byte-identical.

The shared axis table in `tests/unit/test_check_summaries.py` now recognizes the density ratio method and checks the exact explanations for density and unknown methods. Full CI caught the missing table entry. All 15 focused checks passed after the test-only fix, which passed independent review. The companion change to `tests/unit/test_band_placebo.py` pins the structural regimen and other unmatched designs so they do not inherit a classifier warning. The implementation repeat review and statistical-claim review found no outstanding issues.

On GCP, the same eight fixed reports at ba22c730a5d and 75fbf84b9e6 gave identical numerical results, refit call counts, warnings and parent support across all 158 refits. The two density passes at 20 draws became descriptive. Both density controls at 19 stayed descriptive and the four classifier controls retained their passes. For the excluded reports the verdict is undefined, the table is descriptive and both summaries explain why. This comparison measures no operating characteristics.

## Docs

Updated `docs/user-guide/refutation.md`, `docs/technical-reference/validation-methods.md` and `docs/technical-reference/method-evidence/refuter-calibration-band.md`. The API index links to the conditions and lists unchanged calls. There is no corresponding library roadmap item.

## Checks

- [x] `ruff check .` and `ruff format --check .`
- [x] `mypy` (369 files)
- [x] Targeted pytest on GCP (2,134 passed, one skipped, 279 warnings). Full repository checks run in CI.
- [x] `python -m tests.docs_impact --worktree --body-file` without waivers
- [x] `python -m tests.prose` with no undecided findings
- [x] `nox -s docs`
- [ ] Build, strict Twine validation, archive checks and clean install checks run in CI.

No artifact regeneration or roadmap transfer applies.
