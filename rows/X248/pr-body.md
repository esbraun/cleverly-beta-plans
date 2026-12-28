## Release notes

- Call `study.identify(target).available_methods()` to check which methods fit a design.
  The list checks the target against two-phase and case-control restrictions and excludes
  longitudinal baselines with replicate weights. For fixed continuous doses, the parametric
  g-formula remains available without replicates when its covariate laws are specified.
  An available row without an `only` hint accepts the method defaults. A hint gives
  settings to use when the defaults refuse. Check `effect.planned_fits()` before training.
  A particular split or fitted model can still fail.
- The hints cover separable effects, direct Riesz learning, two-fold DR-TMLE and
  continuous longitudinal outcomes. For ordinary static regimens, TMLE, SDR and IPSI
  accept declared outcome bounds or in-sample fitting. G-computation with its default
  learners and longitudinal Riesz TMLE need bounds for a continuous outcome.
- When treatment and outcome are missing on the same rows, adaptive IPTW needs
  `cross_fit=False`. Collaborative TMLE is unavailable because per-arm outcome-adaptive
  selection needs a missing outcome among rows with recorded treatment. Learned-rule
  reports require a design that admits the target and method.
- The list flags targets that require a binary outcome and rules out collaborative
  TMLE when clusters and baseline strata occur together. It shows the bounds
  needed for conditional contrasts and for natural-course means and attributable
  risks with missing continuous outcomes. A negative observed outcome rules out the
  conditional log ratio. Restricted treatment adjustment rules out per-arm outcome-adaptive
  selection and incremental interventions. For a difference projection with an estimated
  weight-tilted declaration, the empty DR guard gives ordinary TMLE.
- For a controlled direct effect of a conditional contrast, the list shows DR-TMLE and
  collaborative TMLE as unavailable. Every such fit was already refused.
- Clustered collaborative TMLE refusals identify the selected strategy and keep the
  clusters in the suggested alternatives. Derivative advice accounts for the whole
  request, including natural-course targets with missing outcomes. Malformed target
  declarations retain the clustered refusal and ordinary TMLE advice.
  A split-plan mismatch reports what the data
  fingerprints establish without assuming that every row moved.
- The identified effect’s return type now includes continuous-time survival results.
  The guide distinguishes the causal question’s method names from the availability
  table’s settings indicator.

## Documentation review

Docs-waiver: docs/technical-reference/conditional-effects.md: The zero lower bound and the projection equations are unchanged.
Docs-waiver: docs/user-guide/conditional-effects.md: The guide already requires nonnegative outcomes and bounds starting at zero for log ratios.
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
