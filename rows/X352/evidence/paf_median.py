"""The attributable fraction of a repeated fit (three splits, 5 folds) at a law of paf.py: today, and a trial in which each split's complete variance,
curve and added part, enters the median rule. Also the first split alone. Arguments: fits, law."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from cleverly.estimators import TMLE
from cleverly.inference.influence import _median_adjusted_variance
from ratio_hidden import hidden
from paf import L,LR
def one(a):
    k,i=a;n,g,q0,q1=L[k];rng=np.random.default_rng([3529,k,i]);W=rng.binomial(1,.5,n);A=rng.binomial(1,np.array(g)[W]);Y=rng.binomial(1,np.where(A==1,q1,q0));g=np.mean(g);t=1-q0/(g*q1+(1-g)*q0)
    try: r=TMLE(outcome_learner=LR(),treatment_learner=LR(),n_folds=5,repeats=3,simultaneous=False,random_state=i,estimands=("ey0","ey_obs","paf")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W)),outcome="Y",treatment="A",covariates=["W"]).single()
    except Exception as x: return type(x).__name__+str(x)[:60],*[np.nan]*8
    get=lambda E,s:E[next(x for x in E if x.startswith(s))];e=get(r.estimates,"paf");P=[];V=[];F=[];S=[]
    for q in r.repeats:
        E=q.estimates;d=get(E,"paf");r0=E[next(x for x in E if x.startswith("ey0") or x.startswith("ey["))];rec=r0._record;nd=rec.population.nodes[0];Q=rec.predictions[0]
        nat=replace(rec,chances=(nd.raw,),residuals=(rec.population.outcome-Q[np.arange(n),nd.taken],));po=E["ey_obs"].psi;h=hidden(rec,nat,-1/po,r0.psi/po**2,natural=True);P.append(d.psi);V.append(d._default_variance());F.append(V[-1]+h);S.append(d)
    lim=lambda s,psi,v:replace(s,psi=psi,scale="difference",bounds=None,skew_interval=True,variance=v,components=None,_record=None)._interval_limits(.05,0.);m=int(np.argsort(P)[1])
    M=lambda z:(float(z[0]>t),float(z[1]<t));P,V,F=map(np.array,(P,V,F));return e.support.label+("" if e.supplies_inference else " withheld"),*M(e.plugin_interval),*M(lim(S[m],P[m],_median_adjusted_variance(P,V))),*M(lim(S[m],P[m],_median_adjusted_variance(P,F))),*M(lim(S[0],P[0],F[0]))
if __name__=="__main__":
    with get_context("spawn").Pool(4) as p:D=pd.DataFrame(p.map(one,[(int(sys.argv[2]),i) for i in range(int(sys.argv[1]))],chunksize=4),columns=["label"]+[a+b for a in("today","skew","complete","first") for b in("_l","_h")])
    f=D.dropna();print(L[int(sys.argv[2])],len(f),D.label.value_counts().to_dict(),"|"," | ".join("%s %.4f (%.4f, %.4f)"%(a,1-f[a+"_l"].mean()-f[a+"_h"].mean(),f[a+"_l"].mean(),f[a+"_h"].mean()) for a in("today","skew","complete","first")))
    for l,u in f.groupby("label"): print("    %s %d: "%(l,len(u))+" | ".join("%s %.4f"%(a,1-u[a+"_l"].mean()-u[a+"_h"].mean()) for a in("today","complete")))
