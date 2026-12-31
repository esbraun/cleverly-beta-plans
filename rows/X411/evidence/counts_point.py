"""Counts on ordinary and failing fits of one visit. dec: followers expected among the people who hold half of the expected weight variance.
lim: largest bias the propensity limit can leave, over the SE. rv: effective number of rows that hold the variance. Argument: draws per law."""
import sys, warnings, numpy as np, pandas as pd
from multiprocessing import Pool
warnings.filterwarnings("ignore")
from cleverly.estimators import TMLE
from sklearn.linear_model import LinearRegression, LogisticRegression
LR = lambda: LogisticRegression(C=1e6)
def deciding(g, share=.5):
    g = np.sort(np.clip(g, 1e-6, 1)); w = np.cumsum(1 / g)
    return g[: np.searchsorted(w, share * w[-1]) + 1].sum()
def rows_var(d):
    d = d - d.mean(); return (d**2).sum()**2 / (d**4).sum()
def group(n, s, t, bounds, known, r):
    x = r.binomial(1, s, n); g = np.where(x, .01, .5); a = r.binomial(1, g); y = r.binomial(1, .1 + (t-.1)*x*a)
    return x, g, a, y, .1 + (t-.1)*s, bounds, known
def smooth(n, b, r, sd=None):
    x = r.normal(size=n); g = 1/(1+np.exp(-b*x)); a = r.binomial(1, g)
    if sd is None:
        y = r.binomial(1, 1/(1+np.exp(1-.5*x))); z = np.random.default_rng(0).normal(size=2_000_000); return x, g, a, y, np.mean(1/(1+np.exp(1-.5*z))), "auto", False
    y = r.lognormal(0, sd, n) if sd else r.normal(size=n) + x
    return x, g, a, y, np.exp(sd**2/2) if sd else 0., "auto", False
LAWS = {
 "group4 .65 n6000 bounds .05": lambda r: group(6000,.04,.65,(.05,.95),False,r),
 "group4 .35 n6000 bounds .05": lambda r: group(6000,.04,.35,(.05,.95),False,r),
 "group8 declared n1200": lambda r: group(1200,.08,.65,(.005,.995),True,r),
 "overlap good n200": lambda r: smooth(200,.5,r), "overlap good n1000": lambda r: smooth(1000,.5,r),
 "overlap fair n1000": lambda r: smooth(1000,1.,r), "overlap poor n1000": lambda r: smooth(1000,2.,r),
 "normal n1000": lambda r: smooth(1000,.5,r,0), "normal n200": lambda r: smooth(200,.5,r,0),
 "overlap 1.5 n1000": lambda r: smooth(1000,1.5,r), "overlap 1.5 n5000": lambda r: smooth(5000,1.5,r), "overlap poor n5000": lambda r: smooth(5000,2.,r),
 "lognormal .5 n1000": lambda r: smooth(1000,0,r,.5), "lognormal 1 n1000": lambda r: smooth(1000,0,r,1.),
 "lognormal 1.5 n1000": lambda r: smooth(1000,0,r,1.5), "lognormal 2 n1000": lambda r: smooth(1000,0,r,2.), "lognormal 2.5 n1000": lambda r: smooth(1000,0,r,2.5),
 "lognormal 1 n200": lambda r: smooth(200,0,r,1.),
}
def one(z):
    k, i = z; r = np.random.default_rng([411, 7, i]); x, g, a, y, t, b, known = LAWS[k](r)
    d = pd.DataFrame(dict(A=a, Y=y, X=x)); binary = set(np.unique(y)) <= {0, 1}
    f = TMLE(cross_fit=False, estimands=("ey1",), outcome_learner=LR() if binary else LinearRegression(), treatment_learner=LR(), g_bounds=b, random_state=1).fit(d, outcome="Y", treatment="A", covariates=["X"], **({"treatment_probabilities": g} if known else {})).single()
    e = f["ey1"]; ci = e.plugin_interval
    raw = g if known else LR().fit(x[:, None], a).predict_proba(x[:, None])[:, 1]
    n = len(y); auto = 5/(np.sqrt(n)*np.log(n)); lo = auto if b == "auto" else b[0]; gb = np.maximum(raw, lo)
    worst = np.mean((gb-raw)/gb) * y.std() / np.sqrt(e.variance)
    return k, ci[0] <= t <= ci[1], deciding(np.maximum(raw, auto)), worst, np.mean(raw < lo), rows_var(np.asarray(e.influence_curve)), e.support.label != "supported"
if __name__ == "__main__":
    n = int(sys.argv[1])
    with Pool(4) as p: out = pd.DataFrame(p.map(one, [(k, i) for k in LAWS for i in range(n)], chunksize=20), columns=["law","cover","dec","worst","share","rv","exp"])
    pd.set_option("display.width", 200, "display.max_columns", 20)
    out["dec_fire"]=out.dec<10; out["lim_fire"]=out.worst>.25; out["fire"]=out.dec_fire|out.lim_fire|(out.rv<10)
    print(out.groupby("law",sort=False).apply(lambda d: pd.Series(dict(cover=d.cover.mean(),dec=d.dec.median(),dec_fire=d.dec_fire.mean(),worst=d.worst.median(),lim_fire=d.lim_fire.mean(),share=d.share.mean(),fire=d.fire.mean(),silent=(~d.fire).sum(),cover_silent=d.cover[~d.fire].mean())),include_groups=False).round(3))
