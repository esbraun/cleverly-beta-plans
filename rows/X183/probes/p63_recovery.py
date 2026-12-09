"""p63: make_recovery_score / recovery_score_truth / recovery_offer_count independent check (group C)."""
import numpy as np
from cleverly.datasets import make_recovery_score, recovery_score_truth, recovery_offer_count
ex = lambda x: 1/(1+np.exp(-x))
def sim(n, seed, plan=None):
    """plan: tuple of 3 items, each None (natural), 0/1, or a function of dict history -> array."""
    rng = np.random.default_rng(seed)
    al = rng.binomial(1, 0.35, n).astype(float); r = rng.uniform(0, 1, n)
    def dec(k, nat_p, h):
        u = rng.random(n)
        if plan is None or plan[k] is None: return (u < nat_p).astype(float)
        p = plan[k]
        return np.asarray(p(h), float) if callable(p) else np.full(n, float(p))
    o1 = dec(0, ex(-2.4 + 1.0*r + 2.4*al), {"lives_alone": al})
    s1 = (rng.random(n) < 0.30 + 0.45*al - 0.55*o1*al).astype(float)
    o2 = dec(1, ex(-1.2 + 1.5*r + 0.4*al + 1.2*s1 + 0.6*o1), {"lives_alone": al, "symptoms_day10": s1})
    s2 = (rng.random(n) < 0.20 + 0.10*al - 0.05*o2 - 0.20*o2*al).astype(float)
    o3 = dec(2, ex(-1.3 + 1.5*r + 0.3*al + 1.2*s2 + 0.7*o2), {"lives_alone": al, "symptoms_day10": s1, "symptoms_day20": s2})
    y = 70 - 12*r - 4*al + 2*o1 + 1.3*o2 + 2*o3 - 22*s1 - 14*s2 + rng.uniform(-8, 8, n)
    return dict(lives_alone=al, discharge_risk=r, offer_discharge=o1, symptoms_day10=s1, offer_day10=o2, symptoms_day20=s2, offer_day20=o3, recovery_day30=y)
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
N = 1_000_000
fr, truth = make_recovery_score(N, seed=8)
sm = sim(N, 88)
P(f"== law check n={N}")
for k in sm:
    g = fr[k].to_numpy(); s = sm[k]; se = np.sqrt(g.var()/N + s.var()/N)
    P(f"{k}: gen={g.mean():.5f} sim={s.mean():.5f} z={(g.mean()-s.mean())/se:.2f}")
for c in ("offer_day10", "recovery_day30"):
    for a in (0, 1):
        g = fr[c][fr.lives_alone == a].mean(); s = sm[c][sm["lives_alone"] == a].mean()
        P(f"E[{c}|alone={a}]: gen={g:.4f} sim={s:.4f}")
P("score range:", fr.recovery_day30.min(), fr.recovery_day30.max(), "(doc: within 10..84)")
P("== truth check (MC N=4e6, common random numbers)")
Ns = 4_000_000
res = {}
for name, plan in {"always": (1, 1, 1), "never": (0, 0, 0)}.items():
    res[name] = sim(Ns, 5, plan)["recovery_day30"]
    k = f"ey_regimen[{name}]"; v = res[name]
    P(f"{k}: truth={truth[k]:.5f} mc={v.mean():.5f} gap/SE={(v.mean()-truth[k])/(v.std()/np.sqrt(Ns)):.2f}")
d = res["always"]-res["never"]; k = "ate_regimen[always vs never]"
P(f"{k}: truth={truth[k]:.5f} mc={d.mean():.5f} gap/SE={(d.mean()-truth[k])/(d.std()/np.sqrt(Ns)):.2f} id_err={truth[k]-(truth['ey_regimen[always]']-truth['ey_regimen[never]']):.1e}")
cols = ("offer_discharge", "offer_day10", "offer_day20")
base = sim(Ns, 6, (0, 0, 0))
for node, col in enumerate(cols):
    plan = tuple(1 if t == node else 0 for t in range(3))
    s = sim(Ns, 6, plan); d = s["recovery_day30"] - base["recovery_day30"]; al = s["lives_alone"]
    e0 = d[al == 0]; e1 = d[al == 1]
    k = f"blip[{col}:1.0:intercept]"
    P(f"{k}: truth={truth[k]:.5f} mc={e0.mean():.5f} gap/SE={(e0.mean()-truth[k])/(e0.std()/np.sqrt(len(e0))):.2f}")
    k = f"blip[{col}:1.0:lives_alone]"
    diff = e1.mean()-e0.mean(); se = np.sqrt(e1.var()/len(e1)+e0.var()/len(e0))
    if k in truth: P(f"{k}: truth={truth[k]:.5f} mc={diff:.5f} gap/SE={(diff-truth[k])/se:.2f}")
    else: P(f"{k}: (absent from truth; mc={diff:.5f}, expected 0)")
P("closed form blips (doc: g1=2+12.1*alone, g2=2+2.8*alone, g3=2):", {k: round(v, 6) for k, v in truth.items() if k.startswith("blip")})
# rules
tg = (lambda h: h["lives_alone"], lambda h: h["symptoms_day10"], lambda h: h["symptoms_day20"])
s = sim(Ns, 9, tg); t = recovery_score_truth(*tg)
P(f"targeted rule mean: truth={t:.5f} mc={s['recovery_day30'].mean():.5f} gap/SE={(s['recovery_day30'].mean()-t)/(s['recovery_day30'].std()/np.sqrt(Ns)):.2f}")
cnt = s["offer_discharge"] + s["offer_day10"] + s["offer_day20"]; tc = recovery_offer_count(*tg)
P(f"targeted offer count: truth={tc:.5f} mc={cnt.mean():.5f} gap/SE={(cnt.mean()-tc)/(cnt.std()/np.sqrt(Ns)):.2f}")
mix = (1, lambda h: 1 - h["symptoms_day10"], lambda h: h["lives_alone"] * h["symptoms_day20"])
s = sim(Ns, 10, mix); t = recovery_score_truth(*mix); tc = recovery_offer_count(*mix)
cnt = s["offer_discharge"] + s["offer_day10"] + s["offer_day20"]
P(f"mixed rule mean: truth={t:.5f} mc={s['recovery_day30'].mean():.5f} gap/SE={(s['recovery_day30'].mean()-t)/(s['recovery_day30'].std()/np.sqrt(Ns)):.2f}; count truth={tc:.5f} mc={cnt.mean():.5f} gap/SE={(cnt.mean()-tc)/(cnt.std()/np.sqrt(Ns)):.2f}")
P("docstring examples:", round(recovery_score_truth(1,1,1)-recovery_score_truth(0,0,0), 4), round(recovery_score_truth(*tg)-recovery_score_truth(0,0,0), 4), recovery_offer_count(1,1,1), round(recovery_offer_count(lambda h: h["lives_alone"], 0, 0), 2))
# IPW on generator's data
f = fr; r = f.discharge_risk.to_numpy(); al = f.lives_alone.to_numpy(); o1 = f.offer_discharge.to_numpy(); s1 = f.symptoms_day10.to_numpy(); o2 = f.offer_day10.to_numpy(); s2 = f.symptoms_day20.to_numpy(); o3 = f.offer_day20.to_numpy(); y = f.recovery_day30.to_numpy()
p1 = ex(-2.4 + r + 2.4*al); p2 = ex(-1.2 + 1.5*r + 0.4*al + 1.2*s1 + 0.6*o1); p3 = ex(-1.3 + 1.5*r + 0.3*al + 1.2*s2 + 0.7*o2)
for name, a in (("always", 1), ("never", 0)):
    w = ((o1 == a)*(o2 == a)*(o3 == a)) / (np.where(a, p1, 1-p1)*np.where(a, p2, 1-p2)*np.where(a, p3, 1-p3))
    c = w*y; est = c.sum()/w.sum(); se = np.std(w*(y-est))/np.sqrt(N)/w.mean()
    P(f"IPW(Hajek) ey_regimen[{name}]: truth={truth[f'ey_regimen[{name}]']:.4f} ipw={est:.4f} gap/SE={(est-truth[f'ey_regimen[{name}]'])/se:.2f}")
P("truth n/seed invariant:", make_recovery_score(10, seed=1)[1] == make_recovery_score(20, seed=2)[1])
P("seed reproducible:", make_recovery_score(300, seed=4)[0].equals(make_recovery_score(300, seed=4)[0]))
P("keys:", sorted(truth))
open("/home/user/cleverly-beta-plans/rows/X183/probes/out/p63_recovery.txt", "w").write("\n".join(out) + "\n")
