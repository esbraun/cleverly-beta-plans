"""Rev 3 (finding A4): does the moment df measure the noise of the variance estimate, and is
sigma_hat independent of the error, on each diagnosis law?  Reads rev 1/rev 2 parquets only
(no new fits, no held-out law).  For each estimand: the empirical relative variance of se^2
over replicates against the mean of 2/nu that the moment df implies; corr(se^2, err^2) and
corr(se, err) (signed); normal and capped-t coverage.  Usage: python noise_vs_df.py <dir>"""
import sys, numpy as np, pandas as pd
from scipy import stats
D = sys.argv[1]
z = stats.norm.ppf(.975)
def nu_of(d):
    if "kappa" in d:  # rev 1 parquets (n = 2000): kappa over all rows, as scale_compare.py
        n = 2000.0
        m = d.nnz.to_numpy(float) if "nnz" in d else np.full(len(d), n)
        km = d.kappa.to_numpy(float) * m / n
        return np.where(km > 1, 2 * m / np.maximum(km - 1, 1e-12), np.inf)
    k = d.kappa_m.to_numpy(float); m = d.m.to_numpy(float)
    return np.where(k > 1, 2 * m / (k - 1), np.inf)
rows = []
for f, fam, names in [
    ("logitmsm", "binomial (logit MSM coef)", ["msm[a][V=2]", "msm[W][V=2]", "msm[(intercept)][V=2]"]),
    ("idmsm", "bounded continuous (identity MSM coef)", ["msm[a][V=2]", "msm[W][V=2]"]),
    ("strat_in", "binomial (arm mean, contrast)", ["ey[1][V=2]", "ey[0][V=2]", "ate[V=2]"]),
    ("fresh_rare", "binomial (arm mean, contrast)", ["ey[1][V=2]", "ey[0][V=2]", "ate[V=2]"]),
    ("sdr", "binomial DR-TMLE", ["ey[1][V=2]", "ate[V=2]"]),
    ("fresh_student", "continuous t3", ["ey[1][V=2]", "ate[V=2]"]),
    ("fresh_lognormal06", "continuous lognormal 0.6", ["ey[1][V=2]", "ate[V=2]"]),
    ("fresh_lognormal", "continuous lognormal 1.2", ["ey[1][V=2]", "ate[V=2]"]),
]:
    dd = pd.read_parquet(f"{D}/{f}.parquet")
    for nm in names:
        d = dd[dd.name == nm]
        d = d[np.isfinite(d.se) & (d.se > 1e-6)]
        nu = nu_of(d); se2 = d.se.to_numpy() ** 2; err = (d.est - d.truth).to_numpy()
        rel = se2.var(ddof=1) / se2.mean() ** 2
        implied = np.mean(2 / nu)
        zz = np.abs(err) / d.se.to_numpy()
        tq = stats.t.ppf(.975, np.maximum(nu, 5))
        rows.append(dict(law=f, outcome=fam, name=nm, R=len(d), med_nu=np.median(nu),
                         relvar_se2=rel, mean_2_over_nu=implied, ratio=rel / implied,
                         corr_se2_err2=np.corrcoef(se2, err ** 2)[0, 1],
                         corr_se_err=np.corrcoef(d.se, err)[0, 1],
                         cov_normal=(zz <= z).mean(), cov_capped_t=(zz <= tq).mean()))
out = pd.DataFrame(rows)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(out.round(4).to_string(index=False))
