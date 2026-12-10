X158-F6: weighted fluctuation for the dose-response curve, curve SE from the initial-Q residual, node Kish support floor 60 (provisional), continuous MSM IC on the initial-Q residual.

Docs-waiver: docs/technical-reference/point-treatment-tmle.md: the TMLE change only passes the continuous-dose MSM's initial-Q residual to the target; the curve's IC is documented in msm-projections.md, updated here, and this page links there
Docs-waiver: inverse_sum: parameter of the internal node_kish helper, not a public name; the floor is documented in dose-response.md
Docs-waiver: msm_initial: field of the internal TargetContext dataclass, not user-facing
Docs-waiver: w_nodes: parameter of the internal fluctuation helpers, not a public name
Docs-waiver: w_obs: parameter of the internal fluctuation helpers, not a public name
