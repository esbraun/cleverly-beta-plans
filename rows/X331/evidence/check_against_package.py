import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, regret_pilot as r
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule
def prod(x): x=np.asarray(x,float); return np.column_stack([x,x[:,:1]*x[:,1:]])
import time
for seed in range(3):
    n,p=2000,8; rng=np.random.default_rng([331,seed,n,p]); x=r.covariates(rng,n,p); a=rng.binomial(1,r.g1(x)).astype(float); y=rng.binomial(1,r.q0(a,x,"non_exceptional")).astype(float)
    folds=rng.permutation(n)%10
    f=pd.DataFrame(x,columns=[f"W{i}" for i in range(p)]); f["A"]=a; f["Y"]=y
    g=r.g1(x); t=time.time()
    L=make_pipeline(FunctionTransformer(prod),LogisticRegression(C=np.inf,solver="newton-cholesky",max_iter=200))
    res=TMLE(learned_rule=LearnedRule(),n_folds=10,cv_evaluation=True,g_bounds="auto",estimands=["ey_optimal_rule"],outcome_learner=L,random_state=seed).fit(f,outcome="Y",treatment="A",covariates=[f"W{i}" for i in range(p)],treatment_probabilities=np.column_stack([1-g,g])).single()
    e=res["ey_optimal_rule[learned rule]"]
    fo=None
    for path in ("nuisance","nuisances"):
        obj=getattr(res,path,None)
        if obj is not None:
            fo=getattr(obj,"folds",None)
    folds=np.asarray(res.repeats[0].folds.assignment if hasattr(res.repeats[0],"folds") and hasattr(res.repeats[0].folds,"assignment") else res.repeats[0].nuisance.folds.assignment)
    print("package",e.psi,np.sqrt(e.variance) if hasattr(e,"variance") else e,e.ci,time.time()-t)
    print("copy   ",*r.estimate(x,a,y,folds,"main")[:2])
