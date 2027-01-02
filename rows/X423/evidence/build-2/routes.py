"""Use the same assignments and positive rows, with zero-weight copies added."""
import hashlib, warnings, sys
from datetime import datetime
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import provenance
from cleverly.estimators import TMLE,CTMLE,DRTMLE,ctmle,targeting
from cleverly.learners.crossfit import Folds
from cleverly.msm import MSM
from cleverly.estimators.serialize import dumps,loads
from tests.unit import test_hazard_targeting_rules as hz,test_hazard_msm as hm,test_stopping_rule_longitudinal as panel
from tests.unit.test_effect_modification_exact import declared
from tests.conftest import linear_drtmle
from tests.unit import test_estimator_invariances as battery
class Clock(datetime):
    @classmethod
    def now(cls,tz=None):
        return datetime(2027,1,2,tzinfo=tz)
def design(label,horizon,frame):
    return hm._design(True)(label,horizon,frame)
def pad(d,z):
    return pd.concat([d,d.iloc[:len(d)//4].assign(wt=0.)],ignore_index=True) if z else d
walk=hz.hazard_module.walk_curve
solve=targeting.solve_one_step
def fit(route,rule,z,cap=100,weighted=False):
    targeting.solve_one_step=lambda *a,**k:solve(*a,**{**k,"max_steps":cap})
    hz.hazard_module.walk_curve=lambda *a,**k:walk(*a,**{**k,"max_steps":cap})
    lr=LogisticRegression(C=np.inf,max_iter=5000,tol=1e-10)
    if route.startswith("haz"):
        d=hz.LAW.frame()
        d["wt"]=1.+weighted*(np.arange(len(d))%3)
        kw=dict(msm=MSM(design=design,terms=("1","a","t","aW"),design_kind="known",link="logit")) if route=="hazmsm" else {}
        return hz.LTMLE(hz.REGIMENS,n_folds=1,random_state=1,survival_model="hazard",stopping=rule,targeting="iterative" if route=="haziter" else "one_step",max_iter=cap,step_size=.02,outcome_learner=hm.Additive() if kw else hz.ArmOnly(),treatment_learner=hz.CellProbabilities(),censoring_learner=hz.CellMeans(),**kw).fit(pad(d,z),weights="wt",**hz.LAW.fit_columns())
    if route in ("seq","trim"):
        d,_=panel.make_longitudinal(n=300,seed=12)
        d["wt"]=1.+weighted*(np.arange(len(d))%3)
        return hz.LTMLE(panel.PLANS,n_folds=1,stopping=rule,ratio_trim=.9 if route=="trim" else None,**panel.learners(treatment_learner=lr,outcome_learner=lr,censoring_learner=lr)).fit(pad(d,z),outcome="Y",weights="wt",**panel.NODES)
    if route in ("dr","penalty"):
        d=battery.frame("drtmle","Z")
        d["wt"]=1.+weighted*(np.arange(len(d))%3)
        kw={} if route=="penalty" else dict(treatment_learner=lr,reduced_treatment_learner=lr)
        return DRTMLE(**linear_drtmle(**kw,stopping=rule,cross_fit=False,estimands=("ate",))).fit(pad(d,z),outcome="Y",treatment="A",weights="wt").single()
    r=np.random.default_rng([77,1])
    w=r.normal(size=240); a=r.binomial(1,1/(1+np.exp(-1.2*w)))
    y=r.binomial(1,1/(1+np.exp(-.5+a*.6+w+.8*a*w*w)))
    d=pad(pd.DataFrame(dict(Y=y,A=a,W=w,V=r.normal(size=240),S=(w>0).astype(int),wt=1.+weighted*(np.arange(240)%3))),z)
    labels=np.r_[np.arange(240)%5,np.repeat([0,1],[50,10])]
    TMLE._folds=lambda self,data,seed=None:Folds(labels[:data.n],5)
    kw=dict(n_folds=5,targeting_scheme="fold")
    args={}
    if route in ("joint","bound","search"):kw.update(msm=MSM.linear())
    if route in ("bound","search"):kw.update(step_bound=.01,step_search=route=="search")
    if route=="effect":kw.update(effect_modification=declared("difference"))
    if route=="strata":args.update(strata=["S"]);kw["targeting_scheme"]="pooled"
    if route=="ct":
        ctmle.make_folds=lambda n,v,*a,**k:Folds(np.arange(n)%v,v)
        kw=dict(strategy="ordered",ordering=("W","V"),selection_folds=2,selection_split=np.arange(len(d))%2,cross_fit=False,estimands=("ate",))
    return (CTMLE if route=="ct" else TMLE)(outcome_learner=lr,treatment_learner=lr,random_state=1,simultaneous=False,stopping=rule,targeting="iterative" if route in ("bound","search") else "one_step",step_size=.01,max_iter=cap,**kw).fit(d,outcome="Y",treatment="A",covariates=["W","V"] if route=="ct" else ["W","S"] if route=="strata" else ["W"],weights="wt",**args).single()
def digest(b):
    return hashlib.sha256(b).hexdigest()
def audit(route,rule,cap,mode):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        a=fit(route,rule,rule=="relative",cap,mode=="weighted")
    if mode!="pairs":
        raw=dumps(a)
        b=loads(raw)
        for k,e in a.estimates.items():
            assert e.psi==b.estimates[k].psi
            np.testing.assert_array_equal(e.influence_curve,b.estimates[k].influence_curve)
        print(mode,route,rule,len(raw),digest(raw),digest(repr([(w.category.__name__,str(w.message)) for w in caught]).encode()))
        return
    b=fit(route,rule,True,cap)
    ref=fit("seq",rule,False,cap) if route=="trim" else a
    diff={k:abs(b.estimates[k].psi-e.psi) for k,e in a.estimates.items()}
    errors=[v/ref.estimates[k].std_error for k,v in diff.items() if ref.estimates[k].supplies_inference]
    print(route,rule,cap,max(errors,default=None),max(diff.values()))
    if route in ("joint","bound","point","effect","search"):
        for f in (a,b):
            rec=next(iter(f.fluctuations.values()))
            print([(x.n_iter,x.converged,round(x.rule_ratio,6)) for x in rec.folds])
    if route.startswith("haz"):
        for f in (a,b):
            rec=next(iter(hz._records(f).values()))
            print(rec.n_iter,rec.converged,rec.rule_ratio,rec.thresholds)
if __name__=="__main__":
    provenance.datetime=Clock
    warnings.simplefilter('ignore')
    for mode in sys.argv[1:] or ['equal','weighted','pairs']:
        for rule in ("scaled_var","sample_size"):
            for route in "joint bound point effect strata ct dr seq trim haz haziter hazmsm".split()+(['penalty','search'] if mode=='pairs' else []):
                for cap in ([100,2] if mode=="pairs" and route in ("joint","bound","haz","hazmsm") else [100]):
                    audit(route,rule,cap,mode)
    if 'equal' in sys.argv:
        for route in ('joint','bound','effect','haz','hazmsm'):
            audit(route,'relative',2,'padded')
