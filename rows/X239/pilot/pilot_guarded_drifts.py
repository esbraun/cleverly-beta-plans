"""Guarded `low vs mid` with one or both nuisances wrong. PYTHONPATH=. python pilot_guarded_drifts.py N R JOBS"""
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import canonical_composite_drtmle as c
from tests.studies import composite_drtmle_properties as p
law = c.LAWS[c.THREE_ARM]; mu = np.full_like(law.mu, p.WRONG_MU); mech = dict(g=p.WRONG_G[c.THREE_ARM], recorded=p.WRONG_RECORDED)
CONFIG = {"outcome_drift": dict(mu=mu), "mechanism_drift": mech, "both_wrong": dict(mu=mu, **mech)}
def one(cfg, n, rep):
    warnings.simplefilter("ignore"); old = c.DRTMLE; c.DRTMLE = lambda **k: old(reference="mid", **k)
    try:
        f, t = c.draw_from_seed(c.THREE_ARM, n, 71230000 + rep); r = c.fit_cleverly(f, law, simultaneous=False, **CONFIG[cfg])
    finally: c.DRTMLE = old
    a, b = t["ey[low]"], t["ey[mid]"]; o = lambda q: q / (1 - q)
    true = {"ate": a - b, "rr": np.log(a / b), "or": np.log(o(a) / o(b))}; out = []
    for k, v in true.items():
        e = r.estimates[f"{k}[low vs mid]"]; est, lo, hi = (e.psi, *e.ci) if k == "ate" else np.log([e.psi, *e.ci])
        out.append((cfg, k, est - v, e.std_error, lo <= v <= hi))
    return out
n, R, J = map(int, sys.argv[1:4])
o = Parallel(J, batch_size=5)(delayed(one)(k, n, i) for k in CONFIG for i in range(R))
g = pd.DataFrame([x for y in o for x in y], columns=["config", "stat", "err", "se", "cov"]).groupby(["config", "stat"]).agg(n=("err", "size"), bias=("err", "mean"), sd=("err", "std"), se=("se", "mean"), cov=("cov", "mean"))
g["ratio"] = g.se / g.sd; g["bias_sd"] = g.bias / g.sd
print("guarded low vs mid, n", n); print(g.round(4).to_string())
