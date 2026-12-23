import sys,warnings; root=sys.argv[1]; sys.path[:0]=[root,root+"/src"]; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, cleverly; assert cleverly.__file__.startswith(root+"/")
from sklearn.linear_model import LogisticRegression as L
from cleverly.estimators import TMLE
def data(n,treated,seed):
    g=np.random.default_rng(seed); W=g.normal(size=(n,2)); A=np.zeros(n); A[g.permutation(n)[:treated]]=1
    p=1/(1+np.exp(-(.2+.5*A+.4*W[:,0]))); return pd.DataFrame(dict(W1=W[:,0],W2=W[:,1],A=A,Y=(g.random(n)<p)*1.))
def go(tag,treated=20,seed=3,**k):
    r=TMLE(outcome_learner=L(),treatment_learner=L(),simultaneous=False,random_state=0,**k).fit(data(1000,treated,seed),outcome="Y",treatment="A",covariates=["W1","W2"]).single()
    f=lambda s:f"{s.label}/{s.row}"
    print("##",tag,"treated",treated)
    for n,e in r.estimates.items():
        print("  ",n,"result",e.inference,f(e.support),"| draws",[f(d.estimates[n].support) if d.estimates else None for d in r.repeats],"| cv",None if r.cv_targeting is None else (f(r.cv_targeting.fold_evaluated[n].support),f(r.cv_targeting.pooled[n].support)))
    if "ey[1]" in r.estimates:
        try: e=r.ratio("ey[1]","ey[0]"); print("   ratio",e.inference,f(e.support),"|",e.support.reason[:260])
        except Exception as x: print("   ratio",type(x).__name__,str(x)[:120])
E2=("ate","ey")
cv=dict(cross_fit=True,cv_evaluation=True,n_folds=2,estimands=E2)
for t in (20,400):
    go("T04",t,targeting_scheme="fold",**cv); go("T03",t,**cv)
    go("in-sample",t,cross_fit=False,estimands=E2); go("stacked",t,cross_fit=True,n_folds=5,estimands=E2); go("repeats3",t,cross_fit=True,n_folds=5,repeats=3,estimands=E2)
