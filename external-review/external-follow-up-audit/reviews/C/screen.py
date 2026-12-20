"""Independent point-ATE replay. One covariate means the screen must keep it."""
import os

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"

import traceback
import cleverly as cl
import numpy as np
import pandas as pd
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

seed = 7139
rng = np.random.default_rng(seed)
x = rng.normal(size=800)
a = rng.binomial(1, np.where(x > 0, .64, .36))
y = rng.binomial(1, .20 + .16 * a + .27 * (x > 0))
frame = pd.DataFrame(dict(x=x, a=a, y=y, w=np.where(x > 0, 2., 1.)))
print(cl.__file__, sklearn.__version__, "metadata routing", sklearn.get_config()["enable_metadata_routing"])


def model(nested=False):
    last = LogisticRegression()
    if nested:
        last = Pipeline([("lr", last)])
    return Pipeline([("scale", StandardScaler()), ("classifier", last)])


for weights in (None, "w"):
    print("weights", weights)
    w = np.ones(len(x)) if weights is None else frame.w.to_numpy()
    flat = model().fit(x[:, None], a, classifier__sample_weight=w)
    nested = model(True).fit(x[:, None], a, classifier__lr__sample_weight=w)
    print("direct sklearn max probability difference, expect 0",
          np.max(np.abs(flat.predict_proba(x[:, None]) - nested.predict_proba(x[:, None]))))
    design = cl.PointTreatment(outcome="y", treatment="a", adjustment=("x",), weights=weights)
    study = cl.CausalStudy(frame, design=design).identify(cl.ATE())
    for name, learner, screen in [
        ("flat", model(), False),
        ("bare screened", LogisticRegression(), True),
        ("flat screened", model(), True),
        ("nested unscreened", model(True), False),
    ]:
        print(name, "expect fit", "and same ATE as flat" if name != "bare screened" else "")
        try:
            result = study.estimate(outcome_learner=LogisticRegression(), treatment_learner=learner,
                                    screen_treatment=screen, n_folds=2, random_state=seed)
            print("observed ATE", result["ate"].psi)
        except Exception as exc:
            print("observed", type(exc).__name__, str(exc))
            print([(os.path.basename(t.filename), t.lineno)
                   for t in traceback.extract_tb(exc.__traceback__)[-9:]])
