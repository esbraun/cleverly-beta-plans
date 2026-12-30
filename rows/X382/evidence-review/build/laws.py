"""Own laws: two treatments, covariates, policies, options. One process per tree; writes estimates."""
import sys,json,warnings,hashlib
import numpy as np,pandas as pd
import cleverly; print(cleverly.__file__)
from sklearn.linear_model import LinearRegression as OLS, LogisticRegression as LR
from sklearn.ensemble import RandomForestClassifier as RF, RandomForestRegressor as RFR
from cleverly.longitudinal import *
from cleverly.longitudinal import LTMLE,SDR,IPSI,SequentialIPW,SequentialGComputation,DynamicRegimen
from cleverly.interventions import Incremental,Stochastic
from cleverly.msm import MSM
warnings.simplefilter("ignore")
def draw(seed,cens=False):
    r=np.random.default_rng([99,seed]); n=700
    W=r.normal(size=n).round(1); A1=(r.random(n)<1/(1+np.exp(-.4*W)))*1.; L2=(r.random(n)<.3+.3*A1)*1.; A2=(r.random(n)<.3+.4*A1)*1.
    Y1=(r.random(n)<.12+.05*(W>0))*1.; Y2=np.maximum(Y1,(r.random(n)<np.where((A1==1)&(A2==1),.0,.2))*1.)
    wt=np.where(r.random(n)<.15,0.,r.uniform(.5,2.,n))
    z=np.flatnonzero((A1==1)&(A2==1)&(Y1==0)&(wt==0)); Y2[z[:3]]=1.
    d=pd.DataFrame(dict(W=W,A1=A1,Y1=Y1,L2=L2,A2=A2,Y2=Y2,wt=wt,g=np.arange(n)//7)); d.loc[d.Y1==1,["L2","A2"]]=np.nan
    return d
K=dict(outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]],weights="wt")
R={"a":(1,1),"b":(0,0)}; dyn=[DynamicRegimen("a",(1,1)),DynamicRegimen("rule",(lambda h:(h["W"]>0).astype(float),1),rule_kind="known")]
C=dict(outcome_learner=LR(),treatment_learner=LR(),pseudo_learner=OLS(),random_state=0,simultaneous=False)
def des(l,h,f): return np.column_stack((np.ones(len(f)),np.full(len(f),float(l=="a"))))
M=dict(msm=MSM(design=des,terms=("i","a"),design_kind="known"))
S={}
for c in(LTMLE,SDR):
    q=c.__name__
    S[q+" both horizons"]=lambda c=c:c(R,reference="b",n_folds=1,**C)
    S[q+" 4 folds"]=lambda c=c:c(R,reference="b",n_folds=4,**C)
    S[q+" forest"]=lambda c=c:c(R,reference="b",n_folds=1,**{**C,"outcome_learner":RF(20,min_samples_leaf=5,random_state=1),"pseudo_learner":RFR(20,min_samples_leaf=5,random_state=1)})
    S[q+" msm"]=lambda c=c:c(R,n_folds=1,**M,**C)
    S[q+" msm 4 folds"]=lambda c=c:c(R,n_folds=4,**M,**C)
    S[q+" rule"]=lambda c=c:c(dyn,reference="a",n_folds=1,**C)
S["LTMLE scaled_var"]=lambda:LTMLE(R,reference="b",n_folds=1,stopping="scaled_var",**C)
S["LTMLE best step"]=lambda:LTMLE(R,reference="b",n_folds=1,step_bound=.1,iterate="best",**C)
S["LTMLE policy_weighted"]=lambda:LTMLE(R,reference="b",n_folds=1,variance="policy_weighted",**C)
S["IPW"]=lambda:SequentialIPW(R,reference="b",random_state=0); S["IPW HT"]=lambda:SequentialIPW(R,reference="b",normalization="horvitz_thompson",random_state=0)
S["G-comp"]=lambda:SequentialGComputation(R,reference="b",random_state=0)
S["IPSI"]=lambda:IPSI({"a":(1,1),"t":Incremental(2.)},reference="t",n_folds=1,**C)
S["IPSI 4 folds"]=lambda:IPSI({"a":(1,1),"t":Incremental(2.)},reference="t",n_folds=4,**C)
def rec(f,d,k):
    try: r=f().fit(d,**k)
    except Exception as e: return [type(e).__name__,str(e)[:160]]
    o={}
    for n,e in r.estimates.items():
        ci=list(e.ci) if e.supplies_inference else None
        o[n]=[e.psi,e.plugin_std_error,ci,e.inference,e.support.label,e.node is not None,hashlib.md5(np.asarray(e.influence_curve).tobytes()).hexdigest()]
    return o
out={}; lo,hi=int(sys.argv[2]),int(sys.argv[3])
for s in range(lo,hi):
    d=draw(s); P=K
    varied=d.copy(); i=varied.index[(d.A1==1)&(d.A2==1)&(d.Y1==0)&(d.wt>0)][:2]; varied.loc[i,"Y2"]=1.
    V={"masked":(d,K),"deleted":(d[d.wt>0].reset_index(drop=True),K),"positive":(d.assign(wt=d.wt+.3),K),"unweighted":(d,{k:v for k,v in K.items() if k!="weights"}),"varied":(varied,K),
       "cl masked":(d,dict(K,id="g")),"cl deleted":(d[d.wt>0].reset_index(drop=True),dict(K,id="g"))}
    for nm,f in S.items():
        for v,(x,k) in V.items():
            if v.startswith("cl") and "4 folds" in nm: continue
            out[f"{s}|{nm}|{v}"]=rec(f,x,k)
json.dump(out,open(sys.argv[1],"w"))
