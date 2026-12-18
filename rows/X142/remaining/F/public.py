import warnings, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.learners import library as L, SuperLearner
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
L.default_library = lambda task, random_state=None: [("logistic", LogisticRegression(max_iter=1000))]
seen = []
orig = L.DoseSecondOrder.fit
def fit(self, X, y, sample_weight=None):
    r = orig(self, X, y, sample_weight); seen.append(self.model_.named_steps["model"].coef_.sum()); return r
L.DoseSecondOrder.fit = fit
rng = np.random.default_rng(1); n, p = 5000, 20
W = rng.uniform(-1, 1, (n, p)); A = 0.5 + rng.normal(size=n) / np.sqrt(1 + 0.9 * W[:, 0])
Y = rng.binomial(1, 1 / (1 + np.exp(-(0.3 * A - 0.2 * W[:, 1])))).astype(float)
f = pd.DataFrame(W, columns=[f"W{i}" for i in range(p)]); f["A"] = A; f["Y"] = Y
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = TMLE(policies=[Shift(0.3, cap=None, name="up")], ratio="classifier", outcome_learner=LogisticRegression(max_iter=1000),
             treatment_learner=SuperLearner(task="classification", n_folds=2, clip=(0.0, 1.0), random_state=0), n_folds=2, random_state=0
             ).fit(f, outcome="Y", treatment="A", covariates=list(f.columns[:p])).single()
print(len(seen), repr(seen[:4]))
e=r.estimate; print({k: v for k, v in vars(e).items() if isinstance(v, (float, np.floating))} if hasattr(e, "__dict__") else [getattr(e, s) for s in e.__slots__])
