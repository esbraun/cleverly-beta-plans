import sys, warnings, hashlib
import cleverly as c
from pathlib import Path
assert Path(c.__file__).parents[2].name == sys.argv[1]
from cleverly.datasets import make_longitudinal_competing,make_longitudinal_survival
from cleverly.estimators.serialize import dumps,loads
from cleverly.longitudinal import estimator as E
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import _arm_leverage as arm
import numpy as np
warnings.simplefilter("ignore")
arm.ARM_SUPPORT_FLOOR=57.5
def safe(p,k):
    try: return getattr(p,k)
    except Exception as ex: return type(ex).__name__
def fit(comp,reps,plans=None):
    f,_=make_longitudinal_competing(n=220,seed=41) if comp else make_longitudinal_survival(n=140,seed=0)
    return E.LTMLE(plans or {"always":1,"never":0},reference="never",
        outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),censoring_learner=LogisticRegression(max_iter=1000),
        n_folds=2,learner_folds=2,random_state=17,simultaneous=False,repeats=reps,restricted_horizons=(2,)).fit(
        f,outcome={"relapse":("R1","R2"),"death":("D1","D2")} if comp else ("Y1","Y2"),
        treatment=("A1","A2"),baseline=("W1","W2"),time_varying=((),("L2",)),censoring=("C1","C2"))
for comp in (False,True):
    for reps in (1,2):
        r=fit(comp,reps)
        for v in (r,loads(dumps(r))):
            h=hashlib.sha256()
            bad=[]
            def check(tag,es):
                for key,x in es.items():
                    for p in (x,*(x.components or ())):
                        if p.name in es and p.support!=es[p.name].support: bad.append((tag,key,p.name))
                        h.update(repr((key,p.name,p.psi,safe(p,'std_error'),safe(p,'ci'),p.inference,p.support.label)).encode())
                        h.update(p.influence_curve.tobytes())
            check("main",v.estimates)
            for d in v.repeats:
                check("draw",d.estimates)
                check("own",E._own_estimates(d))
                for b in (v.config.g_bounds,(.4,1.)):
                    check(b,E._refit_bound(v,d,b).estimates)
            print(comp,reps,h.hexdigest()[:12],len(bad),bad[:2])
try:
    r=fit(False,1,{"never":0,"always":1,"always vs never":(1,0)})
    print(r.restricted_index)
except Exception as ex: print(type(ex).__name__,str(ex)[:200])
