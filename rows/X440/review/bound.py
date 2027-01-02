"""Which SE is right for a tilt-only contrast: sampling spread against the two reported SEs."""
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from tests.unit.test_gformula_policy_tilt import *
from cleverly.longitudinal import estimator as E, IPSI
from dataclasses import replace
Q=drawn(lambda h: share_of(.25,h),"quarter"); T=(Incremental(2.),Incremental(.5))
plans={"q":DynamicRegimen("q",T),"other":DynamicRegimen("other",(Q,Q)),"t2":DynamicRegimen("t2",(Incremental(3.),Incremental(1.))),"s":DynamicRegimen("s",(1,1))}
roles=dict(outcome="Y",treatment=["A","B"],baseline=["W"],time_varying=[[],["L"]])
o=dict(random_state=173,simultaneous=False,treatment_learner=GLM(),outcome_learner=GLM())
orig=E._estimates
def show(t,r):
    for k,e in r.estimates.items():
        print(t,k,"psi %.4f se %.4f src %s ci %s"%(e.psi,e.std_error,e.variance_source,np.round(e.ci,4)))
if __name__=="__main__":
    f=panel(); r=ParametricGFormula(plans,n_draws=40,**o).fit(f,**roles); show("gf kept  ",r)
    print("assignment at tilt nodes",np.unique(r.fits["q"].assignment,axis=0),len(f))
    keep=r.fits
    def leak(data,fits,*a,**k): return orig(data,{key:replace(x,policy=keep[key].policy) for key,x in fits.items()},*a,**k)
    E._estimates=leak; show("gf density",ParametricGFormula(plans,n_draws=40,**o).fit(f,**roles)); E._estimates=orig
    g=np.column_stack([np.full(len(f),1/3),(1+f.L)/3])
    show("ltmle     ",LTMLE(plans,n_folds=1,pseudo_learner=GLM(),**o).fit(f,treatment_probabilities=g,**roles))
    rng=np.random.default_rng(3); ps=[]
    for i in range(60):
        b=f.iloc[rng.integers(len(f),size=len(f))].reset_index(drop=True)
        b=ParametricGFormula(plans,n_draws=10,**o).fit(b,**roles); ps.append([e.psi for e in b.estimates.values()])
    print("bootstrap sd",dict(zip(r.estimates,np.round(np.std(ps,0,ddof=1),4))))
