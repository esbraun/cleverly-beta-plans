"""Two visits with under 20 effective followers: coverage of the restored interval, its label, containment."""
import os,sys,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); sys.path.insert(0,os.environ.get("LIB","/home/user/x387")+"/src")
import numpy as np,pandas as pd
from multiprocessing import Pool
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
def go(t):
    j,i=t; n,q,p,o=[(80,.1,.2,.4),(80,.3,.1,.4),(80,.1,.5,.4)][j]; g=np.random.default_rng([55,j,i])
    while True:
        w=g.uniform(size=n); a=g.binomial(1,.4,n); l=g.binomial(1,.5,n); b=g.binomial(1,.4,n); hi=w>1-q
        y=g.binomial(1,np.where((b==1)&hi,p,o)); z=y[hi&(a==1)&(b==1)]
        if len(z) and z.min()==z.max(): break
    f=pd.DataFrame(dict(W=w,A=a,L=l,B=b,Y=y))
    try: r=LTMLE({"rule":DynamicRegimen("rule",(1,lambda h:(h["W"]>1-q).astype(float)),rule_kind="known")},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=1).fit(f,outcome="Y",treatment=["A","B"],baseline=["W"],time_varying=[[],["L"]])
    except Exception: return j,0,0,0,0,0
    e=next(iter(r.estimates.values())); 
    if not e.supplies_inference or not e._added: return j,0,0,0,0,0
    s=e._before_level; T=q*p+(1-q)*o
    return j,1,e.inference=="sparse_arm_plugin",e.ci[0]<=T<=e.ci[1],s.ci[0]<=T<=s.ci[1],e.ci[1]-e.ci[0]
with Pool(4) as P: x=np.array(P.map(go,[(j,i) for j in range(3) for i in range(200)],chunksize=5),float)
for j in range(3):
    k=x[(x[:,0]==j)&(x[:,1]==1)]; s=k[k[:,2]==1]; print(j,"restored",len(k),"of 200; sparse",len(s),"cover",s[:,3].mean().round(3),"ordinary",s[:,4].mean().round(3),"length",s[:,5].mean().round(3))
