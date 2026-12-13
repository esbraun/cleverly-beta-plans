import sys, warnings; sys.path.insert(0, "/tmp/x165-planreview")
import proto
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.longitudinal import StructuralNestedMean
warnings.simplefilter("ignore")
def law(kind, n=4000, seed=0):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=n); A1 = rng.binomial(1, 1 / (1 + np.exp(-W)))
    L2 = W + A1 + rng.normal(size=n)
    if kind == "bin":
        A2 = np.where(A1 == 1, 1, rng.binomial(1, 1 / (1 + np.exp(-0.5 * L2))))
    elif kind == "tri2":   # A1=1 -> A2=2
        A2 = np.where(A1 == 1, 2, rng.integers(0, 3, n))
    elif kind == "tri12":  # A1=1 -> A2 in {1,2}: reference never seen on the support
        A2 = np.where(A1 == 1, rng.integers(1, 3, n), rng.integers(0, 3, n))
    Y = W + L2 + A1 + (0.5 + 0.7 * A1) * (A2 > 0) + rng.normal(size=n)
    return pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
L = {"LR": (LinearRegression(), LogisticRegression(max_iter=2000)),
     "HGB": (HistGradientBoostingRegressor(max_iter=100, random_state=0), HistGradientBoostingClassifier(max_iter=100, random_state=0))}
for kind in ["bin", "tri2", "tri12"]:
    reg = {"a": 1, "n": 0} if kind == "bin" else {"a": [1, 2], "n": [0, 0]}
    for name, (ol, tl) in L.items():
        try:
            r = StructuralNestedMean(reg, reference="n", blip_features={1: [], 2: ["A1"]}, outcome_learner=ol,
                                     treatment_learner=tl, n_folds=5, random_state=0).fit(law(kind), **kw)
            res = "fit"
        except Exception as e:
            res = f"{type(e).__name__}: {str(e)[:80]}"
        proto.show(f"{kind}/{name}"); print("   ->", res)
