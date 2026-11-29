import time, warnings, sys; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
from cleverly.estimators.mediation import MediationTMLE
m=law.LAWS[sys.argv[2]]; nm=law.effect_names(m)
eff=np.array([study.EFFICIENCY_BOUNDS[f"{m.name}_{e}"] for e in nm])
class Pen(law.SplineLogistic):
    def fit(self, X, y, sample_weight=None):
        if hasattr(self,"splines_"): del self.splines_
        self.model_=LogisticRegression(C=1.0,max_iter=5000).fit(self._design(X),np.asarray(y).astype(int),sample_weight=sample_weight)
        self.classes_=self.model_.classes_; return self
def eng(arm, seed):
    kw=law.learners(m,"truth")
    if arm=="oracle_h": kw["mediated_treatment_learner"]=law.Oracle(m.name,"h")
    if arm=="oracle_r": kw["mediated_intermediate_learner"]=law.Oracle(m.name,"r")
    if arm=="C=1": 
        kw["mediated_treatment_learner"]=Pen(interact=0)
        if m.has_z: kw["mediated_intermediate_learner"]=Pen(interact=1)
    return MediationTMLE(functional="interventional" if m.has_z else "natural",cross_fit=True,n_folds=law.N_FOLDS,g_bounds=law.BOUND,random_state=seed,**kw)
n=2000; R=int(sys.argv[1]); arms=sys.argv[3].split(",")
out={a:[] for a in arms}
for r in range(R):
    d=law.mediation_data(m,m.draw(n, 9000+r))
    for a in arms:
        res=eng(a,r).fit(d); out[a].append([res[e].std_error for e in nm])
for a,v in out.items():
    v=np.array(v); print(m.name,a,"R",R,"meanSE/eff",np.round(v.mean(0)/(eff/np.sqrt(n)),3),"+-",np.round(v.std(0)/np.sqrt(R)/(eff/np.sqrt(n)),3))
