"""pk.py OUT SEC SEED0 cfgs: the same configs through the package (own drawing), contrasts with both static regimes"""
import os,sys,time,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
sys.path.insert(0,"."); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, sim
from scipy.special import expit
from sklearn.base import BaseEstimator, ClassifierMixin
from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule, Static
import cleverly.estimators._nuisance as N
class L(ClassifierMixin,BaseEstimator):
    """design is (A, W); any learner of sim.learn"""
    def __init__(self,kind="main"): self.kind=kind
    def fit(self,X,y,sample_weight=None):
        X=np.asarray(X,float); y=np.asarray(y,float); self.classes_=np.array([0,1]); a=X[:,0]; W=X[:,1:]; n=len(y)
        if self.kind.startswith("pre"):
            q0,q1=sim.learn(self.kind,W,a,y,np.ones((n,1))); self.m=(q0[0,0],q1[0,0]); return self
        D=np.column_stack([np.ones(n),W]); 
        F=[sim.fits(d,y,np.ones((n,1))) for d in ([np.column_stack([D,a[:,None]*D])] if self.kind=="main" else [D,np.column_stack([D,a]),np.column_stack([D,a[:,None]*D])])]
        k=D.shape[1]
        if self.kind=="main": b=F[0][0][:,0]
        else:
            c=np.log(n) if self.kind=="bic" else 2.
            j=int(np.argmax([2*f[1][0]-c*len(f[0]) for f in F])); b=np.zeros(2*k); b[:len(F[j][0])]=F[j][0][:,0]
        self.b=b; return self
    def predict_proba(self,X):
        X=np.asarray(X,float); a=X[:,0]
        if self.kind.startswith("pre"): p=np.where(a==1,self.m[1],self.m[0])
        else:
            D=np.column_stack([np.ones(len(X)),X[:,1:]]); k=D.shape[1]; p=expit(D@self.b[:k]+a*(D@self.b[k:]))
        return np.column_stack([1-p,p])
SLAB=[]
def one(rng,cfg,tr,seed):
    kind,shape,c,g,n,p,V,base=cfg; x,gg,a,y=sim.draw(rng,n,p,shape,c,g,base)
    W=[f"W{i}" for i in range(p)]; f=pd.DataFrame(x,columns=W); f["A"]=a; f["Y"]=y
    res=TMLE(learned_rule=LearnedRule(),n_folds=V,cv_evaluation=True,g_bounds="auto",interventions=[Static(0),Static(1)],estimands=["ey_optimal_rule","ate_optimal_rule"],outcome_learner=L(kind),random_state=seed).fit(f,outcome="Y",treatment="A",covariates=W,treatment_probabilities=np.column_stack([1-gg,gg])).single()
    at=np.empty(n,int); fo=res.repeats[0].nuisance.folds.assignment; at=np.asarray(fo)
    q=[]
    for v in np.unique(at):
        m=L(kind).fit(np.column_stack([a,x])[at!=v],y[at!=v]); q.append([m.predict_proba(np.column_stack([np.full(n,h),x]))[:,1] for h in (0.,1.)])
    b=np.array(q)[:,1].T-np.array(q)[:,0].T; m=b.mean(1); s=np.sqrt(((b-m[:,None])**2).sum(1)); r=abs(m)/np.where(s>1e-12,s,1)
    tail=np.where(s>1e-12,sim.norm.cdf(-r),np.where(abs(m)>1e-12,0.,.5)); hat=np.mean(abs(m)*tail); U=2*tail.mean()
    o=dict(hat=hat,U=U)
    for nm,e in res.estimates.items():
        j=0 if nm.startswith("ey_optimal") else 1 if "always 0" in nm else 2 if "always 1" in nm else None
        if j is None or nm.startswith("ey_known"): continue
        t=tr[0]-(tr[j] if j else 0); lo,hi=e.ci if np.isfinite(e.psi) else (np.nan,np.nan); 
        try: se=e.std_error
        except Exception: se=np.nan
        o|={f"psi{j}":e.psi,f"se{j}":se,f"lo{j}":lo,f"hi{j}":hi,f"t{j}":t,f"status{j}":str(e.support.label if e.support is not None else None),f"scale{j}":e.interval_scale,f"inf{j}":str(e.inference)}
    return o
if __name__=="__main__":
    out,sec,seed0,cf=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(",")
    allr=[]
    for i,s in enumerate(cf):
        cfg=sim.parse(s); tr=sim.truth(cfg[1],cfg[2],cfg[7]); t0=time.time(); k=0
        while time.time()-t0<sec/len(cf): allr.append(one(np.random.default_rng([seed0,i,k]),cfg,tr,k)|{"cfg":s}); k+=1
        pd.DataFrame(allr).to_csv(out,index=False)
