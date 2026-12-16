"""Generated indicator name collides with a user column: which columns do name-based selections pick?"""
import numpy as np, pandas as pd
from _common import law, fit, run
from cleverly import PointTreatment, CausalStudy
df = law(); rng = np.random.default_rng(2)
lv = np.array(["a", "b"])[rng.integers(0, 2, len(df))]
d = df.assign(C=lv, **{"C__b": rng.normal(size=len(df))})
for ta in [("C",), ("C__b",), ("W1",)]:
    def go(ta=ta):
        s = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4","C","C__b"), treatment_adjustment=ta))
        return s.data.covariate_names, s.data.treatment_covariate_names, s.data.mechanism_covariate_names
    run(f"treatment_adjustment={ta}", go)
r = fit(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4","C","C__b")))
run("benchmark covariates=['C__b']", lambda: r.sensitivity.benchmark(covariates=["C__b"]).to_frame().iloc[:, :6].to_dict("records"))
run("benchmark covariates=['C']", lambda: r.sensitivity.benchmark(covariates=["C"]).to_frame().iloc[:, :6].to_dict("records"))
s = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4","C","C__b"), strata=("C",)))
run("strata=('C',) with the collision", lambda: s.estimate(__import__('cleverly').ATE(), outcome_learner=__import__('sklearn.linear_model',fromlist=['x']).LogisticRegression(), treatment_learner=__import__('sklearn.linear_model',fromlist=['x']).LogisticRegression(), random_state=1).to_frame()[["estimand","psi"]].values.tolist())
