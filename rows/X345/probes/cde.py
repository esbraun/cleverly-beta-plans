"""Coverage of the direct effect at M=1 when arm 0 has no event there. usage: cde.py SEED0 REPS"""
import sys,warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.inference.influence import supplies_inference
s0,R=map(int,sys.argv[1:]); L=lambda:LogisticRegression()
for s in range(s0,s0+R):
    rng=np.random.default_rng(s);n=1000;W=rng.normal(size=n);A=rng.binomial(1,.5,n);M=rng.binomial(1,.3,n)
    p=np.where(M==1,np.where(A==1,.2,.02),.3);Y=rng.binomial(1,p); z=int(Y[(A==0)&(M==1)].sum()==0)
    r=TMLE(estimands=("ate","att","ey0"),outcome_learner=L(),treatment_learner=L(),random_state=s,n_folds=2,simultaneous=False).fit(pd.DataFrame(dict(W=W,A=A,M=M,Y=Y)),outcome="Y",treatment="A",covariates=["W"],intermediate="M")[1.0]
    for k,t in (("ate",.18),("att",.18),("ey0",.02)):
        e=r[k]; sh=supplies_inference(e.inference); print(s,z,k,e.psi,e.plugin_std_error,int(sh),int(sh and e.ci[0]<=t<=e.ci[1]),str(e.support.label)+"|"+e.inference,sep=",")
