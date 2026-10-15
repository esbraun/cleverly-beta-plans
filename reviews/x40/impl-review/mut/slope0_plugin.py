"""Mutation: |e'| forced to 0 (control) (drops the 1/factor of a tuned Scale)."""
import cleverly.interventions.policy as pol
import cleverly.longitudinal.regimen as reg
import cleverly.estimators._tuned_policies as tp

_orig = pol.tuned_cap_parts

def _mut(policy, fitted, frame, n):
    b, e, g, s = _orig(policy, fitted, frame, n)
    return b, e, g, 0.0

for mod in (pol, reg, tp):
    if hasattr(mod, "tuned_cap_parts"):
        mod.tuned_cap_parts = _mut
print("slope mutation installed")
