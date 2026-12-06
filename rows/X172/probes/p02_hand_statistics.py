"""P02: placebo t, subset rho and reference, noise shift recomputed by hand from the refits (exact)."""
import numpy as np
from scipy import stats
from _common import *
from cleverly.validation import refute

df = frame(800, seed=1)
for cf in (False, True):
    kw = dict(cross_fit=cf, random_state=5)
    if cf: kw["q_bounds"] = (df.Y.min() - 1, df.Y.max() + 1)
    res = CausalStudy(df, design=design()).estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), **kw)
    r = refute(res, random_state=3)
    se = res["ate"].plugin_std_error; psi = res["ate"].psi
    pl = r["placebo"]; v = np.array(pl.values); t = v.mean() / (v.std(ddof=1) / np.sqrt(v.size))
    print(f"cross_fit={cf} placebo t lib={pl.statistic:.12g} hand={t:.12g} p lib={pl.statistic_pvalue:.6g} hand={2*stats.t.sf(abs(t), v.size-1):.6g}")
    sb = r["subset"]; v = np.array(sb.values); n = len(df); m = int(0.7 * n)
    ref = se * np.sqrt((n / m - 1) * n / (n - 1)); rho = v.std(ddof=1) / ref
    print(f"  subset rho lib={sb.statistic:.12g} hand={rho:.12g}")
    nc = r["random_common_cause"]; v = np.array(nc.values)
    print(f"  noise shift lib={nc.statistic:.12g} hand={(v.mean()-psi)/se:.12g} extras={nc.extras}")
    # Paired baseline witness: learners that ignore the appended noise column give shift exactly 0.
    res2 = CausalStudy(df, design=design()).estimate(ATE(), outcome_learner=FirstKReg(LinearRegression(), 5), treatment_learner=FirstKClf(LogisticRegression(), 4), **kw)
    r2 = refute(res2, tests=("random_common_cause",), random_state=3)
    v2 = np.array(r2["random_common_cause"].values)
    print(f"  noise-blind learners: max |refit - original| = {np.max(np.abs(v2 - res2['ate'].psi)):.3g}")
    # seed_spread: noise-blind learner => the seed-spread baseline is genuine fold noise; with no-fold fit it is 0
    r3 = refute(res2, tests=("random_common_cause",), random_state=3, seed_spread=True)
    print("  seed_spread extras:", r3["random_common_cause"].extras)
