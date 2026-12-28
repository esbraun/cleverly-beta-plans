"""Blocker 1: package fits of treat all against treat all except in a rare group S, the third value of a three-level covariate C.
4,000 rows, chance .5, risks .7 and .3 in S and .5 elsewhere. As an indicator, a constant S is dropped and the rule fails with KeyError.
mover = today, new = the plan. Arguments: fits."""
from pathlib import Path
import sys,warnings;H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence")];warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Rule
IX=lambda:make_pipeline(PolynomialFeatures(3),LogisticRegression(C=1e6,max_iter=500))
from dataclasses import replace
from hidden_variance import group
def rule(W): return (np.asarray(W["C"])!=2).astype(float)
def one(a):
    es,i=a;n=4000;rng=np.random.default_rng([71,int(es*10),i]);S=rng.binomial(1,es/n,n);A=rng.binomial(1,.5,n);V=rng.binomial(1,.5,n)
    Y=rng.binomial(1,np.where(S==1,np.where(A==1,.7,.3),.5)).astype(float);f=pd.DataFrame(dict(Y=Y,A=A,C=np.where(S==1,2,V)));tr=es/n*.4
    try:r=TMLE(outcome_learner=IX(),treatment_learner=LogisticRegression(),cross_fit=False,simultaneous=False,estimands=None,random_state=0,interventions=[Static(1),Rule(rule,name="rule",rule_kind="known")]).fit(f,outcome="Y",treatment="A",covariates=["C"]).single()
    except Exception as x: return es,int(S.sum()),"fail:"+type(x).__name__+str(x)[:120],*[np.nan]*4
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if "[rule" in e.name: tr=-tr
    if e.components is None or not e.supplies_inference: return es,int(S.sum()),"other:"+str(e.inference),*[np.nan]*4
    a,b=e.components;new=float(e.ci[0]<=tr<=e.ci[1])
    if e.variance>1e-12*max(a.variance,b.variance):
        k=np.where(S==1,2,V);cm=lambda lv:pd.Series(np.where(A==lv,Y,np.nan)).groupby(k).transform("mean").fillna(.5).to_numpy();res=Y-np.where(A==1,cm(1),cm(0));p=A.mean()
        ad=sum(group((S==1)*1.,np.full(n,gl),np.where(A==lv,Y,np.nan),np.where(A==lv,res,0),n,None,cm(lv)) for lv,gl in((1,p),(0,1-p)))
        z=replace(e,components=None,skew_interval=True,variance=e.variance+ad);new=float(z.ci[0]<=tr<=z.ci[1])
    return es,int(S.sum()),e.support.label+":"+str(e.inference),float(e.ci[0]<=tr<=e.ci[1]),e.ci[1]-e.ci[0],e.pvalue,new
if __name__=="__main__":
    N=int(sys.argv[1])
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(c,i) for c in(1,2,5,10,25) for i in range(N)],chunksize=20),columns="es s label cov len p new".split())
    for es,g in D.groupby("es"):
        z=g[g.s==0];y=g[g.s>0];u=y[y.label.str.startswith("supported")];c=lambda d:"mover %.3f new %.3f"%(d["cov"].mean(),d.new.mean())
        print("S rows expected",es,"|",len(g),g.label.str[:60].value_counts().to_dict(),"| all:",c(g),"| no row in S: %d, %s, median length %.1e, p %.2f, %s"%(len(z),c(z),z.len.median(),z.p.median(),z.label.value_counts().to_dict()),"| supported with a row in S:",len(u),c(u))
