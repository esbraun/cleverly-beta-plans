import sys, warnings; sys.path.insert(0, "/tmp/x165-planreview")
import proto
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
warnings.simplefilter("ignore")
ex = lambda x: 1/(1+np.exp(-x))
def law(c, n, seed, det=False):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=n); A1 = rng.binomial(1, ex(W)); L2 = W + A1 + rng.normal(size=n)
    A2 = np.where(A1 == 1, 1, rng.binomial(1, ex(0.5*L2))) if det else rng.binomial(1, ex(0.5*L2 + c*A1))
    Y = W + L2 + A1 + (0.5 + 0.7*A1)*A2 + rng.normal(size=n)
    return pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1","A2"], baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
LRN = {"GLM": lambda: (GLM(), GLM(family="binomial")),
       "LR": lambda: (LinearRegression(), LogisticRegression(max_iter=2000)),
       "HGB": lambda: (HistGradientBoostingRegressor(max_iter=100, random_state=0), HistGradientBoostingClassifier(max_iter=100, random_state=0))}
def run(tag, c, n, seeds, lname, det=False):
    vals = []; fails = 0; cnts = []
    for s in seeds:
        ol, tl = LRN[lname]()
        before = len(proto.RECORD)
        try:
            StructuralNestedMean({"a":1,"n":0}, reference="n", blip_features={1: [], 2: ["A1"]}, outcome_learner=ol,
                treatment_learner=tl, n_folds=5, random_state=s).fit(law(c, n, 500+s, det), **kw)
        except Exception as e:
            if len(proto.RECORD) == before: fails += 1; err = str(e)[:90]; continue
        rec = proto.RECORD[-1]; row = [r for r in rec[1]["rows"] if r[0] == "A1"][0]
        vals.append(row[3]); cnts.append(row[4])
    v = np.array(vals)
    print(f"{tag} {lname} n={n}: fits {len(v)}/{len(seeds)} r(A1) min {v.min() if len(v) else np.nan:.2e} med {np.median(v) if len(v) else np.nan:.2e} max {v.max() if len(v) else np.nan:.2e}; "
          f"<1e-4: {(v<1e-4).sum()}, <1e-2: {(v<1e-2).sum()}; count(A2=0|A1=1) min {min(cnts) if cnts else '-'} max {max(cnts) if cnts else '-'}" + (f"; fail: {err}" if fails else ""))
which = sys.argv[1]
if which == "weak":
    for p in (0.994, 0.999):
        c = np.log(p/(1-p)) - 0.5
        for lname in ("GLM", "LR", "HGB"):
            run(f"weak{p}", c, 2000, range(20), lname)
else:
    for n in (500, 1000, 2000, 4000, 8000):
        for lname in ("LR", "HGB", "GLM"):
            run("det", 0, n, range(8), lname, det=True)
