"""Real-law population-limit bias of P-mis (and P-qg) on L2, in SD units at n, by slope."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from engine import *

N = 200_000
real = L.draw_law("L2", N, 99, slope=0.5)
X = real[COLS].to_numpy(float); A = real["A"].to_numpy(float)
w, b = X[:, :4], X[:, 4:]
g0 = L.propensity(w, b)
for slope in [float(x) for x in sys.argv[1].split(",")]:
    mu = np.column_stack([L.outcome_mean("L2", 0.0, w, b, slope=slope), L.outcome_mean("L2", 1.0, w, b, slope=slope)])
    rng = np.random.default_rng(5)
    Y = (rng.random(N) < np.where(A == 1, mu[:, 1], mu[:, 0])).astype(float)
    psi = L.truth("L2", slope=slope)
    for nn in (1000, 4000):
        lo = bound(nn); scale = N / nn
        g = np.clip(LogisticRegression(C=scale, max_iter=3000).fit(X, A).predict_proba(X)[:, 1], lo, 1 - lo)
        F1 = np.column_stack([np.ones(N), X]); F0 = np.column_stack([np.zeros(N), X])
        mq = LogisticRegression(C=scale, max_iter=3000).fit(np.column_stack([A, X]), Y)
        Q = np.column_stack([mq.predict_proba(F0)[:, 1], mq.predict_proba(F1)[:, 1]])
        Qs = target(Q, g, g0, mu)   # population fluctuation uses e = g0, m = mu
        out = {}
        for name, (c1, c0) in {"ate": (1, -1), "arm1": (1, 0), "arm0": (0, 1)}.items():
            D = c1 * (A / g * (Y - Qs[:, 1]) + Qs[:, 1]) + c0 * ((1 - A) / (1 - g) * (Y - Qs[:, 0]) + Qs[:, 0])
            sd = np.sqrt(D.var() / nn)
            bias = c1 * (Qs[:, 1] - mu[:, 1]).mean() + c0 * (Qs[:, 0] - mu[:, 0]).mean()
            plug = c1 * (Q[:, 1] - mu[:, 1]).mean() + c0 * (Q[:, 0] - mu[:, 0]).mean()
            out[name] = (round(bias / sd, 3), round(plug / sd, 3))
        p1, p0 = mu[:, 1].mean(), mu[:, 0].mean()
        D = (A / g * (Y - Qs[:, 1]) + Qs[:, 1]) / p1 - ((1 - A) / (1 - g) * (Y - Qs[:, 0]) + Qs[:, 0]) / p0
        out["logrr"] = round((np.log(Qs[:, 1].mean() / Qs[:, 0].mean()) - np.log(p1 / p0)) / np.sqrt(D.var() / nn), 3)
        print("slope", slope, "n", nn, "psi", round(psi, 4), "prev", round(np.mean(np.where(A==1,mu[:,1],mu[:,0])), 3), "P-mis (TMLE bias SD, plug-in SD):", out, flush=True)
