"""p65: make_two_decision_rules truth independent check (group C). learned_regimen_truth is p66."""
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
from scipy.integrate import quad
from cleverly.datasets import make_two_decision_rules
ex = lambda x: 1/(1+np.exp(-x))
def Q(a1, a2, s, w, al): return ex(-0.2 + 0.6*w - 0.2*al + 0.3*s + a2*(-0.1 + 1.2*s - 0.6*a1) + a1*(0.3 + 1.2*w))
def sim(n, seed, rule1=None, rule2=None):
    rng = np.random.default_rng(seed)
    w = rng.uniform(-1, 1, n); al = (rng.random(n) < 0.5).astype(float)
    u1 = rng.random(n); a1 = (u1 < ex(0.8*w - 0.3*al)).astype(float) if rule1 is None else rule1(w, al)
    c1 = rng.random(n) < ex(2.5 + 0.3*w)
    s = 0.5*w + 0.2*al - 0.8*a1 + rng.standard_normal(n)
    u2 = rng.random(n); a2 = (u2 < ex(-0.2 + 0.3*s + 0.4*a1)).astype(float) if rule2 is None else rule2(s, a1, w, al)
    c2 = rng.random(n) < ex(2.5 - 0.2*s)
    py = Q(a1, a2, s, w, al); y = (rng.random(n) < py).astype(float)
    return w, al, a1, c1, s, a2, c2, y, py
out = []
def P(*a):
    t = " ".join(str(x) for x in a); print(t); out.append(t)
N = 1_000_000
fr, truth = make_two_decision_rules(N, seed=12)
w, al, a1, c1, s, a2, c2, y, py = sim(N, 1212)
obs14 = c1; obs30 = c1 & c2
sm = {"readiness": w, "lives_alone": al, "navigation": a1, "tracked_14": c1.astype(float), "self_care_14": np.where(obs14, s, np.nan),
      "telemonitoring": np.where(obs14, a2, np.nan), "tracked_30": np.where(obs14, c2.astype(float), np.nan), "home_30": np.where(obs30, y, np.nan)}
P(f"== law check n={N}")
for k in sm:
    g = fr[k].to_numpy(); t = sm[k]; g = g[~np.isnan(g)]; t = t[~np.isnan(t)]
    se = np.sqrt(g.var()/len(g) + t.var()/len(t))
    P(f"{k}: gen={g.mean():.5f} (n={len(g)}) sim={t.mean():.5f} (n={len(t)}) z={(g.mean()-t.mean())/se:.2f}")
for a in (0, 1):
    P(f"E[home_30|telemonitoring={a}]: gen={fr.home_30[fr.telemonitoring == a].mean():.5f} sim={np.nanmean(sm['home_30'][sm['telemonitoring'] == a]):.5f}")
P("== truth check")
Ns = 4_000_000; base = None
for key, (b1, b2) in {"ey_neither": (0, 0), "ey_navigation_only": (1, 0), "ey_telemonitoring_only": (0, 1), "ey_both": (1, 1)}.items():
    *_, yy, pp = sim(Ns, 55, lambda w, al: np.full(w.shape, float(b1)), lambda s, a1, w, al: np.full(s.shape, float(b2)))
    est = pp.mean(); se = pp.std()/np.sqrt(Ns)  # conditional-mean MC (Rao-Blackwellised)
    P(f"{key}: truth={truth[key]:.6f} mc={est:.6f} gap/SE={(est-truth[key])/se:.2f}")
# second-rule cutoffs: closed form from the law
for a, nm in ((0, "without_navigation"), (1, "after_navigation")):
    k = f"telemonitoring_cutoff_{nm}"; P(f"{k}: truth={truth[k]:.6f} closed-form={(0.1+0.6*a)/1.2:.6f}")
# navigation cutoffs by independent adaptive quadrature over self_care_14
def arm_value(a1, w, al, tele):
    m = 0.5*w + 0.2*al - 0.8*a1
    if tele == "none":
        f = lambda z: Q(a1, 0, m+z, w, al)*norm.pdf(z); return quad(f, -12, 12, epsabs=1e-13, epsrel=1e-13, limit=200)[0]
    c = (0.1 + 0.6*a1)/1.2 - m
    lo = quad(lambda z: Q(a1, 0, m+z, w, al)*norm.pdf(z), -12, c, epsabs=1e-13, epsrel=1e-13, limit=200)[0]
    hi = quad(lambda z: Q(a1, 1, m+z, w, al)*norm.pdf(z), c, 12, epsabs=1e-13, epsrel=1e-13, limit=200)[0]
    return lo + hi
cuts = {}
for tele, pre in (("best", "navigation_cutoff_"), ("none", "navigation_cutoff_without_telemonitoring_")):
    for alv, nm in ((0, "with_others"), (1, "alone")):
        r = brentq(lambda w: arm_value(1, w, alv, tele) - arm_value(0, w, alv, tele), -1, 1, xtol=1e-13)
        k = pre + nm; cuts[(tele, alv)] = r
        P(f"{k}: truth={truth[k]:.8f} quad+brentq={r:.8f} gap={truth[k]-r:.2e}")
# check single crossing of the navigation gap on [-1,1]
for alv in (0, 1):
    gs = [arm_value(1, w, alv, "best") - arm_value(0, w, alv, "best") for w in np.linspace(-1, 1, 41)]
    P(f"alone={alv}: sign changes of nav gap over 41 pts:", int(np.sum(np.diff(np.sign(gs)) != 0)), "gap at -1,1:", round(gs[0], 4), round(gs[-1], 4))
# value of the best pair: MC with independent cutoffs, plus independent deterministic integral
r1 = lambda w, al: (w > np.where(al == 1, cuts[("best", 1)], cuts[("best", 0)])).astype(float)
r2 = lambda s, a1, w, al: (s > (0.1 + 0.6*a1)/1.2).astype(float)
vals = []
for sd in (77, 78):
    *_, yy, pp = sim(Ns, sd, r1, r2); vals.append((pp.mean(), pp.std()/np.sqrt(Ns)))
P("ey_best_rules: truth=%.6f mc=%s gap/SE=%s" % (truth["ey_best_rules"], [round(v, 6) for v, _ in vals], [round((v-truth["ey_best_rules"])/s_, 2) for v, s_ in vals]))
tot = 0.0
for alv in (0, 1):
    c = cuts[("best", alv)]
    f = lambda w: arm_value(1 if w > c else 0, w, alv, "best")
    tot += 0.25*(quad(f, -1, c, epsabs=1e-12, limit=200)[0] + quad(f, c, 1, epsabs=1e-12, limit=200)[0])
P(f"ey_best_rules: truth={truth['ey_best_rules']:.8f} adaptive-quad={tot:.8f} gap={truth['ey_best_rules']-tot:.2e} (doc claims ~1e-5)")
for key, (b1, b2) in {"ey_neither": (0, 0), "ey_both": (1, 1)}.items():
    v = sum(0.25*quad(lambda w: quad(lambda z: Q(b1, b2, 0.5*w+0.2*alv-0.8*b1+z, w, alv)*norm.pdf(z), -12, 12, epsabs=1e-13)[0], -1, 1, epsabs=1e-12)[0] for alv in (0, 1))
    P(f"{key}: truth={truth[key]:.8f} adaptive-quad={v:.8f} gap={truth[key]-v:.2e}")
# optimality sanity: perturbing the best cutoffs lowers the value (deterministic)
P("docstring 0.5579:", round(truth["ey_best_rules"], 4))
P("truth n/seed invariant:", make_two_decision_rules(5, seed=0)[1] == make_two_decision_rules(9, seed=3)[1])
P("seed reproducible:", make_two_decision_rules(300, seed=4)[0].equals(make_two_decision_rules(300, seed=4)[0]))
P("keys:", sorted(truth))
open("/home/user/cleverly-beta-plans/rows/X183/probes/out/p65_two_decisions.txt", "w").write("\n".join(out) + "\n")
