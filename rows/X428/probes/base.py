import sys, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE


def data(law, i, design="ids", seed=None):
    rng = np.random.default_rng([0xA9C428B1, i, 731] if seed is None else seed)
    size = {"mixed": 4, "shared": 4, "unequal": [1, 7]*250, "fewG": 100}.get(design, 1)
    n = 500 if isinstance(size, list) else 2000//size
    w = rng.binomial(1, .25, n)
    a = rng.binomial(1, .4, n)
    ref = law == "ref_p2"
    group = (w == 1) & (a == int(not ref))
    q = np.where(group, .22, np.where(ref & (a == 1), .1, .05))
    pi = dict(few=.01, ordinary=.65, ref_p2=.007)[law]
    r = rng.binomial(1, np.where(group, pi, .9))
    y = np.where(r, rng.binomial(1, q), np.nan)
    d = pd.DataFrame(dict(A=a,W=w,R=r,Y=y,Z=np.arange(n)))
    d = d.iloc[np.repeat(np.arange(n),size)].reset_index(drop=True)
    if design=="mixed":
        d["Y"] = np.where(d.R,rng.binomial(1,np.repeat(q,4)),np.nan)
    if design in ("ids","jk","twenty","shrink"):
        d.Z = np.arange(n)//dict(ids=4,shrink=4,jk=50,twenty=100)[design]
    if design == "smooth":
        d["X"] = rng.normal(size=n)
        d.Z = np.arange(n)//4
    b, e = (.0925, .1) if ref else (.05, .0925)
    o = .6*b+.4*e
    return d, dict(par=o-b,paf=1-b/o,ate=e-b,ey1=e,ey0=b,ey_obs=o,
                   rr=e/b, **{"or":e*(1-b)/(b*(1-e))})


def fit(d, keys, design="ids", opts=None, **kw):
    def lr():
        return LogisticRegression(C=1e6,max_iter=500)
    def ix():
        return make_pipeline(PolynomialFeatures(2,interaction_only=True),lr())
    args = dict(delta="R",outcome="Y",treatment="A",covariates=["W","X"] if design=="smooth" else ["W"],**kw)
    if design=="jk":
        from cleverly.data import CausalData
        from cleverly.data.replicates import ReplicateDesign
        cols = tuple(f"w{i}" for i in range(40))
        for i,col in enumerate(cols):
            d[col] = (d.Z!=i)*(40/39)
        d = CausalData.from_frame(d,replicates=ReplicateDesign(cols,"JK1",combined=False),**args)
        args = {}
    return TMLE(outcome_learner=ix().set_params(logisticregression__C=.1) if design=="shrink" else ix(),treatment_learner=lr(),missingness_learner=ix(),
                **dict({"cross_fit":False},**(opts or {})),simultaneous=False,random_state=791428,
                estimands=tuple(keys)).fit(d,**args).single()


if __name__ == "__main__":
    out = []
    for i in range(int(sys.argv[1])):
        d,t = data("few",i)
        for kw in ({},{"id":"Z"}):
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter("always")
                f = fit(d,["par","paf"],**kw)
            for k in ("par","paf"):
                x = f[k]
                lo,hi = x.plugin_interval
                if not i:
                    print(k,kw,x.psi,lo,hi,x.support.label,[w.category.__name__ for w in ws])
                out.append((k,bool(kw),x.support.label,lo<=t[k]<=hi))
    print(pd.DataFrame(out,columns="key ids label hit".split()).groupby(
        ["key","ids","label"]).hit.agg(["size","mean"]))
