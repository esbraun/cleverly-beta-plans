import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin, clone
class Dispatch(BaseEstimator, RegressorMixin):
    """Reduced 'outcome' learner that fits qr with one learner and gr2 with another.
    gr2's target (A-g)/g equals -1 exactly on every A=0 row; qr's residual Y-Q never does."""
    def __init__(self, qr=None, gr2=None):
        self.qr = qr; self.gr2 = gr2
    def fit(self, X, y, sample_weight=None):
        y = np.asarray(y, float)
        self.role_ = "gr2" if np.mean(y == -1.0) > 0.05 else "qr"
        self.model_ = clone(self.qr if self.role_ == "qr" else self.gr2).fit(X, y)
        return self
    def predict(self, X):
        return self.model_.predict(X)
