"""Checks of `observed_mean` (ratio_hidden.py). Without missing outcomes it equals the one-residual form `hidden(natural=True)` behind the pilots of
paf.py, on the records of package fits, active bounds included. A worked row with missing outcomes gives the two contributions of the plan's T12.
Both forms get one residual here: the real two differ a little even without missing outcomes, because `ey0` is targeted (parts apart by up to .2%)."""
import warnings;warnings.filterwarnings("ignore")
import numpy as np
from dataclasses import replace
from cleverly.inference import _hidden
import ratio_hidden as rh
from paf import L,LR,TMLE,pd
gap=0.;added=low=lost=0;m=0
for k,(n,g,q0,q1) in enumerate(L+[(3000,(.06,.02),.05,.05)]):
    for i in range(40):
        r=np.random.default_rng([3528,k,i]);W=r.binomial(1,.5,n);A=r.binomial(1,np.array(g)[W]);Y=r.binomial(1,np.where(A==1,q1,q0))
        try: E=TMLE(outcome_learner=LR(),treatment_learner=LR(),**(dict(g_bounds=(.05,.95)) if k==len(L) else {}),cross_fit=False,simultaneous=False,random_state=0,estimands=("ey0","ey_obs")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W)),outcome="Y",treatment="A",covariates=["W"]).single().estimates
        except Exception: lost+=1;continue
        e0=next(v for x,v in E.items() if x!="ey_obs");po=E["ey_obs"].psi;p0=e0.psi;rec=e0._record;nd=rec.population.nodes[0];res=Y-rec.predictions[0][np.arange(n),nd.taken]
        for b1,b0 in((-1/po,p0/po**2),(-1.,1.)):
            a=rh.hidden(replace(rec,residuals=(res,)),replace(rec,chances=(nd.raw,),residuals=(res,)),b1,b0,natural=True);b=rh.observed_mean(nd.taken,np.ones(n,bool),Y,0,nd.raw,nd.bounded,nd.raw,np.ones((n,2)),res,res,rec.predictions[0],b1,b0)
            m+=1;added+=a>0;low+=(nd.raw!=nd.bounded).any();gap=max(gap,abs(a-b)/max(a,b,1e-300))
print("no missing outcomes: %d parts, %d above 0, %d with a chance under the bound, largest relative difference %.1e, fits lost %d"%(m,added,low,gap,lost))
for s,b1,b0 in(("par",-1.,1.),("paf",-1/.25,.2/.25**2)):
    l1,l0=b1/(.8*.5),b0/.5;print("%s, chance of the arm .8, to be observed .5, regressions .2 and .4, an event: two residuals %.2f, one residual (.2) %.2f, one residual (.4) %.2f"%(s,l1*.8+l0*.6,(l1+l0)*.8,(l1+l0)*.6))
