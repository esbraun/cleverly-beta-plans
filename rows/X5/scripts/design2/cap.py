import warnings, numpy as np
warnings.simplefilter("ignore")
from tests.studies import _mediation_static_law as law
from cleverly.estimators.mediation import MediationTMLE
SEEN={}
class Cap(law.SplineLogistic):
    def fit(self, X, y, sample_weight=None):
        SEEN.setdefault(self.interact, []).append((np.asarray(X).shape, None if sample_weight is None else float(np.mean(sample_weight))))
        self.X0=np.asarray(X)[:3]; SEEN[('x',self.interact)]=np.asarray(X)[:2]
        return super().fit(X,y,sample_weight)
m=law.LAWS["S"]; fr=m.draw(2000,5)
kw=law.learners(m,"truth"); kw["mediated_treatment_learner"]=Cap(0); kw["mediated_intermediate_learner"]=Cap(1)
res=MediationTMLE(functional="interventional", cross_fit=True, n_folds=10, g_bounds=law.BOUND, random_state=0, **kw).fit(law.mediation_data(m,fr))
for k,v in SEEN.items(): print(k, v if isinstance(k,tuple) else (v[:2], len(v)))
print(fr.head(2).to_string())
