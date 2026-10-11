import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.datasets import make_binary_outcome
from cleverly import CausalStudy, CrossFitting, ModelSpec, PointTreatment, PopulationAttributableRisk, TMLEMethod
frame, truth = make_binary_outcome(n=200, seed=101)

rng = np.random.default_rng(7)
observed = frame.assign(Delta=(rng.random(len(frame)) < 0.85).astype(int))
observed.loc[observed["Delta"] == 0, "Y"] = np.nan
mar_study = CausalStudy(
    observed,
    design=PointTreatment(
        outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), missingness="Delta"
    ),
)
in_sample_mar = TMLEMethod(
    models=ModelSpec(
        outcome_learner=LogisticRegression(max_iter=1000),
        treatment_learner=LogisticRegression(max_iter=1000),
        missingness_learner=LogisticRegression(max_iter=1000),
    ),
    cross_fitting=CrossFitting(enabled=False),
)
attributable = mar_study.estimate(PopulationAttributableRisk(reference=0), method=in_sample_mar)
print(attributable.summary()[:600])
print(attributable.estimates)
