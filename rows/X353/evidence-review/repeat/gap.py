"""Replay a forced flag. The alternative law is used only to evaluate the error."""
from revision import rev
import numpy as np
import pandas as pd
from tests.unit.test_boundary_node_mass import (
    LTMLE, CellMeans, logistic, LinearRegression, DynamicRegimen, drawn, share_of, quiet,
)

rng = np.random.default_rng(36)
n = 5000
w = np.arange(n) % 2
a = rng.binomial(1, .5, n)
y = rng.binomial(1, .2, n)
b = rng.binomial(1, np.where(w, .01, .5))
df = pd.DataFrame(dict(W=w, A1=a, Y1=y, A2=np.where(y, np.nan, b), Y2=y))
plan = DynamicRegimen("plan", (
    drawn(lambda h: share_of(.5, h), "half"),
    drawn(lambda h: share_of(.99, h), "almost"),
))
count = sum(w * b * (1-y))
truth = .2 + .8 * .5 * .99 * .1
print(rev, "treated high risk", count, "P(no event)", .9 ** count, "truth", truth)
for opt in ({}, {"ratio_trim": .9}, {"g_bounds": (.25, 1.)}):
    model = LTMLE({"plan": plan}, outcome_learner=logistic(), treatment_learner=CellMeans(),
                  pseudo_learner=LinearRegression(), n_folds=1, random_state=0,
                  simultaneous=False, **opt)
    r = quiet(lambda: model.fit(df, treatment=["A1", "A2"], outcome=["Y1", "Y2"], baseline=["W"]))
    e = r["risk_regimen[plan @ t=2]"]
    f = r.fits["plan @ t=2"]
    risk = (w * b * (1-y)) > 0
    print(opt, r.config.g_bounds, "clipped risky",
          sum(risk & (f.cumulative[:, 1] > f.cumulative_unbounded[:, 1])),
          e.psi, e.inference, e.support.label, e.ci if e.supplies_inference else "-",
          e.node.loadings.nodes)
