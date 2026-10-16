"""Mutation: the tuner influence function drops the at-risk share pi."""
import numpy as np
import cleverly.interventions.tuning as tu
_orig = tu.tuner_influence
def _mut(fitted, doses, frame, at_risk, weights=None):
    out = _orig(fitted, doses, frame, at_risk, weights)
    risk = np.asarray(at_risk, dtype=bool)
    w = tu._normalised(weights, risk.size)
    share = float(np.sum(w[risk]) / np.sum(w))
    return out * share
tu.tuner_influence = _mut
import cleverly.longitudinal.regimen as reg, cleverly.estimators._tuned_policies as tp
reg.tuner_influence = _mut; tp.tuner_influence = _mut
