"""Law H: a finite law for BlipProjection, every nuisance a cell mean, the coefficients of visit 2 on (1, W).
python blip_exact.py SRC BOUND C0 A2 N REPS
W in -1,0,1; A1 a fair coin; stay log-odds C0 + 1.0 W; L binary; A2 log-odds A2 + .8 W ("coin": .5). Two folds.
Shares: the three sources of plan section 2, each the larger of the plain and the squared-loading share."""
import os,sys,warnings,itertools
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
src,bound,c0,a2,n,reps=sys.argv[1:]; c0,n,reps=float(c0),int(n),int(reps); a2=None if a2=="coin" else float(a2)
sys.path.insert(0,src)
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd
from scipy.special import expit
from sklearn.base import BaseEstimator,RegressorMixin,ClassifierMixin
from cleverly.longitudinal import BlipProjection
from cleverly.longitudinal.estimator import _clipped_prefix as CP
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
pc=lambda W: expit(c0+1.0*W)
pl=lambda W,A1: expit(-.2+.6*W+.8*A1)
pa=lambda W: expit(a2+.8*W) if a2 is not None else np.full(np.shape(W),.5)
py=lambda W,A1,L,A2: expit(-.5+.5*W+.4*A1+.5*A2+.6*L+.6*A2*W)
def law(n,g):
    W=g.integers(-1,2,n); A1=(g.random(n)<.5).astype(int); C1=(g.random(n)<pc(W)).astype(float); L=(g.random(n)<pl(W,A1)).astype(float)
    A2=(g.random(n)<pa(W)).astype(int); Y=(g.random(n)<py(W,A1,L,A2)).astype(float); m=C1==0
    return pd.DataFrame(dict(W=W,A1=A1,C1=C1,L2=np.where(m,np.nan,L),A2=np.where(m,np.nan,A2),C2=np.where(m,np.nan,1.),Y=np.where(m,np.nan,Y)))
def truth():
    M=np.zeros((2,2)); b=np.zeros(2)
    for w,a,l in itertools.product((-1,0,1),(0,1),(0,1)):
        p=(1/3)*.5*(pl(w,a) if l else 1-pl(w,a)); f=np.array([1.,w]); M+=p*np.outer(f,f); b+=p*f*(py(w,a,l,1)-py(w,a,l,0))
    return np.linalg.solve(M,b)
def big(cl,l): return max(cl.mean(),(l*l*cl).sum()/(l*l).sum()) if len(cl) else 0.
def one(s):
    warnings.simplefilter("ignore"); d=law(n,np.random.default_rng([80,s]))
    f=BlipProjection(features={2:["W"]},g_bounds=bound if bound=="auto" else (float(bound),1.),n_folds=2,outcome_learner=C(),pseudo_learner=R(),treatment_learner=C(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
    rows=(d.C1==1).to_numpy(); ck=f.retention.factors[:,0]<f.retention.cumulative[:,0]-1e-12
    phi=np.column_stack([np.ones(rows.sum()),d.W.to_numpy()[rows]]); L=np.linalg.solve(np.asarray(f.prefix_fits[1].means[2:])[[0,1,1,2]].reshape(2,2),phi.T).T; r=[]
    for j,(k,e) in enumerate(x for x in f.items() if x[0].startswith("blip_projection[A2")):
        own=max(big(np.asarray(CP(c.cumulative_unbounded,c.cumulative,nd.time,nd.trained_on),float),L[np.asarray(nd.trained_on),j]) for c in f.node_fits[1].msm_fits[0].fits for nd in c.scored_nodes)
        r.append(dict(j=j,k=k,psi=e.psi,lo=e.plugin_interval[0],hi=e.plugin_interval[1],se=e.plugin_std_error,own=own,ret=max(big(ck[rows].astype(float),L[:,j]),ck[rows].mean())))
    return r
if __name__=="__main__":
    t_=truth()
    with ProcessPoolExecutor(4) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=5) for a in z])
    print(sys.argv[2:],"truth",t_.round(4))
    for (j,k),g in D.groupby(["j","k"]):
        t=t_[j]; print(f"{k} coverage {((g.lo<=t)&(g.hi>=t)).mean():.3f} SE/SD {np.sqrt((g.se**2).mean())/g.psi.std():.3f} bias/SD {(g.psi.mean()-t)/g.psi.std():+.2f}; share own cells {g.own.mean():.3f}, retention {g.ret.mean():.3f}; withheld {((g.own>.05)|(g.ret>.05)).mean():.3f}")
