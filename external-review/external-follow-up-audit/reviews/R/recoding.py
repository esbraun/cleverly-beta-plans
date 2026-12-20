"""Fresh reviewer witness. Same law, count the missing direction and inspect ratios."""
import warnings
import numpy as np
import pandas as pd
from cleverly.longitudinal import StructuralNestedMean
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier

np.random.seed(19)
for k in (0, 3, 200):
    r = np.random.default_rng(0)
    w = r.normal(size=4000)
    a = r.binomial(1, 1/(1+np.exp(-w)))
    l = w+a+r.normal(size=len(w))
    t = r.binomial(1, 1/(1+np.exp(-.5*l)))
    g = (w>0).astype(int)
    t[g==1] = 1
    t[np.flatnonzero(g)[:k]] = 0
    y = w+l+a+(.5+.7*g)*t+r.normal(size=len(w))
    print(k, "counts", np.bincount(2*g+t), "changed by alternative, expected", k,
          "observed", np.count_nonzero(g*(t-1)))
    for z in (g, g+1):
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            print(k, z.min(), "expect", "refuse" if k < 5 else "equal slopes and SEs")
            try:
                m = StructuralNestedMean({"a":1,"n":0}, reference="n", blip_features={1:[],2:["Z"]},
                    outcome_learner=HistGradientBoostingRegressor(random_state=0),
                    treatment_learner=HistGradientBoostingClassifier(random_state=0),
                    n_folds=5, random_state=0)
                f = m.fit(pd.DataFrame(dict(W=w,A1=a,L2=l,A2=t,Y=y,Z=z)),
                    outcome="Y", treatment=["A1","A2"], baseline=["W","Z"],
                    time_varying=[[],["L2"]], family="gaussian")
                b = f.estimates["blip[A2:1:Z]"]
                print(k, z.min(), b.psi, b.std_error, b.support.label, b.support.reason,
                      f.structural_diagnostics.identification_ratio)
            except Exception as e:
                print(k, z.min(), type(e).__name__, str(e))
            print("warnings", [str(u.message) for u in ws], flush=True)
