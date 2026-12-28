"""A cap tuned with the population target has folds too, and keeps the ordinary weights."""
from fold_common import *
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.base import BaseEstimator, RegressorMixin
from cleverly.interventions import Shift, DoseQuantile, Stochastic
rng = np.random.default_rng(1); n = 1200
owner = np.repeat([0, 1, 2], [600, 300, 300])
# visit 1 a treatment, visit 2 a dose with a tuned cap, visit 3 a treatment that nobody starts late
A1 = rng.binomial(1, np.array([.3, .5, .7])[owner]); D = rng.normal(size=n); A3 = A1 * rng.binomial(1, .5, n)
frame = pd.DataFrame(dict(W=rng.normal(size=n), A1=A1, D=D, A3=A3)); frame["Y"] = rng.binomial(1, .3 + .2 * A3)
class Off(LinearRegression):
    def __init__(self, eps=0.): super().__init__(); self.eps = eps
    def fit(self, x, y, sample_weight=None): return super().fit(x, y, sample_weight)
    def predict(self, x):
        x = np.asarray(x); return super().predict(x) + self.eps * ((x[:, 1] == 0) & (x[:, -1] == 1))
def run(route, target, eps=0.):
    f = Folds(assignment=owner, n_folds=3); est._SequentialEstimator._folds = lambda self, data, seed=None: f
    late = ModifiedPolicy("late", apply=lambda a, h, e: np.maximum(np.asarray(a), e), randomizer=Randomizer((0, 1), (.7, .3)), policy_kind="known")
    dose = Shift(.2, cap=DoseQuantile(.9), target=target)
    return quiet(lambda: route({"q": DynamicRegimen("q", (natural, dose, late))}, treatment_learner=LogisticRegression(max_iter=500),
        pseudo_learner=LinearRegression(), outcome_learner=Off(eps), random_state=0, density_bins=20, n_folds=3).fit(frame, outcome="Y", treatment=["A1", "D", "A3"], baseline=["W"], continuous_treatment=["D"]))
u = .3 * (A1 == 0)
print("by hand: pooled", u.mean(), "by fold", np.mean([u[owner == k].mean() for k in range(3)]))
for target in ("population", "fold_average"):
    for route in (LTMLE, SDR):
        a, b = run(route, target), run(route, target, .01)
        n0 = next(iter(a.estimates)); print(target, route.__name__, "share", next(iter(a.fits.values())).unseen_history.share, "move", (b[n0].psi - a[n0].psi) / .01)
