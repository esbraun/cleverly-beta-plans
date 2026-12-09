"""p42: make_longitudinal_repeated / repeated_truth.

Independent route: own path simulator of the structural law under each plan (Bernoulli draws,
4e6 units per plan), plus an exact enumeration over all 3*2^8 paths written independently
(product of node probabilities, not the module's forward recursion), plus IPW on the
generator's own data with the known mechanisms.
"""
import os, itertools
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from cleverly.datasets import make_longitudinal_repeated, REPEATED_RULE_LABEL

def expit(x): return 1/(1+np.exp(-x))
def pL(w, a, y, l1): return expit(-0.4 + 0.3*w - 2.0*a + 1.4*y + 0.9*l1)
def pA1(w): return expit(0.2 + 0.2*w)
def pA(w, l, y, a, y2): return expit(-1.2 + 0.2*w + 0.5*l - 0.2*y + 0.7*a + 1.6*y2)
def pC1(w, a): return expit(2.4 + 0.2*w - 0.3*a)
def pC(l, y, a, y2): return expit(3.6 + 0.3*l - 0.2*y + 0.3*a - 1.4*y2)
def pY(w, a, l, y, y2, l1): return expit(-1.6 + 0.3*w - 0.7*a + 0.4*l + 0.3*y - 1.1*a*y + 1.8*y2 + 0.2*l1)

def arm(plan, t, yprev):
    if plan == "never": return 0*yprev
    if plan == "always": return 0*yprev + 1
    return 0*yprev + 1 if t == 1 else yprev

out = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
def z2(x, y):
    x = x[~np.isnan(x)]; y = y[~np.isnan(y)]
    return (x.mean()-y.mean())/np.sqrt(x.var()/x.size + y.var()/y.size)

def sim(n, rng, plan=None):
    w = rng.integers(0, 3, n).astype(float)
    d = {"W": w}; alive = np.ones(n, bool)
    yp = np.zeros(n); yp2 = np.zeros(n); ap = np.zeros(n); lp = np.zeros(n); ys = []
    for t in (1, 2, 3):
        l = np.zeros(n) if t == 1 else (rng.random(n) < pL(w, ap, yp, lp)).astype(float)
        if plan is None:
            pa = pA1(w) if t == 1 else pA(w, l, yp, ap, yp2)
            a = (rng.random(n) < pa).astype(float)
            pc = pC1(w, a) if t == 1 else pC(l, yp, a, yp2)
            c = (rng.random(n) < pc).astype(float)
        else:
            a = arm(plan, t, yp).astype(float); c = np.ones(n)
        y = (rng.random(n) < pY(w, a, l, yp, yp2, lp)).astype(float)
        obs = alive & (c == 1)
        if t > 1: d[f"L{t}"] = np.where(alive, l, np.nan)
        d[f"A{t}"] = np.where(alive, a, np.nan); d[f"C{t}"] = np.where(alive, c, np.nan)
        d[f"Y{t}"] = np.where(obs, y, np.nan)
        alive = obs; yp2, yp, ap, lp = yp, y, a, l; ys.append(y)
    return d, ys

def enumerate_truth(plan, h):
    tot = 0.0
    for w in (0.0, 1.0, 2.0):
        for L2, L3, Y1, Y2, Y3 in itertools.product((0, 1), repeat=5):
            pr = 1/3
            a1 = arm(plan, 1, Y1*0.0)
            pr *= pY(w, a1, 0, 0, 0, 0) if Y1 else 1 - pY(w, a1, 0, 0, 0, 0)
            if h == 1:
                tot += pr*Y1 if (L2 == 0 and L3 == 0 and Y2 == 0 and Y3 == 0) else 0.0; continue
            q = pL(w, a1, Y1, 0); pr *= q if L2 else 1 - q
            a2 = arm(plan, 2, float(Y1))
            q = pY(w, a2, L2, Y1, 0, 0); pr *= q if Y2 else 1 - q
            if h == 2:
                tot += pr*Y2 if (L3 == 0 and Y3 == 0) else 0.0; continue
            q = pL(w, a2, Y2, L2); pr *= q if L3 else 1 - q
            a3 = arm(plan, 3, float(Y2))
            q = pY(w, a3, L3, Y2, Y1, L2); pr *= q if Y3 else 1 - q
            tot += pr*Y3
    return tot

n = 1_000_000
f, truth = make_longitudinal_repeated(n=n, seed=1)
g = {c: f[c].to_numpy(dtype=float) for c in f.columns}
s, _ = sim(n, np.random.default_rng(2))
p("== law check ==")
p("  columns:", list(f.columns))
for c in g:
    p(f"  mean {c}: z={z2(g[c], s[c]):+.2f}")
for c, cond in (("Y3", "Y2"), ("A3", "Y1"), ("L3", "A2"), ("C3", "Y1")):
    for v in (0.0, 1.0):
        p(f"  E[{c}|{cond}={v}]: z={z2(np.where(g[cond]==v, g[c], np.nan), np.where(s[cond]==v, s[c], np.nan)):+.2f}")
p("  min P(Y_t=0|Y_{t-1}=1) over cells (doc says >=0.15):",
  round(min(1-pY(w, a, l, 1, y2, l1) for w in (0, 1, 2) for a in (0, 1) for l in (0, 1) for y2 in (0, 1) for l1 in (0, 1)), 4))

p("== truth: path simulation (4e6 per plan) and independent enumeration ==")
worst = 0
plans = ("never", "always", REPEATED_RULE_LABEL)
for i, plan in enumerate(plans):
    _, ys = sim(4_000_000, np.random.default_rng(10+i), plan)
    for h in (1, 2, 3):
        t = truth[f"ey_regimen[{plan} @ t={h}]"]; m = ys[h-1].mean(); se = np.sqrt(m*(1-m)/ys[h-1].size)
        e = enumerate_truth(plan, h); worst = max(worst, abs(t-m)/se)
        p(f"  ey[{plan} @ t={h}] truth={t:.8f} sim={m:.6f} gap/se={(t-m)/se:+.2f} enum={e:.8f} |truth-enum|={abs(t-e):.1e}")
for plan in plans[1:]:
    for h in (1, 2, 3):
        k = f"ate_regimen[{plan} vs never @ t={h}]"
        p(f"  {k} identity err={abs(truth[k]-(truth[f'ey_regimen[{plan} @ t={h}]']-truth[f'ey_regimen[never @ t={h}]'])):.1e}")
p("  keys:", len(truth))

p("== IPW on generator data ==")
w = g["W"]
def nz(k): return np.nan_to_num(g[k])
A = {t: nz(f"A{t}") for t in (1, 2, 3)}; C = {t: nz(f"C{t}") for t in (1, 2, 3)}
Y = {t: nz(f"Y{t}") for t in (1, 2, 3)}; Lc = {1: np.zeros(n), 2: nz("L2"), 3: nz("L3")}
Y[0] = np.zeros(n); Y[-1] = np.zeros(n); A[0] = np.zeros(n)
for plan in plans:
    ratio = np.ones(n); ok = np.ones(n, bool)
    for t in (1, 2, 3):
        d = arm(plan, t, Y[t-1])
        pa = pA1(w) if t == 1 else pA(w, Lc[t], Y[t-1], A[t-1], Y[t-2])
        pc = pC1(w, A[t]) if t == 1 else pC(Lc[t], Y[t-1], A[t], Y[t-2])
        ok &= (A[t] == d) & (C[t] == 1)
        ratio = ratio*np.where(d == 1, pa, 1-pa)*pc
        v = ok*Y[t]/ratio
        tt = truth[f"ey_regimen[{plan} @ t={t}]"]; se = v.std()/np.sqrt(n)
        p(f"  ipw ey[{plan} @ t={t}]={v.mean():.5f} z={(v.mean()-tt)/se:+.2f}")
p(f"WORST |gap|/se: {worst:.2f}")
open(os.path.join(os.path.dirname(__file__), "out", "p42_repeated.txt"), "w").write("\n".join(out) + "\n")
