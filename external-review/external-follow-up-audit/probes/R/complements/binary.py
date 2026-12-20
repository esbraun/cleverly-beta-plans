"""X165-F1. Original binary p03c pair and an unmodified-treatment control."""
from pathlib import Path
import sys
import cleverly

if Path(cleverly.__file__).resolve() != Path(sys.argv[1]).resolve() / "src/cleverly/__init__.py":
    raise RuntimeError("Expected the pinned library source")
print("begin", Path(__file__).stem, cleverly.__version__)

import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import StructuralNestedMean
frame, _ = make_longitudinal(n=600, seed=0, censoring=False)
fp = frame.copy(); fp.loc[fp.A1 == 1, "A2"] = 1
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
for label, data, bf in (
    ("restricted", fp, {1: ["W1"], 2: ["W1"]}),
    ("unidentified", fp, {1: ["W1"], 2: ["W1", "A1"]}),
    ("restored", frame, {1: ["W1"], 2: ["W1", "A1"]}),
):
    print(label, "A2=0 among A1=1", int(((data.A1 == 1) & (data.A2 == 0)).sum()),
          "expect", "named refusal" if label == "unidentified" else "fit, inspect warnings")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features=bf, outcome_learner=LogisticRegression(),
                treatment_learner=LogisticRegression(), n_folds=2, random_state=0).fit(data, **kw)
        except cleverly.CleverlyError as err:
            print(label, "observed", type(err).__name__, str(err))
        else:
            print(label, "observed fit", r.to_frame().to_string(index=False))
        print(label, "warnings", [(x.category.__name__, str(x.message)) for x in w])
print("end binary")
