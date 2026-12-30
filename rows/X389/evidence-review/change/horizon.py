import sys, warnings, cleverly as c
from pathlib import Path
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import estimator as E
from sklearn.linear_model import LinearRegression, LogisticRegression
assert Path(c.__file__).parents[2].name == sys.argv[1]
warnings.simplefilter("ignore")
f,_=make_longitudinal_survival(n=48,seed=0)
cols=dict(outcome=("Y1","Y2"),treatment=("A1","A2"),baseline=("W1","W2"),
          time_varying=((),("L2",)),censoring=("C1","C2"))
opts=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),
          n_folds=2,learner_folds=2,random_state=17,simultaneous=False)
e=c.CausalStudy(f,design=c.LongitudinalTreatment(**cols)).identify(
    c.RegimeContrast({"always":1,"never":0},reference="never",horizons=(2,),restricted_horizons=(2,)))
r=e.estimate(**opts)
d=r.repeats[0]
b=r.config.g_bounds
re=E._refit_bound(r,d,b)
print({x.support.row for x in r.estimates.values()},{p.support.row for x in r.estimates.values() for p in x.components or ()})
for v in [r,re]:
    x=v.estimates["rmst_regimen[always vs never @ t=2]"]
    for p in x.components:
        print(p.name,round(p.psi,5),p.support.label,"F44" in p.support.evidence)
