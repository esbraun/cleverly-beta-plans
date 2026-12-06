import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
from cleverly import CausalStudy, PointTreatment, ATE
f, _ = make_longitudinal(n=2000, seed=3)
f = f[f.C1 == 1].copy().reset_index(drop=True); f["Yb"] = f["L2"].gt(0).astype(float)
for wbig in (1.0, 1e2, 1e4, 1e6):
    g = f.copy(); g["wt"] = 1.0; g.loc[0, "wt"] = wbig
    kish = g.wt.sum()**2 / (g.wt**2).sum()
    st = CausalStudy(g, design=PointTreatment(outcome="Yb", treatment="A1", adjustment=("W1", "W2"), weights="wt"))
    try:
        r = st.identify(ATE(reference=0)).estimate(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False); pt=f"point ate {r['ate'].psi:.4f} se {r['ate'].std_error:.4f} {r['ate'].support.label}"
    except Exception as e: pt=f"point !! {type(e).__name__}: {e}"
    rl = LTMLE({"t": 1, "c": 0}, reference="c", n_folds=1, outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
               treatment_learner=LogisticRegression(max_iter=1000)).fit(g, outcome="Yb", treatment=["A1"], baseline=["W1","W2"], weights="wt")
    k = "ate_regimen[t vs c]"
    print(f"w={wbig:g} kish={kish:.1f} {pt} | ltmle {rl[k].psi:.4f} se {rl[k].std_error:.4f} {rl[k].support.label}")
