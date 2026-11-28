"""Finite-difference check of plan-n2 rev 2 section 2.2: the fold-norm curve c_i with the
pooled stratum share term, under the fold-evaluated (omega = 1/V) and stacked
(omega = W_v / W) reports. Compares c_i / (n w_i) with dT/dw_i."""
import numpy as np
rng = np.random.default_rng(1); n = 60; V = 3
fold = np.repeat(np.arange(V), n // V); S = (rng.random(n) < 0.35).astype(float)
phi = 1 + rng.random(n) * 3 * (1 + fold)   # fold scores differ (the fold rules differ)
w0 = 0.5 + rng.random(n)                    # weighted rows, as exact_frame()

def parts(w, stacked, strat):
    W = w.sum(); p = (w * S).sum() / W if strat else 1.0; x = S * phi if strat else phi
    for v in range(V):
        m = fold == v; Wv = w[m].sum(); F = (w[m] * x[m]).sum() / Wv
        yield m, W, Wv, F, (Wv / W if stacked else 1 / V), p, x

def nubar(w, stacked, strat):
    return sum(om * np.sqrt(F) / p for m, W, Wv, F, om, p, x in parts(w, stacked, strat))

def plan_curve(w, stacked, strat, share=True):
    c = np.zeros(n); nb = nubar(w, stacked, strat)
    for m, W, Wv, F, om, p, x in parts(w, stacked, strat):
        c[m] = om * n * w[m] / Wv * (x[m] - F) / (2 * np.sqrt(F)) / p
    if strat and share:
        c += -nb * n * w * (S - p) / W / p
    return c

def grad(w, stacked, strat, h=1e-7):
    b = nubar(w, stacked, strat); g = np.zeros(n)
    for i in range(n):
        e = w.copy(); e[i] += h; g[i] = (nubar(e, stacked, strat) - b) / h
    return g

for stacked in (False, True):
    for strat in (False, True):
        d = np.abs(plan_curve(w0, stacked, strat) / (n * w0) - grad(w0, stacked, strat)).max()
        print(f"stacked={stacked} strata={strat} max|plan - FD| {d:.2e}")
d = np.abs(plan_curve(w0, False, True, share=False) / (n * w0) - grad(w0, False, True)).max()
print(f"fold-evaluated, strata, share term dropped (mutation) {d:.2e}")
nb = nubar(w0, True, False); extra = np.zeros(n)
for m, W, Wv, F, om, p, x in parts(w0, True, False):
    extra[m] = n * w0[m] / W * (np.sqrt(F) - nb)
d = np.abs((plan_curve(w0, True, False) + extra) / (n * w0) - grad(w0, True, False)).max()
print(f"stacked plus n w_i/W (nu_v - nubar) {d:.2e}")
