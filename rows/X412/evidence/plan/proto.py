"""Prototype of check_interval() for X412, for one-visit fits with independent rows.
Worlds: "fitted", and "higher"/"lower" for the one group (arm, people least likely to get it) that can move the estimate most.
Usage: python proto.py LAW OUTER DRAWS   (one line per outer sample, then a summary)"""
import sys, warnings, time, numpy as np, pandas as pd
from multiprocessing import Pool
from scipy.stats import beta, t as student
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier
from cleverly.estimators import TMLE
SMALL = 0.
LR = lambda: LogisticRegression(C=1e6, max_iter=2000)

def truth(name, q, g):
    m = {a: q[:, a].mean() for a in range(q.shape[1])}
    if name in ("ey1", "ey0"): return m[int(name[-1])]
    if name == "ate": return m[1] - m[0]
    if name == "rr": return m[1] / m[0]
    if name == "att": return np.sum(g[:, 1] * (q[:, 1] - q[:, 0])) / g[:, 1].sum()
    raise ValueError(name)

def limits(y, lo, hi, binary, level=.95):
    "Exact limits for a risk; t limits held inside [lo, hi] for a mean."
    n = len(y); al = 1 - level
    if n == 0: return lo, hi
    if binary:
        s = y.sum(); return (beta.ppf(al/2, s, n-s+1) if s > 0 else 0.), (beta.ppf(1-al/2, s+1, n-s) if s < n else 1.)
    if n == 1: return lo, hi
    h = student.ppf(1-al/2, n-1) * y.std(ddof=1) / np.sqrt(n)
    return max(lo, y.mean()-h), min(hi, y.mean()+h)

def groups(ga):
    "Nested sets of the people least likely to get the arm, by expected followers 1, 2, 4, ..., everyone. Ties stay together."
    order = np.argsort(ga, kind="stable"); s = ga[order]; c = np.cumsum(s); n = len(s)
    ends = np.r_[np.flatnonzero(np.diff(s) > 1e-9) + 1, n]          # ends of tied runs
    out = set(); m = 1.
    while True:
        ok = ends[c[ends-1] <= m]; out.add(int(ok[-1]) if len(ok) else int(ends[0]))
        if m >= c[-1]: break
        m *= 2
    out.add(n); return [order[:k] for k in sorted(out)]

def pull(q, g, a, S, mean, end):
    "Move arm a's outcome mean in S toward `end` until the mean over the followers expected in S is `mean`."
    w = g[S, a]; now = np.sum(w*q[S, a]) / w.sum() if w.sum() > 0 else q[S, a].mean()
    if (mean-now)*(end-now) <= 0: return None
    lam = min(1., (mean-now)/(end-now)); out = q.copy(); out[S, a] += lam*(end-q[S, a]); return out

def worlds(names, q, g, A, Y, se, lo, hi, binary):
    "The fitted world, and four more in which one group's outcome mean sits at, or halfway to, its lower and upper limit."
    base = {k: truth(k, q, g) for k in names}; best = None
    size = lambda new: max(abs(np.log(max(truth(k,new,g),1e-9)/max(base[k],1e-9)) if k == "rr" else truth(k,new,g)-base[k]) / se[k] for k in names)
    for a in range(q.shape[1]):
        for S in groups(g[:, a]):
            y = Y[S][A[S] == a]; L, U = limits(y, lo, hi, binary); f = g[S, a]; m = f.sum(); now = np.sum(f*q[S, a])/m if m > 0 else q[S, a].mean()
            new = [(w, z, pull(q, g, a, S, z, e)) for w, z, e in (("low",L,lo),("low half",(L+now)/2,lo),("high half",(U+now)/2,hi),("high",U,hi))]; new = [z for z in new if z[2] is not None]
            if not new: continue
            r = max(min(np.sum(f*q[S, a]), np.sum(f*(1-q[S, a]))) if binary else m, 0.)
            score = max(size(z[2]) for z in new) / np.sqrt(1+r)
            if best is None or score > best[0]: best = (score, new, dict(arm=a, people=len(S), expected=round(float(m),2), followers=len(y), total=round(float(y.sum()),2), fitted=round(float(now),3)))
    out = {"fitted": q}
    if best is None: return out, {}
    out.update({w: z for w, _, z in best[1]}); return out, dict(best[2], score=round(float(best[0]),2), levels={w: round(float(z),3) for w, z, _ in best[1]})

def generator(f, d, binary):
    nu = f.nuisance; g = np.asarray(nu.propensity.values); sc = nu.scaler
    q = np.column_stack([nu.outcome.arms[a] for a in nu.propensity.arms]); q = sc.lower + q*(sc.upper-sc.lower)
    return q, g

GEN = {}
def check(f, d, names, fit, draws, seed, known=None):
    A = d.A.values.astype(int); Y = d.Y.values.astype(float); binary = set(np.unique(Y)) <= {0., 1.}; n = len(d)
    q, g = generator(GEN["fit"](d, known) if "fit" in GEN else f, d, binary)
    lo, hi = (0., 1.) if binary else (Y.min(), Y.max())
    res = None if binary else Y - q[np.arange(n), A]
    if not binary: res = res - np.array([res[A == a].mean() for a in range(g.shape[1])])[A]
    ws, note = worlds(names, q, g, A, Y, {k: f[k].plugin_std_error for k in names}, lo, hi, binary)
    rows = {}
    for w, qq in list(ws.items())[:1 if __import__("os").environ.get("FITTED_ONLY") else None]:
        tr = {k: truth(k, qq, g) for k in names}; hit = {k: 0 for k in names}; shown = {k: 0 for k in names}; fail = 0
        for i in range(draws):
            r = np.random.default_rng([seed, i]); z = r.integers(0, n, n); u = r.random(n)
            a = (u < g[z, 1]).astype(int)
            if binary: y = (r.random(n) < qq[z, a]).astype(float)
            else: y = qq[z, a] + r.choice(res, n)
            s = d.iloc[z].reset_index(drop=True).copy(); s["A"] = a; s["Y"] = y
            try: e = fit(s, None if known is None else known[z])
            except Exception: fail += 1; continue
            for k in names:
                if e[k].supplies_inference: lo_, hi_ = e[k].ci; shown[k] += 1; hit[k] += lo_ <= tr[k] <= hi_
        rows[w] = {k: (tr[k], fail, shown[k], hit[k]) for k in names}
    return rows, note

def tm(names, bounds="auto", ql=None, tl=None, cf=False, **kw):
    def fit(s, known=None):
        b = set(np.unique(s.Y)) <= {0., 1.}
        x = [c for c in s if c not in "AY"]
        return TMLE(cross_fit=cf, estimands=names, outcome_learner=ql() if ql else (LR() if b else LinearRegression()), treatment_learner=tl() if tl else LR(), g_bounds=bounds, random_state=1, **kw).fit(
            s, outcome="Y", treatment="A", covariates=x, **({"treatment_probabilities": known} if known is not None else {})).single()
    return fit
def group(n, s, p, b, dlt, bounds, known, names=("ey1",)):
    def law(r):
        x = r.binomial(1, s, n); g = np.where(x, p, .5); a = r.binomial(1, g); y = r.binomial(1, b+dlt*x*a)
        return pd.DataFrame(dict(X=x, A=a, Y=y.astype(float))), {"ey1": b+dlt*s, "ate": dlt*s}, (g if known else None)
    return law, names, tm(names, bounds)
def smooth(n, b, sd=None, names=("ey1",), **kw):
    def law(r):
        x = r.normal(size=n); a = r.binomial(1, 1/(1+np.exp(-b*x)))
        if sd is None:
            y = r.binomial(1, 1/(1+np.exp(1-.5*x))).astype(float); z = np.random.default_rng(0).normal(size=1_000_000); t = np.mean(1/(1+np.exp(1-.5*z)))
        else: y = r.lognormal(0, sd, n) if sd else r.normal(size=n)+x; t = np.exp(sd**2/2) if sd else 0.
        return pd.DataFrame(dict(X=x, A=a, Y=y)), {"ey1": t, "ate": 0., "att": 0., "rr": 1.}, None
    return law, names, tm(names, **kw)
def rare(n, pa, p1, p0, names):
    def law(r):
        W = r.normal(size=(n, 2)); a = r.binomial(1, pa, n); y = (r.random(n) < np.where(a, p1, p0)).astype(float)
        return pd.DataFrame(dict(x=W[:,0], z=W[:,1], A=a, Y=y)), {"ate": p1-p0, "rr": p1/p0, "ey1": p1}, None
    return law, names, tm(names)
RF = lambda: RandomForestClassifier(100, min_samples_leaf=5, random_state=0)
def forest(n, cf):
    law = smooth(n, 1., names=("ate",))[0]
    return law, ("ate",), tm(("ate",), ql=RF, tl=RF, cf=cf)
def deep(cf):
    F = lambda: RandomForestClassifier(60, min_samples_leaf=2, random_state=0)
    return smooth(400, 1., names=("ate",))[0], ("ate",), tm(("ate",), ql=F, tl=F, cf=cf)
def deepc(cf):
    from sklearn.ensemble import RandomForestRegressor as R
    F = lambda: RandomForestClassifier(60, min_samples_leaf=2, random_state=0)
    return smooth(400, 1., 0, names=("ate",))[0], ("ate",), tm(("ate",), ql=lambda: R(60, min_samples_leaf=2, random_state=0), tl=F, cf=cf)
def thinfold(n, pa):
    names = ("ey1",); l = rare(n, pa, .4, .3, names)[0]
    return l, names, tm(names, cf=True, cv_evaluation=True, n_folds=10)
LAWS = {
 "thinfold": thinfold(400, .05),
 "cdeep_in": deepc(False), "cdeep_in_oof": deepc(False),
 "deep_in": deep(False), "deep_in_oof": deep(False),
 "empty8_declared": group(1200,.08,.01,.1,.55,(.005,.995),True), "group4_65": group(6000,.04,.01,.1,.55,(.05,.95),False),
 "group4_35": group(6000,.04,.01,.1,.25,(.05,.95),False), "group2_declared": group(4000,.021,.015,.05,.8,(.005,.995),True),
 "group0.4": group(6000,.004,.003,.015,.835,(.05,.95),False), "group1_declared": group(4000,.01,.02,.05,.8,(.005,.995),True),
 "rare_events": rare(1000,.06,.06,.10,("ate",)), "ratio_near1": rare(400,.15,.95,.90,("rr",)),
 "logn2": smooth(1000,0,2.), "logn2.5": smooth(1000,0,2.5), "forest_in": forest(500,False), "forest_in_oof": forest(500,False), "forest_cf": forest(500,True),
 "group5_declared": group(2000,.05,.03,.1,.4,(.005,.995),True), "group5_ate": group(2000,.05,.03,.1,.4,(.005,.995),True,("ate",)),
 "good200": smooth(200,.5), "good1000": smooth(1000,.5), "good1000_ate": smooth(1000,.5,names=("ate",)), "fair1000": smooth(1000,1.), "poor1000": smooth(1000,2.),
 "normal200": smooth(200,.5,0), "normal1000": smooth(1000,.5,0), "good1000_cf": smooth(1000,.5,names=("ate",),cf=True), "good1000_att": smooth(1000,.5,names=("att",)),
}
def one(z):
    k, o, draws = z; law, names, fit = LAWS[k]; r = np.random.default_rng([412, o]); d, t, known = law(r)
    try: f = fit(d, known)
    except Exception as e: return k, o, "fit failed", None, None, None
    e = f[names[0]]
    if not e.supplies_inference: return k, o, "withheld", None, None, None
    cov = e.ci[0] <= t[names[0]] <= e.ci[1]
    if draws == 0: return k, o, cov, None, None, None
    if draws < 0:
        A = d.A.values.astype(int); Y = d.Y.values.astype(float); b = set(np.unique(Y)) <= {0., 1.}; q, g = generator(f, d, b)
        w, note = worlds(names, q, g, A, Y, {j: f[j].plugin_std_error for j in names}, 0. if b else Y.min(), 1. if b else Y.max(), b); return k, o, cov, note, None, None
    GEN.clear()
    if k.endswith("_oof"): GEN["fit"] = (deepc(True) if k[0] == "c" else deep(True) if k[0] == "d" else forest(500, True))[2]
    s = time.time(); rows, note = check(f, d, names, fit, draws, 1000+o, known); return k, o, cov, rows, note, time.time()-s
if __name__ == "__main__":
    k, O, D = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 4) as p: out = p.map(one, [(k, o, D) for o in range(O)], chunksize=1)
    if D < 0:
        u = [x for x in out if x[3] is not None]; F = [bool(x[3]) for x in u]
        print(f"{k:16s} usable {len(u)}/{O} true coverage {np.mean([bool(x[2]) for x in u]):.3f} | extra worlds in {np.mean(F):.2f} | coverage where none: {np.mean([bool(x[2]) for x, z in zip(u, F) if not z]) if not all(F) else float('nan'):.3f} (n={sum(not z for z in F)}) | median people, followers in the group: " + str([float(np.median([v[c] for x in u for v in [x[3]] if v])) if any(F) else None for c in ("people", "followers")])); sys.exit()
    ok = [x for x in out if x[3] or D == 0 and x[2] in (True, False)]
    print(f"== {k}: samples {O}, usable {len(ok)}, true coverage of the user's interval {np.mean([bool(x[2]) for x in ok]):.3f}")
    if D:
        nm = LAWS[k][1][0]; T = {w: [100*x[3][w][nm][3]/max(1,x[3][w][nm][2]) for x in ok if w in x[3]] for w in ("low","low half","fitted","high half","high")}
        low = [min(100*v[nm][3]/max(1,v[nm][2]) for v in x[3].values()) for x in ok]
        for w, v in T.items():
            if v: print(f"  {w:9s} n={len(v):3d} coverage 10/50/90%: {np.percentile(v,[10,50,90]).round(1)}")
        print(f"  lowest  coverage 10/50/90%: {np.percentile(low,[10,50,90]).round(1)}  share of samples with a world under 90: {np.mean(np.array(low)<90):.2f}; fitted world alone under 90: {np.mean(np.array(T['fitted'])<90):.2f}")
        print("  first groups:", ok[0][4]); print("  sec per check", round(np.mean([x[5] for x in ok]),1), "failed refits", sum(v[nm][1] for x in ok for v in x[3].values()), "withheld", sum(D-v[nm][1]-v[nm][2] for x in ok for v in x[3].values()))
