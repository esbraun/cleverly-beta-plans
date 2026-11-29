"""Grid IC SD of the truth cell with h, r fitted (C = SPLINE_C) on one training-size sample."""
import warnings, numpy as np
warnings.simplefilter("ignore")
from sklearn.base import ClassifierMixin, BaseEstimator
from cleverly.estimators.mediation import MediationTMLE
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
from tests.unit import test_mediation_static_design as dt
STORE={}
class FixedC(ClassifierMixin, BaseEstimator):
    def __init__(self, key=""): self.key=key
    def fit(self, X, y, sample_weight=None): self.classes_=np.array([0,1]); return self
    def predict_proba(self, X): return STORE[self.key].predict_proba(X)
name="S"; m=law.LAWS[name]; model,data,w=dt._grid(name); sds=dt._effect_sds(name); eff=law.effect_names(m)
for C in (1.0, 1e4):
    law.SPLINE_C=C
    for ntr in (450, 1800, 7200, 300000):
        vals=[]
        for s in range(4 if ntr<300000 else 1):
            fr=m.draw(ntr, 777+s)
            STORE["h"]=law.SplineLogistic(0).fit(fr[["M1","M2","W1","W2","W3"]].to_numpy(), fr["A"].to_numpy())
            STORE["r"]=law.SplineLogistic(1).fit(fr[["A","M1","M2","W1","W2","W3"]].to_numpy(), fr["Z"].to_numpy())
            kw=law.learners(model,"truth",population=True); kw["mediated_treatment_learner"]=FixedC("h"); kw["mediated_intermediate_learner"]=FixedC("r")
            res=MediationTMLE(functional="interventional", cross_fit=False, n_folds=10, g_bounds=law.BOUND, random_state=0, **kw).fit(data)
            vals.append([dt._sd(name,res[e].influence_curve) for e in eff]/sds)
        print(f"C={C:g} train n={ntr}: grid IC SD/eff mean {np.round(np.mean(vals,0),3)} range {np.round(np.min(vals,0),3)}-{np.round(np.max(vals,0),3)}", flush=True)
