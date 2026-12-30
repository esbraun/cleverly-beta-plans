import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
import cleverly.longitudinal as L
from cleverly.interventions import Incremental
N="constant_node_plugin"; bad=tot=held=0
for seed in range(24):
    r=np.random.default_rng(seed); n=500
    w=r.normal(size=n);a=r.integers(0,2,n);b=r.integers(0,2,n)
    y=r.gamma(2,2.5,n); wt=r.uniform(.5,2,n); which=[(0,0),(1,1),None][seed%3]; one=seed%2
    if which:
        m=(a==which[0])&(b==which[1]); y[m]=[0.,5.,100.][seed%3 if seed%5 else 1]
        k=np.flatnonzero(m)
        if one: wt[k[0]]=0;y[k[0]]=33.
        if seed%4==3: y[k[1]]+=1e-6
    d=pd.DataFrame(dict(W=w,A=a,B=b,Y=y,wt=wt)); kw=dict(weights="wt") if one else {}
    for eng in ("LTMLE","SDR","SequentialIPW"):
        from cleverly.learners import GLM
        op=dict(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=2,random_state=1,q_bounds=(0.,200.)) if eng!="SequentialIPW" else dict(treatment_learner=GLM(),random_state=1,q_bounds=(0.,200.))
        try: f=getattr(L,eng)({"never":0,"always":1,"late":[0,1]},reference="never",**op).fit(d,outcome="Y",treatment=["A","B"],baseline=["W"],**kw)
        except Exception as e: print("ERR",seed,eng,str(e)[:120]); continue
        reg={"never":(0,0),"always":(1,1),"late":(0,1)}
        con={k:(lambda v:np.ptp(v)<=8*2.2e-16*y[wt*(1 if one else 1)>0].max())(y[(a==p)&(b==q)&((wt>0) if one else True)]) for k,(p,q) in reg.items()}
        for name,e in f.estimates.items():
            exp=any(con[k] for k in reg if k in name); got=e.inference==N; tot+=1; held+=exp
            if exp!=got: bad+=1; print("DIFF",seed,eng,name,e.inference,exp)
print("longitudinal checked",tot,"withheld",held,"bad",bad)
