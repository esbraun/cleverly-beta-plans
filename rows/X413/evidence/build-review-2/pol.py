"""rho of a stochastic plan over two visits. The policy is the natural one (.5/.5 with chance .5), so everybody stays with chance 1."""
import cross as C,numpy as np,pandas as pd
from unittest.mock import patch
R=C.R; from cleverly.inference import thin_data as T
from cleverly.longitudinal import LTMLE,DynamicRegimen; from cleverly.interventions import Stochastic; from cleverly.learners import GLM
r=np.random.default_rng(3); n=2000; x=r.normal(size=n); a=r.binomial(1,.5,n); b=r.binomial(1,.5,n); y=r.binomial(1,.3,n)
d=pd.DataFrame(dict(X=x,A1=a,A2=b,Y=y)); half=lambda f:np.tile([.5,.5],(len(f),1))
pl=DynamicRegimen("nat",(Stochastic(half,"q",density_kind="known"),Stochastic(half,"q",density_kind="known")))
o=T.stay_chance
def s(h,g,l=1.): v=o(h,g,l); print("rho",v,"cells",len(h)); return v
with patch.object(R.counts,"stay_chance",s): f=LTMLE({"nat":pl,"never":0},reference="never",n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",baseline=["X"],treatment=["A1","A2"],time_varying=[[],[]])
