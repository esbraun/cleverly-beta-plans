"""Package fits: the population attributable fraction, 1 - E[Y^0] / E[Y], and the risk, E[Y] - E[Y^0]: today, with the skew-widened t and the added variance on its own scale, and as 1 minus the ratio's interval."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from pathlib import Path
from multiprocessing import get_context
sys.path[:0]=[str(Path(__file__).parents[2]/"X334/evidence")]
from hidden_variance import group
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
#  rows, P(A), risk untreated, treated
L=[(2000,.02,.05,.30),(4000,.02,.05,.15),(3000,.05,.10,.05),(2000,.02,.05,.05),(4000,.5,.1,.3),(1000,.3,.2,.4)]
def one(a):
    k,i=a;n,g,q0,q1=L[k];rng=np.random.default_rng([3524,k,i]);W=rng.binomial(1,.5,n);A=rng.binomial(1,g,n);Y=rng.binomial(1,np.where(A==1,q1,q0))
    E=TMLE(outcome_learner=LR(),treatment_learner=LR(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W)),outcome="Y",treatment="A",covariates=["W"]).single().estimates
    e=E[next(x for x in E if x.startswith("paf"))];e0=E[next(x for x in E if x.startswith("ey0") or x.startswith("ey["))];eo=E["ey_obs"];t=1-q0/(g*q1+(1-g)*q0);p0,po=e0.psi,eo.psi
    # "treat nobody" against the natural course. Every row differs at level 1 (gap -chance) and at level 0 (gap +chance of treatment)
    gh=pd.Series(A).groupby(W).transform("mean").to_numpy();l0,lo=1/p0,1/po;h=hd=0.;mod=LR().fit(np.column_stack([A,W]),Y)
    for a,gap,flat in((1,abs(lo*gh),gh),(0,abs(l0-lo*(1-gh)),gh)):
        G=gh if a else 1-gh;took=A==a;res=np.where(took,Y-pd.Series(np.where(took,Y,np.nan)).groupby(W).transform("mean").to_numpy(),0.);q=mod.predict_proba(np.column_stack([np.full(n,a),W]))[:,1];y=np.where(took,Y.astype(float),np.nan);h+=group(gap,G,y,res,n,Q=q);hd+=group(flat,G,y,res,n,Q=q)
    v=e._default_variance();r=p0/po;c=np.asarray(e.influence_curve)
    s=replace(e,scale="difference",bounds=None,skew_interval=True,variance=v+r*r*h,components=None);u=replace(s,psi=np.log(r),influence_curve=-c/r,variance=v/r/r+h)
    M=lambda z:(float(z[0]>t),float(z[1]<t));o=s._interval_limits(.05,0.);z=u._interval_limits(.05,0.);w=e.plugin_interval
    d=E[next(x for x in E if x.startswith("par"))];b=g*(q1-q0);D=lambda z:(float(z[0]>b),float(z[1]<b));dr=replace(d,bounds=None,skew_interval=True,variance=d._default_variance()+hd,components=None)
    return k,e.support.label,*D(d.plugin_interval),*D(dr._interval_limits(.05,0.)),d.support.label,*M(w),*M(o),*M((1-np.exp(z[1]),1-np.exp(z[0]))),(o[1]-o[0])/(w[1]-w[0]),float(h>0)
if __name__=="__main__":
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(k,i) for k in range(len(L)) for i in range(int(sys.argv[1]))],chunksize=20),columns="k label pl ph ql qh plabel wl wh ol oh ll lh len added".split())
    for k,g in D.groupby("k"):
        f=lambda g,a:"%.4f (%.4f, %.4f)"%(1-g[a+"l"].mean()-g[a+"h"].mean(),g[a+"l"].mean(),g[a+"h"].mean());s=g[g.label=="supported"]
        print(L[k],len(g),g.label.value_counts().to_dict(),"| coverage (misses below, above): today",f(g,"w"),"| own scale",f(g,"o"),"| log scale",f(g,"l"),"| length over today %.3f, part added in %.3f | supported fits only: today"%(g.len.mean(),g.added.mean()),f(s,"w"),"own scale",f(s,"o"),"| par",g.plabel.value_counts().to_dict(),"today",f(g,"p"),"chosen",f(g,"q"))
