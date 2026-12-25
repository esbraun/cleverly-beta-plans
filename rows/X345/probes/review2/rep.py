import warnings,sys,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.longitudinal import IPSI,LTMLE,SDR
from cleverly.longitudinal.data import Repeated
from cleverly.inference.influence import supplies_inference
import cleverly.interventions as I
n=600
mode=sys.argv[1]; R=int(sys.argv[2]); s0=int(sys.argv[3]) if len(sys.argv)>3 else 0
out=[];k=0;err={}
for s in range(s0,s0+R):
    rng=np.random.default_rng(s);W=rng.normal(size=n);A1=rng.binomial(1,.5,n);A2=rng.binomial(1,.5,n)
    base=dict(outcome_learner=Lin(),pseudo_learner=Lin(),treatment_learner=Log(),random_state=1,n_folds=1)
    if mode=="repcost":   # repeated cost, static never vs always, horizon 1 mean of never =102
        c=lambda A:100+np.where(A==1,rng.gamma(2,2.5,n),np.where(rng.random(n)<.002,rng.gamma(4,250,n),0.))
        Y1=c(A1);Y2=c(A2)
        if np.unique(Y1[A1==0]).size>1: continue
        d=pd.DataFrame(dict(W=W,A1=A1,A2=A2,Y1=Y1,Y2=Y2)); regs={"never":(0,0),"always":(1,1)}; cls=LTMLE; oc=Repeated(["Y1","Y2"]); base["q_bounds"]=(0,3100)
        truth={"never @ t=1":102.,"always @ t=1":105.}; 
    else:                  # survival, IPSI, level 0 has no event at node 1
        h=lambda A:rng.binomial(1,np.where(A==1,.02,.005))
        Y1=h(A1); 
        if Y1[A1==0].any(): continue
        Y2=np.maximum(Y1,h(A2)); base["outcome_learner"]=Log()
        d=pd.DataFrame(dict(W=W,A1=A1,A2=np.where(Y1==1,np.nan,A2),Y1=Y1,Y2=Y2)); oc=["Y1","Y2"]
        if mode=="survipsi": regs={"up":I.Incremental(2.),"down":I.Incremental(.25)};cls=IPSI;base["n_folds"]=2;base["reference"]="down"; truth={"up @ t=1":2/3*.02+1/3*.005,"down @ t=1":.2*.02+.8*.005}
    k+=1
    try: r=cls(regs,**base).fit(d,outcome=oc,treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
    except Exception as x: err[type(x).__name__+str(x)[:200]]=1; continue
    for q,e in r.estimates.items():
        for t,v in truth.items():
            if q.endswith(f"regimen[{t}]"):
                sh=supplies_inference(e.inference); lo,hi=e.ci if sh else (np.nan,)*2; out.append((q,sh,lo<=v<=hi,e.support.label if e.support else None))
    if "never" in regs:
        for q,e in r.estimates.items():
            if q.startswith("ate") and "t=1" in q: sh=supplies_inference(e.inference); lo,hi=e.ci if sh else (np.nan,)*2; out.append((q,sh,lo<=3*(1 if e.psi>0 else -1)<=hi,e.support.label if e.support else None))
print(mode,"draws with a constant level",k,err)
for q in sorted({o[0] for o in out}): z=[o for o in out if o[0]==q]; print(" ",q,"shown",sum(o[1] for o in z),"covered",sum(o[2] for o in z),{o[3] for o in z})
