import warnings, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import TMLE, DRTMLE, CTMLE, AdaptiveIPTW
from cleverly.validation import refute
warnings.simplefilter("ignore")
lr=LogisticRegression(C=np.inf,tol=1e-10,max_iter=2000); ol=LinearRegression()
r=np.random.default_rng(3); n=400
W=r.normal(size=n); A=r.integers(0,3,n); S=(W>0).astype(int)
Y=r.binomial(1,np.where(A==2,.95,1/(1+np.exp(-W)))); base=pd.DataFrame(dict(A=A,W=W,S=S,Y=Y*1.,wt=1.))
def go(tag,C,x,f={},**kw):
    k=dict(cross_fit=False,simultaneous=False,treatment_learner=lr,outcome_learner=lr,random_state=1); k.update(kw)
    try:
        z=C(**k).fit(x,**{**dict(treatment='A',outcome='Y',weights='wt',covariates=['W']),**f}).single()
        print(tag,'OK',{a:(round(e.psi,3),e.inference) for a,e in list(z.estimates.items())[:4]}); return z
    except Exception as e: print(tag,type(e).__name__,str(e)[:230])
x=base.copy(); x.loc[x.A==2,'wt']=0
for C in (TMLE,CTMLE,AdaptiveIPTW): go(C.__name__,C,x)
go('DR',DRTMLE,x,reduced_outcome_learner=ol,reduced_mechanism_residual_learner=ol)
two=base[base.A<2].reset_index(drop=True); t=two.copy(); t.loc[t.A==1,'wt']=0; go('binary',TMLE,t)
# arm whose weighted rows all lack an outcome
m=two.copy(); m.loc[(m.A==1),'wt']=np.where(np.arange((m.A==1).sum())<10,1.,0.); i=m.index[(m.A==1)&(m.wt>0)]; m.loc[i,'Y']=np.nan; m['D']=m.Y.notna().astype(float)
go('weighted rows lack Y',TMLE,m,dict(delta='D'))
# strata
s=base.copy(); s.loc[(s.A==2)&(s.S==1),'wt']=0; go('strata',TMLE,s,dict(strata='S',covariates=['W','S'])); go('nostrata',TMLE,s)
# policies to arms 0/1 only, regimes
from cleverly.interventions import Static
def R(a):
    return Static(a)
for iv in ([Static(0),Static(1)],[Static(0),Static(2)]):
    try: go('regimes'+str([q for q in iv])[:60],TMLE,x,interventions=iv)
    except Exception as e: print(e)
# only a few weighted rows of arm 1 : refuters
q=two.copy(); q.loc[q.index[q.A==1][3:],'wt']=0
z=go('3 weighted',TMLE,q)

def count(z,t_,k):
    import re
    try:
        o=refute(z,tests=(t_,),n_replicates=k,random_state=2); print(t_, o.to_frame().T.to_string()[:900] if hasattr(o,'to_frame') else str(o.summary())[:900])
    except Exception as e: print(t_,type(e).__name__,str(e)[:250])
for t_ in ('placebo','subset','bootstrap_measurement_error'): count(z,t_,10)
# replicate weights: one replicate removes the only weighted rows of an arm
from cleverly.data.replicates import ReplicateWeights
