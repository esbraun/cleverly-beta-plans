import sys, os, warnings; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "probes")); warnings.simplefilter("ignore")
import numpy as np, _law as L
from cleverly import CausalStudy, ModifiedTreatmentPolicyEffect as MTPE
from cleverly.interventions import Shift
from sklearn.linear_model import LogisticRegression, LinearRegression
base = L.draw(1500, 21)
P = lambda: MTPE([Shift(0.0, cap=None), Shift(0.5, cap=None)])
class Spy(LogisticRegression):
    calls = []
    def predict(self, X): Spy.calls.append("predict"); return super().predict(X)
    def predict_proba(self, X): Spy.calls.append("proba"); return super().predict_proba(X)
for lab, f, kw in [("binary", base, {}), ("bounded", base.assign(Y=0.3 + 0.4 * base.Y), {"q_bounds": (0.3, 0.7)})]:
    for cf in (False, True):
        Spy.calls = []
        r = CausalStudy(f, design=L.design()).estimate(P(), outcome_learner=Spy(C=1e6, max_iter=2000), treatment_learner=LogisticRegression(C=1e6, max_iter=2000), random_state=4, cross_fit=cf, **kw)
        fr = r.to_frame(); print(lab, "cross_fit", cf, round(fr.psi.iloc[0], 5), round(fr.std_err.iloc[0], 5), "outcome calls:", sorted(set(Spy.calls)))
