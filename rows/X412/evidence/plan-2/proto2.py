"""Prototype of check_interval() for plan rev 2: yes/no outcomes, TMLE, one visit, independent rows.
Changes against proto.py: every set of least likely people is a candidate, each compared arm has its own group and both move together,
predictions are averaged over people with the same covariates, and each draw is made from the fit's own stored data object, declaration included.
Usage: python proto2.py LAW DATASETS DRAWS [CORES]   (0 draws: true coverage only)"""
import sys, warnings, time, numpy as np, pandas as pd
from dataclasses import replace
from multiprocessing import Pool
from scipy.stats import beta
warnings.filterwarnings("ignore")
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
import proto
TARGET = {"ey1": ("mean",1,None), "ey0": ("mean",0,None), "ate": ("diff",1,0), "att": ("att",1,0), "rr": ("rr",1,0), "or": ("or",1,0), "ate[1.0 vs 0.0]": ("diff",1,0)}

def truth(t, q, g):
    kind, v, r = t; w = g[:, v] if kind == "att" else np.ones(len(q)); m = lambda a: float(w@q[:, a]/w.sum())
    if kind == "mean": return m(v)
    if kind in ("diff", "att"): return m(v)-m(r)
    if kind == "rr": return m(v)/m(r) if m(r) > 0 and m(v) > 0 else None
    return m(v)*(1-m(r))/(m(r)*(1-m(v))) if 0 < m(v) < 1 and 0 < m(r) < 1 else None

def group(p, m, w, took, y):
    "The set of people least likely to get the arm whose outcome matters most and shows least."
    o = np.argsort(p, kind="stable"); s = p[o]; end = np.r_[np.flatnonzero(s[1:] != s[:-1]), len(s)-1]; c = lambda v: np.cumsum(v[o])[end]
    e, k, j = c(p), c(took.astype(float)), c(took*y); size = end+1.
    now = np.where(e > 0, c(p*m)/np.where(e > 0, e, 1), c(m)/size)
    L = np.where(j > 0, beta.ppf(.025, np.maximum(j, 1), k-j+1), 0.); U = np.where(j < k, beta.ppf(.975, j+1, np.maximum(k-j, 1)), 1.)
    up = np.where(now < 1, np.clip((U-now)/np.where(now < 1, 1-now, 1), 0, 1), 0); down = np.where(now > 0, np.clip((now-L)/np.where(now > 0, now, 1), 0, 1), 0)
    move = np.maximum(up*c(w*(1-m)), down*c(w*m))/w.sum(); score = move/np.sqrt(1+np.minimum(c(p*m), c(p*(1-m))))
    b = int(np.argmax(score)); return dict(rows=o[:end[b]+1], up=up[b], down=down[b], L=L[b], U=U[b], now=now[b], expected=e[b], followers=int(k[b]), events=int(j[b]), move=move[b])

def halfway(lam): return lam/2      # half the distance to the limit is half the pull
def moved(q, a, G, lam, end): out = q.copy(); out[G["rows"], a] += lam*(end-q[G["rows"], a]); return out

def population(f):
    d = f.data; nu = f.nuisance; g = np.asarray(nu.propensity.values, float); q = np.column_stack([nu.outcome.arms[a] for a in nu.propensity.arms])
    sc = nu.scaler; q = sc.lower+q*(sc.upper-sc.lower); key = np.asarray(d.covariates, float)
    if d.known_treatment is not None: key = np.column_stack([key, g])
    _, cell = np.unique(key, axis=0, return_inverse=True); cell = cell.ravel(); n = np.bincount(cell)
    avg = lambda M: np.column_stack([(np.bincount(cell, M[:, j])/n)[cell] for j in range(M.shape[1])])
    return avg(g) if d.known_treatment is None else g, avg(q)

def rows_of(t, g, q, A, Y):
    kind, v, r = t; w = g[:, v] if kind == "att" else np.ones(len(q)); arms = [v] if r is None else [v, r]
    G = {a: group(g[:, a], q[:, a], w, A == a, Y) for a in arms}; out = {}
    for name, h, sign in (("low",1.,-1),("low half",.5,-1),("fitted",0.,0),("high half",.5,1),("high",1.,1)):
        x = q
        for a in arms:
            s = sign if a == v else -sign
            if s: x = moved(x, a, G[a], h*(G[a]["up"] if s > 0 else G[a]["down"]), 1. if s > 0 else 0.)
        if name != "fitted" and np.array_equal(x, q): continue
        out[name] = (x, truth(t, x, g))
    return out, G

def draw(f, g, x, rng):
    d = f.data; n = len(x); z = rng.integers(0, n, n); u = rng.random(n); y = rng.random(n)
    c = np.cumsum(g[z][:, ::-1], axis=1); k = g.shape[1]; a = k-1-np.minimum((u[:, None] >= c).sum(1), k-1)
    s = d.subset(z); s = replace(s.with_treatment(a.astype(float)), known_treatment=s.known_treatment)
    return s.with_outcome((y < x[z, a]).astype(float), family="binomial")

def check(f, name, draws, seed):
    A = np.asarray(f.data.treatment).astype(int); Y = np.asarray(f.data.outcome, float); g, q = population(f); t = TARGET[name]
    R, G = rows_of(t, g, q, A, Y); out = {}; errors = {}
    for w, (x, tr) in R.items():
        if tr is None: continue
        shown = hit = fail = 0
        for i in range(draws):
            try: e = f.estimator.refit(draw(f, g, x, np.random.default_rng([seed, i])), random_state=1000+i)[name]
            except Exception as z: fail += 1; errors[type(z).__name__+": "+str(z)[:90]] = errors.get(type(z).__name__+": "+str(z)[:90], 0)+1; continue
            if e.supplies_inference: shown += 1; hit += e.ci[0] <= tr <= e.ci[1]
        out[w] = (tr, fail, shown, hit)
    return out, {a: dict(people=len(v["rows"]), expected=round(float(v["expected"]),2), followers=v["followers"], events=v["events"], L=round(float(v["L"]),2), U=round(float(v["U"]),2)) for a, v in G.items()}, errors

class Score(ClassifierMixin, BaseEstimator):
    "Returns the columns it is given as the chances of the arms."
    def __init__(self, first=0): self.first = first
    def fit(self, X, y, sample_weight=None): self.classes_ = np.unique(y); return self
    def predict_proba(self, X): X = np.asarray(X, float); return np.c_[1-X[:, 0], X[:, 0]] if X.shape[1] == 1 else np.c_[X[:, :2], 1-X[:, :2].sum(1)]
def plain(names, lo=.1): 
    return lambda d, known=None: TMLE(cross_fit=False, estimands=names, outcome_by_arm=True, outcome_learner=DummyClassifier(), treatment_learner=Score(), g_bounds=(lo, .9), calibrate_propensity=False, random_state=1).fit(d, outcome="Y", treatment="A", covariates=[c for c in d if c not in "AY"]).single()
def cancel(r):
    n = 20050; k = r.choice(3, n, p=np.array([50,12000,8000])/n); x = np.array([.04,.09,.1])[k]; a = r.binomial(1, x); y = np.where(a, r.random(n) < np.array([.5,.8,.095])[k], r.random(n) < .5)
    return pd.DataFrame(dict(X=x, A=a, Y=y.astype(float))), {"ey1": .5179551122194514}, None
def opposite(r, n=10000):
    c = r.integers(2, size=n); l = .1-1.2/np.sqrt(n); p = np.where(c[:, None] == 0, [[.1, l, .9-l]], [[l, .1, .9-l]]); u = r.random(n)
    a = np.where(u < p[:, 0], 0, np.where(u < p[:, 0]+p[:, 1], 1, 2)); y = r.random(n) < np.where(a < 2, np.where(c == 0, .75, .25), .5)
    return pd.DataFrame(dict(X=p[:, 0], Z=p[:, 1], V=p[:, 2], A=a, Y=y.astype(float))), {"ate[1.0 vs 0.0]": 0.}, None
def opp_fit(d, known=None):
    return TMLE(cross_fit=False, estimands=("ate",), outcome_by_arm=True, outcome_learner=DummyClassifier(), treatment_learner=Score(), g_bounds=(.1, .9), calibrate_propensity=False, random_state=1, **OPP).fit(d, outcome="Y", treatment="A", covariates=["X","Z","V"]).single()
OPP = {}
def tie(r):
    n = 20000; x = np.where(r.random(n) < .04, .00125, .1); a = r.binomial(1, x); return pd.DataFrame(dict(X=x, A=a, Y=r.binomial(1, .5, n).astype(float))), {"ey1": .5}, None
LAWS = dict(proto.LAWS, cancel=(cancel, ("ey1",), plain(("ey1",))), sound=(tie, ("ey1",), plain(("ey1",))), opposite=(opposite, ("ate[1.0 vs 0.0]",), opp_fit),
  good1000_rr=proto.smooth(1000,.5,names=("rr",)), good1000_or=proto.smooth(1000,.5,names=("or",)), poor1000_ate=proto.smooth(1000,2.,names=("ate",)), tree_cf=(proto.smooth(1000,.5,names=("ate",))[0], ("ate",), proto.tm(("ate",), cf=True, ql=proto.RF, tl=proto.RF)))
def one(z):
    k, o, D = z; law, names, fit = LAWS[k]; d, t, known = law(np.random.default_rng([412, o])); nm = names[0]
    try: f = fit(d, known); e = f[nm]
    except Exception as x: return o, repr(x)[:200], None, None, None, 0
    if not e.supplies_inference: return o, "withheld", None, None, None, 0
    cov = e.ci[0] <= t.get(nm, 1.) <= e.ci[1]; s = time.time()
    return (o, cov, *(check(f, nm, D, 1000+o) if D else (None, None, None)), time.time()-s)
if __name__ == "__main__":
    k, O, D = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 4) as p: out = p.map(one, [(k, o, D) for o in range(O)], chunksize=1)
    ok = [x for x in out if x[1] in (True, False)]; bad = [x[1] for x in out if x[1] not in (True, False)]
    print(f"== {k}: data sets {O}, usable {len(ok)}, true coverage {np.mean([bool(x[1]) for x in ok]):.3f}", bad[:1])
    if D and ok:
        c = lambda v: 100*v[3]/v[2] if v[2] else np.nan
        for w in ("low","low half","fitted","high half","high"):
            v = [c(x[2][w]) for x in ok if w in x[2]]
            if v: print(f"  {w:9s} n={len(v):3d} covers 10/50/90%: {np.nanpercentile(v,[10,50,90]).round(1)}")
        low = np.array([np.nanmin([c(v) for v in x[2].values()]) for x in ok]); fit = np.array([c(x[2]["fitted"]) for x in ok])
        print(f"  lowest    10/50/90%: {np.nanpercentile(low,[10,50,90]).round(1)}  under 90: {(low<90).sum()} of {len(ok)}; as fitted under 90: {(fit<90).sum()}")
        E = {}; [E.__setitem__(a, E.get(a, 0)+b) for x in ok for a, b in x[4].items()]
        print("  group", ok[0][3], "| failed", sum(v[1] for x in ok for v in x[2].values()), "withheld", sum(D-v[1]-v[2] for x in ok for v in x[2].values()), "| s per check", round(np.mean([x[5] for x in ok]),1), "|", E or "")
