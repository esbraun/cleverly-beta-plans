import numpy as np, warnings; warnings.simplefilter("ignore")
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import DoseResponseTMLE
from common import law, CURVE
seen = []
class Spy(ClassifierMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X); seen.append(("fit", X.shape, np.round(X[:3], 3).tolist())); self.classes_ = np.array([0.0, 1.0]); return self
    def predict_proba(self, X):
        X = np.asarray(X); seen.append(("pred", X.shape)); p = np.full(len(X), .5); return np.column_stack([1-p, p])
f = law(400, 3)
DoseResponseTMLE(CURVE, outcome_learner=Spy(), treatment_learner=LogisticRegression(), density_bins=10, random_state=0).fit(f, outcome="Y", treatment="A", covariates=["W1","W2"])
print(f[["A","W1","W2"]].head(3).round(3).values.tolist()); print(seen[0])
