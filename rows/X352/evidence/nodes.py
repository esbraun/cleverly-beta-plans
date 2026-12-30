"""Package fits (X334's build): the ratio of two longitudinal regimens, with the added part from the fit's own records (ratio_hidden.py).

part_first, early_event, shared_event: "always" treats at both nodes, "adapt" treats at node 1 only outside S, and everybody at node 2.
regimens: always treat against treat at node 2 only outside S. empty_shared: both treat at node 1. At node 2 stratum 0 is untreated and stratum
1 treated by both, and they part in stratum 2. The treated rows of stratum 1 are few, often none.
Rules: today; none = skew-widened t, nothing added; chosen = X334's flag (added only over 1.3 SE); always = added to every fit; pooled = chosen, with the
shared rows read over the whole follow-up only; swap = early slopes swapped; unshared = no shared group; credit = nodes summed as variances."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression,LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.longitudinal import LTMLE,DynamicRegimen
from ratio_hidden import hidden,chosen
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
IX=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LR())
PX=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LinearRegression())
#       kind, rows, share of S, P(A1=1) outside and in S, P(A2=1), risk of the event at time 1 and at time 2 (0 in the first place: one outcome at the end)
#       as (outside S untreated, treated), (in S untreated, treated); the untreated row outside S is on neither policy
LAWS={"part_first":("end",6000,.10,(.5,.05),.5,((0,0),(0,0)),((.01,.01),(.70,.15))),
      "early_event":("event",6000,.10,(.5,.05),.5,((.007,.007),(.40,.07)),((.003,.003),(.50,.08))),
      "shared_event":("event",4000,.106,(.1,.1),.5,((.0036,.0036),(.0267,.60)),((.0036,.0036),(.0267,.68))),
      "regimens":("second",4000,.10,(.5,.5),.3,None,((.2,.2),(.1,.03))),
#       rows, shares of strata 1 and 2, P(A2=1) in strata 0 to 2, risks at the end by stratum (untreated, treated at node 2)
      "empty_shared":("empty",3500,(.02,.78),(.5,.04,.5),None,None,((.02,.02),(.02,.80),(.03,.08)))}
RULES="none chosen always pooled swap unshared credit".split()
def adapt(h): return (np.asarray(h["S"])==0).astype(float)
def in12(h): return (np.asarray(h["S1"])+np.asarray(h["S2"])>0).astype(float)
def in1(h): return (np.asarray(h["S1"])>0).astype(float)
def fit(c,i):
    kind,n,pw,g1,g2,h1,h2=LAWS[c];rng=np.random.default_rng([3527,list(LAWS).index(c),i]);kw=dict(n_folds=1,simultaneous=False,random_state=0,pseudo_learner=PX(),treatment_learner=LR());D=lambda nm,*r:DynamicRegimen(nm,r,rule_kind="known")
    if kind=="empty":
        q=np.array(h2);S=rng.choice(3,n,p=[1-sum(pw),*pw]);A1=rng.binomial(1,.5,n);A2=rng.binomial(1,np.array(g1)[S]);Y=rng.binomial(1,q[S,A2]);p=np.array([1-sum(pw),*pw]);t1,t0=p@[q[0,0],q[1,1],q[2,1]],p@[q[0,0],q[1,1],q[2,0]]
        f=pd.DataFrame(dict(S1=(S==1)*1,S2=(S==2)*1,A1=A1,A2=A2,Y=Y));return LTMLE({"one":D("one",1,in12),"zero":D("zero",1,in1)},reference="zero",outcome_learner=LR(),**kw).fit(f,outcome="Y",treatment=("A1","A2"),baseline=("S1","S2")),("one","zero"),np.log(t1/t0)
    S=rng.binomial(1,pw,n);A1=rng.binomial(1,np.array(g1)[S]);A2=rng.binomial(1,g2,n);h2=np.array(h2)
    if kind=="second":
        Y=rng.binomial(1,h2[S,A2]);f=pd.DataFrame(dict(S=S,A1=A1,A2=A2,Y=Y));r=LTMLE({"always":(1,1),"adapt":D("adapt",1,adapt)},reference="always",outcome_learner=IX(),**kw).fit(f,outcome="Y",treatment=("A1","A2"),baseline=("S",))
        return r,("adapt","always"),np.log((pw*h2[1,0]+(1-pw)*h2[0,1])/(pw*h2[1,1]+(1-pw)*h2[0,1]))
    h1=np.array(h1);Y1=rng.binomial(1,h1[S,A1]);Y2=np.maximum(Y1,rng.binomial(1,h2[S,A1]));f=pd.DataFrame(dict(S=S,A1=A1,A2=A2,Y=Y2));out="Y"
    if kind=="event": f=pd.DataFrame(dict(S=S,A1=A1,Y1=Y1,A2=np.where(Y1==1,np.nan,A2),Y2=Y2));out=("Y1","Y2")
    risk=1-(1-h1)*(1-h2);t1=pw*risk[1,0]+(1-pw)*risk[0,1];t0=pw*risk[1,1]+(1-pw)*risk[0,1]
    return LTMLE({"always":(1,1),"adapt":D("adapt",adapt,1)},reference="always",outcome_learner=IX(),**kw).fit(f,outcome=out,treatment=("A1","A2"),baseline=("S",)),("adapt","always"),np.log(t1/t0)
def one(a):
    c,i=a
    try: r,nm,tr=fit(c,i);ks=[k for k in r.estimates if k.startswith("ey") or k.startswith("risk_")];e1,e0=(r.estimates[[k for k in ks if x in k][-1]] for x in nm);e=r.ratio(*[[k for k in ks if x in k][-1] for x in nm])
    except Exception as x: return c,type(x).__name__,*[np.nan]*(2*len(RULES)+6)
    b1,b0=1/e1.psi,-1/e0.psi;v=e._default_variance();R=e1._record,e0._record,b1,b0;K=e1._record.decisions
    x=replace(e,psi=np.log(e1.psi/e0.psi),scale="difference",bounds=None,log_psi=None,skew_interval=True,influence_curve=np.asarray(e1.influence_curve)*b1+np.asarray(e0.influence_curve)*b0,variance=v,components=None,transform=None,_record=None)
    T=hidden(*R);h=dict(none=0.,chosen=chosen(T,v,K),always=T,pooled=chosen(hidden(*R,last_levels=False),v,K),swap=hidden(*R,swap=True),unshared=hidden(*R,shared=False),credit=hidden(*R,nodes=False))
    M=lambda z:(float(z[0]>tr),float(z[1]<tr));L={k:replace(x,variance=v+h[k])._interval_limits(.05,0.) for k in RULES};now=np.log(e.plugin_interval);w=lambda z:z[1]-z[0]
    return c,e.support.label+("" if e.supplies_inference else " withheld"),*M(now),*[m for k in RULES for m in M(L[k])],w(L["chosen"])/w(now),w(L["chosen"])/w(L["none"]),float(h["chosen"]>0),np.sqrt(1+T/v)
if __name__=="__main__":
    N=int(sys.argv[1]);names=sys.argv[2:] or list(LAWS)
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(c,i) for c in names for i in range(N)],chunksize=10),columns=["c","label","today_l","today_h"]+[k+b for k in RULES for b in("_l","_h")]+["len","lenn","flagged","factor"])
    cov=lambda f,a:"%s %.4f (%.4f, %.4f)"%(a,1-f[a+"_l"].mean()-f[a+"_h"].mean(),f[a+"_l"].mean(),f[a+"_h"].mean())
    for c,g in D.groupby("c",sort=False):
        f=g.dropna();u=f[f.flagged==0]
        print(c,len(f),"of",len(g),g.label.value_counts().to_dict(),"| flagged %.3f, others: %s | SE factor median %.3f mean %.3f"%(f.flagged.mean(),cov(u,"none") if len(u) else "none",f.factor.median(),f.factor.mean()))
        for nm,f in(("all",f),("not withheld",f[~f.label.str.contains("withheld")])):
          if nm=="all" or 0<len(f)<len(g): print("   %s:"%nm," | ".join(cov(f,a) for a in ["today"]+RULES),"| log length of chosen over today, mean %.3f; over nothing added, mean %.3f SD %.3f"%(f.len.mean(),f.lenn.mean(),f.lenn.std()))
