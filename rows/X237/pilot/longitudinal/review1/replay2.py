exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"replay.py")).read().split("for gb in")[0])
from cleverly.sensitivity.positivity import truncation_curve
import inspect
r=LTMLE({"always":(1,1),"never":(0,0)},reference="never",outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),censoring_learner=GLM(),n_folds=1,simultaneous=False,random_state=1,g_bounds=(.2,1.)).fit(f,**roles)
from cleverly.longitudinal import estimator as E
b=E._refit_bound(r,r.repeats[0],(.01,1.))
for k in r.estimates:
    a=r[k];z=b.estimates[k]; print(k,"| fit:",a.inference,a.supplies_inference,"| replay:",z.inference,z.supplies_inference,z.support.label,"| same reason:",z.support.reason==a.support.reason); print("  fit reason:",a.support.reason[:400])
