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
from cleverly.estimators import _arm_leverage
_arm_leverage.ARM_SUPPORT_FLOOR=57.5
plans={"never":0,"always":1}
s=c.CausalStudy(f,design=c.LongitudinalTreatment(**cols))
e=s.identify(c.RegimeContrast(plans,reference="never",restricted_horizons=(2,)))
r=e.estimate(**opts)
raw=E.LTMLE(plans,reference="never",restricted_horizons=(2,),**opts).fit(f,**cols)
name="rmst_regimen[always vs never @ t=2]"
for b in [r.config.g_bounds,(.4,1.)]:
    for z in [raw,r]:
        x=E._refit_bound(z,z.repeats[0],b).estimates[name].components[0]
        print(b,z is raw,x.psi,x.support)
