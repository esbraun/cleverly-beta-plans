"""Reviewer's own inputs: does the witness of plan rev 3 separate shortened standard errors?

own.py CASE N  -> one line per seed set: alert against SE(bound)/SE(no bound), per estimate."""
import sys, warnings, json
import numpy as np, pandas as pd
from unittest.mock import patch
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE, LongitudinalData
import cleverly
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]/"probes"))
from final3 import witness

def fit(est, data):
    seen = []; ref = LTMLE.refit
    def trace(self, *a, **k):
        x = ref(self, *a, **k); seen.append(x); return x
    with warnings.catch_warnings(record=True) as ws, patch.object(LTMLE, "refit", trace):
        warnings.simplefilter("always"); x = est.fit(data)
    return x, seen, ws

def make(case, s):
    r = np.random.default_rng(770000 + s)
    J, m = (6, 16) if case == "six" else (10, 24)
    n = J * m; g = np.arange(n) // m
    w = r.normal(size=n); u = r.normal(size=J)[g]
    kw = dict(regimens={"zero": [0], "one": [1]}, n_folds=1, random_state=0,
              treatment_learner=LogisticRegression(), outcome_learner=LogisticRegression() if case.startswith("haz") else LinearRegression(),
              cluster_variance="jackknife")
    d = pd.DataFrame(dict(g=g, w=w)); spec = dict(baseline=["w"], id="g", outcome="y", treatment=["a"])
    e = lambda p: r.random(n) < p
    a = e(1/(1+np.exp(-.4*w))).astype(int)
    if case in ("single", "six", "weights", "both", "loose"):
        p = np.clip(np.where(a, .09, .09 if case == "both" else .3) * np.exp(.3*w + .3*u), 0, .9)
        d["a"] = a; d["y"] = e(p).astype(int); nb = {1: (.001 if case == "loose" else .05, 1.)}
        if case == "weights":
            d["v"] = np.where(g == 0, 0., r.gamma(1.5, 1/1.5, n)); spec["weights"] = "v"
    elif case == "units":      # continuous outcome in dollars, bound from above
        d["a"] = a; d["y"] = 1000 * np.clip(r.beta(4, .5, n) + .05*u, 0, 1)
        nb = {1: (0., 905.)}; kw.update(outcome_learner=LinearRegression(), q_bounds=(0., 1000.))
    elif case in ("twonode1", "twonode2"):
        l = .5*w + .5*a + r.normal(size=n); b = e(1/(1+np.exp(-.4*l))).astype(int)
        d["a1"] = a; d["l"] = l; d["a2"] = b
        d["y"] = e(np.clip(.08*np.exp(.3*l + .3*u) + .15*(1-a), 0, .9)).astype(int)
        spec = dict(baseline=["w"], treatment=["a1", "a2"], time_varying=[[], ["l"]], outcome="y", id="g")
        kw["regimens"] = {"zero": [0, 0], "one": [1, 1]}; nb = {int(case[-1]): (.06, 1.)}
        kw["pseudo_learner"] = LinearRegression()
    elif case in ("surv", "haz", "hazloose", "hazdef"):
        h = np.clip(np.where(a, .05, .12) * np.exp(.3*w + .3*u), 0, .9)
        T = [e(h) for _ in range(3)]; y = np.maximum.accumulate(np.array(T), axis=0).astype(int)
        for k in range(3): d[f"y{k+1}"] = y[k]
        d["a"] = a; spec.update(outcome=["y1", "y2", "y3"], treatment="a")
        kw.update(horizons=[1, 2, 3]); lo = {"surv": .04, "haz": .035}.get(case, .001)
        nb = {t: (lo, 1.) for t in (1, 2, 3)}
        if case.startswith("haz"): kw["survival_model"] = "hazard"
        else: kw["pseudo_learner"] = LinearRegression()
    return kw, nb, LongitudinalData.from_frame(d, **spec)

case, N = sys.argv[1], int(sys.argv[2])
rows = []; errs = {}; codes = {}
for s in range(N):
    try:
        kw, nb, data = make(case, s)
        x, refs, ws = fit(LTMLE(node_bounds=nb, **kw), data)
        z, _, _ = fit(LTMLE(**kw), data)
    except Exception as err:
        k = f"{type(err).__name__}: {str(err)[:150]}"; errs[k] = errs.get(k, 0) + 1; continue
    hits = sum(witness(q) is not None for q in refs)
    for q in refs:
        if witness(q) is None: continue
        for f in q.fits.values():
            for c in ([f.hazard.failure] if f.hazard else [t.fluctuation.failure for t in f.steps if t.fluctuation and not t.fluctuation.converged]):
                codes[str(c)] = codes.get(str(c), 0) + 1
    for k, v in x.estimates.items():
        o = z.estimates[k]
        if v.supplies_inference and o.supplies_inference and o.std_error > 0:
            rows.append((s, k, hits, bool(x.converged), len(ws), v.std_error / o.std_error))
print(cleverly.__file__.split("/src")[0], case, "fits", N, "errors", errs)
for name, sel in [("alert, full fit converged", lambda r: r[2] and r[3]), ("alert, full fit open", lambda r: r[2] and not r[3]),
                  ("silent", lambda r: not r[2])]:
    q = np.array([r[5] for r in rows if sel(r)]); fitsn = len({r[0] for r in rows if sel(r)})
    if len(q): print(f"  {name}: fits {fitsn}, intervals {len(q)}, ratio min {q.min():.3f} median {np.median(q):.3f} max {q.max():.3f}, below .95: {(q<.95).sum()}, below .9: {(q<.9).sum()}, no other warning: {len({r[0] for r in rows if sel(r) and not r[4]})}")
print("  codes of matched refits", codes)
