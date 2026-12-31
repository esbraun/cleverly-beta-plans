import sys,os,warnings,hashlib,pickle
sys.path[:0]=[__import__("os").path.dirname(__import__("os").path.abspath(__file__))]
from crossfit import *; import cleverly, dataclasses
from cleverly.estimators import TMLE,CTMLE
from cleverly.data import CausalData
log=lambda:S.LogisticRegression(C=np.inf,max_iter=2000,tol=1e-9)
def H(r):
    h=hashlib.sha256()
    for k,e in sorted(r.estimates.items()): h.update(repr((k,e.psi,tuple(np.ravel(e.ci)),e.plugin_std_error,e.inference,e.support.label)).encode());h.update(np.asarray(e.influence_curve).tobytes())
    return h.hexdigest()[:12]
f,_=M.draw("two","binary",700,np.random.default_rng([4417,1])); f["wt"]=np.random.default_rng(2).uniform(.3,2,700); f["cl"]=np.arange(700)//7
f["D"]=(np.arange(700)%6!=0)*1.; fm=f.copy(); fm.loc[fm.D==0,"Y"]=np.nan
P={0:"p0",1:"p1"}
def E(k="lin",**kw):
    d=dict(outcome_learner=log(),treatment_learner=log(),cross_fit=False,simultaneous=False,estimands=("ey0","ey1","ate"),random_state=0,**(red(k) if k else {})); d.update(kw); return d
def fit(cls,kw,fr=f,**a): return cls(**kw).fit(fr,outcome="Y",treatment="A",covariates=["V","W"],**a).single()
C={}
for nm,k in (("simple","lin"),("m4flex","q20"),("tree","t40")):
  for dn,dk in (("est",{}),("dec",dict(treatment_probabilities=P))):
    C[f"{nm}-in-{dn}"]=lambda k=k,dk=dk:fit(DRTMLE,E(k),**dk)
    C[f"{nm}-fold-{dn}"]=lambda k=k,dk=dk:fit(DRTMLE,E(k,cross_fit=True,n_folds=5),**dk)
    C[f"{nm}-pool-{dn}"]=lambda k=k,dk=dk:fit(DRTMLE,E(k,cross_fit=True,n_folds=5,reduced_crossfit="pooled"),**dk)
    C[f"{nm}-empty-{dn}"]=lambda k=k,dk=dk:fit(DRTMLE,E(k,guard=()),**dk)
C["simple-w"]=lambda:fit(DRTMLE,E(),weights="wt"); C["simple-cl"]=lambda:fit(DRTMLE,E(),id="cl")
C["tree-w-fold"]=lambda:fit(DRTMLE,E("t40",cross_fit=True,n_folds=5),weights="wt")
C["miss-tree"]=lambda:fit(DRTMLE,E("t40",missingness_learner=log(),max_outer=2),fm,delta="D")
C["obs-tree"]=lambda:fit(DRTMLE,E("t40",estimands=("ey_obs",)))
C["guardQ-simple"]=lambda:fit(DRTMLE,E(guard=("Q",))); C["guardg-simple"]=lambda:fit(DRTMLE,E(guard=("g",)))
C["biv-simple"]=lambda:fit(DRTMLE,E(reduction="bivariate"))
C["biv-tree"]=lambda:fit(DRTMLE,E("t40",reduction="bivariate"))
C["tmle"]=lambda:fit(TMLE,{k:v for k,v in E(None).items()}); C["tmle-dec"]=lambda:fit(TMLE,E(None),treatment_probabilities=P)
C["unset"]=lambda:fit(DRTMLE,E(None)); C["unset-fold"]=lambda:fit(DRTMLE,E(None,cross_fit=True,n_folds=5))
if __name__=="__main__":
    import multiprocessing as mp
    def go(k):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            try: r=C[k](); return k,H(r),[r.estimates[e].support.label[:4] for e in r.estimates][-1],sum("Flexible" in str(x.message) for x in w)
            except Exception as x: return k,type(x).__name__,str(x)[:90],0
    mp.set_start_method("fork")
    with mp.Pool(4) as p:
        for r in p.imap(go,sorted(C)): print(*r,sep="|",flush=True)
