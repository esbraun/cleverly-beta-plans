"""p62: make_weekly_orders / weekly_orders_truth independent check (group C)."""
import numpy as np
from cleverly.datasets import make_weekly_orders, weekly_orders_truth
ex = lambda x: 1/(1+np.exp(-x))
def pA(W, L, Yp, Ap): return ex(0.8 + 0.1*W - 0.4*L - 1.4*Yp + 0.2*Ap)
def pC(W, L, A): return ex(2.8 + 0.2*W + 0.4*L - 0.5*A)
def sim(n, seed, plan=None):
    rng = np.random.default_rng(seed)
    W = rng.integers(0, 3, n).astype(float)
    Y = (rng.random(n) < ex(-0.4 + 0.4*W)).astype(float)
    cols = {"tenure": W, "order_0": Y.copy()}; L = np.zeros(n); A = np.zeros(n); obs = np.ones(n, bool)
    for t in (1, 2, 3):
        lp = ex(-0.3 + 0.4*W + 0.8*Y) if t == 1 else ex(-0.7 + 0.3*W + 1.1*L + 0.7*A + 0.8*Y)
        L = (rng.random(n) < lp).astype(float)
        u = rng.random(n); pa = pA(W, L, Y, A)
        if plan is None: An = (u < pa).astype(float)
        elif plan == "never": An = np.zeros(n)
        elif plan == "always": An = np.ones(n)
        elif plan == "win_back": An = (Y == 0).astype(float)
        else:  # tilt factor
            d = plan; An = (u < d*pa/(d*pa + 1 - pa)).astype(float)
        C = (rng.random(n) < pC(W, L, An)) if plan is None else np.ones(n, bool)
        Yn = (rng.random(n) < ex(-1.5 + 0.3*W + 1.0*L + 0.9*An + 1.2*Y - 0.7*An*A)).astype(float)
        cols[f"engaged_{t}"] = np.where(obs, L, np.nan); cols[f"offer_{t}"] = np.where(obs, An, np.nan)
        cols[f"tracked_{t}"] = np.where(obs, C.astype(float), np.nan)
        obs = obs & C
        cols[f"order_{t}"] = np.where(obs, Yn, np.nan)
        A, Y = An, Yn
    return cols
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
N = 1_000_000
fr, truth = make_weekly_orders(N, seed=21)
sm = sim(N, 321)
P(f"== law check n={N}")
for k in sm:
    g = fr[k].to_numpy(); s = sm[k]; g = g[~np.isnan(g)]; s = s[~np.isnan(s)]
    se = np.sqrt(g.var()/len(g) + s.var()/len(s))
    P(f"{k}: gen={g.mean():.5f} (n={len(g)}) sim={s.mean():.5f} (n={len(s)}) z={(g.mean()-s.mean())/se:.2f}")
m = fr.order_1 == 0; ms = sm["order_1"] == 0
P(f"P(offer_2|order_1=0): gen={fr.offer_2[m].mean():.5f} sim={np.nanmean(sm['offer_2'][ms]):.5f}")
# missingness pattern doc: tracked_t=0 -> order_t and later missing
bad = ((fr.tracked_1 == 0) & fr.order_1.notna()).sum() + ((fr.tracked_1 == 0) & fr.engaged_2.notna()).sum()
P("tracked_1=0 rows with order_1 or engaged_2 present:", int(bad))
P("== truth check (independent MC, N=4e6, common random numbers)")
Ns = 4_000_000; plans = {"never": "never", "always": "always", "win_back": "win_back", "natural course": 1.0, "odds x2": 2.0}
res = {k: sim(Ns, 777, v) for k, v in plans.items()}
mx = 0
for name in plans:
    for t in (1, 2, 3):
        k = f"ey_regimen[{name} @ t={t}]"; v = res[name][f"order_{t}"]; z = (v.mean()-truth[k])/(v.std()/np.sqrt(Ns)); mx = max(mx, abs(z))
        P(f"{k}: truth={truth[k]:.6f} mc={v.mean():.6f} gap/SE={z:.2f}")
for name, ref in [("always", "never"), ("win_back", "never"), ("odds x2", "natural course")]:
    for t in (1, 2, 3):
        k = f"ate_regimen[{name} vs {ref} @ t={t}]"; d = res[name][f"order_{t}"]-res[ref][f"order_{t}"]
        z = (d.mean()-truth[k])/(d.std()/np.sqrt(Ns)); mx = max(mx, abs(z))
        idt = truth[k] - (truth[f"ey_regimen[{name} @ t={t}]"] - truth[f"ey_regimen[{ref} @ t={t}]"])
        P(f"{k}: truth={truth[k]:.6f} mc={d.mean():.6f} gap/SE={z:.2f} id_err={idt:.1e}")
P("max |z| MC:", round(mx, 2))
# IPW second route on generator's own data (known propensity and tracking chances)
P("== IPW on generator data n=1e6 (known g and tracking)")
f = fr; W = f.tenure.to_numpy(); Yp = f.order_0.to_numpy(); Ap = np.zeros(N)
wt = {"always": np.ones(N), "odds x2": np.ones(N), "win_back": np.ones(N)}
for t in (1, 2, 3):
    L = f[f"engaged_{t}"].to_numpy(); A = f[f"offer_{t}"].to_numpy(); C = f[f"tracked_{t}"].to_numpy(); Y = f[f"order_{t}"].to_numpy()
    alive = ~np.isnan(A)
    pa = pA(W, L, Yp, Ap); pc = pC(W, L, A)
    tilt = 2*pa/(2*pa + 1 - pa)
    for name in wt:
        if name == "always": num = (A == 1).astype(float); den = pa
        elif name == "win_back": target = (Yp == 0); num = (A == target).astype(float); den = np.where(A == 1, pa, 1-pa)
        else: num = np.where(A == 1, tilt, 1-tilt); den = np.where(A == 1, pa, 1-pa)
        wt[name] = np.where(alive, wt[name]*num/den/pc, 0.0)
    for name in wt:
        contrib = np.where(np.isnan(Y), 0.0, wt[name]*np.nan_to_num(Y))
        k = f"ey_regimen[{name} @ t={t}]"; est = contrib.mean(); se = contrib.std()/np.sqrt(N)
        P(f"IPW {k}: truth={truth[k]:.6f} ipw={est:.6f} gap/SE={(est-truth[k])/se:.2f}")
    Yp, Ap = Y, A
P("docstring examples:", round(truth["ate_regimen[always vs never @ t=1]"], 3), round(truth["ate_regimen[odds x2 vs natural course @ t=3]"], 3), round(truth["ate_regimen[win_back vs never @ t=2]"], 3))
P("seed reproducible:", make_weekly_orders(300, seed=4)[0].equals(make_weekly_orders(300, seed=4)[0]))
P("keys:", len(truth), sorted(truth))
open("/home/user/cleverly-beta-plans/rows/X183/probes/out/p62_weekly_orders.txt", "w").write("\n".join(out) + "\n")
