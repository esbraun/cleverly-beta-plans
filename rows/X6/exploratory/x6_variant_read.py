"""Read x6_variant_diag.py output beside the main run's split-0 fit on the same draws."""
import glob, sys
import numpy as np, pandas as pd
from scipy.stats import norm
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import continuous_survival_law as law

z = norm.ppf(0.975)
v = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("<scratch>/var_*.csv"))])
v = v[v["error"].fillna("") == ""]
m = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("<scratch>/diag_*.csv"))])
m = m[(m["error"].fillna("") == "") & (m.split == 0) & m.draw.isin(v.draw.unique())]
m = m.assign(variant="cf10_default")[["draw", "variant", "estimand", "truth", "estimate", "se_ic", "se_mb"]]
d = pd.concat([m, v[m.columns]])
eff = {}
for code, cause in law.CAUSES.items():
    for t in law.TIMES[:2]:
        e = law.efficiency_sd(code, t)
        eff[law.level_name("treated", cause, t)] = e["treated"]
        eff[law.level_name("control", cause, t)] = e["control"]
        eff[law.difference_name(cause, t)] = e["difference"]

def logit_cover(est, se, tr, name):
    if name.startswith("ate"):
        f, fi, fp = np.arctanh, np.tanh, lambda x: 1 / (1 - x ** 2)
    else:
        f, fi, fp = (lambda x: np.log(x / (1 - x))), (lambda y: 1 / (1 + np.exp(-y))), (lambda x: 1 / (x * (1 - x)))
    return ((fi(f(est) - z * se * fp(est)) <= tr) & (tr <= fi(f(est) + z * se * fp(est)))).mean()

rows = []
for (name, variant), g in d.groupby(["estimand", "variant"], sort=False):
    if "0.46" not in name:
        continue
    tr, est = g.truth.iloc[0], g.estimate.values
    sd, esd = est.std(ddof=1), eff[name] / np.sqrt(1000)
    rows.append(dict(estimand=name.replace("cif_regimen", "cif").replace("ate_regimen[treated vs control, ", "rd["),
                     variant=variant, draws=len(est), sd_eff=sd / esd,
                     ic_mean_eff=g.se_ic.mean() / esd, mb_mean_eff=g.se_mb.mean() / esd,
                     cv_ic=g.se_ic.std() / g.se_ic.mean(), cv_mb=g.se_mb.std() / g.se_mb.mean(),
                     c_ic=(np.abs(est - tr) <= z * g.se_ic).mean(),
                     c_ic_logit=logit_cover(est, g.se_ic.values, tr, name),
                     c_mb_logit=logit_cover(est, g.se_mb.values, tr, name)))
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).round(3).to_string(index=False))
