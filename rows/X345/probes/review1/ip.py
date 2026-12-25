import warnings,sys,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.longitudinal import IPSI
from cleverly.inference.influence import supplies_inference
import cleverly.interventions as I
n=600
for kind in ("cost","yesno"):
    out=[];k=0
    for s in range(90):
        rng=np.random.default_rng(s);W=rng.normal(size=n);A=rng.binomial(1,.5,n)
        if kind=="cost": Y=100+np.where(A==1,rng.gamma(2,2.5,n),np.where(rng.random(n)<.002,rng.gamma(4,250,n),0.)); m1,m0=105.,102.
        else: Y=np.where(A==1,rng.binomial(1,.02,n),rng.binomial(1,.005,n)); m1,m0=.02,.005
        if np.unique(Y[A==0]).size>1: continue
        k+=1; kk=dict(outcome_learner=Lin() if kind=="cost" else Log(),pseudo_learner=Lin(),treatment_learner=Log(),random_state=1,n_folds=2)
        if kind=="cost": kk["q_bounds"]=(0,3100)
        r=IPSI({"up":I.Incremental(2.),"down":I.Incremental(.25)},reference="down",**kk).fit(pd.DataFrame(dict(W=W,L=rng.normal(size=n),A=A,Y=Y)),outcome="Y",treatment=["A"],baseline=["W"],time_varying=[["L"]])
        t={"ey_regimen[up]":2/3*m1+1/3*m0,"ey_regimen[down]":.2*m1+.8*m0}
        for q,v in t.items():
            e=r.estimates[q]; sh=supplies_inference(e.inference); lo,hi=e.ci if sh else (np.nan,)*2; out.append((q,sh,sh and lo<=v<=hi))
    print(kind,"constant-level draws",k,{q:("shown",sum(o[1] for o in out if o[0]==q),"covered",sum(o[2] for o in out if o[0]==q)) for q in t})
