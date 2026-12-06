"""X163 probe 04: one-node LTMLE against point TMLE on the same data (plan T8: agree within SE)."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.longitudinal import LTMLE

for seed in range(3):
    rng = np.random.default_rng(seed); n = 4000
    W = rng.normal(size=(n, 3)); pa = 1 / (1 + np.exp(-(0.5 * W[:, 0] - 0.4 * W[:, 1])))
    A = (rng.random(n) < pa).astype(float)
    Y = (rng.random(n) < 1 / (1 + np.exp(-(-0.3 + 0.8 * A + 0.5 * W[:, 0] + 0.3 * W[:, 2])))).astype(float)
    df = pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "W3": W[:, 2], "A": A, "Y": Y})
    for cf in (False, True):
        pt = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3")))
        pr = pt.identify(ATE(reference=0)).estimate(outcome_learner=LogisticRegression(C=np.inf, max_iter=1000),
             treatment_learner=LogisticRegression(C=np.inf, max_iter=1000), cross_fit=cf, random_state=0)
        lr = LTMLE({"t": 1, "c": 0}, reference="c", n_folds=5 if cf else 1, random_state=0,
                   outcome_learner=LogisticRegression(C=np.inf, max_iter=1000),
                   treatment_learner=LogisticRegression(C=np.inf, max_iter=1000)).fit(df, outcome="Y", treatment=["A"], baseline=["W1", "W2", "W3"])
        p, l = pr["ate"], lr["ate_regimen[t vs c]"]
        print(f"seed {seed} cf={cf}: point {p.psi:.5f} se {p.std_error:.5f} {p.support.label} | ltmle {l.psi:.5f} se {l.std_error:.5f} {l.support.label} | diff/SE {(p.psi-l.psi)/p.std_error:+.3f}")
