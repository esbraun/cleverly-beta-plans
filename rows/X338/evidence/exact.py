"""A finite law whose nuisances are all cell means: does the gap survive correct outcome models, and does the row-wise rule hold?
python exact.py SRC BOUND A0 SHIFT N REPS   (treatment log-odds A0 + SHIFT*S + .6 W + .6 L; P(S=1)=.2; W in -1,0,1)
Rule: a cell's share is max(share of read rows, squared-loading share); terms are stratum plan contrasts."""
import os,sys,warnings
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
src,bound,a0,sh,n,reps=sys.argv[1:]; a0,sh,n,reps=float(a0),float(sh),int(n),int(reps)
sys.path.insert(0,src)
from concurrent.futures import ProcessPoolExecutor
import itertools,numpy as np,pandas as pd
from scipy.special import expit
from sklearn.base import BaseEstimator,RegressorMixin,ClassifierMixin
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal.estimator import _clipped_prefix as CP
from cleverly.msm import MSM
class _M(BaseEstimator):
    def fit(self,X,y,sample_weight=None):
        X=np.asarray(X,float); y=np.asarray(y,float); w=np.ones(len(y)) if sample_weight is None else np.asarray(sample_weight,float)
        self.classes_=np.array([0,1]); u,i=np.unique(X.round(9),axis=0,return_inverse=True); i=i.ravel()
        self.t_=dict(zip(map(tuple,u),np.bincount(i,w*y)/np.bincount(i,w))); self.g_=np.average(y,weights=w); return self
    def _m(self,X):
        u,i=np.unique(np.asarray(X,float).round(9),axis=0,return_inverse=True); return np.array([self.t_.get(tuple(r),self.g_) for r in u])[i.ravel()]
class R(RegressorMixin,_M):
    def predict(self,X): return self._m(X)
class C(ClassifierMixin,_M):
    def predict_proba(self,X): p=self._m(X); return np.column_stack([1-p,p])
    def predict(self,X): return (self._m(X)>.5).astype(int)
P={"never":(0,0),"always":(1,1)}
def pl(W,A1): return expit(-.2+.6*W+.8*A1)
def py(S,W,A1,L,A2): return expit(-.5+.7*W+.4*A1+.5*A2+.6*L+.3*S)
def law(n,g):
    S=(g.random(n)<.2).astype(int); W=g.integers(-1,2,n); a=a0+sh*S+.6*W
    A1=(g.random(n)<expit(a)).astype(int); L=(g.random(n)<pl(W,A1)).astype(int); A2=(g.random(n)<expit(a+.6*L)).astype(int)
    return pd.DataFrame(dict(S=S,W=W,A1=A1,L2=L,A2=A2,Y=(g.random(n)<py(S,W,A1,L,A2)).astype(int)))
def mean(s,v): return np.mean([pl(w,v)*py(s,w,v,1,v)+(1-pl(w,v))*py(s,w,v,0,v) for w in (-1,0,1)])
T=("S0","S1","always:S0","always:S1")
def X(l,h,w):
    s=np.asarray(w.S,float); t=float(str(l)=="always"); return np.column_stack([1-s,s,t*(1-s),t*s])
def one(s):
    warnings.simplefilter("ignore"); d=law(n,np.random.default_rng([79,s]))
    f=LTMLE(P,reference=None,msm=MSM(design=X,terms=T,design_kind="known"),g_bounds=bound if bound=="auto" else (float(bound),1.),n_folds=1,outcome_learner=C(),pseudo_learner=R(),treatment_learner=C(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["S","W"],time_varying=[[],["L2"]])
    m=f.repeats[0].msm_fits[0]; L=np.abs(np.einsum("jk,ick->icj",np.linalg.inv(m.projection.jacobian),np.asarray(m.model.weighted_design))); mx=L.max((0,1)); r=[]
    for j,(k,e) in enumerate(f.estimates.items()):
        share=whole=0.
        for c,x in enumerate(m.fits):
            if L[:,c,j].max()<=1e-9*mx[j]: continue
            for nd in x.scored_nodes:
                q=np.asarray(nd.trained_on); cl=np.asarray(CP(x.cumulative_unbounded,x.cumulative,nd.time,nd.trained_on),float); w=L[q,c,j]
                whole=max(whole,cl.mean()); share=max(share,cl[w>1e-9*mx[j]].mean(),(w*w*cl).sum()/(w*w).sum())
        r.append(dict(k=k[12:-1],psi=e.psi,lo=e.plugin_interval[0],hi=e.plugin_interval[1],se=e.plugin_std_error,share=share,whole=whole))
    return r
if __name__=="__main__":
    TR={f"always:S{s}":mean(s,1)-mean(s,0) for s in (0,1)}
    with ProcessPoolExecutor(4) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=5) for a in z])
    print(sys.argv[2:])
    for k,g in D.groupby("k"):
        t=TR.get(k)
        if t is None: continue
        c=lambda q: f"{((q.lo<=t)&(q.hi>=t)).mean():.3f} ({len(q)})" if len(q) else "none"
        print(f"{k} coverage {c(g)} SE/SD {np.sqrt((g.se**2).mean())/g.psi.std():.3f} bias/SD {(g.psi.mean()-t)/g.psi.std():+.2f} share {g.share.mean():.3f}, whole plan {g.whole.mean():.3f} (above 5% in {(g.whole>.05).mean():.3f}); withheld {(g.share>.05).mean():.3f}; kept covers {c(g[g.share<=.05])}")
