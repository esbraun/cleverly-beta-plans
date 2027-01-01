"""Paired one-fold fits based on evidence/row_order.py."""
import warnings
import numpy as np
import pandas as pd
from cleverly.longitudinal import LTMLE
from tests.discrete_law_longitudinal import CellMeans

models = ("iterated_mean", "hazard")
heavy = 1.000000000468753

def data(h=heavy):
    rows = [(g%2,a,j%2 if j else np.nan,float(j==0),
             float(j==0 or (not a and j==1)),h if j in (2,4) else 1.)
            for g in range(32) for a in (0,1) for j in range(6)]
    return pd.DataFrame(rows, columns="W A B Y1 Y2 wt".split())

def fit(d, model, seed=None, learner=CellMeans):
    if seed is not None:
        d = d.sample(frac=1, random_state=seed).reset_index(drop=True)
    kw = dict(pseudo_learner=CellMeans()) if model == models[0] else {}
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        r = LTMLE({"a":1,"b":0}, reference="b", horizons=[2], n_folds=1,
                  random_state=31, simultaneous=False, survival_model=model,
                  outcome_learner=CellMeans(), treatment_learner=learner(), **kw
                  ).fit(d, outcome=["Y1","Y2"], treatment=["A","B"],
                        baseline=["W"], weights="wt")
    return r["risk_regimen[a @ t=2]"], sorted({w.category.__name__ for w in ws})

if __name__ == "__main__":
    for model in models:
        for seed in (None,1,2,3,4):
            e, ws = fit(data(), model, seed)
            print(model, seed, "%.9f %.6f [%.4f %.4f]" %
                  (e.psi,e.std_error,*e.ci),e.inference,e.support.label,ws)
