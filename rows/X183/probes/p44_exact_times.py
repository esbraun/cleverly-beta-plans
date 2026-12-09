"""p44: make_exact_readmission / exact_readmission_truth, several horizon sets.

Independent routes: (a) Monte Carlo of counterfactual competing exponential times
(N = 4e6 per arm) for risks, RMTL, RMST and the death-prevented risk; (b) a deterministic
Gauss-Hermite (200 nodes) average of the closed forms, written independently of the module's
scipy.quad route; (c) law check of the generator vs own simulator, and IPW-weighted
Aalen-Johansen-free check: IPW of the uncensored-by-t indicator using the known censoring law
exp(-0.15 t) and known propensity.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from cleverly.datasets import make_exact_readmission, exact_readmission_truth

def expit(x): return 1/(1+np.exp(-x))
def rates(a, x): return np.exp(-1.5 + 0.5*x - a), np.exp(-2.0 - 0.5*x - 0.5*a)
out = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)

xs, ws = np.polynomial.hermite_e.hermegauss(200); ws = ws/np.sqrt(2*np.pi)
def gh(f): return float(np.sum(ws*f(xs)))
def gh_truth(times, restricted, death_prevented=False):
    o = {}
    arms = {"offered": 1, "not offered": 0}
    if death_prevented:
        for t in times:
            for nm, a in arms.items():
                o[f"risk_regimen[{nm} @ t={t:g}]"] = gh(lambda x: 1-np.exp(-rates(a, x)[0]*t))
            o[f"ate_regimen[offered vs not offered @ t={t:g}]"] = o[f"risk_regimen[offered @ t={t:g}]"]-o[f"risk_regimen[not offered @ t={t:g}]"]
            o[f"rr_regimen[offered vs not offered @ t={t:g}]"] = o[f"risk_regimen[offered @ t={t:g}]"]/o[f"risk_regimen[not offered @ t={t:g}]"]
        return o
    for nm, a in arms.items():
        for j, c in ((0, "readmission"), (1, "death")):
            for t in times:
                o[f"cif_regimen[{nm}, {c} @ t={t:g}]"] = gh(lambda x: rates(a, x)[j]/sum(rates(a, x))*(1-np.exp(-sum(rates(a, x))*t)))
            for tau in restricted:
                o[f"rmtl_regimen[{nm}, {c} @ t={tau:g}]"] = gh(lambda x: rates(a, x)[j]/sum(rates(a, x))*(tau-(1-np.exp(-sum(rates(a, x))*tau))/sum(rates(a, x))))
        for tau in restricted:
            o[f"rmst_regimen[{nm} @ t={tau:g}]"] = gh(lambda x: (1-np.exp(-sum(rates(a, x))*tau))/sum(rates(a, x)))
    for c in ("readmission", "death"):
        for t in times:
            o[f"ate_regimen[offered vs not offered, {c} @ t={t:g}]"] = o[f"cif_regimen[offered, {c} @ t={t:g}]"]-o[f"cif_regimen[not offered, {c} @ t={t:g}]"]
            o[f"rr_regimen[offered vs not offered, {c} @ t={t:g}]"] = o[f"cif_regimen[offered, {c} @ t={t:g}]"]/o[f"cif_regimen[not offered, {c} @ t={t:g}]"]
        for tau in restricted:
            o[f"rmtl_regimen[offered vs not offered, {c} @ t={tau:g}]"] = o[f"rmtl_regimen[offered, {c} @ t={tau:g}]"]-o[f"rmtl_regimen[not offered, {c} @ t={tau:g}]"]
    for tau in restricted:
        o[f"rmst_regimen[offered vs not offered @ t={tau:g}]"] = o[f"rmst_regimen[offered @ t={tau:g}]"]-o[f"rmst_regimen[not offered @ t={tau:g}]"]
    return o

N = 4_000_000
rng = np.random.default_rng(44)
sims = {}
for nm, a in (("offered", 1), ("not offered", 0)):
    x = rng.standard_normal(N); h1, h2 = rates(a, x)
    T = rng.exponential(1/(h1+h2)); c = np.where(rng.random(N) < h1/(h1+h2), 1, 2)
    T1only = rng.exponential(1/h1)  # death-prevented world, same readmission hazard
    sims[nm] = (T, c, T1only)

def mc_key(k):
    """MC estimate and SE of a truth key (contrasts via independent arms)."""
    import re
    m = re.match(r"(\w+)_regimen\[(.*) @ t=([\d.e+-]+)\]", k); kind, inner, t = m.group(1), m.group(2), float(m.group(3))
    def arm_val(nm, cause):
        T, c, T1 = sims[nm]
        if kind in ("cif",) or (kind in ("ate", "rr") and cause):
            v = ((T <= t) & (c == {"readmission": 1, "death": 2}[cause])).astype(float)
        elif kind == "rmtl" or (kind == "rmtl" and cause):
            v = np.where(c == {"readmission": 1, "death": 2}[cause], np.clip(t - T, 0, None), 0.0)
        elif kind == "rmst":
            v = np.minimum(T, t)
        elif kind in ("risk", "ate", "rr"):
            v = (T1 <= t).astype(float)
        return v.mean(), v.std()/np.sqrt(N)
    parts = [s.strip() for s in inner.split(",")]
    arm = parts[0]; cause = parts[1] if len(parts) > 1 else None
    if " vs " in arm:
        (m1, s1), (m0, s0) = arm_val("offered", cause), arm_val("not offered", cause)
        if kind == "rr":
            r = m1/m0; return r, r*np.hypot(s1/m1, s0/m0)
        return m1-m0, np.hypot(s1, s0)
    if kind == "rmtl" and cause is None:
        raise ValueError
    return arm_val(arm, cause)

worst = 0.0; worst_gh = 0.0
cases = [((1.5, 3.0), (3.0,), False), ((0.25, 1.0, 2.0, 6.0, 12.0), (1.0, 6.0, 12.0), False),
         ((0.01, 30.0), (0.01, 30.0), False), ((1.5, 3.0), (), True), ((0.5, 5.0, 20.0), (), True)]
for times, restr, dp in cases:
    t = exact_readmission_truth(times, restricted_horizons=restr, death_prevented=dp)
    g = gh_truth(times, restr, dp)
    p(f"== horizons={times} restricted={restr} death_prevented={dp}: {len(t)} keys; key sets equal (truth vs own GH): {set(t) == set(g)} ==")
    for k in sorted(t):
        m, se = mc_key(k)
        z = (t[k]-m)/se if se > 0 else 0.0
        worst = max(worst, abs(z)); worst_gh = max(worst_gh, abs(t[k]-g.get(k, np.nan)))
        flag = "  <-- " if abs(z) > 4 else ""
        p(f"  {k}: truth={t[k]:.7f} mc={m:.7f} gap/se={z:+.2f} |truth-GH|={abs(t[k]-g.get(k, np.nan)):.1e}{flag}")
    # identities
    if not dp:
        for tau in restr:
            for nm in ("offered", "not offered"):
                e = abs(t[f"rmst_regimen[{nm} @ t={tau:g}]"] + t[f"rmtl_regimen[{nm}, readmission @ t={tau:g}]"] + t[f"rmtl_regimen[{nm}, death @ t={tau:g}]"] - tau)
                p(f"  identity rmst + sum rmtl = tau [{nm}, {tau:g}]: err={e:.1e}")

p("== make_exact_readmission: truth equals exact_readmission_truth at given horizons ==")
f, tt = make_exact_readmission(n=10, seed=0, horizons=(0.5, 2.0, 4.0), restricted_horizons=(2.0, 4.0))
p("  equal:", tt == exact_readmission_truth((0.5, 2.0, 4.0), restricted_horizons=(2.0, 4.0)))
f, tt = make_exact_readmission(n=10, seed=0, horizons=(1.5, 3.0), restricted_horizons=())
p("  restricted=() -> no rmst/rmtl keys:", not any(k.startswith(("rmst", "rmtl")) for k in tt))

p("== law check (n=1e6) ==")
n = 1_000_000
f, truth = make_exact_readmission(n=n, seed=9)
G = {c: f[c].to_numpy(float) for c in f.columns}
r = np.random.default_rng(10)
x = r.normal(size=n); a = (r.random(n) < expit(x)).astype(float); h1, h2 = rates(a, x)
T = r.exponential(1/(h1+h2)); c = np.where(r.random(n) < h1/(h1+h2), 1, 2); D = r.exponential(1/0.15, n)
S = {"time": np.minimum(T, D), "event": np.where(T <= D, c, 0), "offered": a, "risk_score": x}
for k in ("time", "risk_score", "offered"):
    p(f"  mean {k}: z={(G[k].mean()-S[k].mean())/np.sqrt(G[k].var()/n+S[k].var()/n):+.2f}")
for e in (0, 1, 2):
    for aa in (0, 1):
        u = (G["event"] == e)[G["offered"] == aa]; v = (S["event"] == e)[S["offered"] == aa]
        p(f"  P(event={e}|offered={aa}): z={(u.mean()-v.mean())/np.sqrt(u.var()/u.size+v.var()/v.size):+.2f}")
for q in (0.5, 2.0, 6.0):
    u = G["time"] <= q; v = S["time"] <= q
    p(f"  P(time<={q}): z={(u.mean()-v.mean())/np.sqrt(u.var()/n+v.var()/n):+.2f}")
p("== IPW/IPCW on generator data (known propensity expit(x), censoring survival exp(-0.15 t)) ==")
x, a, tm, ev = G["risk_score"], G["offered"], G["time"], G["event"]
ps = expit(x)
for t in (1.5, 3.0):
    for nm, aa in (("offered", 1), ("not offered", 0)):
        for j, cn in ((1, "readmission"), (2, "death")):
            v = (a == aa)/np.where(aa == 1, ps, 1-ps) * ((tm <= t) & (ev == j))/np.exp(-0.15*tm)
            k = f"cif_regimen[{nm}, {cn} @ t={t:g}]"; se = v.std()/np.sqrt(n)
            p(f"  ipcw {k}={v.mean():.5f} truth={truth[k]:.5f} z={(v.mean()-truth[k])/se:+.2f}")
p("== docstring examples ==")
tt = exact_readmission_truth((1.5, 3.0), restricted_horizons=(3.0,))
p("  ate readmission t=3 (doc -0.2125):", round(tt["ate_regimen[offered vs not offered, readmission @ t=3]"], 4))
p("  rmst contrast t=3 (doc 0.556):", round(tt["rmst_regimen[offered vs not offered @ t=3]"], 3))
p("  cif not offered readmission t=3 (doc 0.4251):", round(make_exact_readmission(n=200, seed=0)[1]["cif_regimen[not offered, readmission @ t=3]"], 4))
p(f"WORST |gap|/se (MC) = {worst:.2f}; max |truth - own GH| = {worst_gh:.1e}")
open(os.path.join(os.path.dirname(__file__), "out", "p44_exact_times.txt"), "w").write("\n".join(out) + "\n")
