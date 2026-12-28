"""Forecast, traced peak and a digest of every reported number for one fit.

Usage: PYTHONPATH=<tree>/src python probe.py '{"n":2000,...}' [trace|fit|plan|time]
Run it once on the base tree and once on the changed tree, then compare.
"""
import dataclasses, hashlib, json, resource, sys, time, tracemalloc, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ReplicateDesign
from cleverly.bases import Additive, Linear, Modifiers, interactions
from cleverly.data import CausalData
from cleverly.effect_modification import EffectModification
from cleverly.estimators import TMLE, _memory

warnings.simplefilter("ignore")

def build(c):
    n, W, m = c["n"], c.get("W", 5), c.get("m", 2)
    rng = np.random.default_rng(c.get("seed", 0))
    cols = [f"x{i}" for i in range(W)]
    f = pd.DataFrame(rng.uniform(-1, 1, (n, W)), columns=cols)
    f["A"] = rng.integers(c.get("arms", 2), size=n)
    mean = 0.4 + 0.1 * (f.A == 1) + 0.1 * f.x0
    f["Y"] = rng.binomial(1, mean) if c.get("binary", True) else mean + rng.normal(size=n)
    kw = {}
    sizes = c.get("clusters")
    if sizes:                       # an int, or a list of [count, size]
        if isinstance(sizes, int):
            f["g"] = np.arange(n) // sizes
        else:
            f["g"] = np.repeat(np.arange(sum(a for a, _ in sizes)), np.concatenate([[s] * a for a, s in sizes]))
        kw["id"] = "g"
    if c.get("weights"):
        f["w"] = rng.uniform(0.5, 2, n); kw["weights"] = "w"
    if c.get("jk"):
        J = c["jk"]; f["w"] = 1.0; names = tuple(f"jk{i}" for i in range(J))
        f[list(names)] = (np.arange(n)[:, None] % J != np.arange(J)) * J / (J - 1)
        kw.update(weights="w", replicates=ReplicateDesign(columns=names, type="JK1"))
    if c.get("strata"):
        f["S"] = np.arange(n) % c["strata"]; cols = cols + ["S"]; kw["strata"] = ["S"]
    if c.get("levels"):
        f["Z"] = rng.binomial(1, 0.5, n); kw["intermediate"] = "Z"
    if c.get("missing"):
        f.loc[rng.uniform(size=n) < 0.1, "Y"] = np.nan
    data = CausalData.from_frame(f, outcome="Y", treatment="A", covariates=cols, **kw)
    names = cols[:m]
    basis = Linear(names)
    if c.get("pairs"):
        basis = interactions(Additive(*(Linear([v]) for v in names)), order=2)
    spec = EffectModification(basis, Modifiers(names, domains=dict.fromkeys(names, (-1.0, 1.0))),
                              c.get("scale", "difference"), treatment=1, reference=0)
    opts = dict(n_folds=c.get("folds", 5), n_jobs=c.get("jobs", 1), random_state=0)
    opts.update(c.get("opts", {}))
    if c.get("levels"): opts["intermediate_learner"] = LogisticRegression()
    if c.get("missing"): opts["missing_learner"] = LogisticRegression()
    out = LogisticRegression() if c.get("binary", True) else LinearRegression()
    return TMLE(effect_modification=spec, outcome_learner=out, treatment_learner=LogisticRegression(), **opts), data

def digest(result):
    h, rows = hashlib.sha256(), 0
    def put(v):
        h.update(repr(v).encode())
    for lev, fit in result.items():
        put(lev)
        for k, e in sorted(fit.estimates.items()):
            rows += 1
            put((k, float(e.psi).hex(), float(e.std_error or 0).hex(), str(e.ci), str(getattr(e, "p_value", None)), e.inference, e.support))
            h.update(np.asarray(e.influence_curve).tobytes())
        if fit.simultaneous is not None:
            put((float(fit.simultaneous.critical_value).hex(), sorted((k, str(v)) for k, v in fit.simultaneous.bands.items())))
        put(sorted(map(str, getattr(fit, "notes", ()) or ())))
    boot = result[next(iter(result))].bootstrap
    if boot is not None:
        for k in sorted(boot.draws): h.update(k.encode() + np.asarray(boot.draws[k]).tobytes() + np.asarray(boot.std_errors.get(k, ())).tobytes())
    return h.hexdigest()[:16], rows

if __name__ == "__main__":
    c, mode = json.loads(sys.argv[1]), sys.argv[2]
    est, data = build(c)
    seen, orig = [], _memory.predict
    def rec(x):
        p = orig(x); seen.append(p); return p
    _memory.predict = rec
    from threadpoolctl import threadpool_limits
    r = {}
    with threadpool_limits(1):
        if mode == "plan":
            est._planned_fits(data)
        elif mode == "time":
            f = est._repeat_draws(data, est._resolved_estimands(data) if hasattr(est, "_resolved_estimands") else ("cate",), force_treatment=True)
            tracemalloc.start(); est._point_memory_prediction(data, ("cate",), f); r["fpeak"] = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
            t = time.perf_counter(); est._point_memory_prediction(data, ("cate",), f); r["fsec"] = round(time.perf_counter() - t, 4)
        elif mode == "fit":
            t = time.perf_counter(); res = est.fit(data); r["sec"] = round(time.perf_counter() - t, 2)
            r["digest"], r["rows"] = digest(res)
        elif mode == "rss":
            wc = dict(c, n=200, clusters=None, W=5, m=1, pairs=False, strata=0, jk=0, opts={}); e2, d2 = build(wc); e2.fit(d2)
            open("/proc/self/clear_refs", "w").write("5")
            get = lambda k: int([l for l in open("/proc/self/status") if l.startswith(k)][0].split()[1]) * 1024
            a = get("VmRSS"); seen.clear(); est.fit(data); r["rss"] = get("VmHWM") - a
        else:
            wc = dict(c, n=min(c["n"], 400), clusters=None, W=5, m=1, pairs=False, strata=0, jk=0, opts={}); e2, d2 = build(wc); e2.fit(d2); seen.clear()
            tracemalloc.start(); a = tracemalloc.get_traced_memory()[0]; est.fit(data)
            r["peak"] = tracemalloc.get_traced_memory()[1] - a; tracemalloc.stop()
    p = seen[-1]
    r["pred"] = p.predicted
    r["phase"] = max(("nuisance", "band", "bootstrap", "projection", "validation"), key=lambda k: getattr(p, k, 0))
    print(json.dumps(r))
