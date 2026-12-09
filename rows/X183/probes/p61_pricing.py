"""p61: make_sequential_pricing / pricing_truth independent check (group C)."""
import sys, numpy as np
from scipy.stats import norm
from cleverly.datasets import make_sequential_pricing, pricing_truth, price_rise, PRICE_PLANS
ex = lambda x: 1/(1+np.exp(-x))
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 7
def tn(rng, m, lo, hi, sd=1.5):
    a, b = norm.cdf((lo-m)/sd), norm.cdf((hi-m)/sd)
    return m + sd*norm.ppf(a + rng.random(m.shape)*(b-a))
def assign(kind, f, p, e):
    lo, hi = 4+2*e, 8+2*e
    if kind == "up": return np.where(p < hi/f, f*p, p)
    if kind == "down": return np.where(p < lo/f, p, f*p)
    return p
def sim(n, seed, kind="nat", f=1.0, eng_held=False, eng_engine=False):
    rng = np.random.default_rng(seed)
    W = norm.ppf(rng.uniform(norm.cdf(-2.5), norm.cdf(2.5), n))
    ga = np.zeros(n); gn = np.zeros(n); L = np.zeros(n); earlier = np.zeros(n); cols = {"usage": W}
    for t in (1, 2, 3):
        ge = gn if eng_held else ga
        gp = gn if eng_engine else ga
        L = (rng.random(n) < ex(0.3 + 0.6*W - 0.35*ge + 0.8*L)).astype(float)
        c = 6 + 2*L
        p = tn(rng, c + 0.3*gp + 0.3*W, c-2, c+2)
        a = assign(kind, f, p, L)
        cols[f"engaged_{t}"] = L; cols[f"price_{t}"] = a
        ga, gn = a - c, p - c
        if t < 3: earlier += ga
    py = ex(0.5 - 0.45*ga + 0.9*L + 0.3*W - 0.1*earlier)
    y = (rng.random(n) < py).astype(float)
    cols["renewed"] = y; cols["revenue"] = y*a
    return cols
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
N = 500_000
fr, truth = make_sequential_pricing(N, seed=SEED)
sm = sim(N, SEED+100)
P(f"== law check n={N} seed={SEED}")
for k in sm:
    g, s = fr[k].to_numpy(), sm[k]; se = np.sqrt(g.var()/N + s.var()/N)
    P(f"{k}: gen={g.mean():.5f} sim={s.mean():.5f} z={(g.mean()-s.mean())/se:.2f}")
for lab, gm, sm_ in [("E[engaged_2|gap1>0]", fr.engaged_2[(fr.price_1 - 6 - 2*fr.engaged_1) > 0].mean(), sm["engaged_2"][(sm["price_1"]-6-2*sm["engaged_1"]) > 0].mean()),
                     ("E[price_3|engaged_3=1]", fr.price_3[fr.engaged_3 == 1].mean(), sm["price_3"][sm["engaged_3"] == 1].mean()),
                     ("E[renewed|engaged_3=0]", fr.renewed[fr.engaged_3 == 0].mean(), sm["renewed"][sm["engaged_3"] == 0].mean())]:
    P(f"{lab}: gen={gm:.5f} sim={sm_:.5f} diff={gm-sm_:.5f}")
P("price within band:", bool(((fr.price_3 >= 4+2*fr.engaged_3) & (fr.price_3 <= 8+2*fr.engaged_3)).all()), "revenue max", fr.revenue.max())
P("== truth check (independent MC, common random numbers)")
Ns = 3_000_000
plans = {"natural_prices": ("nat", 1.0), "price_up": ("up", 1.12), "price_down": ("down", 0.85), "up_6": ("up", 1.06), "up_25": ("up", 1.25)}
base = sim(Ns, SEED*31)
res = {}
for lab, (kind, f) in plans.items():
    c = base if kind == "nat" else sim(Ns, SEED*31, kind, f)
    res[lab] = c
    for key, col in (("ey_regimen", "renewed"), ("ey_revenue", "revenue")):
        v = c[col]; t = truth[f"{key}[{lab}]"]; se = v.std()/np.sqrt(Ns)
        P(f"{key}[{lab}]: truth={t:.6f} mc={v.mean():.6f} gap/SE={(v.mean()-t)/se:.2f}")
    if lab != "natural_prices":
        for key, col in (("ate_regimen", "renewed"), ("ate_revenue", "revenue")):
            d = c[col] - base[col]; t = truth[f"{key}[{lab} vs natural_prices]"]; se = d.std()/np.sqrt(Ns)
            idt = t - (truth[f"{key.replace('ate','ey')}[{lab}]"] - truth[f"{key.replace('ate','ey')}[natural_prices]"])
            P(f"{key}[{lab} vs natural_prices]: truth={t:.6f} mc={d.mean():.6f} gap/SE={(d.mean()-t)/se:.2f} id_err={idt:.1e}")
for name, (eh, en) in {"ate_engagement_held": (True, False), "ate_engine_held": (False, True), "ate_both_held": (True, True)}.items():
    for lab in ("price_up", "price_down"):
        kind, f = plans[lab]
        c = sim(Ns, SEED*31, kind, f, eh, en)
        d = c["renewed"] - base["renewed"]; t = truth[f"{name}[{lab}]"]; se = d.std()/np.sqrt(Ns)
        P(f"{name}[{lab}]: truth={t:.6f} mc={d.mean():.6f} gap/SE={(d.mean()-t)/se:.2f}")
P("keys:", sorted(truth))
P("docstring -0.1003:", round(truth["ate_regimen[price_up vs natural_prices]"], 4))
t2 = pricing_truth(nodes=(12, 32)); P("max |default - (12,32)|:", max(abs(truth[k]-t2[k]) for k in truth))
P("seed reproducible:", make_sequential_pricing(300, seed=4)[0].equals(make_sequential_pricing(300, seed=4)[0]))
P("price_rise(1.25).label:", price_rise(1.25).label)
open(f"/home/user/cleverly-beta-plans/rows/X183/probes/out/p61_pricing{'' if SEED == 7 else '_seed'+str(SEED)}.txt", "w").write("\n".join(out) + "\n")
