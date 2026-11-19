import cleverly, hashlib, json, warnings
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast
from cleverly.datasets import make_longitudinal_survival
from cleverly.learners import GLM
warnings.simplefilter("ignore")
out = {}
for tv in (True, False):
    frame, _ = make_longitudinal_survival(n=400, seed=12)
    d = LongitudinalTreatment(outcome=["Y1","Y2"], treatment=["A1","A2"], baseline=["W1","W2"],
        time_varying=[[], ["L2"]] if tv else [[], []], censoring=["C1","C2"])
    e = CausalStudy(frame, design=d).identify(RegimeContrast(regimens={"a1":1,"a0":0}, reference="a0"))
    s = dict(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000),
             censoring_learner=LogisticRegression(max_iter=1000), n_folds=3, random_state=5,
             survival_model="hazard", targeting="one_step")
    if tv: s["pseudo_learner"] = LinearRegression()
    for cf in (True, False):
        r = e.estimate(None, cross_fit=cf, **s)
        t = r.to_frame()
        out[f"tv={tv},cf={cf}"] = [hashlib.sha256(t.to_csv(float_format="%.17g").encode()).hexdigest()[:16], str(t.iloc[0].to_dict())[:160]]
print(cleverly.__file__); print(json.dumps(out))
