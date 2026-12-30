"""What each route prints for the total when every follower of `rule` (or of a static arm) has failed. routes.py [name...]"""
from common import *
import sys
import cleverly.longitudinal as L
d = law(4); K2 = ["P1","P2"]
rng = np.random.default_rng(1)
dw = d.assign(wt=rng.uniform(.5, 2, len(d)), cl=np.arange(len(d)) // 6)
from cleverly.interventions import Stochastic; STO = Stochastic(lambda h: np.where(np.asarray(h["W"]).astype(int)[:, None] == np.arange(2), 1., 0.), "rule", density_kind="known")
# static arm: every treated row fails
def static(seed=4):
    g = np.random.default_rng(seed); x = law(seed); a = g.integers(0, 2, len(x)); return _by(a, g, x)
def _by(a, g, x):
    n = len(x); alive = np.ones(n, bool); kind = np.where(g.random(n) < .5, "P", "Q"); cum = np.zeros(n, bool); x = x[["W"]].assign(A=a)
    for k in (0, 1):
        e = alive & (g.random(n) < np.where(a == 1, (.5, 1.)[k], (.1, .2)[k])); alive &= ~e; cum |= e
        for c in "PQ": x[f"{c}{k+1}"] = (cum & (kind == c)).astype(int)
        x[f"E{k+1}"] = cum.astype(int)
    return x
ds = static()
CASES = {
 "rule": lambda m: fit(d, m), "crossfit": lambda m: fit(d, m, n_folds=5, random_state=1),
 "repeats": lambda m: fit(d, m, n_folds=3, repeats=3, random_state=1),
 "weights+clusters": lambda m: fit(dw, m, weights="wt", id="cl"),
 "jackknife": lambda m: fit(dw, m, id="cl", cluster_variance="jackknife"),
 "isotonic": lambda m: fit(d, m, isotonic=True),
 "static": lambda m: fit(ds, m, {"one": 1, "ctl": 0}),
 "stochastic": lambda m: fit(d, m, {"rule": STO, "ctl": 0}),
 "bootstrap": lambda m: fit(d, m, n_bootstrap=60, random_state=1),
 "last only": lambda m: fit(law(4, p=(1.,), q=(.2,)), m, horizons=[1]),
 "late covariate": lambda m: fit(d.assign(L=rng.normal(size=len(d))).assign(L=lambda x: x.L.where(x.E1 == 0)), m, time_varying=[[], ["L"]]),
 "policy_weighted": lambda m: fit(d, m, variance="policy_weighted"),
 "rare Q at 1 only": lambda m: fit(law(4, p=(.5, 1.)).pipe(lambda x: x.assign(P2=x.P2 | (x.E2 * (1 - x.E1)), Q2=x.Q1)), m),
 "SDR": lambda m: None if m == "hazard" else fit(d, "x", cls=SDR),
 "stored rmst": lambda m: fit(d, m, restricted_horizons=(3,)),
}
for name in (sys.argv[1:] or CASES):
    for m in ("hazard", "iterated_mean"):
        try: r = CASES[name](m)
        except Exception as x: print(f"== {name} | {m}: {type(x).__name__} {str(x)[:260]}"); continue
        if r is None: continue
        lab = "one" if name == "static" else "rule"; H = max(h for h in r.config.horizons)
        P, Q = (f"cif_regimen[{lab}, {c} @ t={H}]" for c in "PQ")
        print(f"== {name} | {m} converged {r.converged}")
        t = r.incidence_total(); print(t[t.regimen == lab].to_string(header=False))
        print("   P     ", line(r.estimates[P]))
        tot = r.contrast(lambda x: x[0] + x[1], [P, Q], scale="level")
        print("   P+Q   ", line(tot), "boot", None if tot.bootstrap is None else (tot.bootstrap.ci if hasattr(tot.bootstrap, "ci") else tot.bootstrap))
        try: print("   dif   ", line(r.contrast(lambda x: x[0] + x[1], [f"ate_regimen[{lab} vs ctl, {c} @ t={H}]" for c in "PQ"])))
        except Exception as x: print("   dif", type(x).__name__, str(x)[:120])
        try: print("   rmst3 ", line(r.rmst(lab, H if H > 2 else 3)))
        except Exception as x: print("   rmst", type(x).__name__, str(x)[:120])
        for k, e in r.estimates.items():
            if "rmst" in k or "rmtl" in k: print("   ", k, line(e))
