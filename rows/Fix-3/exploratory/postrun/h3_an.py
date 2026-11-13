"""Read h3_se.py's replicate files: coverage, SE ratio with a 99% bootstrap interval, and the
decomposition against H3's exact efficiency SDs. python h3_an.py <csv> [<csv> ...]"""
import sys
import numpy as np, pandas as pd
from scipy import stats
EFF = {"msm[(intercept)][V=2]": 14.38449960984247, "msm[a][V=2]": 14.953379997757368,
       "msm[W][V=2]": 10.101453072512538}
TRUTH = {"msm[(intercept)][V=2]": 0.6, "msm[a][V=2]": 0.9, "msm[W][V=2]": -0.4}
rng = np.random.default_rng(1)
for path in sys.argv[1:]:
    d = pd.read_csv(path)
    print(path, "fits", d.r.nunique(), "errors", int(d.get("err", pd.Series(dtype=str)).notna().sum()))
    d = d[d.psi.notna()]
    for nm, g in d.groupby("name"):
        n = int(g.n.iloc[0]); err = g.psi - TRUTH[nm]; se = g.se; R = len(g)
        z = stats.norm.ppf(0.975)
        cov = float((np.abs(err) <= z * se).mean())
        tq = stats.t.ppf(0.975, 5)  # placeholder not used
        sd = err.std(ddof=1)
        idx = rng.integers(0, R, size=(2000, R))
        e, s = err.to_numpy(), se.to_numpy()
        boot = s[idx].mean(1) / e[idx].std(1, ddof=1)
        lo, hi = np.quantile(boot, [0.005, 0.995])
        cp = stats.binomtest(int(round(cov * R)), R).proportion_ci(0.99)
        effse = EFF[nm] / np.sqrt(n)
        orc = float((np.abs(err) <= z * sd).mean())
        print(f"  {nm:24s} n={n} R={R} cov={cov:.4f} [{cp.low:.4f},{cp.high:.4f}] se_ratio={s.mean()/sd:.4f} [{lo:.4f},{hi:.4f}]"
              f" bias/sd={err.mean()/sd:.3f} empSD/eff={sd/effse:.4f} rmsSE/eff={np.sqrt((s**2).mean())/effse:.4f} oracle_sd_cov={orc:.4f}"
              f" miss_low={(err > z*se).mean():.4f} miss_high={(err < -z*se).mean():.4f}")
