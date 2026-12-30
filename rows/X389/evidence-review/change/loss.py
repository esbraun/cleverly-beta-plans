import sys, warnings, cleverly as c
from pathlib import Path
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import estimator as E
from sklearn.linear_model import LinearRegression, LogisticRegression
assert Path(c.__file__).parents[2].name == sys.argv[1]
warnings.simplefilter("ignore")
cols=dict(outcome=("Y1","Y2"),treatment=("A1","A2"),baseline=("W1","W2"),
          time_varying=((),("L2",)),censoring=("C1","C2"))
opts=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),
          n_folds=2,learner_folds=2,random_state=17,simultaneous=False)
from cleverly.estimators import _arm_leverage as arm
for n,floor in [(48,arm.ARM_SUPPORT_FLOOR),(140,57.5)]:
    arm.ARM_SUPPORT_FLOOR=floor
    f,_=make_longitudinal_survival(n=n,seed=0)
    s=c.CausalStudy(f,design=c.LongitudinalTreatment(**cols))
    r=s.estimate(c.RegimeContrast({"never":0,"always":1},reference="never",
                                  restricted_horizons=(2,)),**opts)
    d=r.repeats[0]
    re=E._refit_bound(r,d,r.config.g_bounds)
    print(n,"matches",E._fitted_replay_matches(r,d,re))
    for v in [r,re]:
        p=v.estimates["rmst_regimen[always vs never @ t=2]"].components[0]
        print(round(p.psi,5),p.support.label,"F44" in p.support.evidence)
