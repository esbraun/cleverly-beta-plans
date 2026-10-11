import sys
import warnings

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression

sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15")
warnings.simplefilter("ignore")
from cleverly.estimators import DRTMLE, TMLE  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402
from tests.unit import _known_mechanism_support as law  # noqa: E402

for arms in (2, 3):
    frame = law.point_frame(arms)
    truth = law.point_truth(arms)
    probs = {float(a): f"p{a}" for a in range(arms)}
    for name, learner in [("main", LogisticRegression(max_iter=1000)), ("dummy", DummyClassifier(strategy="prior"))]:
        for cross_fit in (False, True):
            r = TMLE(outcome_learner=learner, treatment_learner=LogisticRegression(), cross_fit=cross_fit, n_folds=5, random_state=0, simultaneous=False, estimands="all").fit(
                frame, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_probabilities=probs).single()
            worst = max(abs(r.estimates[k].psi - truth[k]) for k in r.estimates if k in truth)
            print(arms, name, cross_fit, f"{worst:.2e}", sorted(set(r.estimates) - set(truth)))
frame = law.point_frame(2)
wt = TMLE(outcome_learner=LogisticRegression(max_iter=1000), cross_fit=False, simultaneous=False, estimands="all").fit(
    frame, outcome="Y", treatment="A", covariates=["W1", "W2"], weights="wt", treatment_probabilities={0.0: "p0", 1.0: "p1"}).single()
t = law.point_truth(2, weighted=True)
print("weighted", max(abs(wt.estimates[k].psi - t[k]) for k in wt.estimates if k in t))
for guard in [(), ("g",), ("Q",), ("Q", "g")]:
    for red in ("univariate", "bivariate"):
        r = DRTMLE(guard=guard, reduction=red, outcome_learner=LogisticRegression(max_iter=1000), reduced_outcome_learner=LinearRegression(), reduced_treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, simultaneous=False, estimands=("ey0", "ey1", "ate")).fit(
            frame, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_probabilities={0.0: "p0", 1.0: "p1"}).single()
        print("dr", guard, red, max(abs(r.estimates[k].psi - truth[k]) for k in r.estimates))
truth = law.point_truth(2)
for cens in (False, True):
    f = law.smart_frame(censoring=cens)
    cols = dict(law.SMART_COLUMNS)
    kw = {"treatment_probabilities": law.SMART_TREATMENT}
    if cens:
        cols["censoring"] = ["C1", "C2"]
        kw["censoring_probabilities"] = law.SMART_CENSORING
    r = LTMLE({"always": 1, "never": 0, "early": (1, 0)}, n_folds=1, outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(), simultaneous=False).fit(f, **cols, **kw)
    print("ltmle", cens, len(f), {k: f"{e.psi - (law.smart_truth(1,1) if 'always' in k and 'vs' not in k else law.smart_truth(0,0) if 'never' in k and 'vs' not in k else law.smart_truth(1,0) if 'early' in k and 'vs' not in k else np.nan):.2e}" for k, e in r.items()})
