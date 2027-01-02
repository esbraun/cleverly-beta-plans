## Fixes

- ParametricGFormula now reports overlap when a plan changes treatment odds without a separate policy. Previously support(), run_all() and assess() raised IndexError.

Append the merged pull request link at release time.

Docs-waiver: docs/technical-reference/longitudinal-tmle.md: The targeted estimator and its treatment laws are unchanged.
Docs-waiver: docs/user-guide/longitudinal.md: The common workflow and result interface are unchanged.
Docs-waiver: docs/user-guide/longitudinal-plans.md: The accepted plans and their syntax are unchanged.
