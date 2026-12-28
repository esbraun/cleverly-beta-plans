## Release notes

- Call `study.identify(target).available_methods()` to check which methods fit a design.
  The list now accounts for fixed continuous doses, sampling designs and replicate weights.
  It gives settings for separable effects, missing outcomes, direct Riesz learning and
  two-fold DR-TMLE. Check `effect.planned_fits()` with the selected method and settings
  before training. Listing cannot predict problems that depend on the actual split.
- The list flags targets that require a binary outcome and rules out collaborative
  TMLE when clusters and baseline strata occur together. It shows the bounds
  needed for conditional contrasts and for natural-course means and attributable
  risks with missing continuous outcomes.
- For a controlled direct effect of a conditional contrast, the list shows DR-TMLE and
  collaborative TMLE as unavailable. Every such fit was already refused.
- Clustered collaborative TMLE refusals identify the selected strategy and keep the
  clusters in the suggested alternatives. A split-plan mismatch reports what the data
  fingerprints establish without assuming that every row moved.
- The identified effect’s return type now includes continuous-time survival results.
  The guide distinguishes the causal question’s method names from the availability
  table’s settings indicator.

## Documentation review

Docs-waiver: docs/technical-reference/dr-tmle/index.md: The DR estimator and its evidence are unchanged.
Docs-waiver: docs/technical-reference/dr-tmle/supported-estimands.md: Existing missing-outcome and fold limits still apply.
Docs-waiver: docs/technical-reference/longitudinal-tmle.md: The hazard and fixed-dose guards still enforce the documented rules.
Docs-waiver: docs/technical-reference/nuisance-learners.md: No learner or fold assignment changed.
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: The sampling correction and scale requirements are unchanged.
Docs-waiver: docs/user-guide/data-design.md: Column roles and design declarations are unchanged.
Docs-waiver: docs/user-guide/estimands.md: No target or identification rule changed.
Docs-waiver: docs/user-guide/longitudinal-estimators.md: The same estimator configurations fit.
Docs-waiver: docs/user-guide/longitudinal-plans.md: The estimated tilt example still has the same exclusions.
Docs-waiver: docs/user-guide/longitudinal.md: Panel setup and estimation calls are unchanged.
Docs-waiver: docs/user-guide/refutation.md: Only a source comment about resampled positions changed.
Docs-waiver: docs/user-guide/results-assessment.md: The provenance digest definitions still apply.
Docs-waiver: docs/user-guide/survival-competing-events.md: The existing hazard one-step example still applies.
Docs-waiver: docs/user-guide/survival-fitting.md: The drift change corrects a docstring receiver only.
Docs-waiver: docs/user-guide/survival.md: No survival design or fitting arguments changed.
