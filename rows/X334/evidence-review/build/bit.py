import numpy as np, pandas as pd, warnings, sys, pickle, os
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import TMLE
from cleverly.interventions import *
from cleverly.longitudinal import LTMLE, SDR
import cleverly
out={}
def rec(tag,R):
    for k,e in R.estimates.items():
        try: ci=tuple(e.ci)
        except Exception as x: ci=type(x).__name__
        try: p=e.pvalue
        except Exception as x: p=type(x).__name__
        b=e.bootstrap
        bb=None if b is None else tuple(np.ravel(getattr(b,"ci",0)))
        out[(tag,k)]=(e.psi,e.variance,ci,p,e.interval_scale,e.support.label,e.variance_source,bb)
    s=getattr(R,"simultaneous",None)
def go(tag,f):
    try: rec(tag,f())
    except Exception as x: out[(tag,"ERR")]=(type(x).__name__,str(x)[:150])
r=np.random.default_rng(3); n=600
W=r.normal(size=n);V=r.binomial(1,.4,n);A=r.binomial(1,1/(1+np.exp(-.5*W)));p=1/(1+np.exp(-(-1+.6*W+.5*A)))
Y=r.binomial(1,p);C=W+A+r.normal(size=n);D=r.normal(.3*W,1)
f=pd.DataFrame(dict(W=W,V=V,A=A,Y=Y,C=C,D=D,cl=np.arange(n)//4,w=r.uniform(.5,2,n),O=r.binomial(1,.85,n)))
f["Ym"]=np.where(f.O==1,f.Y,np.nan)
f["YD"]=r.binomial(1,1/(1+np.exp(-(-1+.4*W+.4*D))))
lr=LogisticRegression(C=10); ol=LinearRegression()
def pt(y="Y",a="A",o=lr,fk={},**k):
    k={"cross_fit":False,"random_state":0,"treatment_learner":lr,**k}
    return lambda:TMLE(outcome_learner=o,**k).fit(f,outcome=y,treatment=a,covariates=["W","V"],**fk).single()
go("static",pt()); go("static_cf",pt(cross_fit=True)); go("w",pt(fk={"weights":"w"})); go("cl",pt(fk={"id":"cl"}))
go("rep",pt(cross_fit=True,repeats=3)); go("cont",pt("C",o=ol)); go("boot",pt(n_bootstrap=20)); go("nobayes",pt(calibrate_propensity=False))
go("miss",pt("Ym",fk={"delta":"O"},missingness_learner=lr))
go("foldev",pt(cross_fit=True,cv_evaluation=True,estimands=['ate']))
rules=[Static(1),Static(0),Rule(lambda h:(np.asarray(h["W"])>0)*1.,name="d",rule_kind="known")]
go("rules",pt(interventions=rules,estimands=None)); go("rulescl",pt(interventions=rules,estimands=None,fk={"id":"cl"})); go("rulesc",pt("C",o=ol,interventions=rules,estimands=None))
go("rulesboot",pt(interventions=rules,estimands=None,n_bootstrap=20))
go("inc",pt(incremental=[Incremental(1.),Incremental(1.5)],estimands=None))
pol=[ModifiedPolicy("stay",apply=lambda a,h:a,policy_kind="known"),ModifiedPolicy("up",apply=lambda a,h:np.minimum(np.asarray(a,float)+1,1),policy_kind="known")]
go("mtp",pt(policies=pol,estimands=None))
def pl():
    q=np.random.default_rng(5);L1=q.normal(size=n);A1=q.binomial(1,.5,n);L2=L1+.5*A1+q.normal(size=n);A2=q.binomial(1,1/(1+np.exp(-.4*L2)))
    return pd.DataFrame(dict(L1=L1,A1=A1,L2=L2,A2=A2,Y=q.binomial(1,1/(1+np.exp(-(-1+.4*L2+.3*A1+.3*A2)))),cl=np.arange(n)//4))
P=pl()
for K in(LTMLE,SDR):
  for cf in(False,True):
    for nm,reg in dict(st={"a":(1,1),"b":(0,0)},sh={"a":(1,1),"b":(1,0)}).items():
      go(f"{K.__name__}{cf}{nm}",lambda:K(reg,outcome_learner=lr,treatment_learner=lr,pseudo_learner=ol,n_folds=3 if cf else 1,random_state=0).fit(P,outcome="Y",treatment=["A1","A2"],baseline=["L1"],time_varying=[[],["L2"]]))

import tempfile
def ld(tag,g):
    R=g(); d=tempfile.mkdtemp()+"/r"; R.save(d); S=cleverly.load(d); rec(tag,S)
    k=[k for k in S.estimates if S.estimates[k].components][-1]
    c=list(S.estimates)[1::-1]
    q=S.contrast(lambda p:p[0]-p[1],c); out[(tag,"form")]=(q.psi,q.variance,tuple(q.ci),q.interval_scale,q.support.label)
    print(tag,[(x,np.round([a.ci[0]-R.estimates[x].ci[0],a.variance-R.estimates[x].variance],14)) for x,a in S.estimates.items() if np.any(np.array(a.ci)!=R.estimates[x].ci)], q.ci,S.estimates[k].ci,getattr(q,"_added",None),getattr(S.estimates[k],"_added",None))
f["Yr"]=r.binomial(1,np.where(f.A==1,.004,.15))
sr=[Static(0),Rule(lambda h:(np.asarray(h["W"])>1.2)*1.,name="d",rule_kind="known")]
for t,g in dict(ldr=pt("Yr",interventions=sr,estimands=None),ldinc=pt(incremental=[Incremental(1.),Incremental(1.5)],estimands=None)).items():
    try: ld(t,g)
    except Exception as x: print(t,repr(x)[:300])
pickle.dump(out,open(sys.argv[1],"wb")); print(len(out),[ (k[0],v) for k,v in out.items() if k[1]=="ERR"],cleverly.__file__)
