"""Conditional frozen variance: redraw the real outcomes Y ~ Bern(mu_A(W)) given (W, A), keep e and the
reference arm means fixed, and recompute each pipeline's limit reading. Its SD over redraws is the
reading's frozen SD given the design; compare with sqrt(U_n)."""
import os
import sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from engine import *

def main(slope, n, seeds, K, imp, out):
    lo = bound(n)
    with open(out, "a") as fh:
        for s in seeds:
            t0 = time.time()
            real = L.draw_law("L2", n, s, slope=slope)
            X = real[COLS].to_numpy(float); A = real["A"].to_numpy(int); Y0 = real["Y"].to_numpy(float)
            w, b = X[:, :4], X[:, 4:]
            g0 = L.propensity(w, b)
            mu = np.column_stack([L.outcome_mean("L2", 0.0, w, b, slope=slope), L.outcome_mean("L2", 1.0, w, b, slope=slope)])
            e = np.clip(crossfit_e(X, A, s), lo, 1 - lo)
            q, p0, p1 = reference_fits(X, A, Y0, e, s)
            cpl = mu
            M = surface(imp, mu, g0, ref=(p0, p1), cpl=cpl)
            g_main = fit_g("main", X, e, lo)
            rng = np.random.default_rng([s, 4242])
            reads = {"P-mis": [], "P-qg": []}; Us = {"P-mis": [], "P-qg": []}
            for k in range(K + 1):
                Y = Y0 if k == 0 else (rng.random(n) < np.where(A == 1, mu[:, 1], mu[:, 0])).astype(float)
                m = unit_means(imp, A, Y, ref=(p0, p1), cpl=cpl)
                for p, kind in (("P-mis", "main"), ("P-qg", "basis")):
                    Q = fit_Q(kind, X, e, m)
                    Qs = target(Q, g_main, e, m)
                    r = readings(Qs, g_main, e, m)["ate"]
                    reads[p].append(r["bias"]); Us[p].append(r["U"])
            rec = dict(seed=s, imp=imp, n=n, slope=slope, K=K,
                       **{p: dict(obs=reads[p][0], mean=float(np.mean(reads[p][1:])), sd=float(np.std(reads[p][1:], ddof=1)),
                                  sqrtU=float(np.sqrt(np.mean(Us[p][1:]))), sqrtU_obs=float(np.sqrt(Us[p][0]))) for p in reads})
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            print(s, imp, {p: (round(rec[p]["mean"], 2), round(rec[p]["sd"], 3), round(rec[p]["sqrtU"], 3)) for p in reads}, round(time.time() - t0, 1), flush=True)

if __name__ == "__main__":
    a, bb = sys.argv[3].split("-")
    main(float(sys.argv[1]), int(sys.argv[2]), range(int(a), int(bb) + 1), int(sys.argv[4]), sys.argv[5], sys.argv[6])
