from pathlib import Path

p = Path("docs/roadmap.md")
s = p.read_text(encoding="utf-8")
row_start = s.index("| 1.7 | Known stochastic categorical policies at a longitudinal node |")
row_end = s.index("\n", row_start) + 1
s = s[:row_start] + s[row_end:]
a = s.index("### F1. Stochastic categorical policies at a longitudinal node")
b = s.index("### X12. Modified treatment policies beyond the additive point shift")
s = s[:a] + s[b:]

old = """Each policy must be fixed before the fit and declared `"known"`, as `Rule` and `DynamicRegimen`
declare it. A policy learned from the analysis sample stays refused."""
new = """Each policy must be fixed before the fit and declared `"known"`, as `Rule` and `DynamicRegimen`
declare it. A policy learned from the analysis sample stays refused.

Part (b) can build on four private helpers that the
[known stochastic policies](technical-reference/longitudinal-tmle.md#known-stochastic-policies)
fit ships. They are `regimen._node_numerator(plan, data, time)`, the plan's density at the
observed arm; `sequential.outcome_design(data, plan, time, arm)`, the node design with the arm
blocks; `sequential._carried(policy, by_arm)`, the policy-weighted mean of the per-level
predictions; and `Plan.masks(data)`, the support masks. A categorical policy $d(a_t, h_t)$ passes
the one-hot matrix of $d$ as `policy` to `_carried`. Its numerator reads the fitted mechanism,
so `_node_numerator` must gain an argument for `Mechanism.treatment_observed`, the `(n, K)`
matrix of $g_t(\\cdot \\mid H_t)$."""
assert s.count(old) == 1
s = s.replace(old, new)

old = """Part (b) is a different parameter from part (a). Give it its own name and its own estimand, and
do not alias it to `Incremental`."""
new = """Part (b) is a different parameter from part (a). Give it its own name and its own estimand, and
do not alias it to `Incremental`.

A tilt is a policy density that is a function of the mechanism. The
[known stochastic policies](technical-reference/longitudinal-tmle.md#known-stochastic-policies)
fit carries such a density through `sequential._carried(policy, by_arm)` and reads its numerator
through `regimen._node_numerator(plan, data, time)`. A tilt also needs the numerator to read
`Mechanism.treatment_observed`, and the curve needs a mechanism-derivative term at every node."""
assert s.count(old) == 1
s = s.replace(old, new)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
