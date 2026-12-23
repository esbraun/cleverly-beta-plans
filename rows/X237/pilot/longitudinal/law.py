"""X237 Part B pilots: laws, fits and the runner.

End-of-study law on K nodes. W ~ N(0, I_p), L_t ~ N(0, I_q) for t >= 2 (independent innovations), S = sum(W)/sqrt(p),
V_t = sum(L_t)/sqrt(q). A_t ~ B(expit(conf * (S + V_t))), observed after node t with probability `keep`.
Y ~ B(expit(-.5 + index + .4 sum A_t)), index ~ N(0, 1) (S alone, or S and the V_t with equal shares).
The regression of node t is fitted on the m_t rows that follow the regimen and stay observed to t, with d_t = p + q (t-1) columns.
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import json, sys, time, warnings, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE, SDR, IPSI
Z, W_ = np.polynomial.hermite_e.hermegauss(80); W_ = W_ / W_.sum()
def risk(k, s): return float((W_ * expit(-.5 + Z + .4 * s)).sum())

def draw(c, rng):
    n, p, q, K = c["n"], c["p"], c.get("q", 0), c["K"]; conf = c.get("conf", 0.); keep = c.get("keep", 1.)
    cl = c.get("cluster", 0)
    W = rng.normal(size=(n, p))
    if cl: W = np.repeat(rng.normal(size=(n // cl, p)), cl, axis=0)
    S = W.sum(1) / np.sqrt(p); blocks = K - 1 if q else 0; share = 1 / np.sqrt(1 + blocks)
    f = {f"W{j}": W[:, j] for j in range(p)}; tv = [[]]; idx = share * S; tot = np.zeros(n); alive = np.ones(n, bool); A, C = [], []
    for t in range(1, K + 1):
        V = 0.
        if t > 1:
            if q:
                L = rng.normal(size=(n, q)); V = L.sum(1) / np.sqrt(q); idx = idx + share * V
                for j in range(q): f[f"L{t}_{j}"] = np.where(alive, L[:, j], np.nan)
                tv.append([f"L{t}_{j}" for j in range(q)])
            else: tv.append([])
        pr = expit(conf * (S + V)); a = rng.binomial(1, pr, n)
        if c.get("whole"): a = np.repeat(rng.binomial(1, pr[::cl]), cl)
        f[f"A{t}"] = np.where(alive, a, np.nan); tot = tot + a; A.append(f"A{t}")
        if keep < 1:
            alive = alive & (rng.random(n) < keep); f[f"C{t}"] = alive.astype(int); C.append(f"C{t}")
    if cl and c.get("frail", 1):
        u = np.repeat(rng.random(n // cl), cl); u2 = rng.random(n)
        y = np.where(rng.random(n) < c.get("icc", .2), u, u2) < expit(-.5 + idx + .4 * tot)
    else: y = rng.random(n) < expit(-.5 + idx + .4 * tot)
    f["Y"] = np.where(alive, y.astype(float), np.nan); 
    if cl: f["id"] = np.repeat(np.arange(n // cl), cl)
    return pd.DataFrame(f), dict(outcome="Y", treatment=A, baseline=[f"W{j}" for j in range(p)], time_varying=tv, **({"censoring": C} if C else {}), **({"id": "id"} if cl else {}))

def estimator(c, i):
    g = GLM() if c.get("mech") == "logit" else DummyClassifier(strategy="prior")
    kw = dict(outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=g, n_folds=c.get("folds", 1), simultaneous=False, random_state=i)
    K = c["K"]
    return {"ltmle": LTMLE, "sdr": SDR}[c.get("est", "ltmle")]({"always": (1,) * K, "never": (0,) * K}, reference="never", **kw)

def one(arg):
    c, i = arg; rng = np.random.default_rng([237, 20261223, zlib.crc32(c["name"].encode()), i]); r = dict(cell=c["name"], i=i)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            f, roles = draw(c, rng); K = c["K"]
            A = f[roles["treatment"]].to_numpy(); ok = f["Y"].notna().to_numpy()
            r["m"] = [int((ok & (A == a).all(1)).sum()) for a in (1, 0)]
            res = estimator(c, i).fit(f, **roles)
            for key, name, t in (("lev", "always", risk(K, K)), ("ate", "ate", risk(K, K) - risk(K, 0))):
                e = [v for k, v in res.estimates.items() if (k == "ey_regimen[always]" if key == "lev" else k.startswith("ate"))][0]
                r[key] = [e.psi - t, e.std_error, *[b - t for b in e.ci]]; r["lab"] = e.support.label; r["row"] = e.support.row
        except Exception as x: r["fail"] = f"{type(x).__name__}: {x}"[:300]
    return r

def summary(c, rows, t0):
    ok = [r for r in rows if "fail" not in r]; bad = [r for r in rows if "fail" in r]
    d = c["p"] + c.get("q", 0) * (c["K"] - 1); m = np.mean([min(r["m"]) for r in rows]); out = f"{c['name']:<34} d={d:<4} m_K={m:7.0f} d/m={d / m:.3f}"
    for key in ("lev", "ate"):
        if not ok: break
        a = np.array([r[key] for r in ok], float); sd = a[:, 0].std(ddof=1); cov = np.mean((a[:, 2] <= 0) & (a[:, 3] >= 0))
        out += f" | {key} cover={cov:.3f} SE/SD={np.sqrt(np.mean(a[:, 1] ** 2)) / sd:.3f} bias/SD={a[:, 0].mean() / sd:+.2f}"
    return out + f" | R={len(ok)} fail={len(bad)} row={ok[0]['row'] if ok else bad[0]['fail']} {time.time() - t0:.0f}s"

def run(cells, reps, out, workers=4):
    """All cells at once over one pool; prints each cell's line when done."""
    with ProcessPoolExecutor(workers) as ex:
        futs = [(c, ex.map(one, [(c, i) for i in range(c.get("R", reps))], chunksize=10)) for c in cells]
        t0 = time.time()
        with open(out, "a") as fh:
            for c, it in futs:
                rows = list(it); s = summary(c, rows, t0); print(s, flush=True); fh.write(s + "\n"); fh.flush()
