## What this changes

Start with `docs/user-guide/assessment.md`. A point TMLE fit can spend more time on the first assessment than on estimation, even when refits are off. X190 adds `result.assessment_work()` to estimate inverse-weight calibration work. Call `result.assess(include_redraws=False)` to defer the entire nuisance check. Validation then reports the omission and cannot pass. The full family stays together so its multiplicity adjustment and diagnostic meaning are preserved.

## Evidence

[Paired measurements and raw records](https://github.com/esbraun/cleverly-beta-plans/blob/2ceef89aba478716e57539cdfba729a88f59d1c8/rows/X190/results.md) cover 100,000 rows and 100 features on GCP. Warm medians were 1.32 s to fit, 3.63 s for first assessment (3.20 s redraws), 2.9 ms cached, 0.141 s for the preview and 0.196 s for partial assessment. Full assessment stays on by default because it flagged both arms of the planted propensity error after recovery. No learner refits occurred during assessment. This is a work control, with no general speed claim.

Across 29 processes, the 121 complete reports agreed with their seeded baselines at absolute tolerance 1e-12 and relative tolerance 1e-11 for floats, with exact discrete checks. All 36 partial reports blocked a pass and preserved unrelated statuses. One new test module exercises both orders, eviction and design gates. No exemptions, thresholds or support labels changed.

The shared reader test in `tests/unit/test_point_vector_treatment.py` now requires the preview to be present and successful. The scalar fit adjusts for F and W, while the vector fit adjusts for W. The density vector also tests a cell slope. The test pins the width and family size for both routes and requires exact equality of every other preview field. Both cases passed the targeted headless rerun.

The six registered studies on the shared calibration path are unaffected. `calibration-slope-warning`, `learner-assessment-families` and `learner-assessment-longitudinal` keep the same eligible family and slope thresholds. `inverse-weight-calibration`, `inverse-weight-calibration-families` and `inverse-weight-calibration-longitudinal` keep the same groups, work counts, references, draws and seeded tests. None requests the preview or deferral. No registered study artifacts changed.

An unrelated CI failure exposed an unseeded inner split in the shared competing-risks plotting fixture in `tests/unit/test_plotting_x100.py`. The split could give both causes identical weights. The fixture now fixes the Super Learner seed to 0. The test still requires different weights, correct bars for each cause and the same mutation control. The failing case passed headlessly. No production seeding changed.

## Docs

Updated the assessment and results guides, workflow, sensitivity API, validation methods, point result docstrings and architecture invariants. This audit fix has no roadmap entry.

## Checks

- [x] Independent plan, implementation, benchmark design and results reviews. Resolved all findings.
- [x] GCP Ruff lint and format, mypy (371 source files), targeted assessment, calibration, learner, sweep and plot matrix checks.
- [x] Docs impact without waivers, prose and documentation checks, strict Sphinx build via nox.
- [ ] Standard PR CI covers the suite and packaging checks. No registered evidence regeneration or roadmap change applies.

GCP targeted library gate (documentation checks reported separately, including 7,831 after paragraph fixes).

pytest: 2264 passed, 0 skipped.
