"""p41: make_longitudinal_survival / survival_truth, make_longitudinal_competing / competing_truth /
competing_rule_truth.

Independent route: own simulator of the structural law; Rao-Blackwellised MC of the
counterfactual cumulative incidences (averaging h1*s1 + (1-h1)*h2*s2 over simulated W, L2);
a plain Bernoulli path simulation as a cross-check of the formula itself; IPW on the
generator's own data with the known mechanisms.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from cleverly.datasets import make_longitudinal_survival, make_longitudinal_competing, competing_rule_truth

def expit(x): return 1/(1+np.exp(-x))
def h1f(w1, w2, a1): return expit(-1.1 - 0.7*a1 + 0.35*w1 - 0.25*w2)
def h2f(w1, w2, l2, a1, a2): return expit(-1.15 - 0.25*a1 - 0.8*a2 + 0.4*l2 + 0.3*w1 - 0.2*w2 + 0.5*np.tanh(l2))
def s1f(w1, w2, a1): return expit(0.15 + 1.1*a1 + 0.3*w1 - 0.2*w2)
def s2f(w1, l2, a1, a2): return expit(0.1 + 0.5*a1 + 0.9*a2 - 0.25*l2 + 0.2*w1)

out = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
def z2(x, y):
    x = x[~np.isnan(x)]; y = y[~np.isnan(y)]
    return (x.mean()-y.mean())/np.sqrt(x.var()/x.size + y.var()/y.size)

def sim_comp(n, rng):
    w1 = rng.standard_normal(n); w2 = rng.standard_normal(n)
    a1 = (rng.random(n) < expit(0.3*w1 - 0.4*w2)).astype(float)
    c1 = (rng.random(n) < expit(2.2 + 0.3*w1 - 0.3*a1)).astype(float)
    e1 = (rng.random(n) < h1f(w1, w2, a1)).astype(float)
    r1 = e1*(rng.random(n) < s1f(w1, w2, a1)); d1 = e1 - r1
    l2 = 0.6*w1 + 0.9*a1 + rng.standard_normal(n)
    a2 = (rng.random(n) < expit(0.5*l2 + 0.6*a1 - 0.2*w2)).astype(float)
    c2 = (rng.random(n) < expit(2.4 + 0.2*l2)).astype(float)
    e2 = (rng.random(n) < h2f(w1, w2, l2, a1, a2)).astype(float)
    r2 = e2*(rng.random(n) < s2f(w1, l2, a1, a2)); d2 = e2 - r2
    o1 = c1 == 1; ar = o1 & (e1 == 0); o2 = ar & (c2 == 1)
    return dict(W1=w1, W2=w2, A1=a1, C1=c1, R1=np.where(o1, r1, np.nan), D1=np.where(o1, d1, np.nan),
                Y1=np.where(o1, e1, np.nan), L2=np.where(ar, l2, np.nan), A2=np.where(ar, a2, np.nan),
                C2=np.where(ar, c2, np.nan),
                R2=np.where(o1 & (e1 == 1), r1, np.where(o2, r2, np.nan)),
                D2=np.where(o1 & (e1 == 1), d1, np.where(o2, d2, np.nan)),
                Y2=np.where(o1 & (e1 == 1), 1.0, np.where(o2, e2, np.nan)))

def rb(a1, rule, N, rng, chunks=8):
    """Rao-Blackwellised MC: returns dict of (mean, se) for all-cause and each cause by t=1,2."""
    acc = {k: [] for k in ("all1", "all2", "rel1", "rel2", "dea1", "dea2")}
    for _ in range(chunks):
        w1 = rng.standard_normal(N); w2 = rng.standard_normal(N)
        l2 = 0.6*w1 + 0.9*a1 + rng.standard_normal(N); a2 = rule(l2)
        h1 = h1f(w1, w2, a1); h2 = h2f(w1, w2, l2, a1, a2); s1 = s1f(w1, w2, a1); s2 = s2f(w1, l2, a1, a2)
        acc["all1"].append(h1); acc["all2"].append(h1 + (1-h1)*h2)
        acc["rel1"].append(h1*s1); acc["rel2"].append(h1*s1 + (1-h1)*h2*s2)
        acc["dea1"].append(h1*(1-s1)); acc["dea2"].append(h1*(1-s1) + (1-h1)*h2*(1-s2))
    res = {}
    for k, v in acc.items():
        v = np.concatenate(v); res[k] = (v.mean(), v.std()/np.sqrt(v.size))
    return res

def path_sim(a1, rule, N, rng):
    """Plain Bernoulli path simulation of the intervened process (checks the formula itself)."""
    w1 = rng.standard_normal(N); w2 = rng.standard_normal(N)
    e1 = rng.random(N) < h1f(w1, w2, a1); r1 = e1 & (rng.random(N) < s1f(w1, w2, a1))
    l2 = 0.6*w1 + 0.9*a1 + rng.standard_normal(N); a2 = rule(l2)
    e2 = ~e1 & (rng.random(N) < h2f(w1, w2, l2, a1, a2)); r2 = e2 & (rng.random(N) < s2f(w1, l2, a1, a2))
    return dict(rel2=(r1 | r2).mean(), dea2=((e1 & ~r1) | (e2 & ~r2)).mean(), all2=(e1 | e2).mean())

plans = {"always": (1.0, lambda l: 1.0), "never": (0.0, lambda l: 0.0), "early": (1.0, lambda l: 0.0), "late": (0.0, lambda l: 1.0)}
rng = np.random.default_rng(101)
mc = {lab: rb(a1, r, 1_000_000, rng) for lab, (a1, r) in plans.items()}

n = 1_000_000
p("== make_longitudinal_survival: law check ==")
fs, ts = make_longitudinal_survival(n=n, seed=1)
gs = {c: fs[c].to_numpy(dtype=float) for c in fs.columns}
sc = sim_comp(n, np.random.default_rng(2))
for c in gs:
    p(f"  mean {c}: z={z2(gs[c], sc[c]):+.2f}")
p("== survival truth vs RB-MC ==")
worst = 0
for lab in plans:
    for h in (1, 2):
        t = ts[f"risk_regimen[{lab} @ t={h}]"]; m, se = mc[lab][f"all{h}"]
        worst = max(worst, abs(t-m)/se)
        p(f"  risk[{lab} @ t={h}] truth={t:.6f} mc={m:.6f} gap/se={(t-m)/se:+.2f}")
for h in (1, 2):
    k = f"ate_regimen[always vs never @ t={h}]"
    p(f"  {k} identity err={abs(ts[k]-(ts[f'risk_regimen[always @ t={h}]']-ts[f'risk_regimen[never @ t={h}]'])):.1e}")
p(f"  keys: {sorted(ts)}")
p("== survival IPW on generator data ==")
w1, w2, a1, c1 = gs["W1"], gs["W2"], gs["A1"], gs["C1"]
y1, l2, a2, c2, y2 = (np.nan_to_num(gs[k]) for k in ("Y1", "L2", "A2", "C2", "Y2"))
g1 = np.where(a1 == 1, expit(0.3*w1-0.4*w2), 1-expit(0.3*w1-0.4*w2)); k1 = expit(2.2+0.3*w1-0.3*a1)
for lab, (A1v, rule) in plans.items():
    a2v = float(rule(0))
    v1 = (a1 == A1v)*(c1 == 1)*y1/(g1*k1)
    g2 = expit(0.5*l2+0.6*a1-0.2*w2); g2 = np.where(a2v == 1, g2, 1-g2); k2 = expit(2.4+0.2*l2)
    ev1 = (c1 == 1)*(y1 == 1); ar = (c1 == 1)*(y1 == 0)
    v2 = (a1 == A1v)*(ev1 + ar*(a2 == a2v)*(c2 == 1)*y2/(g2*k2))/(g1*k1)
    for h, v in ((1, v1), (2, v2)):
        t = ts[f"risk_regimen[{lab} @ t={h}]"]; se = v.std()/np.sqrt(n)
        p(f"  ipw risk[{lab} @ t={h}]={v.mean():.5f} z={(v.mean()-t)/se:+.2f}")
p("== survival clustered draw ==")
fsc, tsc = make_longitudinal_survival(n=n, seed=3, cluster_size=20)
p(f"  truth identical: {tsc == ts}; cols={list(fsc.columns)}")
gc = {c: fsc[c].to_numpy(dtype=float) for c in fsc.columns}
for c in ("Y1", "A2", "Y2"):
    p(f"  mean {c}: z={z2(gc[c], sc[c]):+.2f} (naive SE)")

p("== make_longitudinal_competing: law check ==")
fc, tc = make_longitudinal_competing(n=n, seed=4)
gc = {c: fc[c].to_numpy(dtype=float) for c in fc.columns}
sc = sim_comp(n, np.random.default_rng(5))
for c in gc:
    p(f"  mean {c}: z={z2(gc[c], sc[c]):+.2f}")
p("  R/D exclusive:", bool(np.nanmax(gc["R2"] + gc["D2"]) <= 1))
p("== competing truth vs RB-MC ==")
for lab in plans:
    for cause, k in (("relapse", "rel"), ("death", "dea")):
        for h in (1, 2):
            t = tc[f"cif_regimen[{lab}, {cause} @ t={h}]"]; m, se = mc[lab][f"{k}{h}"]
            worst = max(worst, abs(t-m)/se)
            p(f"  cif[{lab}, {cause} @ t={h}] truth={t:.6f} mc={m:.6f} gap/se={(t-m)/se:+.2f}")
    for h in (1, 2):
        sm = tc[f"cif_regimen[{lab}, relapse @ t={h}]"] + tc[f"cif_regimen[{lab}, death @ t={h}]"]
        p(f"  sum of causes == survival risk [{lab} t={h}]: err={abs(sm - ts[f'risk_regimen[{lab} @ t={h}]']):.1e}")
for cause in ("relapse", "death"):
    for h in (1, 2):
        k = f"ate_regimen[always vs never, {cause} @ t={h}]"
        p(f"  {k} identity err={abs(tc[k]-(tc[f'cif_regimen[always, {cause} @ t={h}]']-tc[f'cif_regimen[never, {cause} @ t={h}]'])):.1e}")
p("== competing: plain path simulation (2e6) checks the RB formula ==")
for lab, (a1v, r) in (("always", plans["always"]), ("never", plans["never"])):
    ps = path_sim(a1v, r, 2_000_000, np.random.default_rng(7))
    for k, key in (("rel2", f"cif_regimen[{lab}, relapse @ t=2]"), ("dea2", f"cif_regimen[{lab}, death @ t=2]")):
        se = np.sqrt(ps[k]*(1-ps[k])/2e6)
        p(f"  path {key}: sim={ps[k]:.5f} truth={tc[key]:.5f} z={(ps[k]-tc[key])/se:+.2f}")
p("== competing IPW on generator data (relapse/death @ t=2) ==")
w1, w2, a1, c1 = gc["W1"], gc["W2"], gc["A1"], gc["C1"]
r1, d1, l2, a2, c2, r2, d2 = (np.nan_to_num(gc[k]) for k in ("R1", "D1", "L2", "A2", "C2", "R2", "D2"))
g1 = np.where(a1 == 1, expit(0.3*w1-0.4*w2), 1-expit(0.3*w1-0.4*w2)); k1 = expit(2.2+0.3*w1-0.3*a1)
for lab, (A1v, rule) in plans.items():
    a2v = float(rule(0))
    g2 = expit(0.5*l2+0.6*a1-0.2*w2); g2 = np.where(a2v == 1, g2, 1-g2); k2 = expit(2.4+0.2*l2)
    ar = (c1 == 1)*(r1 + d1 == 0)
    for cause, x1, x2 in (("relapse", r1, r2), ("death", d1, d2)):
        v = (a1 == A1v)*((c1 == 1)*x1 + ar*(a2 == a2v)*(c2 == 1)*x2/(g2*k2))/(g1*k1)
        t = tc[f"cif_regimen[{lab}, {cause} @ t=2]"]; se = v.std()/np.sqrt(n)
        p(f"  ipw cif[{lab}, {cause} @ t=2]={v.mean():.5f} z={(v.mean()-t)/se:+.2f}")

p("== competing_rule_truth vs RB-MC ==")
rules = [(1.0, lambda l: (np.asarray(l) > 0).astype(float), 0.0, "a1=1, l2>0"),
         (0.0, lambda l: (np.asarray(l) > 0).astype(float), 0.0, "a1=0, l2>0"),
         (1.0, lambda l: (np.asarray(l) <= 0.8).astype(float), 0.8, "a1=1, l2<=0.8"),
         (0.0, lambda l: (np.asarray(l) > -0.5).astype(float), -0.5, "a1=0, l2>-0.5")]
for a1v, rule, split, name in rules:
    res = rb(a1v, rule, 1_000_000, rng)
    for cause, k in (("relapse", "rel"), ("death", "dea")):
        for h in (1, 2):
            t = competing_rule_truth(a1v, rule, cause, h, split=split); m, se = res[f"{k}{h}"]
            worst = max(worst, abs(t-m)/se)
            p(f"  rule[{name}] {cause} t={h}: truth={t:.6f} mc={m:.6f} gap/se={(t-m)/se:+.2f}")
p("  docstring example 0.2523:", round(competing_rule_truth(1.0, lambda l: (l > 0).astype(float), "relapse", 2), 4))
p(f"WORST |gap|/se over truth keys: {worst:.2f}")
open(os.path.join(os.path.dirname(__file__), "out", "p41_long_survival_competing.txt"), "w").write("\n".join(out) + "\n")
