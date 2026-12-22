merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

## Verified, no finding

- The shared major in implementation-review.md and docs-review.md is resolved. Reviewed only
  6b001f9b320..508e3cd0c9e against the two remediation tables at plans cce286797b76.
  All six pages assign learner selection and validation to users. The survival guide explicitly
  includes defaults. Each link reaches the diagnostic families and limits under "Checks of one
  fit's learners". The repository's relative-link check passed on all six pages.
- The evidence manifest separates identities at truth from prediction accuracy. The index,
  longitudinal reference and both study pages distinguish interval evidence from learner
  suitability. The full-refit statement about knowing the generating laws agrees with the
  cell means in tests/studies/full_refit_bootstrap_properties.py (70-122, 280 onward).
  No new numerical claim, learner implementation, class or settings gate, or certification.
- Ran the survival guide's first fit with cross_fit=True as directed for the diagnostic.
  The calibration check returned ran, with treatment at baseline, censoring at visits 2-4
  and regression or outcome slopes across visits 1-4 for both arms at horizon 4.
  These slopes assess the spread of predictions relative to their targets. They cannot
  establish correct specification. _learner_longitudinal.py:628 onward excludes in-sample
  fits and untestable slopes. The guidance describes a check, without promising a verdict.
- Docs impact passed on the branch with the draft PR body and on the six-page diff alone
  without waivers. Applying the full PR body only to the documentation commit flagged
  the three earlier code waivers as stale because their code was outside that diff.
  No new waiver, map or test change. git diff --check passed. No study run.

## Findings

None. The shared fix is complete. Combined checks remain with the coordinator.
