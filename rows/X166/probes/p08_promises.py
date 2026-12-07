"""X166 p08: P7 (Hajek range, q_bounds), P8 (g_bounds), P10 (MC share), P14 (weights_estimated),
P16/P17 (clusters, bootstrap), P20 (GLM family), P22 (separating mechanism), P23 (categorical
text covariate), P25 (support frame), P26 (refute)."""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from cleverly.learners import GLM
from _common import COLS, frame, fit, vals, attempt

data, _ = frame(1500, 0)
rng = np.random.default_rng(5)
cont = data.copy(); obs = cont["Y"].notna(); cont.loc[obs, "Y"] = cont.loc[obs, "Y"] * 3 + rng.normal(size=obs.sum())
lo, hi = float(cont["Y"].min()), float(cont["Y"].max())
print("P7 q_bounds on IPW (continuous Y):")
for norm in ("hajek", "horvitz_thompson"):
    a = vals(fit("ipw", cont, est_kw={"normalization": norm}))
    b = vals(fit("ipw", cont, est_kw={"normalization": norm, "q_bounds": (lo - 5, hi + 5)}))
    print(f"  {norm}: max diff with wide q_bounds {np.nanmax(np.abs(a - b)):.2e}")
print("P8 g_bounds:")
a = vals(fit("gcomp", data)); b = vals(fit("gcomp", data, est_kw={"g_bounds": (0.3, 1.0)}))
print(f"  gcomp estimate moves by {np.nanmax(np.abs(a[:,0]-b[:,0])):.2e}, se moves {np.nanmax(np.abs(a[:,1]-b[:,1])):.2e}")
a = vals(fit("ipw", data)); b = vals(fit("ipw", data, est_kw={"g_bounds": (0.3, 1.0)}))
print(f"  ipw estimate moves by {np.nanmax(np.abs(a[:,0]-b[:,0])):.2e}")
print("P10 MC share and warning at n_draws=1:")
r, w = attempt("mc", lambda: __import__("_common").make("gformula", n_draws=1).fit(data, **COLS))
print("  share:", getattr(r.simulation, "monte_carlo_share", None), "warnings:", sorted(set(w)))
print("P14 weights_estimated:")
wd = data.assign(wt=rng.uniform(0.5, 2, len(data)))
for kind in ("gcomp", "ipw", "gformula"):
    r, _ = attempt(kind, lambda: fit(kind, wd, weights="wt", weights_estimated=True))
    if not isinstance(r, Exception):
        e = next(iter(r.estimates.values())); print(f"  {kind}: inference={e.inference} support={e.support}")
print("P16/P17 clusters (300 clusters) and bootstrap n=30:")
cd = data.assign(cl=np.arange(len(data)) // 5)
for kind in ("gcomp", "ipw", "gformula"):
    r, _ = attempt(kind, lambda: fit(kind, cd, id="cl"))
    if not isinstance(r, Exception):
        print(f"  {kind} clustered: se={np.round(vals(r)[:,1],4)} unclustered={np.round(vals(fit(kind, data))[:,1],4)} n_clusters={next(iter(r.estimates.values())).n_clusters}")
    r, _ = attempt(kind + " boot", lambda: fit(kind, data, est_kw={"n_bootstrap": 30, "random_state": 0}))
    if not isinstance(r, Exception):
        e = next(iter(r.estimates.values())); f = r.to_frame()
        print(f"  {kind} bootstrap: support={e.support} cols={[c for c in f.columns if 'boot' in c]} boot={type(e.bootstrap).__name__}")
print("P20 GLM family on the g-formula:")
from _common import make
for label, kw in [("covariate_learner=GLM(family='poisson')", {"covariate_learner": GLM(family="poisson")}),
                  ("outcome_learner=GLM(family='gaussian') on binary Y", {"outcome_learner": GLM(family="gaussian")}),
                  ("treatment_learner=GLM(family='gaussian')", {"treatment_learner": GLM(family="gaussian")})]:
    r, _ = attempt(label, lambda: make("gformula", **kw).fit(data, **COLS))
    if not isinstance(r, Exception):
        print(f"  {label}: FITTED psi={np.round(vals(r)[:,0],4)} (base {np.round(vals(fit('gformula', data))[:,0],4)})")
print("P22 a diagnostic mechanism under separation (A2 = 1 exactly when L2 > 0):")
sep = data.copy(); m = sep["A2"].notna(); sep.loc[m, "A2"] = (sep.loc[m, "L2"] > 0).astype(float)
r, w = attempt("sep", lambda: fit("gcomp", sep))
if not isinstance(r, Exception):
    print("  gcomp fitted, warnings:", sorted(set(w)))
print("P23 a text covariate of three levels at node 2:")
tx = data.copy(); m = tx["L2"].notna(); tx["L2t"] = np.where(m, rng.choice(["a", "b", "c"], len(tx)), None)
c2 = dict(COLS, time_varying=[[], ["L2t"]])
r, _ = attempt("text", lambda: make("gformula", covariate_types={"L2t": "categorical"}).fit(tx, **c2))
print("P25 support frame:")
for kind in ("gcomp", "ipw", "gformula"):
    r = fit(kind, data)
    s, _ = attempt(kind, lambda: r.diagnostics.support().to_frame())
    if not isinstance(s, Exception):
        print(f"  {kind}: rows={len(s)} epsilon={'epsilon' in s.columns} converged={'converged' in s.columns}")
print("P26 refute:")
for kind in ("gcomp", "ipw", "gformula"):
    r = fit(kind, data)
    s, _ = attempt(kind + " refute", lambda: r.refute())
    if not isinstance(s, Exception):
        print(f"  {kind}: refute ran: {type(s).__name__}")
