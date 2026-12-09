"""X165 p03c: SNMM under a structural positivity violation: warnings and the min_eigenvalue refusal."""
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import StructuralNestedMean
frame, _ = make_longitudinal(n=600, seed=0, censoring=False)
fp = frame.copy(); fp.loc[fp.A1 == 1, "A2"] = 1
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
for bf in [{1: ["W1"], 2: ["W1"]}, {1: ["W1"], 2: ["W1", "A1"]}]:
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features=bf, outcome_learner=LogisticRegression(),
                treatment_learner=LogisticRegression(), n_folds=2, random_state=0).fit(fp, **kw)
            print(bf, "FIT", r.to_frame()[["estimand", "psi", "std_err"]].to_string())
        except Exception as e:
            print(bf, type(e).__name__, str(e)[:300])
        print("  warnings:", [f"{x.category.__name__}: {str(x.message)[:160]}" for x in w])
r = StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: ["W1"], 2: ["W1", "A1"]}, outcome_learner=LogisticRegression(),
    treatment_learner=LogisticRegression(), n_folds=2, random_state=0).fit(fp, **kw)
v = r.config.diagnostics if hasattr(r.config, "diagnostics") else r.__dict__.get("diagnostics_")
for k, val in vars(r).items():
    if type(val).__name__ == "StructuralDiagnostics": print(k, val.smallest_eigenvalue, val.extreme_share)
