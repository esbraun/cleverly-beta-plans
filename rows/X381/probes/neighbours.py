"""Vary a column's physical unit, keeping the outcome and underlying law."""
from reproduce import *
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from cleverly.bases import Linear
from cleverly.msm import MSM
from cleverly.estimators.tmle import TMLE
from tests.unit import test_targeting_curves as tc, test_dose_response as dr
from types import SimpleNamespace

warnings.simplefilter("ignore")
d = frame(pattern(1200,0.,1.), seed=3)
parent,data,w = tc._misspecified()

def targeting(u):
    c=tc.tc.targeting_fit(parent,data,{"S":u*(w[:,0]+.1*w[:,1]),"Z":w[:,1]/u},
                          pair=(1.,0.), n_half_samples=20, random_state=0)
    return [r["estimate"] for q in ("toc","autoc","gain","qini") for r in c.rows(q)]

def opts():
    def learner():
        return make_pipeline(StandardScaler(),LogisticRegression())
    return dict(outcome_learner=learner(),treatment_learner=learner(),random_state=3,cross_fit=False)

def effect(u):
    study=CausalStudy(d.assign(W=u*d.W), design=PointTreatment(outcome="Y",treatment="A",
                                                                adjustment=("W","S")))
    e=study.identify(ConditionalContrast(Modifiers(["W"]),model=Linear(["W"])))
    a=e.estimate(**opts()).effect_curve()
    pred=a.predict(pd.DataFrame({"W":u*np.array([-.5,0.,.5])}),interval=True)
    return pred.select_dtypes(include="number").to_numpy().ravel()

def working(u):
    a=TMLE(msm=MSM.linear(modifiers=("W",),link="logit"),simultaneous=False,
           **opts()).fit(d.assign(W=d.W*u), outcome="Y",treatment="A",covariates=["W","S"]).single()
    return [v.psi*(u if "W" in k else 1) for k,v in a.estimates.items()]

def dose(u):
    c=dr.EXACT_CURVE
    c=dr.DoseResponse(doses=tuple(x*u for x in c.doses),bandwidths=tuple(x*u for x in c.bandwidths),
                      support=tuple(x*u for x in c.support))
    est=dr.DoseResponseTMLE(c,cross_fit=False,fluctuation="linear")
    x=dr._exact_rows()
    dat=est._engine()._prepare(x.assign(A=x.A*u),outcome="Y",treatment="A",covariates=["W"],
        delta=None,weights="p",id=None,intermediate=None,strata=None,treatment_kind="continuous")
    rule=c.quadrature(dr.EXACT_EDGES*u)
    n=dr._Nuisance(dat,rule)
    W=dat.covariates[:,0]
    n.outcome.observed=dr._q_wrong(dat.treatment/u,W)
    n.node_predictions=dr.NodePredictions((np.arange(dat.n),),
                          (np.column_stack([dr._q_wrong(a/u,W) for a in rule.nodes]),))
    n.density=SimpleNamespace(density_at=lambda a: dr._g_exact(a/u,W)/u,
        _density_on=lambda rows,doses: dr._g_exact(doses[None,:]/u,W[rows,None])/u)
    results=est._target(dat,n,[(rule,0)],dr.UNCLASSIFIED,dr._floor(dat,n))[0][0]
    return [v for e in results.values() for v in (e.psi,e.plugin_std_error)]

for f in (targeting,working,effect,dose):
    b=None
    for u in (1.,1e-12,1e-8,1e-4,1e4,1e8,1e12):
        try:
            a=np.array(f(u))
            if b is None: b=a
            print(f.__name__,u,a.shape,np.max(abs(a-b)),a[:4],flush=True)
        except Exception as err:
            print(f.__name__,u,type(err).__name__,str(err)[:142],flush=True)
