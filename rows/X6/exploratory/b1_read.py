"""Read b1_diag.py output: PV against IC at fitted and true hazards, by time (X6 plan rev 2, B1).

All variance columns are scaled by the closed-form efficient variance (efficiency_sd squared), so
1.000 is the truth of every variance at the true nuisances.
"""
import glob, sys
import numpy as np, pandas as pd
from scipy.stats import norm
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import continuous_survival_law as law

z = norm.ppf(0.975)
d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else "<scratch>/b1_*.csv"))])
# an error row has only (draw, library, error), which lands in the estimand column of a file whose
# header came from a good draw
bad = ~d["estimand"].astype(str).str.contains("regimen")
print("failed fits:", d[bad].groupby(["library", "estimand"]).size().to_dict())
d = d[~bad]
eff = {}
for code, cause in law.CAUSES.items():
    for t in law.TIMES:
        e = law.efficiency_sd(code, t)
        eff[law.level_name("treated", cause, t)] = e["treated"] ** 2
        eff[law.level_name("control", cause, t)] = e["control"] ** 2
        eff[law.difference_name(cause, t)] = e["difference"] ** 2

def cover(est, var, tr, name, logit=True):
    se = np.sqrt(var / 1000)
    if not logit:
        return (np.abs(est - tr) <= z * se).mean()
    if name.startswith("ate"):  # Fix-3 PR 2 keeps differences on the identity scale
        return (np.abs(est - tr) <= z * se).mean()
    f = np.log(est / (1 - est)); h = z * se / (est * (1 - est))
    lo, hi = 1 / (1 + np.exp(-(f - h))), 1 / (1 + np.exp(-(f + h)))
    return ((lo <= tr) & (tr <= hi)).mean()

rows = []
for (lib, name), g in d.groupby(["library", "estimand"], sort=False):
    s2 = eff[name]
    est, tr = g.estimate.values, g.truth.iloc[0]
    pv = g.var_plug + g.var_mart_pv
    pv0 = g.var_plug_true + g.var_mart_true
    sd = est.std(ddof=1)
    rows.append(dict(
        library=lib, target=name.replace("cif_regimen", "cif").replace("ate_regimen[treated vs control, ", "rd["),
        draws=len(g), sd2=(1000 * sd ** 2) / s2,
        ic=g.var_ic.mean() / s2, pv=pv.mean() / s2, pv_true=pv0.mean() / s2, oracle=g.var_oracle.mean() / s2,
        plug=g.var_plug.mean() / s2, plug_true=g.var_plug_true.mean() / s2,
        mart_emp=g.var_mart_emp.mean() / s2, mart_pv=g.var_mart_pv.mean() / s2, mart_true=g.var_mart_true.mean() / s2,
        cross=g.cross.mean() / s2,
        seratio_ic=np.sqrt(g.var_ic / 1000).mean() / sd, seratio_pv=np.sqrt(pv / 1000).mean() / sd,
        pv_over_ic=np.sqrt(pv).mean() / np.sqrt(g.var_ic).mean(),
        cv_ic=np.sqrt(g.var_ic).std() / np.sqrt(g.var_ic).mean(), cv_pv=np.sqrt(pv).std() / np.sqrt(pv).mean(),
        c_ic=cover(est, g.var_ic.values, tr, name), c_pv=cover(est, pv.values, tr, name),
        c_max=cover(est, np.maximum(g.var_ic.values, pv.values), tr, name),
        interaction_share=(g.cause1_model == "CoxHazard('interaction')").mean(),
    ))
out = pd.DataFrame(rows)
pd.set_option("display.width", 320)
for lib in out.library.unique():
    print("\n==", lib)
    print(out[out.library == lib].drop(columns="library").round(3).to_string(index=False))
print("\nseconds per fit:", d.drop_duplicates(["draw", "library"]).groupby("library").seconds.mean().round(2).to_dict())
