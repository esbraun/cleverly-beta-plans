import warnings; warnings.filterwarnings("ignore")
import sys; sys.path[:0]=["rows/X331/evidence"]
import numpy as np, pandas as pd, regret_pilot as r
from sklearn.linear_model import LogisticRegression as LR
from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule, Static
r.BLIPS["k"]=lambda w: .1+0*w
for s in range(12):
    n=2000; rng=np.random.default_rng([3331,s]); x=r.covariates(rng,n,2); g=r.g1(x); a=rng.binomial(1,g)*1.; y=rng.binomial(1,r.q0(a,x,"k"))*1.
    f=pd.DataFrame(dict(W1=x[:,0],W2=x[:,1],A=a,Y=y)); L=lambda: LR(C=np.inf,solver="newton-cholesky",max_iter=200)
    for iv in (None,[Static(0),Static(1)]):
        kw={} if iv is None else dict(interventions=iv); es=["ey_learned_rule"]+([] if iv is None else ["ate_learned_rule"])
        res=TMLE(learned_rule=LearnedRule(),n_folds=10,cv_evaluation=True,estimands=es,outcome_learner=L(),treatment_learner=L(),random_state=s,**kw).fit(f,outcome="Y",treatment="A",covariates=["W1","W2"]).single()
        for nm in res.estimates: q=res[nm].support; print(s,nm[:34],nm[-9:],getattr(q,"label",None),getattr(q,"row",None),str(getattr(q,"reason",""))[:260])
