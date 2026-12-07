"""X178 probe 13 (findings review 1): the score-check false failure reaches validate() and assess() (X178-F3)."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, CrossFitting, ModelSpec, PointTreatment, Runtime, Targeting, TMLEMethod
from cleverly.datasets import make_linear_ate
frame, _ = make_linear_ate(n=2000, seed=3)
for c in (1e-5, 1.0):
    f = frame.copy(); f["Y"] = f["Y"] * c
    st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2")))
    m = TMLEMethod(models=ModelSpec(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000)),
                   cross_fitting=CrossFitting(enabled=False), runtime=Runtime(random_state=0),
                   targeting=Targeting(algorithm="one_step", max_iter=1, step_size=0.001))
    r = st.identify(ATE()).estimate(method=m)
    v = r.validate(); a = r.assess()
    print("c", c); print(v.to_frame().iloc[:, :4].to_string()); print(a.to_frame().iloc[:, :4].to_string())
    print(r.summary() if False else "")
