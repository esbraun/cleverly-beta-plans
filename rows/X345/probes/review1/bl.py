import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.longitudinal import BlipProjection,LTMLE
from cleverly.inference.influence import supplies_inference
n=600
for const,tag in ((5.,"interior"),(0.,"end")):
    rng=np.random.default_rng(0);W=rng.normal(size=n);A=rng.binomial(1,.5,n);Y=np.where(A==1,const+rng.gamma(2,2.5,n),const)
    d=pd.DataFrame(dict(W=W,L=rng.normal(size=n),A=A,Y=Y))
    try:
        r=BlipProjection([1],outcome_learner=Lin(),treatment_learner=Log(),n_folds=2,random_state=0,q_bounds=(0,100)).fit(d,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[["L"]])
        print(tag,{q:(e.inference,round(e.psi,3),round(e.plugin_std_error,3)) for q,e in r.estimates.items()})
    except Exception as x: print(tag,type(x).__name__,str(x)[:300])
hit=k=0
for s in range(60):
    rng=np.random.default_rng(s);W=rng.normal(size=n);A=rng.binomial(1,.5,n);Y=100+np.where(A==1,rng.gamma(2,2.5,n),np.where(rng.random(n)<.002,rng.gamma(4,250,n),0.))
    if np.unique(Y[A==0]).size>1: continue
    r=BlipProjection([1],outcome_learner=Lin(),treatment_learner=Log(),n_folds=2,random_state=0,q_bounds=(0,3100)).fit(pd.DataFrame(dict(W=W,L=rng.normal(size=n),A=A,Y=Y)),outcome="Y",treatment=["A"],baseline=["W"],time_varying=[["L"]])
    e=next(iter(r.estimates.values())); k+=1; sh=supplies_inference(e.inference); hit+=bool(sh and e.ci[0]<=3<=e.ci[1])
print("blip draws with constant arm",k,"covered",hit,e.inference)
