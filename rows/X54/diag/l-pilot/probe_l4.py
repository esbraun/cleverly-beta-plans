import warnings
warnings.simplefilter("ignore")
import numpy as np
from cleverly.longitudinal import LTMLE
from cleverly.learners import GLM
from tests.unit._capability_sweep_support import _categorical_frame
J=8
for nf in (1,5):
    f3 = _categorical_frame(3, n=J*100, seed=8); f3["id"] = np.repeat(np.arange(J), 100).astype(float)
    try:
        r = LTMLE({"zero":0,"two":2,"one":1}, reference="zero", n_folds=nf, simultaneous=False, random_state=0, outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=GLM(family="multinomial")).fit(f3, outcome="Y", id="id", treatment=["A1","A2"], baseline=["W"], time_varying=[[],["L2"]])
        for n,e in r.estimates.items(): print(nf, n, e.inference, e.reference_df)
    except Exception as e: print(nf, "REFUSED", type(e).__name__, str(e)[:300])
