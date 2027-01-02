## Fixed

- `ParametricGFormula` now fits a regimen that combines an odds tilt at a binary
  decision with a stochastic or modified treatment policy at another decision,
  in either order. Previously the fit stopped while computing diagnostics.

Docs-waiver: docs/technical-reference/longitudinal-tmle.md: LTMLE still requires declared mechanisms for odds tilts.
Docs-waiver: docs/user-guide/longitudinal.md: the panel layout and missing outcome rules are unchanged.
Docs-waiver: docs/user-guide/longitudinal-plans.md: the declaration syntax and node types are unchanged.
