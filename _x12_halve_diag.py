"""Why halve's calibration SE ratio is 1.04: predict the TMLE's variance with the binned ratio.

TMLE IF with a correct parametric outcome and a binned oracle ratio r_b:
  D_b + c' I^{-1} X (Y - Q),  c = E[(r - r_b) Q (1 - Q) X],  I = E[Q (1 - Q) X X'],
where D_b is the efficient-curve form with r_b.  Reported SE ~ sd(D_b); empirical ~ sd(full).
Not committed.
"""
import sys, warnings, json
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
import numpy as np
from tests.studies import canonical_policy_point_mtp as s, policy_point_mtp_properties as p

n = int(sys.argv[1])
out = {}
for label, name in (("halve below 3", p.HALVE), ("x1.25", p.X125), ("piecewise", "ate_policy[piecewise vs natural course]")):
    ratios = []
    f = s.sample(n, 20261301)
    r = s.fit(f, chosen=p._pair(label))
    rb = np.asarray(r.nuisance.policies.policy_ratio[:, 1], dtype=float)
    a, w1, w2, y = (f[c].to_numpy() for c in ("A", "W1", "W2", "Y"))
    q = s.outcome_mean(a, w1, w2)
    qd = s.outcome_mean(s.MAPS[label](a), w1, w2)
    rt = p._true_ratio(label, a, s.dose_mean(w1, w2))
    X = np.column_stack([np.ones(n), a, w1, w2, a**2])
    v = q * (1 - q)
    I = (X * v[:, None]).T @ X / n
    c = ((rt - rb) * v) @ X / n
    D_b = (rb - 1) * (y - q) + qd - q
    full = D_b + (X @ np.linalg.solve(I, c)) * (y - q)
    bound = p.EFFICIENCY_SD[{"halve below 3": "halve", "x1.25": "x1_25", "piecewise": "piecewise"}[label]]
    out[label] = {"reported_over_bound": float(np.std(D_b) / bound), "empirical_over_bound": float(np.std(full) / bound),
                  "predicted_se_ratio": float(np.std(D_b) / np.std(full)), "mean_abs_ratio_error": float(np.mean(np.abs(rt - rb)))}
print(json.dumps(out, indent=1))
