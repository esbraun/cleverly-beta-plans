"""Package fits (X334's build): the population attributable fraction, 1 - E[Y^0] / E[Y], and the risk, E[Y] - E[Y^0]: today, and with the skew-widened t
and the added variance on its own scale. The part comes from the record of `ey0` and a record of the natural course: its chance of a level is the
fitted chance before the bound, and each residual has the weight 1 that the curve of `ey_obs` gives it (`natural` in ratio_hidden.py).
bounded: the control that gives the natural course the weight chance over bounded chance. Arguments: fits."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from ratio_hidden import hidden,groups
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
#  rows, P(A) at W of 0 and 1, risk untreated, treated
L=[(2000,(.02,.02),.05,.30),(4000,(.02,.02),.05,.15),(3000,(.05,.05),.10,.05),(2000,(.02,.02),.05,.05),(4000,(.5,.5),.1,.3),(1000,(.3,.3),.2,.4),(4000,(.03,.003),.05,.15),(3000,(.97,.992),.10,.02),(1500,(.95,.95),.02,.05)]
def one(a):
    k,i=a;n,g,q0,q1=L[k];rng=np.random.default_rng([3528,k,i]);W=rng.binomial(1,.5,n);A=rng.binomial(1,np.array(g)[W]);Y=rng.binomial(1,np.where(A==1,q1,q0));g=np.mean(g)
    try: E=TMLE(outcome_learner=LR(),treatment_learner=LR(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W)),outcome="Y",treatment="A",covariates=["W"]).single().estimates
    except Exception as x: return k,type(x).__name__,*[np.nan]*17
    pick=lambda s:E[next(x for x in E if x.startswith(s))];e,d,e0,eo=pick("paf"),pick("par"),E[next(x for x in E if x.startswith("ey0") or x.startswith("ey["))],E["ey_obs"];t=1-q0/(g*q1+(1-g)*q0);b=g*(q1-q0);r0=e0._record;nd=r0.population.nodes[0]
    Q=r0.predictions[0];nat=replace(r0,chances=(nd.raw,),residuals=(r0.population.outcome-Q[np.arange(n),nd.taken],));p0,po=e0.psi,eo.psi;low=(nd.raw!=nd.bounded).any(1).mean()
    P=lambda e,h:replace(e,scale="difference",bounds=None,skew_interval=True,variance=e._default_variance()+h,components=None,_record=None)._interval_limits(.05,0.)
    h=hidden(r0,nat,-1/po,p0/po**2,natural=True);hd=hidden(r0,nat,-1.,1.,natural=True);hb=hidden(r0,nat,-1/po,p0/po**2)
    M=lambda z,t:(float(z[0]>t),float(z[1]<t));w,z=e.plugin_interval,P(e,h)
    return k,e.support.label+("" if e.supplies_inference else " withheld"),*M(w,t),*M(P(e,0.),t),*M(z,t),*M(P(e,hb),t),*M(d.plugin_interval,b),*M(P(d,0.),b),*M(P(d,hd),b),(z[1]-z[0])/(w[1]-w[0]),float(h>0),low
if __name__=="__main__":
    c="paf_today paf_none paf_chosen paf_bounded par_today par_none par_chosen".split()
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(k,i) for k in range(len(L)) for i in range(int(sys.argv[1]))],chunksize=20),columns=["k","label"]+[a+b for a in c for b in("_l","_h")]+["len","added","low"])
    for k,g in D.groupby("k"):
        f=g.dropna();print(L[k],len(g),g.label.value_counts().to_dict(),"| "+" | ".join("%s %.4f (%.4f, %.4f)"%(a,1-f[a+"_l"].mean()-f[a+"_h"].mean(),f[a+"_l"].mean(),f[a+"_h"].mean()) for a in c),"| length over today %.3f, part added in %.3f, rows under the bound %.3f"%(f.len.mean(),f.added.mean(),f.low.mean()))
        for l,u in f.groupby("label"): print("    %s %d: "%(l,len(u))+" | ".join("%s %.4f (%.4f, %.4f)"%(a,1-u[a+"_l"].mean()-u[a+"_h"].mean(),u[a+"_l"].mean(),u[a+"_h"].mean()) for a in("paf_today","paf_chosen","par_today","par_chosen")))
