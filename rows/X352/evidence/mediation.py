"""Package fits: the indirect-effect ratio of an interventional mediation analysis, which can read `supported`. Its two means share every treated row."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from pathlib import Path
from scipy.special import expit
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression,LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
sys.path[:0]=[str(Path(__file__).parents[2]/"X334/evidence")]
from hidden_variance import reach
import cleverly.estimators._mediation_targeting as mt
from cleverly.data.mediation_data import MediationData
from cleverly.estimators.mediation import MediationTMLE
#      rows, P(A=1), P(M=1|A=0), P(M=1|A=1), risk when M=0, risk when M=1
LAWS={"risk .02, mediator .10 to .20":(2000,.5,.1,.2,.02,.06),"risk .05, mediator .02 to .06":(2000,.5,.02,.06,.05,.25),"risk .30, mediator .30 to .50":(2000,.5,.3,.5,.2,.4),"risk .01, mediator .30 to .50":(2000,.3,.3,.5,.005,.02),"risk .02, mediator .30 to .50":(2000,.3,.3,.5,.01,.03),"risk .01, 4,000 rows":(4000,.5,.3,.5,.004,.016)}
SEEN=[];solve=mt.solve_tilt
def keep(offset,columns,y,w,**k):
    """Records each tilt's weights and residuals, from which the two weights of a row are read."""
    s=solve(offset,columns,y,w,**k);SEEN.append((y,columns[:,0]*w,offset,y-expit(offset+columns@np.atleast_1d(s.coefficients))));return s
mt.solve_tilt=keep
L=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LogisticRegression(C=1e4,max_iter=500))
def one(a):
    k,i=a;n,g,m0,m1,y0,y1=LAWS[k];rng=np.random.default_rng([3521,list(LAWS).index(k),i]);W=rng.binomial(1,.5,n);A=rng.binomial(1,g,n);Z=rng.binomial(1,np.where(A==1,.6,.4));M=rng.binomial(1,np.where(A==1,m1,m0));Y=rng.binomial(1,np.where(M==1,y1,y0))
    t1=y0+(y1-y0)*m1;t0=y0+(y1-y0)*m0
    SEEN.clear()
    try:
        d=MediationData.from_design(pd.DataFrame(dict(W=W,A=A,Z=Z,M=M,Y=Y)).astype(float),outcome="Y",treatment="A",covariates=["W"],mediators=["M"],confounder="Z",family="binomial")
        r=MediationTMLE(scale="ratio",outcome_learner=L(),treatment_learner=LogisticRegression(C=1e4),intermediate_learner=L(),mediated_treatment_learner=L(),mediated_intermediate_learner=L(),pseudo_learner=make_pipeline(PolynomialFeatures(2,interaction_only=True),LinearRegression()),n_folds=5,random_state=i).fit(d)
        name=[x for x in r.estimates if x.startswith("iie")][0];e=r.estimates[name];b=[r.estimates[x] for x in r.estimates if x.startswith("ey_med")]
    except Exception as x: return k,str(type(x).__name__)+str(x)[:80],*[np.nan]*13
    tr=np.log(t1/t0);lo,hi=np.log(e.ci);s=replace(e,psi=float(e.log_psi),scale="difference",log_psi=None,skew_interval=True);l2,h2=s.ci
    # groups of treated rows by the sign of the gap between the two weights; cuts by the weight in the contrast
    h=hd=0.;p1,p0=b[0].psi,b[1].psi;const=0.;(H1,q1,e1),(H0,_,e0)=[(w,o,u) for y,w,o,u in SEEN if np.array_equal(y,Y)][:2]
    for sg in(-1,1):
        u=(A==1)&(np.sign(H1-H0)==sg)
        if not u.any(): continue
        const=max(const,float(Y[u].min()==Y[u].max()))
        def part(l1,l0): m=abs(l1*H1-l0*H0)[u];y=Y[u].astype(float);q=q1[u];return max(0.,(max(reach(m,m,y,n),reach(-q,m,y,n,0),reach(q,m,y,n,1))/1.959963984540054)**2-np.sum((l1*H1*e1-l0*H0*e0)[u]**2)/n**2)
        h+=part(1/p1,1/p0);hd+=part(1.,1.)
    l3,h3=replace(s,variance=s.variance+h).ci
    c=np.asarray(b[0].influence_curve)-np.asarray(b[1].influence_curve);sd=np.sqrt(c.var()/n);dd=p1-p0-(t1-t0);ds=replace(s,psi=dd,influence_curve=c,variance=sd**2+hd);l4,h4=ds.ci
    I=[np.asarray(x.influence_curve) for x in b[:2]];return k,e.support.label,float(lo>tr),float(hi<tr),float(l2>tr),float(h2<tr),np.corrcoef(*I)[0,1],(h3-l3)/(hi-lo),float(l3>tr),float(h3<tr),const,float(abs(dd)>1.96*sd),float(dd>1.96*sd),float(l4>0 or h4<0),float(e.log_psi)-tr
if __name__=="__main__":
    import sys
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(k,i) for k in LAWS if len(sys.argv)<3 or sys.argv[2] in k for i in range(int(sys.argv[1]))],chunksize=5),columns="k label wl wh sl sh r len al ah const dw dwl dn err".split())
    for k,g in D.groupby("k",sort=False):
        f=g.dropna();print(k,len(f),"fits",g.label.value_counts().to_dict(),"r %.3f | today %.3f (below %.3f above %.3f) | skew-t %.3f (below %.3f above %.3f) length %.3f | with added %.3f (below %.3f above %.3f), one side constant in %.3f | difference: today %.3f (below %.3f), repaired %.3f"%(f.r.median(),1-f.wl.mean()-f.wh.mean(),f.wl.mean(),f.wh.mean(),1-f.sl.mean()-f.sh.mean(),f.sl.mean(),f.sh.mean(),f.len.median(),1-f.al.mean()-f.ah.mean(),f.al.mean(),f.ah.mean(),f.const.mean(),1-f.dw.mean(),f.dwl.mean(),1-f.dn.mean()))
