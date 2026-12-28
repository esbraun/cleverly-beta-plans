"""Package fits: the effects of an incremental mediation fit with a rare outcome, today and with the skew-widened t of the same curve."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from mediation import LAWS,L
from sklearn.linear_model import LogisticRegression,LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.data.mediation_data import MediationData
from cleverly.estimators.mediation import MediationTMLE
from cleverly.interventions import Incremental
def truth(g,m0,m1,y0,y1,d=2.):
    t=d*g/(1-g+d*g);y=lambda m:y0+(y1-y0)*m;own=g*y(m1)+(1-g)*y(m0);return y(t*m1+(1-t)*m0)-own  # the outcome reads the mediator only: the direct effect is 0
def one(a):
    k,i=a;n,g,m0,m1,y0,y1=LAWS[k];rng=np.random.default_rng([3525,list(LAWS).index(k),i]);W=rng.binomial(1,.5,n);A=rng.binomial(1,g,n);Z=rng.binomial(1,np.where(A==1,.6,.4));M=rng.binomial(1,np.where(A==1,m1,m0));Y=rng.binomial(1,np.where(M==1,y1,y0));t=truth(g,m0,m1,y0,y1);out=[]
    try:
        d=MediationData.from_design(pd.DataFrame(dict(W=W,A=A,Z=Z,M=M,Y=Y)).astype(float),outcome="Y",treatment="A",covariates=["W"],mediators=["M"],confounder="Z",family="binomial")
        r=MediationTMLE(functional="incremental",interventions=[Incremental(2.)],outcome_learner=L(),treatment_learner=LogisticRegression(C=1e4),intermediate_learner=L(),mediated_treatment_learner=L(),mediated_intermediate_learner=L(),pseudo_learner=make_pipeline(PolynomialFeatures(2,interaction_only=True),LinearRegression()),n_folds=5,random_state=i).fit(d)
        for nm,e in r.estimates.items():
            if e.scale!="difference": continue
            tr=0. if nm.startswith("de_") else t;c=e.plugin_interval;s=replace(e,skew_interval=True,bounds=None,components=None)._interval_limits(.05,0.);out.append((k,nm,e.support.label,e.interval_scale,float(c[0]>tr),float(c[1]<tr),float(s[0]>tr),float(s[1]<tr),e.psi-tr))
    except Exception as x: out.append((k,type(x).__name__+str(x)[:90],"","",*[np.nan]*5))
    return out
if __name__=="__main__":
    with get_context("spawn").Pool(3,maxtasksperchild=10) as P:D=pd.DataFrame([x for l in P.map(one,[(k,i) for k in LAWS if len(sys.argv)<3 or sys.argv[2] in k for i in range(int(sys.argv[1]))],chunksize=5) for x in l],columns="law est label scale wl wh sl sh err".split())
    for (k,e,lb,sc),g in D.groupby(["law","est","label","scale"],sort=False): print(k,"|",e,lb,sc,len(g),"| today %.3f (%.3f, %.3f) | skew-widened t %.3f (%.3f, %.3f) | bias %.5f"%(1-g.wl.mean()-g.wh.mean(),g.wl.mean(),g.wh.mean(),1-g.sl.mean()-g.sh.mean(),g.sl.mean(),g.sh.mean(),g.err.mean()))
