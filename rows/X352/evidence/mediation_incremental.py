"""Package fits: the effects of an incremental mediation fit with a rare outcome, today, with the skew-widened t of the same curve, and with
the added variance: groups by the sign of the difference of the two outcome weights, cuts by weight and by prediction."""
import sys,warnings;warnings.filterwarnings("ignore")
import itertools
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
import mediation
from mediation import LAWS,L,reach
from sklearn.linear_model import LogisticRegression,LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.data.mediation_data import MediationData
from cleverly.estimators.mediation import MediationTMLE
from cleverly.interventions import Incremental
def truth(g,m0,m1,y0,y1,d=2.):
    t=d*g/(1-g+d*g);y=lambda m:y0+(y1-y0)*m;own=g*y(m1)+(1-g)*y(m0);return y(t*m1+(1-t)*m0)-own  # the outcome reads the mediator only: the direct effect is 0
def one(a):
    k,i=a;n,g,m0,m1,y0,y1=LAWS[k];rng=np.random.default_rng([3525,list(LAWS).index(k),i]);W=rng.binomial(1,.5,n);A=rng.binomial(1,g,n);Z=rng.binomial(1,np.where(A==1,.6,.4));M=rng.binomial(1,np.where(A==1,m1,m0));Y=rng.binomial(1,np.where(M==1,y1,y0));t=truth(g,m0,m1,y0,y1);out=[];mediation.SEEN.clear()
    try:
        d=MediationData.from_design(pd.DataFrame(dict(W=W,A=A,Z=Z,M=M,Y=Y)).astype(float),outcome="Y",treatment="A",covariates=["W"],mediators=["M"],confounder="Z",family="binomial")
        r=MediationTMLE(functional="incremental",interventions=[Incremental(2.)],outcome_learner=L(),treatment_learner=LogisticRegression(C=1e4),intermediate_learner=L(),mediated_treatment_learner=L(),mediated_intermediate_learner=L(),pseudo_learner=make_pipeline(PolynomialFeatures(2,interaction_only=True),LinearRegression()),n_folds=5,random_state=i).fit(d)
        B=[(w,o,u) for y,w,o,u in mediation.SEEN if np.array_equal(y,Y)][-3:];lev=[e for e in r.estimates.values() if e.scale=="level"]  # the last pass of the loop
        for nm,e in r.estimates.items():
            if e.scale!="difference": continue
            tr=0. if nm.startswith("de_") else t;c=e.plugin_interval;z=replace(e,skew_interval=True,bounds=None,components=None);s=z._interval_limits(.05,0.)
            p,q=min(itertools.permutations(range(3),2),key=lambda z:np.abs(np.asarray(lev[z[0]].influence_curve)-np.asarray(lev[z[1]].influence_curve)-np.asarray(e.influence_curve)).max());(H1,o1,e1),(H0,_,e0)=B[p],B[q];h=0.
            for sg in(-1,1):
                u=np.sign(np.round(H1-H0,12))==sg
                if u.any(): w=abs(H1-H0)[u];y=Y[u].astype(float);h+=max(0.,(max(reach(w,w,y,n),reach(-o1[u],w,y,n,0),reach(o1[u],w,y,n,1))/1.959963984540054)**2-np.sum((H1*e1-H0*e0)[u]**2)/n**2)
            f=replace(z,variance=e._default_variance()+h)._interval_limits(.05,0.);out.append((k,nm,e.support.label,e.interval_scale,float(c[0]>tr),float(c[1]<tr),float(s[0]>tr),float(s[1]<tr),float(f[0]>tr),float(f[1]<tr),(f[1]-f[0])/(c[1]-c[0]),e.psi-tr))
    except Exception as x: out.append((k,type(x).__name__+str(x)[:90],"","",*[np.nan]*8))
    return out
if __name__=="__main__":
    with get_context("spawn").Pool(3,maxtasksperchild=10) as P:D=pd.DataFrame([x for l in P.map(one,[(k,i) for k in LAWS if len(sys.argv)<3 or sys.argv[2] in k for i in range(int(sys.argv[1]))],chunksize=5) for x in l],columns="law est label scale wl wh sl sh al ah len err".split())
    for (k,e,lb,sc),g in D.groupby(["law","est","label","scale"],sort=False): print(k,"|",e,lb,sc,len(g),"| today %.3f (%.3f, %.3f) | skew-widened t %.3f (%.3f, %.3f) | with the added variance %.3f (%.3f, %.3f), length over today %.2f | bias %.5f"%(1-g.wl.mean()-g.wh.mean(),g.wl.mean(),g.wh.mean(),1-g.sl.mean()-g.sh.mean(),g.sl.mean(),g.sh.mean(),1-g.al.mean()-g.ah.mean(),g.al.mean(),g.ah.mean(),g.len.mean(),g.err.mean()))
