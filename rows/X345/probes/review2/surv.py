import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression as Log, LinearRegression as Lin
from cleverly.longitudinal import LTMLE,IPSI,SDR
import cleverly.interventions as I
from cleverly.inference.influence import supplies_inference
n=600
def go(tag,cls,regs,d,**f):
    k=dict(outcome_learner=Log(),pseudo_learner=Lin(),treatment_learner=Log(),random_state=1,n_folds=1)
    if cls is IPSI: k.update(n_folds=2)
    k.update(f.pop("kk",{}))
    try:
        r=cls(regs,**k).fit(d,**f)
        print("##",tag,{q:(round(e.psi,4),e.inference,round(e.std_error,4) if supplies_inference(e.inference) else None,e.support.label if e.support else None,e.node is not None) for q,e in r.estimates.items()})
        return r
    except Exception as x: print("##",tag,type(x).__name__,str(x)[:400])
rng=np.random.default_rng(3);W=rng.normal(size=n);A=rng.binomial(1,.5,n)
Y1=np.where(A==1,rng.binomial(1,.1,n),0);Y2=np.maximum(Y1,np.where(A==1,rng.binomial(1,.1,n),0))
d=pd.DataFrame(dict(W=W,A=A,L=rng.normal(size=n),A2=A,Y1=Y1,Y2=Y2,Y=Y1))
def S():
    def half(h):
        m=len(h) if hasattr(h,'__len__') else n
        return np.full((n,2),.5)
    return {"half":I.Stochastic(half,"half",density_kind="known")}
def always(k): return S()
from cleverly.longitudinal import *
import cleverly.longitudinal as L
one=dict(treatment=["A"],baseline=["W"],time_varying=[[]])
two=dict(treatment=["A","A2"],baseline=["W"],time_varying=[[],["L"]])
go("eos LTMLE half",LTMLE,S(),d,outcome="Y",**one)
go("eos IPSI",IPSI,{"up":I.Incremental(2.)},d,outcome="Y",**one)
for est,regs in ((LTMLE,S()),(SDR,S()),(IPSI,{"up":I.Incremental(2.)})):
    go("survival Y1,Y2 "+est.__name__,est,regs,d,outcome=["Y1","Y2"],**two)
    d3=d.assign(Y2=Y1+0)  # placeholder
rng=np.random.default_rng(4); A2=rng.binomial(1,.5,n)
R1=np.where(A==1,rng.gamma(2,2,n),0.);R2=np.where(A2==1,rng.gamma(2,2,n),0.)
go("survival, never event at all in level: static never",LTMLE,{"never":(0,0),"always":(1,1)},d,outcome=["Y1","Y2"],**two)
