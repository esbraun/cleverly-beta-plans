"""Rev 3: the shipped interval sigma = max(sigma_IC, sigma_pw) on the probe 5 draws, with the pw contrast
variance floored at 0 (a non-positive pw variance falls back to the IC variance)."""
import sys, numpy as np, pandas as pd
from scipy.stats import norm
Z = norm.ppf(0.975)
def st(err, se):
    cov = np.abs(err) <= Z * se; q = pd.qcut(se, 4, labels=False, duplicates="drop"); sd = err.std(ddof=1)
    return cov.mean(), cov[q == 0].mean(), np.corrcoef(err, se)[0, 1], se.mean() / sd, se.std() / se.mean(), (err > Z*se).mean(), (err < -Z*se).mean()
rows = []
for f in sys.argv[1:]:
    d = pd.read_parquet(f)
    for (study, est, route, name), g in d.groupby(["study", "est", "route", "estimand"]):
        err = (g.psi - g.truth).to_numpy(); n = g.n.to_numpy()
        vd = g.vd_base + g.vd_comdiag
        if name.startswith("ey"):
            vpw = vd; npos = 0
        else:
            vpw = vd + g.vn_emp - 2 * (g.cr_base + g.cr_comdiag)
            npos = int((vpw <= 0).sum())
        se_pw = np.sqrt(np.maximum(vpw, 0) / n)
        se_w = g.se_wald.to_numpy(); se_max = np.maximum(se_w, se_pw)
        W = st(err, se_w); M = st(err, se_max); C = st(err, se_pw.to_numpy())
        rows.append(dict(study=study, est=est, route=route, est_=name[:12], R=len(g), nonpos=npos,
                         share_pw=(se_pw > se_w).mean(),
                         wald_cov=W[0], max_cov=M[0], pw_cov=C[0], wald_lowQ=W[1], max_lowQ=M[1],
                         wald_corr=W[2], max_corr=M[2], wald_ser=W[3], max_ser=M[3], pw_ser=C[3], wald_cv=W[4], max_cv=M[4],
                         max_above=M[5], max_below=M[6]))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(pd.DataFrame(rows).round(3).to_string())
