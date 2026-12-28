"""Package fits of laws of orders.py (search seed 1, pooled): fitted treatment chances by part, an outcome model with one risk per arm in S, which
is correct in these laws. The added variance reads the fit's own chances and initial predictions. Arguments: fits, law:bound:model[:search seed, 1 if not given] ... (bound d: default). Models: pooled = as said, main and ridge = main effects of the
treatment, S and its parts, unpenalized or with a ridge penalty"""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore")
H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence")]
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Stochastic
from hidden_variance import group_reach,Z
from orders import law
Pooled=lambda:make_pipeline(ColumnTransformer([("keep","passthrough",[0,1])]),PolynomialFeatures(2,interaction_only=True,include_bias=False),LogisticRegression(C=1e6,max_iter=500)) # treatment and S alone
MODEL=dict(pooled=Pooled,main=lambda:LogisticRegression(C=1e6,max_iter=500),ridge=lambda:LogisticRegression(C=.05,max_iter=500))
def one(a):
    key,i=a;s,bd,mo,*sd=key.split(":");n,w,g,gap,q1,q0,b=law(int(s),int(sd[0]) if sd else 1,"pooled");rng=np.random.default_rng([55,int(s),i]);K=len(w);k=rng.choice(K,n,p=w/w.sum());A=rng.binomial(1,g[k]);Y=rng.binomial(1,np.where(A==1,q1[k],q0[k])).astype(float);tr=float((w*gap*(q1-q0)).sum())
    cols=[f"P{j}" for j in range(1,K)];f=pd.DataFrame(dict(Y=Y,A=A,S=(k>0)*1.,**{c:(k==j+1)*1. for j,c in enumerate(cols)}));kw={} if bd=="d" else dict(g_bounds=(float(bd),1-float(bd)))
    def pol(W):
        r=1-sum(gap[j+1]*np.asarray(W[c]) for j,c in enumerate(cols));return np.column_stack([1-r,r])
    try:r=TMLE(outcome_learner=MODEL[mo](),treatment_learner=LogisticRegression(C=1e6,max_iter=500),cross_fit=False,simultaneous=False,estimands=None,random_state=0,interventions=[Static(1),Stochastic(pol,name="less",density_kind="known")],**kw).fit(f,outcome="Y",treatment="A",covariates=['S',*cols]).single()
    except Exception as x: return key,"fail:"+type(x).__name__+str(x)[:200],"",*[np.nan]*5
    e=[v for kk,v in r.estimates.items() if kk.startswith("ate")][0]
    if "[less" in e.name: tr=-tr
    if e.components is None or not e.supplies_inference: return key,"other:"+str(e.inference),"",*[np.nan]*5
    lb=5/(np.sqrt(n)*np.log(n)) if bd=="d" else float(bd);N=r.nuisance;gf=N.propensity.values[:,N.propensity.column_for(1.)];gp=gap[k];ad=dict.fromkeys(("bounded","free","both"),0.)
    for lv,G in((1,gf),(0,1-gf)):
        Q=N.outcome.arms[float(lv)];B=np.clip(G,lb,1-lb);at=A==lv;V=(np.where(at,gp/B*(Y-Q),0)**2).sum()/n**2;R=[group_reach(gp,B,np.where(at,Y,np.nan),n,Q=Q,free=x) for x in(B,G)]
        for nm,x in zip(ad,(*R,max(R))): ad[nm]+=max(0,(x/Z)**2-V)
    b_=replace(e,components=None,skew_interval=True);c=lambda z:float(z.ci[0]<=tr<=z.ci[1])
    return key,e.support.label,str(e.support.reason)[:330],c(e),c(b_),*[c(replace(b_,variance=e.variance+x)) for x in ad.values()]
if __name__=="__main__":
    with get_context("spawn").Pool(4) as p:D=pd.DataFrame(p.map(one,[(x,i) for x in sys.argv[2:] for i in range(int(sys.argv[1]))],chunksize=5),columns="key label why mover none bounded free both".split())
    for k,g in D.groupby("key",sort=False): print(k,len(g),g.label.value_counts().to_dict(),g.iloc[:,3:].mean().round(3).to_dict(),"\n   ",g.why.value_counts().head(2).to_dict())
