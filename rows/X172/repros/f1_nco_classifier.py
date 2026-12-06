"""X172-F1 repro: continuous negative control on a binary-outcome fit with a scikit-learn classifier."""
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
warnings.simplefilter("ignore")
rng = np.random.default_rng(7)
n = 400
W = rng.normal(size=(n, 2))
A = rng.binomial(1, 1 / (1 + np.exp(-0.5 * W[:, 0])))
Y = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * A + W[:, 0]))))
df = pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "A": A, "Y": Y})
control = df.W1.to_numpy() + rng.normal(size=n)          # a continuous control the treatment cannot affect
fit = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).estimate(
    ATE(), outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=1)
fit.diagnostics.refute(tests=("placebo", "negative_control_outcome"), negative_control_outcome=control)
# -> 20 placebo refits run, then ValueError: Unknown label type: continuous (scikit-learn)
