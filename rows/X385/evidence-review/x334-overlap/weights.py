import sys,warnings,numpy as np,pandas as pd; warnings.simplefilter('ignore')
from collections import Counter
from cleverly.longitudinal import LTMLE,DynamicRegimen
import cleverly.longitudinal.estimator as E
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.dummy import DummyClassifier
E._level_details=lambda *a,**k:()
# n subjects, S=1 for the few heavy ones; rule treats S=1; never/always as reference
m,wt,p,R=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); n=400; p0=.1
out=Counter()
rng=np.random.default_rng(7); got=0
S=np.r_[np.ones(2*m),np.zeros(n)].astype(int); A=np.r_[np.tile([1,0],m),np.tile([1,0],n//2)]; w=np.where(S==1,wt,1.)
risk=np.where(S==1,np.where(A==1,p,.1),.1); sw=w[S==1].sum()/w.sum()
T={"mix":sw*p+(1-sw)*.1,"never":.1,"always":sw*p+(1-sw)*.1}
while got<R:
    y=rng.binomial(1,risk).astype(float); h=y[(S==1)&(A==1)]
    if 0<h.sum()<m or not 0<y[(S==0)&(A==1)].sum() or not y[(S==0)&(A==0)].sum(): continue
    got+=1; f=pd.DataFrame(dict(S=S,A=A,w=w,Y=y))
    for ref in("never","always"):
        r=LTMLE({"mix":DynamicRegimen("mix",(lambda h:h["S"],),rule_kind="known"),ref:DynamicRegimen(ref,(int(ref=="always"),))},reference=ref,outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),n_folds=1,random_state=0).fit(f,outcome="Y",treatment=["A"],baseline=["S"],time_varying=[[]],weights="w")
        e=next(e for e in r.estimates.values() if e.components is not None and e.scale=="difference"); t=T["mix"]-T[ref]
        if e.supplies_inference: out[ref,e.ci[0]<=t<=e.ci[1],"added" if e._added else "plain"]+=1; out[ref,e.support.label]+=1
        else: out[ref,e.inference]+=1
    e=next(e for q,e in r.estimates.items() if "mix" in q and e.components is None)
    out["mean",bool(e.supplies_inference and e.ci[0]<=T["mix"]<=e.ci[1])]+=1
print(sys.argv[1:],{str(k):v for k,v in out.items()},flush=True)
