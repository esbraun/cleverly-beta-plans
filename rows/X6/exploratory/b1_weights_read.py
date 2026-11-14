"""Read b1_weights.py: (1) where the PV martingale deficit comes from; (2) the switched variance.

(1) mart_pv (all fitted), mart_pv_true_weights (fitted hazards, true weights) and mart_true, each over
the efficient variance.  (2) Per target: mean SE of IC, PV, max and the switched variance
(max(IC, PV) where the IC's variance_rel_sd > 0.125, else IC) over mean IC SE, the share switched, and
coverage with risks on the range-logit scale and differences on the identity scale (Fix-3 PR 2).
"""
import glob, sys
import numpy as np, pandas as pd
from scipy.stats import norm
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import continuous_survival_law as law

z = norm.ppf(0.975)
d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("<scratch>/w_*.csv"))])
d = d[d["kind"].isin(["interval", "weights"])]
print("draws:", d.draw.nunique())
eff = {}
for code, cause in law.CAUSES.items():
    for t in law.TIMES:
        e = law.efficiency_sd(code, t)
        eff[law.level_name("treated", cause, t)] = e["treated"] ** 2
        eff[law.level_name("control", cause, t)] = e["control"] ** 2
        eff[law.difference_name(cause, t)] = e["difference"] ** 2
short = lambda n: n.replace("cif_regimen", "cif").replace("ate_regimen[treated vs control, ", "rd[")

w = d[d.kind == "weights"]
rows = []
for name, g in w.groupby("estimand", sort=False):
    s2 = eff[name]
    rows.append(dict(target=short(name), mart_pv=g.mart_pv.mean() / s2,
                     mart_pv_true_weights=g.mart_pv_true_weights.mean() / s2,
                     mart_true=g.mart_true.mean() / s2,
                     inv_pi_fitted=g.inv_pi_fitted.mean(), inv_pi_true=g.inv_pi_true.mean()))
print(pd.DataFrame(rows).round(3).to_string(index=False))
print(w.drop_duplicates("draw").propensity_model.value_counts().to_dict())

def cover(est, var, tr, name):
    se = np.sqrt(var / 1000)
    if name.startswith("ate"):
        return (np.abs(est - tr) <= z * se).mean()
    f = np.log(est / (1 - est)); h = z * se / (est * (1 - est))
    return ((1 / (1 + np.exp(-(f - h))) <= tr) & (tr <= 1 / (1 + np.exp(-(f + h))))).mean()

v = d[d.kind == "interval"]
rows = []
for name, g in v.groupby("estimand", sort=False):
    tr, est = g.truth.iloc[0], g.estimate.values
    ic, pv = g.var_ic.values, g.var_pv.values
    mx = np.maximum(ic, pv)
    sw = np.where(g.rel_sd.values > 0.125, mx, ic)
    m_ic = np.sqrt(ic).mean()
    rows.append(dict(target=short(name), draws=len(g), median_rel_sd=np.median(g.rel_sd),
                     switched_share=(g.rel_sd > 0.125).mean(),
                     pv_over_ic=np.sqrt(pv).mean() / m_ic, max_over_ic=np.sqrt(mx).mean() / m_ic,
                     sw_over_ic=np.sqrt(sw).mean() / m_ic,
                     c_ic=cover(est, ic, tr, name), c_pv=cover(est, pv, tr, name),
                     c_max=cover(est, mx, tr, name), c_sw=cover(est, sw, tr, name)))
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).round(3).to_string(index=False))

# Predicted S and max SE ratios on the registered study: registered IC SE ratio (early-time.csv at
# 0.46, plan 2.1.2; registered_eff.out at 1.12 and 2.32) times the mean S/IC (or max/IC) SE ratio
# above, and a first-quartile row's calibration pass at R = 3,200 (repeated_sizing.calibration_pass).
from tests.studies.evidence.registry import Margins
from tests.studies.repeated_sizing import calibration_pass
registered = {
    "cif[treated, cause1 @ t=0.46]": 0.998, "cif[treated, cause2 @ t=0.46]": 0.924,
    "cif[control, cause1 @ t=0.46]": 0.962, "cif[control, cause2 @ t=0.46]": 1.005,
    "rd[cause1 @ t=0.46]": 0.976, "rd[cause2 @ t=0.46]": 0.965,
    "rd[cause1 @ t=1.12]": 1.004, "rd[cause1 @ t=2.32]": 1.013, "rd[cause2 @ t=1.12]": 0.988,
    "rd[cause2 @ t=2.32]": 1.002, "cif[control, cause1 @ t=1.12]": 0.992,
    "cif[control, cause1 @ t=2.32]": 0.989, "cif[control, cause2 @ t=1.12]": 1.003,
    "cif[control, cause2 @ t=2.32]": 1.007, "cif[treated, cause1 @ t=1.12]": 1.000,
    "cif[treated, cause1 @ t=2.32]": 1.001, "cif[treated, cause2 @ t=1.12]": 0.978,
    "cif[treated, cause2 @ t=2.32]": 1.005,
}
tab = pd.DataFrame(rows)
out = []
for _, r in tab.iterrows():
    ic = registered[r.target]
    s, m = ic * r.sw_over_ic, ic * r.max_over_ic
    early = "0.46" in r.target
    p = lambda x: float(calibration_pass(Margins(), 3200, np.array([x]))[0]) if early else np.nan
    out.append(dict(target=r.target, registered_ic=ic, predicted_s=s, predicted_max=m,
                    pass_ic_R3200=p(ic), pass_s_R3200=p(s), pass_max_R3200=p(m)))
print(pd.DataFrame(out).round(3).to_string(index=False))
