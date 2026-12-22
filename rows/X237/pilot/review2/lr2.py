import sys,os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
sys.path.insert(0,"/home/user/cleverly-tmle")
import warnings, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.special import expit
from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule
from cleverly.learners import GLM
from cleverly._support import nuisance_class
from tests.studies._learned_rule_in_sample_law import InteractionLogistic
# T43's own learner class: a marked class, so the plan counts its INPUT columns: A + 5 = 6
P=5; n=2000; pr=lambda A,w: expit(-.3+.3*w+A*(.1+.4*w))
def one(i):
    rng=np.random.default_rng([981,43,i]); x=rng.normal(size=(n,P)); a=rng.binomial(1,.5,n); y=(rng.random(n)<pr(a,x[:,0])).astype(int)
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(P)]); cov=list(f); f["A"]=a; f["Y"]=y
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        q=InteractionLogistic().fit(np.column_stack([a,x]),y); z=np.random.default_rng([7,i]).normal(size=(40000,P)); o=np.ones(40000)
        d=q.predict_proba(np.column_stack([o,z]))[:,1]>q.predict_proba(np.column_stack([0*o,z]))[:,1]
        t=np.where(d,pr(1,z[:,0]),pr(0,z[:,0])).mean()
        r=TMLE(outcome_learner=InteractionLogistic(),treatment_learner=GLM(),learned_rule=LearnedRule(),random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov).single()
    e=[v for k,v in r.estimates.items() if "rule" in k][0]
    return dict(err=e.psi-t,se=e.std_error,hit=e.ci[0]<=t<=e.ci[1],lab=e.support.label,row=e.support.row,k=q.model_[-1].coef_.size)
if __name__=="__main__":
    print("class",nuisance_class(InteractionLogistic()))
    with ProcessPoolExecutor(2) as ex: g=pd.DataFrame(ex.map(one,range(600),chunksize=4))
    print("inputs",P+1,"fitted columns",g.k.iloc[0],"cover",round(g.hit.mean(),3),"SE/SD",round(np.sqrt((g.se**2).mean())/g.err.std(),3),"bias/SD",round(g.err.mean()/g.err.std(),2),"supported",(g.lab=="supported").mean(),g.row.iloc[0])
