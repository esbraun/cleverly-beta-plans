"""p60: make_sequential_offers / offers_truth independent check (group C)."""
import numpy as np, pandas as pd
from cleverly.datasets import make_sequential_offers, offers_truth, OFFER_PLANS
ex = lambda x: 1/(1+np.exp(-x))
LOG = {1: (0.40, 0.25, 0.35), 0: (0.30, 0.45, 0.25)}
LV = np.array(["none", "discount", "shipping"], dtype=object)
def rule(name, e):
    if name in ("none", "discount", "shipping"): return np.full(e.shape, name, dtype=object)
    if name == "win_back": return np.where(e == 0, "discount", "none").astype(object)
    return np.where(e == 0, "discount", "shipping").astype(object)
def sim(n, rng, plan=None):
    ten = rng.standard_normal(n)
    e = (rng.random(n) < ex(0.2 + 0.5*ten)).astype(int)
    obs = np.ones(n, bool); D = np.zeros(n); rec = []
    for t in range(3):
        if plan is None:
            p = np.where(e[:, None] == 1, np.array(LOG[1])[None], np.array(LOG[0])[None])
            u = rng.random(n); idx = (u[:, None] > np.cumsum(p, 1)).sum(1)
            a = LV[np.minimum(idx, 2)]
            c = rng.random(n) < ex(2.6 + 0.8*e + 0.3*ten)
        else:
            a = rule(plan, e); c = np.ones(n, bool)
        rec.append((obs.copy(), e.copy(), a.copy(), c.copy()))
        D += (a == "discount") & (e == 1)
        obs &= c
        e = (rng.random(n) < ex(-0.4 + 1.0*e + 2.2*(a == "discount") + 0.5*(a == "shipping") + 0.3*ten)).astype(int)
    y = rng.random(n) < ex(-0.9 + 2.0*e + 0.4*ten - 0.5*D + 0.5*e*ten)
    return ten, rec, obs, y
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
# law check
N = 400_000
panel, truth = make_sequential_offers(N, seed=11)
rng = np.random.default_rng(99)
ten, rec, obs, y = sim(N, rng)
P("== law check n=", N)
for t in range(3):
    g = panel[panel.week == t+1]
    o, e, a, c = rec[t]
    for lab, gv, sv in [("n_rows", len(g)/N, o.mean()), ("engaged", g.engaged.mean(), e[o].mean()),
                        ("discount", (g.offer == "discount").mean(), (a[o] == "discount").mean()),
                        ("shipping", (g.offer == "shipping").mean(), (a[o] == "shipping").mean()),
                        ("consent", g.consent.mean(), c[o].mean()),
                        ("disc|eng0", (g[g.engaged == 0].offer == "discount").mean(), (a[o & (e == 0)] == "discount").mean())]:
        se = np.sqrt(max(gv*(1-gv), 1e-9)/len(g) * 2)
        P(f"week{t+1} {lab}: gen={gv:.5f} sim={sv:.5f} z={(gv-sv)/se:.2f}")
fp = panel.groupby("customer").full_price.first()
gv, sv = fp.mean(), y[obs].mean(); se = np.sqrt(gv*(1-gv)/fp.notna().sum()*2)
P(f"full_price observed mean: gen={gv:.5f} sim={sv:.5f} z={(gv-sv)/se:.2f}; obs frac gen={fp.notna().mean():.5f} sim={obs.mean():.5f}")
# truth check
P("== truth check (independent MC N=4e6 per plan, plus generator policy= cohort n=1e6)")
Ns = 4_000_000; rng = np.random.default_rng(2024); means = {}; ses = {}; ys = {}
for name in OFFER_PLANS:
    rngp = np.random.default_rng(1000)  # common random numbers across plans
    _, _, _, yy = sim(Ns, rngp, plan=name); ys[name] = yy.astype(float)
    means[name] = yy.mean(); ses[name] = yy.std()/np.sqrt(Ns)
for name in OFFER_PLANS:
    k = f"ey_regimen[{name}]"; g = means[name]-truth[k]
    pol, _ = make_sequential_offers(1_000_000, seed=5, policy=name)
    pm = pol.groupby("customer").full_price.first(); pse = pm.std()/np.sqrt(len(pm))
    P(f"{k}: truth={truth[k]:.6f} mc={means[name]:.6f} gap/SE={g/ses[name]:.2f} | policy-cohort={pm.mean():.6f} gap/SE={(pm.mean()-truth[k])/pse:.2f}")
    if name != "none":
        k2 = f"ate_regimen[{name} vs none]"; d = ys[name]-ys["none"]
        P(f"{k2}: truth={truth[k2]:.6f} mc={d.mean():.6f} gap/SE={(d.mean()-truth[k2])/(d.std()/np.sqrt(Ns)):.2f} identity_err={truth[k2]-(truth[f'ey_regimen[{name}]']-truth['ey_regimen[none]']):.2e}")
P("keys:", sorted(truth))
P("docstring 0.072 example:", round(truth["ate_regimen[win_back vs none]"], 3))
P("truth n/seed invariant:", make_sequential_offers(50, seed=1)[1] == make_sequential_offers(70, seed=2)[1])
a1 = make_sequential_offers(500, seed=3)[0]; a2 = make_sequential_offers(500, seed=3)[0]
P("seed reproducible:", a1.equals(a2))
open("/home/user/cleverly-beta-plans/rows/X183/probes/out/p60_offers.txt", "w").write("\n".join(out) + "\n")
