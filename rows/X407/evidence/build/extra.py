"""Additional route, deletion and first/second path witnesses."""
from pathlib import Path
import warnings
from unittest.mock import patch

import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.longitudinal import LTMLE, Repeated, ParametricGFormula
from cleverly.longitudinal.collaborative import SurvivalCTMLE
from cleverly.longitudinal.drift import SurvivalDRTMLE
from cleverly.riesz.longitudinal import RieszLTMLE
from cleverly.riesz import DirectRiesz
from cleverly.interventions import Incremental, Shift, DoseQuantile, Stochastic
from cleverly.longitudinal.regimen import Plan, DynamicRegimen
from cleverly.exceptions import CapabilityError
from cleverly.longitudinal import estimator
from tests.unit import test_cluster_jackknife_fitted as j
from tests.unit import test_fitted_policy as f

assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
warnings.simplefilter("ignore")
t,s=Incremental(2.),j.known_policy(1/3,2/3)
def plans(tilt):
    return j.scripted_regimens({"p":(t if tilt else s,j.ARMS)})

def display(tag,fit):
    for name,a in fit.estimates.items():
        print(tag,name,round(a.psi,7),a.inference,a.support.label, a.ci if a.supplies_inference else "-")

frame=j.tilt_frame()
for v in (None,"influence_curve","jackknife"):
    fit,oracle,_=j.tilt_pair(frame,plans,variance=v)
    display(v,fit)

# Reuse the unit witnesses to print each oracle comparison.
original=f.tilt_pair
def trace(*args,**kwargs):
    a,b,w=original(*args,**kwargs)
    display(label,a)
    return a,b,w
with patch.object(f,"tilt_pair",trace):
    for label in (.001,1.,1000.,"units","step","constant"):
        f.test_tilt_limits(label)
    for label in ("partial","exact","varying","three","two"):
        f.test_tilt_densities(label)
    for label in ("TP","PT","TD","DT"):
        f.test_tilt_cap(label,5,None)
    label="TP1"
    f.test_tilt_cap("TP",1,None)
    label="TPcluster"
    f.test_tilt_cap("TP",5,"influence_curve")

mask=frame.id==4
g=np.where(mask,.5,(frame.W>0).astype(float))
a=np.random.default_rng(18).binomial(1,g)
fr=frame.assign(Y=frame.Y-frame.A1+a,A1=a,G=g,B=1-g,V=mask.astype(float))
cols=dict(outcome="Y",treatment=["A1","A2"],baseline=["W","V"],id="id",treatment_probabilities={"A1":{0:"B",1:"G"}})
def den(h):
    g=np.where(np.asarray(h["V"])>0,.5,(np.asarray(h["W"])>0).astype(float))
    return np.column_stack([1-g,2*g])/(1+g)[:,None]
def varying(tilt,refits=False):
    return j.scripted_regimens({"p":(t if tilt else Stochastic(den,"q",density_kind="known"),j.ARMS)},refits=refits)
saved=Plan._with_fold_tilts
resolved=[]
def watch(self,data,nodes):
    result=saved(self,data,nodes)
    for child in result.fold_plans:
        assert child.point_mass_nodes==result.point_mass_nodes
        for time in nodes:
            if result.is_policy_node(time):
                assert child.policy_at(time) is result.policy_at(time)
    resolved.append(result.point_mass_nodes)
    return result
with patch.object(Plan,"_with_fold_tilts",watch):
    fit,oracle,_=j.tilt_pair(fr,varying,columns=cols,variance="jackknife")
assert resolved[0]==() and resolved.count((1,))==1
j.check_deletions(fit,oracle,varying,fr,cols)
print("collapse by deletion",resolved)

out=j.fitted_frame(100).assign(P=.5)
prob={"A1":f.HALF}
surv=out.assign(A2=out.A2.where(out.E1==0))
binary=dict(outcome_learner=LogisticRegression(),q_bounds=None)
for label,df,outcome,settings in [
    ("repeated",out,Repeated(["Y1","Y"]),{}),
    ("causes",surv,{"r":["R1","R2"],"d":["D1","D2"]},binary|dict(competing_learner=LogisticRegression())),
    ("restricted",surv,["E1","E2"],binary|dict(restricted_horizons=[2])),
]:
    fit,oracle,_=j.tilt_pair(df,plans,columns=dict(outcome=outcome,treatment_probabilities=prob),**settings)
    display(label,fit)
    j.check_replay(fit,oracle)

for engine,kwargs in [(SurvivalCTMLE,{}),(SurvivalDRTMLE,{}),(RieszLTMLE,dict(representer=DirectRiesz())),(ParametricGFormula,{})]:
    results=[]
    for tilt in (True,False):
        try:
            model=engine(plans(tilt),random_state=0,n_folds=5,**kwargs)
            result=model.fit(surv,**(f.TILT_COLUMNS|dict(outcome=["E1","E2"],treatment_probabilities=prob)))
        except (CapabilityError,ValueError) as error:
            print(engine.__name__,tilt,type(error).__name__,str(error)[:165])
            results.append(None)
        else:
            display(engine.__name__,result)
            results.append(result)
    if all(results):
        j.check_reports(*results)
print("extra routes complete")

