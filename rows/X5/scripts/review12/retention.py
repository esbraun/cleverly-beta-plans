"""Review 12: what the projection limits of oracle_limits.py do to 5.3's marginal and reading cells.

The prediction in own SD is rescaled from the plan's (prediction / limit, the cell's eff/own ratio)
to the new limit; the engine pilot keeps g2+b1 must fail when its R_p = 1,000 |mean| reaches
0.377 + 1.645/sqrt(1000) = 0.429 (plan 5.1).  Normal approximation, as review 8's g2b1_retention."""
from math import erf, sqrt

Phi = lambda x: 0.5 * (1 + erf(x / sqrt(2)))
cells = {  # cell, effect: (plan limit, plan prediction, projection limit)
    "S g2+b1 iie": (-0.456, -0.41, -0.437),
    "S g1+b1 iie": (+0.018, +0.01, +0.138),
    "S g1+b1 ite": (-0.142, -0.12, -0.064),
    "S g1+q3 iie": (-0.002, -0.00, -0.093),
    "S0 g2+b4 nie": (+1.482, +1.21, +1.220),
    "S0 g1+b4 nie": (-0.572, -0.37, +0.281),
    "S0 g1+b4 nte": (-0.284, -0.25, +0.145),
}
for k, (lim, pred, new) in cells.items():
    ratio = pred / lim if abs(lim) > 0.05 else float("nan")
    newpred = new * ratio if ratio == ratio else float("nan")
    print(f"{k:14s} limit {lim:+.3f} -> {new:+.3f}; prediction {pred:+.2f} -> {newpred:+.3f}")
for label, pred in (("plan", 0.41), ("projection", 0.41 * 0.437 / 0.456)):
    print(f"g2+b1 kept must fail at the engine pilot ({label} prediction {pred:.3f}): "
          f"{1 - Phi((0.429 - pred) * sqrt(1000)):.2f}")
