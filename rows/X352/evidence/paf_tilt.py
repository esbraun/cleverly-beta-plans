"""Package fits (X334's build) of `par` and `paf` with missing outcomes, as reported (gamma 0) and as tilted bounds (`missingness_tilt`). today;
none = skew-widened t; one = the record of plan rev 9 (one residual; gamma 0 only); two = `observed_mean` of ratio_hidden.py. The tilted mean of a row is
pi Q + (1 - pi) h with h = expit(logit Q + gamma), so its slope in Q is kappa = pi + (1 - pi) h (1 - h) / (Q (1 - Q)). V counts the outcome residuals
alone, not the term of the curve in the response. kappa and pi come from the solve of the arm means for both means: the solve of the natural course holds
only the arm that a unit took (.5 elsewhere), and a kappa that depends on the arm taken puts the units without followers in a stretch of their own
(length 3 to 18 times today's). Truth: the exact functional. Arguments: fits, then the laws."""
import sys,os,warnings;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from scipy import stats
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from ratio_hidden import hidden,observed_mean
import cleverly.sensitivity._tilt_targeting as tt
from cleverly.sensitivity.missingness import missingness_tilt
IX=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LogisticRegression(C=1e6,max_iter=500));LR=lambda:LogisticRegression(C=1e6,max_iter=500);Z=stats.norm.ppf(.975);GAM=(-1.,1.,2.)
#   rows, chance of treatment, risk untreated and treated (times .7 and 1.3 by W), chance to be observed untreated and treated (at W of 1: .2 less)
L=[(3000,.04,.05,.05,.9,.7),(4000,.04,.03,.08,.95,.5),(4000,.03,.05,.15,.9,.7),(3000,.3,.1,.2,.9,.7)]
CAP={}
_n,_a=tt.natural_course_curve,tt.arm_mean_curves
def nn(solve,*a): CAP["n"]=solve;return _n(solve,*a)
def aa(solve,*a): CAP["a"]=solve;return _a(solve,*a)
tt.natural_course_curve,tt.arm_mean_curves=nn,aa
_t=tt.targeted_tilt_estimates;EST={}
def ee(result,repeat,targets,gamma,direction,*a,**k):
    CAP.clear();r=_t(result,repeat,targets,gamma,direction,*a,**k)
    if not k.get("point_only"): EST[round(float(gamma),6)]=(r[0],dict(CAP))
    return r
import cleverly.sensitivity.missingness as mm
mm.targeted_tilt_estimates=ee
def one(a):
    k,i=a;n,g,q0,q1,r0,r1=L[k];r=np.random.default_rng([3535,k,i]);W=r.binomial(1,.5,n);A=r.binomial(1,g,n);R=r.binomial(1,np.where(A==1,r1,r0)-.2*W);qq=lambda a,w:np.where(a==1,q1,q0)*(.7+.6*w);Y=np.where(R==1,r.binomial(1,qq(A,W)),np.nan)
    try:
        f=TMLE(outcome_learner=IX(),treatment_learner=LR(),missingness_learner=IX(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W,R=R)),delta="R",outcome="Y",treatment="A",covariates=["W"]).single();EST.clear();names=[k for k in f.estimates if k.startswith("par") or k.startswith("paf")];missingness_tilt(f,list(GAM),estimands=names)
    except Exception as x: return [(k,s,G,type(x).__name__+str(x)[:60],*[np.nan]*10) for s in("paf","par") for G in(0.,)+GAM]
    e0=next(v for m,v in f.estimates.items() if m.startswith("ey0") or m.startswith("ey["));eo=f.estimates["ey_obs"];rec=e0._record;nd=rec.population.nodes[0];pred=rec.predictions[0];gh=LR().fit(W[:,None],A).predict_proba(W[:,None])[:,1];G=np.column_stack([1-gh,gh]);S=nd.raw/G;obs=R==1;out=[]
    ico=np.asarray(eo.influence_curve);QO=np.full(n,np.nan)   # the regression of the natural course, read from its curve at the rows without an outcome
    for w in(0,1):
        for b in(0,1):
            c=(W==w)&(A==b);m=c&~obs
            if not m.any(): return [(k,s,G_,"empty cell",*[np.nan]*10) for s in("paf","par") for G_ in(0.,)+GAM]
            QO[c]=ico[m][0]+eo.psi
    M=lambda z,t:(float(z[0]>t),float(z[1]<t));yy=np.nan_to_num(Y)
    for gam in(0.,)+GAM:
        tm={(a,w):(lambda q,p:p*q+(1-p)*expit(logit(q)+gam))(float(qq(a,w)),(r1 if a else r0)-.2*w) for a in(0,1) for w in(0,1)};t0=np.mean([tm[0,w] for w in(0,1)]);to=np.mean([g*tm[1,w]+(1-g)*tm[0,w] for w in(0,1)])
        if gam==0: es=f.estimates;p0,po=e0.psi,eo.psi;ka=1.;pi=S;r1_=np.nan_to_num(np.asarray(rec.residuals[0]));r0_=np.where(obs,yy-QO,0.)
        else:
            es,cap=EST[gam];s1,s0=cap["a"],cap["n"];tr=lambda s:tt.tilted_regression(s.outcome,s.mechanism,np.full((1,2),gam));p0=tr(s1)[:,0].mean();po=tr(s0)[np.arange(n),A].mean()
            q,pi=s1.outcome,s1.mechanism;h=expit(logit(q)+gam);ka=pi+(1-pi)*h*(1-h)/(q*(1-q));r1_=np.where(obs,yy-q[np.arange(n),A],0.);r0_=np.where(obs,yy-s0.outcome[np.arange(n),A],0.)
        for nm in names:
            e=es[nm];paf=nm.startswith("paf");t=1-t0/to if paf else to-t0;b1,b0=(-1/po,p0/po**2) if paf else (-1.,1.);assert abs(e.psi-((1-p0/po) if paf else po-p0))<1e-6
            T=observed_mean(A,obs,Y,0,G,G*pi,G*pi,pi,r1_,r0_,pred,b1,b0,ka)
            T9=hidden(rec,replace(rec,chances=(nd.raw,),residuals=(np.where(obs,yy-pred[np.arange(n),A],0.),)),b1,b0,natural=True) if gam==0 else np.nan
            P=lambda h:replace(e,scale="difference",bounds=None,skew_interval=True,variance=e._default_variance()+h,components=None,_record=None)._interval_limits(.05,0.);z=P(T);w=e.plugin_interval
            out.append((k,nm[:3],gam,"ok",*M(w,t),*M(P(0.),t),*(M(P(T9),t) if gam==0 else (np.nan,np.nan)),*M(z,t),(z[1]-z[0])/(w[1]-w[0]),float(T>0)))
    return out
if __name__=="__main__":
    c=["today","none","one","two"];ks=[int(x) for x in sys.argv[2:]] or range(len(L))
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame([x for y in P.map(one,[(k,i) for k in ks for i in range(int(sys.argv[1]))],chunksize=10) for x in y],columns=["k","s","gamma","st"]+[a+b for a in c for b in("_l","_h")]+["len","added"])
    print(D.st.value_counts().to_dict())
    for (k,s,gm),g in D.groupby(["k","s","gamma"],sort=False):
        f=g[g.st=="ok"]
        if len(f): print(L[k],s,"gamma %+d"%gm,len(f),"|"," | ".join("%s %.4f (%.4f, %.4f)"%(a,1-f[a+"_l"].mean()-f[a+"_h"].mean(),f[a+"_l"].mean(),f[a+"_h"].mean()) for a in c if f[a+"_l"].notna().all()),"| length over today mean %.2f median %.2f, part added in %.3f"%(f.len.mean(),f.len.median(),f.added.mean()))
