"""Ordinary composite TMLE, every arm functional, estimated saturated nuisances, n above the arm floor."""
import warnings; warnings.simplefilter("ignore")
import sys, time, numpy as np, pandas as pd
from joblib import Parallel, delayed
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures
from cleverly.estimators import TMLE
from tests.studies import canonical_composite_drtmle as c
from sklearn.pipeline import Pipeline
class Sat(Pipeline):
    cleverly_learner_family='donsker'
def sat(): # saturated: one-hot every column, all interactions, effectively unpenalized
    return Sat([('o',OneHotEncoder(handle_unknown='ignore')),('p',PolynomialFeatures(2,interaction_only=True,include_bias=False)),('l',LogisticRegression(C=1e6,max_iter=2000))])
def fit(frame,law,ref,mode):
    if mode=="oracle" : return None
    k={} if ref is None else dict(reference=ref)
    return TMLE(cross_fit=False,outcome_learner=sat(),treatment_learner=sat(),missingness_learner=sat(),
        estimands=c.laws.REQUESTS[c._key(law)],simultaneous=False,g_bounds=c.G_BOUNDS,nuisance_bound=.01,random_state=0,**k
        ).fit(frame,outcome="Y",treatment="A",covariates=["W"],delta="Delta",treatment_delta="DeltaA").single()
def one(key,n,rep):
    import warnings; warnings.simplefilter("ignore")
    law=c.LAWS[key]; frame,truth=c.draw_from_seed(key,n,92390000+rep)
    truth=dict(truth); out=[]
    fits=[fit(frame,law,None,"sat")]
    if law.arms==3:
        fits.append(fit(frame,law,"mid","sat"))
        a,b=truth["ey[low]"],truth["ey[mid]"]; o=lambda p:p/(1-p)
        truth.update({"ate[low vs mid]":a-b,"rr[low vs mid]":a/b,"or[low vs mid]":o(a)/o(b)})
    seen=set()
    for r in fits:
        for nme,e in r.estimates.items():
            if nme in seen or nme not in truth: continue
            seen.add(nme); lo,hi=e.ci; t=truth[nme]; lg=nme.startswith(("rr","or"))
            out.append((key,nme,np.log(e.psi/t) if lg else e.psi-t,e.std_error,bool(lo<=t<=hi),e.support.label))
    return out
if __name__!='__main__': sys.exit
n=int(sys.argv[1]);R=int(sys.argv[2]);J=int(sys.argv[3]);t0=time.time()
o=Parallel(J,batch_size=20)(delayed(one)(k,n,i) for k in (c.BINARY,c.THREE_ARM) for i in range(R))
d=pd.DataFrame([x for y in o for x in y],columns=["law","name","err","se","cov","lab"])
g=d.groupby(["law","name"]).agg(n=("err","size"),bias=("err","mean"),sd=("err","std"),se=("se","mean"),cov=("cov","mean"),sup=("lab",lambda s:(s=="supported").mean()))
g["se_ratio"]=g.se/g.sd; print("n",n,"R",R,"wall",round(time.time()-t0,1)); print(g.round(4).to_string())

d.to_csv('/tmp/x239/pilot2_%d.csv'%n,index=False)
