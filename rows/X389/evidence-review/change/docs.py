import sys, warnings, cleverly as c
from pathlib import Path
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import estimator as E
from sklearn.linear_model import LinearRegression, LogisticRegression
assert Path(c.__file__).parents[2].name == sys.argv[1]
warnings.simplefilter("ignore")
f,_=make_longitudinal_survival(n=140,seed=0)
cols=dict(outcome=("Y1","Y2"),treatment=("A1","A2"),baseline=("W1","W2"),
          time_varying=((),("L2",)),censoring=("C1","C2"))
opts=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),
          n_folds=2,learner_folds=2,random_state=17,simultaneous=False)
plans={"always":1,"never":0}
s=c.CausalStudy(f,design=c.LongitudinalTreatment(**cols))
e=s.identify(c.RegimeMean(plans,horizons=(2,),restricted_horizons=(2,)))
row=next(x for x in e.available_methods() if x.name=="ipsi")
print(row.available,row.refusal.reason.value if row.refusal else None)
for h in [(2,),None]:
    e=s.identify(c.RegimeMean(plans,horizons=h))
    r=e.estimate(method="ipsi",**opts)
    try: print(h,r.rmst("never",2).psi)
    except Exception as ex: print(type(ex).__name__,str(ex).split(".")[0])
