"""p40: make_longitudinal / longitudinal_truth / longitudinal_rule_truth / make_longitudinal_weighted.

Independent route: own simulator of the structural law (coefficients re-typed from the
docstring/code), Rao-Blackwellised Monte Carlo of the counterfactual means (average of the
outcome probability rather than Bernoulli draws), and IPW on the generator's own data with the
known mechanisms. No *_truth / _quadrature helpers are called in the check route; the truth
values are read only from the returned dict and from the public *_truth API for comparison.
"""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from cleverly.datasets import make_longitudinal, make_longitudinal_weighted, longitudinal_rule_truth

def expit(x): return 1/(1+np.exp(-x))

def py(w1, w2, l2, a1, a2):
    return expit(-0.4 + 0.5*a1 + 0.8*a2 + 0.4*l2 + 0.3*w1 - 0.2*w2 + 0.5*np.tanh(l2))

def sim_obs(n, rng):
    w1 = rng.standard_normal(n); w2 = rng.standard_normal(n)
    a1 = (rng.random(n) < expit(0.3*w1 - 0.4*w2)).astype(float)
    c1 = (rng.random(n) < expit(2.2 + 0.3*w1 - 0.3*a1)).astype(float)
    l2 = 0.6*w1 + 0.9*a1 + rng.standard_normal(n)
    a2 = (rng.random(n) < expit(0.5*l2 + 0.6*a1 - 0.2*w2)).astype(float)
    c2 = (rng.random(n) < expit(2.4 + 0.2*l2)).astype(float)
    y = (rng.random(n) < py(w1, w2, l2, a1, a2)).astype(float)
    return dict(W1=w1, W2=w2, A1=a1, C1=c1, L2=np.where(c1 == 1, l2, np.nan),
                A2=np.where(c1 == 1, a2, np.nan), C2=np.where(c1 == 1, c2, np.nan),
                Y=np.where((c1 == 1) & (c2 == 1), y, np.nan))

def cf(a1, rule, N, rng, chunks=8):
    vals = []
    for _ in range(chunks):
        w1 = rng.standard_normal(N); w2 = rng.standard_normal(N)
        l2 = 0.6*w1 + 0.9*a1 + rng.standard_normal(N)
        a2 = rule(l2)
        vals.append(py(w1, w2, l2, a1, a2))
    v = np.concatenate(vals)
    return v.mean(), v.std()/np.sqrt(v.size)

def z2(x, y):
    x = x[~np.isnan(x)]; y = y[~np.isnan(y)]
    return (x.mean()-y.mean())/np.sqrt(x.var()/x.size + y.var()/y.size)

out = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)

n = 1_000_000
frame, truth = make_longitudinal(n=n, seed=11)
g = {c: frame[c].to_numpy(dtype=float) for c in frame.columns}
s = sim_obs(n, np.random.default_rng(12))
p("== law check make_longitudinal (z of generator - own simulator) ==")
for c in s:
    p(f"  mean {c}: z={z2(g[c], s[c]):+.2f}")
for c, cond in (("A2", "A1"), ("Y", "A2"), ("C2", "A1")):
    for v in (0.0, 1.0):
        p(f"  E[{c}|{cond}={v}]: z={z2(np.where(g[cond]==v, g[c], np.nan), np.where(s[cond]==v, s[c], np.nan)):+.2f}")

p("== truth check (Rao-Blackwellised MC, 8e6 draws each) ==")
rng = np.random.default_rng(13)
plans = {"always": (1, lambda l: 1.0), "never": (0, lambda l: 0.0), "early": (1, lambda l: 0.0),
         "late": (0, lambda l: 1.0), "treat then continue if l2 positive": (1, lambda l: (l > 0).astype(float))}
mc = {}
for lab, (a1, rule) in plans.items():
    m, se = cf(a1, rule, 1_000_000, rng)
    mc[lab] = (m, se)
    t = truth[f"ey_regimen[{lab}]"]
    p(f"  ey[{lab}] truth={t:.6f} mc={m:.6f} se={se:.1e} gap/se={(t-m)/se:+.2f}")
# contrasts (same-seed MC errors partly correlated; use sum of SE as conservative)
for lab in ("always", "treat then continue if l2 positive"):
    t = truth[f"ate_regimen[{lab} vs never]"]
    m = mc[lab][0]-mc["never"][0]; se = np.hypot(mc[lab][1], mc["never"][1])
    p(f"  ate[{lab} vs never] truth={t:.6f} mc={m:.6f} gap/se={(t-m)/se:+.2f}")
    p(f"    identity ate == ey-ey: {abs(t-(truth[f'ey_regimen[{lab}]']-truth['ey_regimen[never]'])):.1e}")

p("== IPW on generator data (known mechanisms) ==")
w1, w2, a1, c1 = g["W1"], g["W2"], g["A1"], g["C1"]
l2, a2, c2, y = (np.nan_to_num(g[k]) for k in ("L2", "A2", "C2", "Y"))
g1 = expit(0.3*w1 - 0.4*w2); k1 = expit(2.2 + 0.3*w1 - 0.3*a1)
g2 = expit(0.5*l2 + 0.6*a1 - 0.2*w2); k2 = expit(2.4 + 0.2*l2)
for lab, (A1v, rule) in plans.items():
    d2 = np.broadcast_to(np.asarray(rule(l2), dtype=float), (n,))
    ind = (a1 == A1v)*(c1 == 1)*(a2 == d2)*(c2 == 1)
    den = np.where(A1v == 1, g1, 1-g1)*k1*np.where(d2 == 1, g2, 1-g2)*k2
    v = ind*y/den
    p(f"  ipw ey[{lab}]={v.mean():.5f} se={v.std()/np.sqrt(n):.1e} truth={truth[f'ey_regimen[{lab}]']:.5f} z={(v.mean()-truth[f'ey_regimen[{lab}]'])/(v.std()/np.sqrt(n)):+.2f}")

p("== longitudinal_rule_truth, other rules (MC route) ==")
for a1v, rule, split, name in ((0.0, lambda l: (np.asarray(l) > 0).astype(float), 0.0, "a1=0, l2>0"),
                               (1.0, lambda l: (np.asarray(l) < 0.7).astype(float), 0.7, "a1=1, l2<0.7"),
                               (0.0, lambda l: (np.asarray(l) > -1.2).astype(float), -1.2, "a1=0, l2>-1.2")):
    t = longitudinal_rule_truth(a1v, rule, split=split)
    m, se = cf(a1v, rule, 1_000_000, rng)
    p(f"  {name}: truth={t:.6f} mc={m:.6f} gap/se={(t-m)/se:+.2f}")

p("== clustered draw: marginal law unchanged, truth unchanged ==")
fc, tc = make_longitudinal(n=n, seed=21, cluster_size=10)
p(f"  truth identical to unclustered: {tc == {k: v for k, v in truth.items()}}")
gc = {c: fc[c].to_numpy(dtype=float) for c in fc.columns}
for c in s:
    p(f"  mean {c}: z={z2(gc[c], s[c]):+.2f} (naive SE, clusters inflate)")
l2c = gc["L2"]; ok = ~np.isnan(l2c)
res = l2c[ok] - 0.6*gc["W1"][ok] - 0.9*gc["A1"][ok]
p(f"  L2 residual mean={res.mean():+.4f} var={res.var():.4f} (expect 0, 1)")
for a in (0.0, 1.0):
    p(f"  IPW-Y check on cluster draw ey[{'always' if a else 'never'}]:")
    w1c, w2c, a1c, c1c = gc["W1"], gc["W2"], gc["A1"], gc["C1"]
    l2z, a2z, c2z, yz = (np.nan_to_num(gc[k]) for k in ("L2", "A2", "C2", "Y"))
    den = np.where(a1c == 1, expit(0.3*w1c-0.4*w2c), 1-expit(0.3*w1c-0.4*w2c))*expit(2.2+0.3*w1c-0.3*a1c)
    g2c = expit(0.5*l2z + 0.6*a1c - 0.2*w2c)
    den = den*np.where(a == 1, g2c, 1-g2c)*expit(2.4+0.2*l2z)
    v = (a1c == a)*(c1c == 1)*(a2z == a)*(c2z == 1)*yz/den
    ids = gc["id"].astype(int); cl = np.bincount(ids, v)
    se = cl.std()*np.sqrt(cl.size)/n
    key = f"ey_regimen[{'always' if a else 'never'}]"
    p(f"    ipw={v.mean():.5f} cluster-se={se:.1e} truth={tc[key]:.5f} z={(v.mean()-tc[key])/se:+.2f}")

p("== make_longitudinal_weighted: weighted means recover population ==")
fw, tw = make_longitudinal_weighted(n=2_000_000, seed=31)
gw = {c: fw[c].to_numpy(dtype=float) for c in fw.columns}
p(f"  truth identical: {tw == truth}  rows={len(gw['w'])} expected~{0.6*2_000_000:.0f}")
for c in ("W1", "A1", "C1"):
    ww = gw["w"]; x = gw[c]
    m = np.sum(ww*x)/np.sum(ww)
    p(f"  weighted mean {c}={m:+.4f} own-sim pop mean={np.nanmean(s[c]):+.4f}")
# weighted IPW for always/never
w1, w2, a1, c1 = gw["W1"], gw["W2"], gw["A1"], gw["C1"]
l2, a2, c2, y = (np.nan_to_num(gw[k]) for k in ("L2", "A2", "C2", "Y"))
for lab, (A1v, rule) in list(plans.items()):
    d2 = np.broadcast_to(np.asarray(rule(l2), dtype=float), (len(y),))
    ind = (a1 == A1v)*(c1 == 1)*(a2 == d2)*(c2 == 1)
    den = np.where(A1v == 1, expit(0.3*w1-0.4*w2), 1-expit(0.3*w1-0.4*w2))*expit(2.2+0.3*w1-0.3*a1)
    g2 = expit(0.5*l2 + 0.6*a1 - 0.2*w2)
    den = den*np.where(d2 == 1, g2, 1-g2)*expit(2.4+0.2*l2)
    v = gw["w"]*ind*y/den / gw["w"].mean()
    se = v.std()/np.sqrt(len(v))
    p(f"  weighted ipw ey[{lab}]={v.mean():.5f} se={se:.1e} z={(v.mean()-tw[f'ey_regimen[{lab}]'])/se:+.2f}")

p("== reproducibility ==")
f1, _ = make_longitudinal(n=1000, seed=5); f2, _ = make_longitudinal(n=1000, seed=5)
p(f"  same seed equal: {f1.equals(f2)}")
p(f"  docstring example ate=0.362: {round(make_longitudinal(n=200, seed=0)[1]['ate_regimen[always vs never]'], 3)}")
os.makedirs(os.path.join(os.path.dirname(__file__), "out"), exist_ok=True)
open(os.path.join(os.path.dirname(__file__), "out", "p40_longitudinal.txt"), "w").write("\n".join(out) + "\n")
