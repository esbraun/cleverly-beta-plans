"""Missed by the review: the difference curve is also (almost) zero when S has rows but one outcome value on both sides. The plan then keeps MOVER.
6,000 rows, risk .20 outside S, treat all against treat all except in S. mover = today; plan = section 3 item 2 as written (MOVER when the variance
of the difference is at most 1e-12 of the larger arm's); fix = MOVER only when no row tells the policies apart, else the added variance, with
the normal limits when the curve has no df. Arguments: fits, model (sat, tree)."""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore");H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence")]
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Rule
from hidden_variance import group
M=dict(sat=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LogisticRegression(C=1e6,max_iter=500)),tree=lambda:DecisionTreeClassifier(max_leaf_nodes=8))
#   share of S, treated chance, risks in S treated and untreated
L={"a":(.01,.5,.05,.02),"b":(.01,.1,.05,.02),"c":(.03,.5,.02,.005),"d":(.10,.5,.004,.001),"e":(.02,.5,.95,.99)}
def rule(W): return (np.asarray(W["S"])==0).astype(float)
def one(a):
    key,mod,i=a;pw,g,q1,q0=L[key];n=6000;rng=np.random.default_rng([72,ord(key),i]);S=rng.binomial(1,pw,n);A=rng.binomial(1,g,n);Y=rng.binomial(1,np.where(S==1,np.where(A==1,q1,q0),.2)).astype(float);tr=pw*(q1-q0)
    f=pd.DataFrame(dict(Y=Y,A=A,S=S));flat=len(set(Y[S==1]))==1
    r=TMLE(outcome_learner=M[mod](),treatment_learner=LogisticRegression(C=1e6),cross_fit=False,simultaneous=False,estimands=None,random_state=0,interventions=[Static(1),Rule(rule,name="rule",rule_kind="known")]).fit(f,outcome="Y",treatment="A",covariates=["S"]).single()
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if "[rule" in e.name: tr=-tr
    if e.components is None or not e.supplies_inference: return key,"other:"+str(e.inference),flat,*[np.nan]*5
    ratio=e.variance/max(x.variance for x in e.components);cm=lambda lv:pd.Series(np.where(A==lv,Y,np.nan)).groupby(S).transform("mean").fillna(.5).to_numpy();res=Y-np.where(A==1,cm(1),cm(0));gh=pd.Series(A).groupby(S).transform("mean").to_numpy();gh=np.clip(gh,.01,.99)
    ad=sum(group((S==1)*1.,gl,np.where(A==lv,Y,np.nan),np.where(A==lv,res,0),n,None,cm(lv)) for lv,gl in((1,gh),(0,1-gh)))
    c=lambda ci:float(ci[0]<=tr<=ci[1]);x=replace(e,components=None,skew_interval=True,variance=e.variance+ad)
    try: new=x.ci
    except Exception: new=(np.nan,np.nan)
    sd=np.sqrt(e.variance+ad)*1.959964
    if not np.isfinite(new[0]): new=(e.psi-sd,e.psi+sd)
    return key,e.support.label,flat,ratio,c(e.ci),c(e.ci) if ratio<=1e-12 else c(new),c(new),e.ci[1]-e.ci[0]
if __name__=="__main__":
    N,mod=int(sys.argv[1]),sys.argv[2]
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(k,mod,i) for k in L for i in range(N)],chunksize=20),columns="k label flat ratio mover plan fix len".split())
    for k,g in D.groupby("k"):
        u=g[g.label=="supported"];z=u[u.flat];m=lambda d:d[["mover","plan","fix"]].mean().round(3).to_dict()
        print(mod,k,len(g),g.label.value_counts().to_dict(),"| supported:",m(u),"| S shows one outcome value: %.3f of fits, ratio at most 1e-12 in %.2f, median ratio %.0e, MOVER length %.0e,"%(len(z)/len(g),(z.ratio<=1e-12).mean(),z.ratio.median(),z.len.median()),m(z))
