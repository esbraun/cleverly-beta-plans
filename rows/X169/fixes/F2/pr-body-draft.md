X169-F2 blocked g2 censoring fit and SurvivalCTMLE memory guard.

Docs-waiver: docs/technical-reference/nuisance-learners.md: the GLM change adds a private row-blocked helper for the aliasing check that keeps the same columns; no learner behavior or option changes
Docs-waiver: docs/user-guide/methods-learners.md: the GLM helper is private and the learner catalog is unchanged; SurvivalCTMLE now reads max_memory_bytes=, which this page states generally for fits over time without listing estimators
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the estimators and their estimands are unchanged; the memory guard is described in longitudinal.md and the technical reference
Docs-waiver: docs/user-guide/longitudinal-plans.md: plans and planned fits are unchanged by this PR (F1 counting is a separate PR)
