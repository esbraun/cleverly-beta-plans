import sys,warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
from cleverly.inference.influence import supplies_inference
DUR={"always":2,"never":0,"early":1,"late":1}
def _duration_design(label,horizon,frame):
    return np.column_stack([np.ones(len(frame)),np.full(len(frame),float(DUR[str(label)]))])
n=1500
for tag,regs,stay in (("2 regimens",{"always":1,"never":0},.85),("4 regimens",{"always":(1,1),"never":(0,0),"early":(1,0),"late":(0,1)},.5)):
    res={};k=0
    for s in range(80):
        rng=np.random.default_rng(s); W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L1=.3*A1+rng.normal(size=n);A2=np.where(rng.random(n)<stay,A1,1-A1);a=A1+A2
        rare=np.where(rng.random(n)<.002,rng.gamma(4,250,n),0.)
        Y=100+np.where(a==0,rare,2+1.5*a+rng.normal(0,1,n))       # means 102, 103.5, 105: intercept 102, slope 1.5
        if np.unique(Y[a==0]).size>1: continue
        k+=1; 
        if k>20: break
        d=pd.DataFrame(dict(W=W,A1=A1,L1=L1,A2=A2,Y=Y))
        r=LTMLE(regs,msm=MSM(design=_duration_design,terms=("(intercept)","duration"),design_kind="known"),outcome_learner=Lin(),treatment_learner=Log(),random_state=1,n_folds=2,q_bounds=(0,3100)).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L1"]])
        for (q,e),t in zip(r.estimates.items(),(102.,1.5)):
            sh=supplies_inference(e.inference); lo,hi=e.ci if sh else (np.nan,)*2
            res.setdefault(q,[]).append((sh,lo<=t<=hi,e.inference,e.psi))
    print(tag,"constant-never draws",min(k,20))
    for q,z in res.items(): print("  ",q,"shown",sum(x[0] for x in z),"covered",sum(x[1] for x in z),{x[2] for x in z},"mean",round(np.mean([x[3] for x in z]),2))
