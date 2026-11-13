"""Read the X6 (a) exploratory diagnostic (x6_early_diag.py output)."""
import glob, sys
import numpy as np, pandas as pd
from scipy.stats import norm
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import continuous_survival_law as law

z = norm.ppf(0.975)
d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("<scratch>/diag_*.csv"))])
print("errors:", (d["error"].fillna("") != "").sum(), "draws:", d.draw.nunique())
d = d[d["error"].fillna("") == ""]
N = 1000
eff = {}
for code, cause in law.CAUSES.items():
    for t in law.TIMES[:2]:
        e = law.efficiency_sd(code, t)
        eff[law.level_name("treated", cause, t)] = e["treated"]
        eff[law.level_name("control", cause, t)] = e["control"]
        eff[law.difference_name(cause, t)] = e["difference"]

def fmap(name):
    if name.startswith("ate"):
        return np.arctanh, np.tanh, lambda x: 1 / (1 - x ** 2)
    return (lambda x: np.log(x / (1 - x))), (lambda y: 1 / (1 + np.exp(-y))), (lambda x: 1 / (x * (1 - x)))

def cover(est, se, tr, scale):
    if scale == "identity":
        return np.abs(est - tr) <= z * se
    f, fi, fp = scale
    return (fi(f(est) - z * se * fp(est)) <= tr) & (tr <= fi(f(est) + z * se * fp(est)))

rows = []
for name, g in d.groupby("estimand", sort=False):
    tr = g.truth.iloc[0]
    s0 = g[g.split == 0].set_index("draw").sort_index()
    est, se_ic, se_mb, se_or = s0.estimate.values, s0.se_ic.values, s0.se_mb.values, s0.se_oracle.values
    se_max = np.maximum(se_ic, se_mb)
    sd = est.std(ddof=1); esd = eff[name] / np.sqrt(N)
    fm = fmap(name)
    # repeated cross-fitting over the three splits: median and Chernozhukov (2018) eq. 3.14
    piv = g.pivot(index="draw", columns="split", values="estimate").dropna()
    pse = g.pivot(index="draw", columns="split", values="se_ic").loc[piv.index]
    med = piv.median(axis=1).values
    var_adj = np.median(pse.values ** 2 + (piv.values - med[:, None]) ** 2, axis=1)
    split_var = piv.var(axis=1, ddof=1).mean()
    rows.append(dict(
        estimand=name.replace("cif_regimen", "cif").replace("ate_regimen[treated vs control, ", "rd["),
        draws=len(est), sd_eff=sd / esd,
        oracle_rms_eff=np.sqrt(np.mean(se_or ** 2)) / esd,
        ic_rms_sd=np.sqrt(np.mean(se_ic ** 2)) / sd, mb_rms_sd=np.sqrt(np.mean(se_mb ** 2)) / sd,
        cv_ic=se_ic.std() / se_ic.mean(), cv_mb=se_mb.std() / se_mb.mean(),
        corr_ic=np.corrcoef(est, se_ic)[0, 1], corr_mb=np.corrcoef(est, se_mb)[0, 1],
        excess_var_share=(sd ** 2 - esd ** 2) / esd ** 2, split_var_share=split_var / esd ** 2,
        med_sd_eff=med.std(ddof=1) / esd, med_se_sd=np.sqrt(np.mean(var_adj)) / med.std(ddof=1),
        c_ic=cover(est, se_ic, tr, "identity").mean(), c_ic_logit=cover(est, se_ic, tr, fm).mean(),
        c_mb=cover(est, se_mb, tr, "identity").mean(), c_mb_logit=cover(est, se_mb, tr, fm).mean(),
        c_max_logit=cover(est, se_max, tr, fm).mean(),
        c_or_logit=cover(est, se_or, tr, fm).mean(),
        c_med3=cover(med, np.sqrt(var_adj), tr, "identity").mean(),
        c_med3_logit=cover(med, np.sqrt(var_adj), tr, fm).mean(),
    ))
out = pd.DataFrame(rows)
pd.set_option("display.width", 300)
print(out.round(3).to_string(index=False))
s0 = d[d.split == 0].drop_duplicates("draw")
print("seconds per fit", d.drop_duplicates(["draw", "split"]).seconds.mean().round(2),
      "max factual control weight median/95%", np.percentile(s0.max_w0, [50, 95]).round(1),
      "treated", np.percentile(s0.max_w1, [50, 95]).round(1))
