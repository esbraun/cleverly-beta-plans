"""X165 p03b: SNMM edge cases with the feature columns declared (constant, duplicated, categorical), positivity."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean
warnings.simplefilter("ignore")
frame, _ = make_longitudinal(n=600, seed=0, censoring=False)
rng = np.random.default_rng(0)
frame = frame.assign(K=1.0, W1c=frame.W1, cat=pd.Categorical(rng.choice(list("abc"), len(frame))))
B = ["W1", "W2", "K", "W1c", "cat"]
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=B, time_varying=[[], ["L2"]])
L = dict(outcome_learner=GLM(family="binomial"), treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0)
def show(tag, f):
    try:
        r = f(); print(f"{tag:50s} FIT", r.inference_status, r.to_frame()[["estimand", "psi", "std_err"]].head(3).to_dict("records"))
    except Exception as e:
        print(f"{tag:50s} {type(e).__name__} [{getattr(getattr(e,'refusal',None),'reason',None)}]: {str(e)[:300]}")
SN = lambda bf, **o: StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features=bf, **{**L, **o})
show("constant feature K", lambda: SN({1: ["K"], 2: ["W1"]}).fit(frame, **kw))
show("duplicated feature W1, W1c", lambda: SN({1: ["W1", "W1c"], 2: ["W1"]}).fit(frame, **kw))
show("categorical feature 'cat'", lambda: SN({1: ["cat"], 2: ["W1"]}).fit(frame, **kw))
show("encoded feature 'cat__b'", lambda: SN({1: ["cat__b"], 2: ["W1"]}).fit(frame, **kw))
fp = frame.copy(); fp.loc[fp.A1 == 1, "A2"] = 1
show("positivity A2=1|A1=1, sklearn logistic", lambda: SN({1: ["W1"], 2: ["W1"]}, treatment_learner=LogisticRegression(), outcome_learner=LogisticRegression()).fit(fp, **kw))
show("binary Y, feature L2, no regimen, default regression_learner", lambda: StructuralNestedMean(blip_features={1: ["W1"], 2: ["L2"]}, **L).fit(frame, **kw))
show("same with regression_learner=GLM()", lambda: StructuralNestedMean(blip_features={1: ["W1"], 2: ["L2"]}, regression_learner=GLM(), **L).fit(frame, **kw))
show("same with sklearn LogisticRegression outcome", lambda: StructuralNestedMean(blip_features={1: ["W1"], 2: ["L2"]}, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), n_folds=2, random_state=0).fit(frame, **kw))
show("default learners (library), feature L2", lambda: StructuralNestedMean(blip_features={1: ["W1"], 2: ["L2"]}, n_folds=2, random_state=0).fit(frame, **kw))
show("treatment with level absent in a fold (3-level, rare)", lambda: SN({1: ["W1"], 2: ["W1"]}).fit(frame.assign(A1=np.where(np.arange(len(frame)) == 0, 2, frame.A1)), **kw))
