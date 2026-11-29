"""Population limits with the study's spline h, r at their (near) KL-projection limit instead of the truth."""
import warnings, time, numpy as np
warnings.simplefilter("ignore")
from scipy.special import logit
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
from cleverly.estimators.mediation import MediationTMLE
from tests.unit import test_mediation_static_design as dt
class Fixed:
    def __init__(self, model): self.model=model
    def get_params(self, deep=True): return {"model": self.model}
    def set_params(self, **k): self.model=k["model"]; return self
    def fit(self, X, y, sample_weight=None): self.classes_=np.array([0,1]); return self
    def predict_proba(self, X): return self.model.predict_proba(X)
    def predict(self, X): return self.model.predict_proba(X)[:,1]
from sklearn.base import ClassifierMixin, BaseEstimator
class FixedC(ClassifierMixin, BaseEstimator):
    def __init__(self, key=""): self.key=key
    def fit(self, X, y, sample_weight=None): self.classes_=np.array([0,1]); return self
    def predict_proba(self, X): return STORE[self.key].predict_proba(X)
    def predict(self, X): return STORE[self.key].predict_proba(X)[:,1]
STORE={}
N=300_000
for name in ("S","S0"):
    m=law.LAWS[name]; fr=m.draw(N, 12345)
    t=time.time()
    xh=fr[["M1","M2","W1","W2","W3"]].to_numpy()
    h=law.SplineLogistic(interact=0).fit(xh, fr["A"].to_numpy()); STORE[name+"h"]=h
    th=m.h1(xh[:,0],xh[:,1],xh[:,2],xh[:,3],xh[:,4])
    eh=logit(np.clip(h.predict_proba(xh)[:,1],1e-9,1-1e-9))-logit(th)
    msg=f"{name}: h logit err RMS {np.sqrt(np.mean(eh**2)):.4f} max {np.abs(eh).max():.3f}"
    if m.has_z:
        xr=fr[["A","M1","M2","W1","W2","W3"]].to_numpy()
        r=law.SplineLogistic(interact=1).fit(xr, fr["Z"].to_numpy()); STORE[name+"r"]=r
        tr=m.r1(xr[:,0],xr[:,1],xr[:,2],xr[:,3],xr[:,4],xr[:,5])
        er=logit(np.clip(r.predict_proba(xr)[:,1],1e-9,1-1e-9))-logit(tr)
        msg+=f"; r logit err RMS {np.sqrt(np.mean(er**2)):.4f} max {np.abs(er).max():.3f}"
    print(msg, f"({time.time()-t:.0f}s)", flush=True)
    model,data,wts=dt._grid(name)
    sds=dt._effect_sds(name)
    truth=np.array([study.truths(name)[e] for e in law.effect_names(m)])
    cells=["truth"]+[c for c in study.CELLS[name] if c not in study.SHARED_FITS and not any(t[0] in "hr" for t in law.tags(c))]
    for cell in cells:
        kw=law.learners(model, cell, population=True)
        kw["mediated_treatment_learner"]=FixedC(name+"h")
        if m.has_z: kw["mediated_intermediate_learner"]=FixedC(name+"r")
        est=MediationTMLE(functional="interventional" if model.has_z else "natural", cross_fit=False, n_folds=law.N_FOLDS, g_bounds=law.BOUND, q_bounds=(0.0,1.0) if model.continuous else None, random_state=0, **kw)
        res=est.fit(data)
        eff=law.effect_names(m)
        lim=(np.array([res[e].psi for e in eff])-truth)/sds
        decl=np.array(study.LIMITS[name].get(cell,(0,0,0)))
        extra=""
        if cell=="truth":
            se=np.array([dt._sd(name,res[e].influence_curve) for e in eff])/sds
            extra=f"  IC SD/eff {np.round(se,3)}"
        print(f"  {name} {cell:8s} limit {np.round(lim,3)} declared {decl} diff {np.round(lim-decl,3)}{extra}", flush=True)
