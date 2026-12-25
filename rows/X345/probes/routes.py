"""Which routes show an interval when arm 0's outcome never varies. usage: routes.py c (the constant) [lo hi]"""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as c
from cleverly.estimators import TMLE, DRTMLE, CTMLE
from cleverly.inference.influence import supplies_inference
const=float(sys.argv[1]); qb=(float(sys.argv[2]),float(sys.argv[3])); binary=len(sys.argv)>4
rng=np.random.default_rng(5); n=1500
W=rng.normal(size=n);V=rng.binomial(1,.5,n);A=rng.binomial(1,1/(1+np.exp(-.3*W)));M=rng.binomial(1,.3+.3*A)
Y=np.where(A==1,rng.binomial(1,.4,n) if binary else rng.gamma(2,2.5,n),const)
d=pd.DataFrame(dict(W=W,V=V,A=A,M=M,Y=Y)); V1=d.assign(Y=np.where((A==0)&(V==0),(rng.binomial(1,.4,n) if binary else rng.gamma(2,2.5,n)),d.Y))
Q=LogisticRegression() if binary else LinearRegression(); G=LogisticRegression()
def show(tag,f):
    try:
        r=f(); es=getattr(r,"estimates",None)
        if es is None: es={k:r[k] for k in r}
        print(f"{tag:26s}", "; ".join(f"{k}={'SHOWN' if supplies_inference(e.inference) else 'x'}:{e.inference if e.inference!='influence_curve' else ''} se={e.plugin_std_error:.3f} {str(getattr(getattr(e,'support',None),'label',''))[:4]}" for k,e in list(es.items())[:7]))
    except Exception as x: print(f"{tag:26s} ERR {type(x).__name__}: {str(x)[:230]}")
kq={} if binary else dict(q_bounds=qb)
def pt(cls=TMLE,data=d,fit={},**k):
    def f():
        k2={**dict(outcome_learner=Q,treatment_learner=G,random_state=1),**kq,**k}
        r=cls(**k2).fit(data,outcome="Y",treatment="A",covariates=["W","V"],**fit); return r.single() if hasattr(r,"single") else r
    return f
from cleverly.longitudinal import LTMLE
S=c.CausalStudy(d,design=c.PointTreatment(outcome="Y",treatment="A",adjustment=["W","V"]))
kw=dict(outcome_learner=Q,treatment_learner=G,random_state=1,**kq)
def st(est,method=None,s=S,**k):
    def f():
        a={**kw,**k}; 
        if method is not None: a={**{x:y for x,y in a.items() if x!="q_bounds"}}; a["method"]=method
        r=s.identify(est).estimate(**a); return r
    return f
from cleverly.bases import Linear, Modifiers
from cleverly.interventions import *
import cleverly.interventions as I
from cleverly.estimators import AdaptiveIPTW
from cleverly.interventions import Incremental, Static, Rule, Shift, Stochastic
from cleverly.data.mediation_data import MediationData
from cleverly.estimators import MediationTMLE
from cleverly.longitudinal import LTMLE
E3=("ate","att","atc","ey0","ey1")
YM=np.where((A==0)&(M==1),const,np.where(A==0,rng.binomial(1,.4,n) if binary else rng.gamma(2,2.5,n),Y)); show("CDE const at M=1",lambda: TMLE(estimands=("ate","att"),outcome_learner=Q,treatment_learner=G,random_state=1,**kq).fit(d.assign(Y=YM),outcome="Y",treatment="A",covariates=["W","V"],intermediate="M")[1.0])
show("CDE",lambda: TMLE(estimands=("ate","att"),outcome_learner=Q,treatment_learner=G,random_state=1,**kq).fit(d,outcome="Y",treatment="A",covariates=["W","V"],intermediate="M")[1.0])
show("IPSI point",lambda: S.identify(c.IncrementalMean((Incremental(2.0),))).estimate(**kw)); show("regimes",pt(interventions=[Static(1),Static(0),Rule(lambda f:(f["V"]>0).astype(int),"v",rule_kind="known")]))
d3=pd.concat([d,d[d.A==1].assign(A=2,Y=lambda f:f.Y+(0 if binary else 1))],ignore_index=True)
show("3 arms",pt(data=d3,estimands=("att","ate","atc")))
rng2=np.random.default_rng(1); dm=d.assign(D=rng2.binomial(1,.85,n)); dm.loc[dm.D==0,"Y"]=np.nan
show("missing",pt(data=dm,estimands=("ate","att"),fit=dict(delta="D")))
show("clusters",pt(data=d.assign(id=np.arange(n)//5),estimands=("ate","att"),fit=dict(id="id")))
show("msm A V",lambda: S.identify(c.MSMProjection(c.MSM.linear(modifiers=("V",)) if hasattr(c,"MSM") else __import__("cleverly.msm",fromlist=["MSM"]).MSM.linear(modifiers=("V",)))).estimate(**kw))
show("proj V=1 const",st(c.ConditionalContrast(Modifiers(["V"]),model=Linear(["V"])),s=c.CausalStudy(V1,design=c.PointTreatment(outcome="Y",treatment="A",adjustment=["W","V"]))))
from sklearn.dummy import DummyClassifier
show("AdaptiveIPTW known",lambda: AdaptiveIPTW(treatment_learner=G,reduced_outcome_learner=LinearRegression(),random_state=1,estimands=["ey1","ey0","ate"],treatment_probabilities=np.full(n,.5) ) .fit(d,outcome="Y",treatment="A",covariates=["W","V"]).single())
show("Riesz ATE",lambda: S.identify(c.ATE()).estimate(method=c.RieszTMLEMethod(),random_state=1,**kq))
def at():
    s=rng2.binomial(1,.5,n); f=d.assign(S=s)
    m=c.AdaptiveTMLEMethod(form="pooled",models=c.ModelSpec(outcome_learner=Q,treatment_learner=G),cross_fitting=c.CrossFitting(enabled=False,learner_folds=3)).with_overrides(random_state=7)
    return c.CausalStudy(f,design=c.TrialWithExternalData(outcome="Y",treatment="A",adjustment=("W",),source="S")).identify(c.TrialATE(population="trial")).estimate(method=m)
show("ATMLE",at)
ds=d.assign(score=.3*W+V)
def sc():
    e=c.CausalStudy(ds,design=c.PointTreatment(outcome="Y",treatment="A",adjustment=["W","V"])).identify(c.ConditionalContrast(Modifiers(["V"]),model=Linear(["V"])))
    r=e.assess_score("score",computed_from=["W","V"],score_kind="external",outcome_learner=Q,treatment_learner=G,**kq); return r
show("assess_score",sc)
def tc():
    r=pt(estimands=("att","ate"))(); print("   trunc curve:",r.sensitivity.truncation_curve().to_string()[:900] if hasattr(r.sensitivity,"truncation_curve") else dir(r.sensitivity)[-15:]); return r
show("truncation",tc)
