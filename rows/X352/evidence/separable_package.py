"""Package fits (X334's build): the risk ratio of a plan with separable effects ("split": relapse at level 1, death at level 0) against level 0 for both,
with the added part from the fit's own records. Two causes, three visits, one yes/no covariate, a rare treatment. Arguments: fits, laws."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly import CausalStudy
from cleverly.longitudinal import Separable
from cleverly.inference._hidden import hidden_variance
from ratio_hidden import hidden,groups
try: from cleverly import TimeToEvent,RegimeMean
except ImportError: from cleverly.study import TimeToEvent,RegimeMean
LR=lambda:make_pipeline(PolynomialFeatures(3,interaction_only=True),LogisticRegression(C=1e6,max_iter=500))
#     rows, share of S, chance of treatment outside and in S, hazard of relapse as ((outside S untreated, treated), (in S untreated, treated)), of death untreated, treated
LAWS={"sparse_part":(3000,.10,(.5,.05),((.004,.004),(.10,.04)),(.02,.03)),"larger_part":(6000,.10,(.5,.05),((.004,.004),(.10,.04)),(.02,.03)),"ordinary":(3000,.5,(.5,.4),((.03,.02),(.06,.04)),(.02,.03))}
def truth(l,aD,aR,T=3):
    n,pw,g,h,d=l;F=0.
    for s,w in((0,1-pw),(1,pw)):
        S=w
        for _ in range(T): F+=S*(1-d[aD])*h[s][aR];S*=(1-d[aD])*(1-h[s][aR])
    return F
def one(a):
    c,i=a;l=LAWS[c];n,pw,g,h,d=l;h=np.array(h);d=np.array(d);rng=np.random.default_rng([3530,list(LAWS).index(c),i]);W=rng.binomial(1,pw,n);A=rng.binomial(1,np.array(g)[W]);t=np.full(n,3);ev=np.zeros(n,int);on=np.ones(n,bool)
    for k in(1,2,3):
        D=on&(rng.random(n)<d[A]);R=on&~D&(rng.random(n)<h[W,A]);t[D|R]=k;ev[D]=2;ev[R]=1;on&=~(D|R)
    tr=np.log(truth(l,0,1)/truth(l,0,0))
    try:
        r=CausalStudy(pd.DataFrame(dict(W=W,A=A,time=t,event=ev)),design=TimeToEvent(time="time",event="event",treatment="A",baseline=("W",),grid=(1,2,3),causes={1:"relapse",2:"death"})).estimate(RegimeMean({"arm0":0,"split":Separable(arms={"relapse":1,"death":0},first="death")},horizons=(3,)),survival_model="hazard",targeting="one_step",outcome_learner=LR(),treatment_learner=LR(),censoring_learner=LR(),cross_fit=False)
        k1,k0=(next(k for k in r.estimates if x in k and "relapse" in k and " vs " not in k) for x in("split","arm0"));e=r.ratio(k1,k0)
    except Exception as x: return c,type(x).__name__+str(x)[:80],*[np.nan]*9
    e1,e0=r.estimates[k1],r.estimates[k0];b1,b0=1/e1.psi,-1/e0.psi;v=e._default_variance();R=e1._record,e0._record;gap=abs(np.sqrt(1+hidden(*R,1.,-1.)/v)-np.sqrt(1+hidden_variance(*R,.05)/v));T=hidden(*R,b1,b0)
    x=replace(e,psi=np.log(e1.psi/e0.psi),scale="difference",bounds=None,log_psi=None,skew_interval=True,influence_curve=np.asarray(e1.influence_curve)*b1+np.asarray(e0.influence_curve)*b0,variance=v,components=None,transform=None,_record=None)
    M=lambda z:(float(z[0]>tr),float(z[1]<tr));z=[x._interval_limits(.05,0.),replace(x,variance=v+T)._interval_limits(.05,0.)];w=np.log(e.plugin_interval)
    return c,e.support.label+""+("" if e.supplies_inference else " withheld"),*M(w),*M(z[0]),*M(z[1]),(z[1][1]-z[1][0])/(w[1]-w[0]),np.sqrt(1+T/v),gap
if __name__=="__main__":
    names=sys.argv[2:] or list(LAWS)
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(c,i) for c in names for i in range(int(sys.argv[1]))],chunksize=5),columns=["c","label"]+[a+b for a in("today","none","chosen") for b in("_l","_h")]+["len","factor","gap"])
    for c,g in D.groupby("c",sort=False):
        f=g.dropna();print(c,LAWS[c],len(f),"of",len(g),g.label.value_counts().to_dict(),"|"," | ".join("%s %.4f (%.4f, %.4f)"%(a,1-f[a+"_l"].mean()-f[a+"_h"].mean(),f[a+"_l"].mean(),f[a+"_h"].mean()) for a in("today","none","chosen")),"| log length over today, mean %.2f | SE factor median %.3f | at slopes (1, -1) against X334's function: %.1e"%(f.len.mean(),f.factor.median(),f.gap.max()))
