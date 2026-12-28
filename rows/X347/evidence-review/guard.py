"""Turn a copy of the prototype into rev 5 plus the shared check in rows of positive weight.
Usage: python guard.py <checkout> {followers|fitted|both}. "followers" leaves the policy-arm check as it is; "fitted" masks its
fitted rows only and not the rows whose policy probability it reads."""
import sys, pathlib
root, mode = pathlib.Path(sys.argv[1]), sys.argv[2]
p = root / "src/cleverly/longitudinal/sequential.py"; s = p.read_text()
def sub(s, a, b, n=1):
    assert s.count(a) == n, (a, s.count(a)); return s.replace(a, b)
s = sub(s, '''recursion's diagnostic."""
    if fitted_on.any():''', '''recursion's diagnostic."""
    fitted_on = fitted_on & (np.asarray(data.weights) > 0.0)
    if fitted_on.any():''')
if mode != "followers":
    s = sub(s, '''    density = plan.policy_at(time)
    observed = plan.arm(time)
    for code, level in enumerate(data.treatment_levels[time - 1]):
        if not np.any(density[at_risk, code] > 0.0):''', '''    density = plan.policy_at(time)
    observed = plan.arm(time)
    weighted = np.asarray(data.weights) > 0.0
    at_risk, fitted_on = at_risk & weighted, fitted_on & weighted
    for code, level in enumerate(data.treatment_levels[time - 1]):
        if not np.any(density[at_risk, code] > 0.0):''')
s = sub(s, "    reached = masks.uncensored[:, time - 1] & masks.followed[:, time - 1]\n    if not reached.any():\n        return \"\"\n    failed",
 "    reached = masks.uncensored[:, time - 1] & masks.followed[:, time - 1]\n    reached = reached & (np.asarray(data.weights) > 0.0)\n    if not reached.any():\n        return \"\"\n    failed")
s = sub(s, "    if not plan.regimen.is_rule(time):\n        return \"\"\n    assigned = plan.arm(time)[at_risk]", "    if time > len(plan.regimen.plan) or not plan.regimen.is_rule(time):\n        return \"\"\n    assigned = plan.arm(time)[at_risk]")
if mode == "fitted": s = sub(s, "at_risk, fitted_on = at_risk & weighted, fitted_on & weighted", "fitted_on = fitted_on & weighted")
p.write_text(s)
h = root / "src/cleverly/longitudinal/hazard.py"; t = h.read_text()
# the shared check runs in the preflight, so the prototype's own check goes
t = sub(t, 'if os.environ.get("X347") != "drop":\n        return\n    for r, label', 'return\n    for r, label')
h.write_text(t)
