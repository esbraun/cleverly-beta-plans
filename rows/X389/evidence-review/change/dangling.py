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
from cleverly.estimators import _arm_leverage as arm
arm.ARM_SUPPORT_FLOOR=57.5
s=c.CausalStudy(f,design=c.LongitudinalTreatment(**cols))
for cls in [c.RegimeMean,c.RegimeContrast]:
    r=s.estimate(cls({"always":1,"never":0},reference="never",horizons=(2,),
                     restricted_horizons=(2,)),**opts)
    d=r.repeats[0]
    print(cls.__name__,sum(k not in d.estimates for k,i in d.replaced_components))
    try: r.diagnostics.truncation_curve([r.config.g_bounds]); print("pass")
    except Exception as ex: print(type(ex).__name__,str(ex)[:90])
