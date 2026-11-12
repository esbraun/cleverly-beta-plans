import sys, numpy as np, pandas as pd
from scipy.stats import norm
Z = norm.ppf(0.975)
def stats(err, se):
    cov = np.abs(err) <= Z * se
    q = pd.qcut(se, 4, labels=False, duplicates="drop")
    sd = err.std(ddof=1)
    return dict(cov=cov.mean(), lowQ=cov[q == 0].mean(), corr=np.corrcoef(err, se)[0, 1],
                se_ratio=se.mean() / sd, rms_ratio=np.sqrt((se**2).mean()) / sd, cv=se.std() / se.mean(),
                above=(err > Z * se).mean(), below=(err < -Z * se).mean(), width=se.mean())
rows = []
for f in sys.argv[1:]:
    d = pd.read_parquet(f)
    for (study, est, route, name), g in d.groupby(["study", "est", "route", "estimand"]):
        err = (g.psi - g.truth).to_numpy()
        w = stats(err, g.se_wald.to_numpy()); c = stats(err, g.se_com.to_numpy())
        r = dict(study=study, est=est, route=route, estimand=name.split("[")[0] + "[" + name.split("[")[1][:10], R=len(g),
                 bias_sd=err.mean() / err.std(ddof=1), sdxrootn=err.std(ddof=1),
                 wald_cov=w["cov"], com_cov=c["cov"], wald_lowQ=w["lowQ"], com_lowQ=c["lowQ"],
                 wald_corr=w["corr"], com_corr=c["corr"], wald_ser=w["se_ratio"], com_ser=c["se_ratio"],
                 wald_rms=w["rms_ratio"], com_rms=c["rms_ratio"], wald_cv=w["cv"], com_cv=c["cv"],
                 com_above=c["above"], com_below=c["below"], width=c["width"] / w["width"],
                 fit_s=g.fit_s.mean(), var_s=g.var_s.mean())
        vd_h = g.vd_emp - g.vd_empdiag + g.vd_comdiag
        if name.startswith("ey"):
            se_h = np.sqrt(vd_h / g.n)
        else:
            se_h = np.sqrt(np.maximum(vd_h + g.vn_emp - 2 * (g.cr_emp - g.cr_empdiag + g.cr_comdiag), 1e-300) / g.n)
        h = stats(err, se_h.to_numpy()); r.update(hyb_cov=h["cov"], hyb_lowQ=h["lowQ"], hyb_ser=h["se_ratio"], hyb_corr=h["corr"])
        if g.se_com_empcross.notna().all():
            e = stats(err, g.se_com_empcross.to_numpy()); r.update(emp_cov=e["cov"], emp_lowQ=e["lowQ"], emp_ser=e["se_ratio"])
        rows.append(r)
pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40)
print(pd.DataFrame(rows).round(3).to_string())
