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
from cleverly.estimators.serialize import loads,dumps
arm.ARM_SUPPORT_FLOOR=57.5
s=c.CausalStudy(f,design=c.LongitudinalTreatment(**cols))
for kind in [c.RegimeMean,c.RegimeContrast]:
    for h in [None,(2,)]:
        for reps in [1,2]:
            r=s.estimate(kind({"always":1,"never":0},reference="never",horizons=h,
                              restricted_horizons=(2,)),**opts,repeats=reps)
            for v in (r,loads(dumps(r))):
                d=v.repeats[0]
                lost=[k for k,i in d.replaced_components if k not in d.estimates]
                try: re=E._refit_bound(v,d,v.config.g_bounds); status=E._fitted_replay_matches(v,d,re)
                except Exception as err: status=(type(err).__name__,str(err)[:80])
                print(kind.__name__,h,reps,lost,status)
