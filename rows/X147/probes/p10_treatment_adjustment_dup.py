"""X147: treatment_adjustment naming a covariate that is dropped as a duplicate leaves the treatment model with no covariates."""
import warnings
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
warnings.filterwarnings("ignore")
rng = np.random.default_rng(0)
n = 20_000
W1, W2 = rng.normal(size=n), rng.normal(size=n)
A = (rng.random(n) < 1 / (1 + np.exp(-1.5 * W1))).astype(float)
Y = (rng.random(n) < 1 / (1 + np.exp(-(0.5 * A + 1.5 * W1 + 0.3 * W2)))).astype(float)
df = pd.DataFrame({"W1": W1, "W2": W2, "K": W1, "A": A, "Y": Y})
# truth by Monte Carlo on the same law
m = 2_000_000; w1, w2 = rng.normal(size=m), rng.normal(size=m)
truth = np.mean(1/(1+np.exp(-(0.5+1.5*w1+0.3*w2))) - 1/(1+np.exp(-(1.5*w1+0.3*w2))))
print("truth", round(truth, 4))
for ta in [("W1",), ("K",)]:
    s = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "K"), treatment_adjustment=ta))
    r = s.estimate(ATE(), outcome_learner=DummyClassifier(strategy="prior"), treatment_learner=LogisticRegression(), random_state=1)
    f = r.to_frame()
    print(ta, "mechanism columns:", s.data.treatment_covariate_names, f[["psi", "ci_lower", "ci_upper", "support"]].values.tolist())
