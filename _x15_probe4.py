import sys
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression

sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15")
warnings.simplefilter("ignore")
from cleverly.estimators import DRTMLE  # noqa: E402
from cleverly.estimators.tmle import correction_parts  # noqa: E402

rng = np.random.default_rng(2)
n = 800
w1 = rng.normal(size=n)
w2 = rng.binomial(1, 0.5, size=n).astype(float)
g1 = expit(0.9 * w1 - 0.5 * w2)
a = rng.binomial(1, g1).astype(float)
y = rng.binomial(1, expit(-0.3 + 0.7 * a + 1.2 * w1 + 0.6 * w1 * a + 0.8 * w2)).astype(float)
frame = pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": y, "p0": 1 - g1, "p1": g1})
for outcome in (DummyClassifier(strategy="prior"), LogisticRegression(max_iter=1000)):
    for guard in [("Q",), ()]:
        r = DRTMLE(guard=guard, outcome_learner=outcome, reduced_outcome_learner=LinearRegression(), reduced_treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, simultaneous=False, estimands=("ate",)).fit(
            frame, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_probabilities={0.0: "p0", 1.0: "p1"}).single()
        fl = r.fluctuations["mean"]
        if guard:
            red = r.nuisance.reduced
            qr = np.asarray(red.qr)
            init = [float(np.mean(qr[:, j] / gj * ((a == arm) - gj))) for j, (arm, gj) in enumerate([(0.0, 1 - g1), (1.0, g1)])]
            parts = correction_parts(r.data, r.nuisance, fl, fl.targeted, r.nuisance.scaler.scale(r.data.outcome))
            dg = max(float(np.max(np.abs(v))) for v in parts.d_g.values())
            mech = fl.mechanism
            gstar = np.asarray(mech.propensity)
            print(type(outcome).__name__, "init PnDA", init, "max|dg|", dg, "final rel", mech.relative_score, "max|g*-g0|", float(np.max(np.abs((gstar if gstar.ndim == 1 else gstar[:, 1]) - g1))), "se", r.estimates["ate"].std_error)
        else:
            print("plain se", r.estimates["ate"].std_error)
