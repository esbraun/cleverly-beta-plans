"""Review 3: does S beat a width-matched inflation of the IC SE?  First review's 193 draws
(review/review_draws.csv.gz; se_mb is the PV SE), first quartile, identity and logit scale.
S is max(IC, PV) here (the switch fires in 93% to 100% of these draws).  Small sample: indicative."""
import numpy as np, pandas as pd
from scipy.stats import norm
d = pd.read_csv("/home/user/cleverly-beta-plans/rows/X6/exploratory/review/review_draws.csv.gz")
d = d[d.error.isna() & d.estimand.str.contains("0.46")]
z = norm.ppf(0.975)
def cover(est, se, truth, level):
    if level:  # logit scale for levels
        lo = lambda p: np.log(p / (1 - p))
        s = se / (est * (1 - est))
        return np.abs(lo(est) - lo(truth)) <= z * s
    return np.abs(est - truth) <= z * se
for name, g in d.groupby("estimand"):
    level = name.startswith("cif")
    ic, pv = g.se_ic.values, g.se_mb.values
    s = np.maximum(ic, pv)
    k = s.mean() / ic.mean()
    c_ic, c_s, c_k = (cover(g.estimate.values, x, g.truth.values, level).mean() for x in (ic, s, k * ic))
    print(f"{name[:46]:46s} n {len(g)} k {k:.3f} cov IC {c_ic:.3f} S {c_s:.3f} IC*k {c_k:.3f}")
