## What this changes

Start with `docs/user-guide/assessment.md`. A point TMLE fit can spend more time on the first assessment than on estimation, even when refits are off. X190 adds `result.assessment_work()` to estimate inverse-weight calibration work. Call `result.assess(include_redraws=False)` to defer the entire nuisance check. Validation then reports the omission and cannot pass. The full family stays together so its multiplicity adjustment and diagnostic meaning are preserved.

## Evidence

The six registered studies on the shared calibration path are unaffected. `calibration-slope-warning`, `learner-assessment-families` and `learner-assessment-longitudinal` keep the same eligible family and slope thresholds. `inverse-weight-calibration`, `inverse-weight-calibration-families` and `inverse-weight-calibration-longitudinal` keep the same groups, work counts, references, draws and seeded tests. None requests the preview or deferral. No registered study artifacts changed.

## Docs

Updated the assessment guide, workflow, validation methods, point result docstrings and architecture invariants.

## Checks

Pending independent review, targeted tests and paired measurements on GCP.
