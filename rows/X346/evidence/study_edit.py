"""The study route: the frame edited between CausalStudy(...) and estimate(), and after the fit."""
import warnings; warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
f, _ = make_linear_ate(n=600, seed=3); d = f.copy()
s = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
go = lambda: s.identify(ATE()).estimate(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
r = go(); print("first estimate", round(r.psi(), 4))
rep = lambda r: [round(float(x), 4) for x in __import__("numpy").ravel([t.statistic if hasattr(t, "statistic") else 0 for t in getattr(r.assess, "x", [])])]
d.loc[d.A == 1, "Y"] = 0.0
print("same study, second estimate after df.loc edit", round(go().psi(), 4), "| kept result's refit", round(r.estimator.refit(r.data)["ate"].psi, 4))
