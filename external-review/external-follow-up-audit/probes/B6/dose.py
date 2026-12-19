import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'C'))
from follow import cl, look, inspect_result
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression
rng = np.random.default_rng(119)
n = int(sys.argv[1])
x = rng.uniform(-1,1,n)
logit = LogisticRegression(max_iter=500)
from cleverly.interventions import Shift
from cleverly.dose_response import DoseResponse
a = rng.uniform(0,5,n)
m = .25*a + x + rng.uniform(-1,1,n)
f = pd.DataFrame(dict(x=x,a=a,m=m,y=.5*a+.4*m+x+rng.uniform(-1,1,n)),index=range(n,2*n))
design = dict(outcome='y', treatment='a',adjustment=('x',))
s = cl.CausalStudy(f,design=cl.PointTreatment(**design,treatment_kind='continuous'))
opts = dict(outcome_learner=LinearRegression(),treatment_learner=logit,n_folds=3,random_state=119,
            q_bounds=(-3.,6.))
shift = cl.ModifiedTreatmentPolicyEffect((Shift(0.,cap=None),Shift(.25,cap=4.)))
r = look('shift, slope .6',lambda:s.identify(shift).estimate(**opts))
inspect_result(r,refits=False)
curve = DoseResponse(doses=[1.,2.5,4.],bandwidths=[.8,1.2],support=(.5,4.5))
c = look('dose response E[Y(a)]=.6a', lambda:s.identify(cl.DoseResponseCurve(curve)).estimate(
    density_bins=10,**opts))
if c is not None: look('band',lambda:c.to_frame()[['psi','ci_lower','ci_upper','band_lower','band_upper']])
inspect_result(c,'curve',False)
def mediation():
    study = cl.CausalStudy(f,design=cl.MediatedTreatment(**design,mediators=('m',)))
    return study.identify(cl.InterventionalMediation()).estimate(**opts)
med=look('continuous mediation expect explicit refusal',mediation)
inspect_result(med)
look('follow advice',lambda:cl.MediatedTreatment(**design,mediators=('m',),treatment_kind='continuous'))
