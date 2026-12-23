import numpy as np, warnings
from sklearn.dummy import DummyClassifier
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE
import sys; sys.path.insert(0,"/home/user/cleverly-beta-plans/rows/X237/pilot/longitudinal"); sys.dont_write_bytecode=True
from law import draw
warnings.simplefilter("ignore")
c=dict(n=1000,p=60,q=20,K=2,conf=1.2,keep=.95)
f,roles=draw(c,np.random.default_rng(3))
for gb in ((.2,1.),"auto",(.01,1.)):
    r=LTMLE({"always":(1,1),"never":(0,0)},reference="never",outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),censoring_learner=GLM(),n_folds=1,simultaneous=False,random_state=1,g_bounds=gb).fit(f,**roles)
    e=r["ey_regimen[always]"]; print("fit",gb,e.inference,e.supplies_inference,e.support.label,e.support.row)
    try:
        t=r.sensitivity.truncation_curve(bounds=[(.2,1.),(.01,1.)]) if hasattr(r,"sensitivity") else None
        d=t.to_frame() if hasattr(t,"to_frame") else t; print([x for x in d.columns]); print(d[[x for x in d.columns if x in("bound","lower","g_bounds","parameter","name","inference","support","std_error")]].to_string())
    except Exception as x: print(type(x).__name__,str(x)[:300])
# width live: two visits, censoring, mild confounding
c=dict(n=4000,p=100,K=2,conf=.2,keep=.95); f,roles=draw(c,np.random.default_rng(3))
r=LTMLE({"always":(1,1),"never":(0,0)},reference="never",outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),censoring_learner=GLM(),n_folds=1,simultaneous=False,random_state=1).fit(f,**roles)
for k,e in r.estimates.items(): print("live",k,e.support.label,e.support.row)
