import sys,warnings,numpy as np,pandas as pd; warnings.simplefilter('ignore')
from collections import Counter
from cleverly.longitudinal import LTMLE,DynamicRegimen
import cleverly.longitudinal.estimator as E
from sklearn.linear_model import LinearRegression,LogisticRegression
E._level_details=lambda *a,**k:()
# four (or m) followers who carry a share of the weight, risk p there; reference 'never' or 'always'
m,p,p0,H,N,R=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),6,int(sys.argv[4]),int(sys.argv[5])
one=len(sys.argv)>6
rng=np.random.default_rng(385)
L=np.repeat([0,1],[N+N//H,m*(H+1)]); a=(np.arange(len(L))%(H+1)==H).astype(int); w=((np.arange(len(L))//(H+1))%100==1).astype(int)
k=1 if one else 2
f=pd.DataFrame(dict(W=np.tile(w,k),L2=np.tile(L,k),B=np.repeat([1,0][:k],len(L)),A=np.tile(a,k)))
risk=np.where(L==0,42/N,np.where(a==1,p,p0)); risk=np.tile(risk,k)
n1=len(L); s=(L==1).mean(); base=42/N
T=dict(mix=(1-s)*base+s*p,never=(1-s)*base+s*p0,always=(1-s)*base+s*p)
risk[(np.tile(L,k)==0)&(np.tile(a,k)==1)]=base
hot=(np.tile(L,k)==1)&(np.tile(a,k)==1)&(f.B.to_numpy()==1)
out=Counter(); tot=0
def r2(r):
    return []

while tot<R:
    y=rng.binomial(1,risk).astype(float)
    if 0<y[hot].sum()<hot.sum(): continue
    tot+=1; f["Y"]=y
    v=lambda x:(1,x) if not one else (x,)
    for ref in ("never","always"):
        r=LTMLE({"mix":DynamicRegimen("mix",v(lambda h:h["L2"]),rule_kind="known"),ref:DynamicRegimen(ref,v(int(ref=="always")))},reference=ref,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=0).fit(f,outcome="Y",treatment=["B","A"] if not one else ["A"],baseline=["W"] if not one else ["W","L2"],time_varying=[[],["L2"]] if not one else [[]])
        e=next(e for e in r.estimates.values() if e.components is not None and e.scale=="difference")
        t=T["mix"]-T[ref]
        if e.supplies_inference:
            ok=bool(e.ci[0]<=t<=e.ci[1]); out[ref,"n"]+=1; out[ref,"cover"]+=ok; out[ref,"added" if e._added>0 else "plain",ok]+=1; out[ref,e.support.label]+=1
        else: out[ref,e.inference]+=1
    e=next(e for q,e in r.estimates.items() if "mix" in q and e.components is None)
    out["mean cover"]+=int(e.ci[0]<=T["mix"]<=e.ci[1])
print(sys.argv[1:],dict(out),flush=True)
