"""Decompose U_n's excess over the conditional frozen variance: naive (Q, g held fixed) frozen variance
vs U_n vs the MC frozen SD (frozen_plan.jsonl), and an attribute-residualized U (Abadie et al. Lemma 3)."""
import os
import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from engine import *
from sklearn.preprocessing import PolynomialFeatures
mc = {json.loads(l)["seed"]: json.loads(l) for l in open("frozen_plan.jsonl")}
n = 1000; lo = bound(n); slope = 0.5
for s in sorted(mc)[:12]:
    real = L.draw_law("L2", n, s, slope=slope)
    X = real[COLS].to_numpy(float); A = real["A"].to_numpy(int); Y = real["Y"].to_numpy(float)
    w, b = X[:, :4], X[:, 4:]
    mu = np.column_stack([L.outcome_mean("L2", 0.0, w, b, slope=slope), L.outcome_mean("L2", 1.0, w, b, slope=slope)])
    e = np.clip(crossfit_e(X, A, s), lo, 1 - lo)
    q, p0, p1 = reference_fits(X, A, Y, e, s)
    m = unit_means("plan", A, Y, ref=(p0, p1))
    g = fit_g("main", X, e, lo)
    out = [s]
    for kind in ("main", "basis"):
        Q = target(fit_Q(kind, X, e, m), g, e, m)
        r = readings(Q, g, e, m)["ate"]; s_ = r["s"]
        ratio, up = (p0 / p1, (p1 - p0) / (1 - p0)) if p1 >= p0 else (None, None)
        d1 = np.where(A == 1, 1.0, 1 - up); d0 = np.where(A == 1, ratio, 1.0)   # dm_a/dY
        db = (e - g) * (d1 / g + d0 / (1 - g)); dtau = d1 - d0
        sig2 = np.where(A == 1, mu[:, 1] * (1 - mu[:, 1]), mu[:, 0] * (1 - mu[:, 0]))
        naive = np.sqrt(np.sum((db + dtau) ** 2 * sig2) / n ** 2) / s_
        # attribute-residualized U
        bb = (e - g) * ((m[:, 1] - Q[:, 1]) / g + (m[:, 0] - Q[:, 0]) / (1 - g)) + (m[:, 1] - m[:, 0])
        Z = PolynomialFeatures(2).fit_transform(np.column_stack([X, e, g]))
        coef, *_ = np.linalg.lstsq(Z, bb, rcond=None)
        res = bb - Z @ coef
        UZ = np.sqrt(np.sum(res ** 2) / n ** 2) / s_
        p = "P-mis" if kind == "main" else "P-qg"
        out += [p, round(np.sqrt(r["U"]), 3), round(naive, 3), round(UZ, 3), round(mc[s][p]["sd"], 3)]
    print(out, flush=True)
