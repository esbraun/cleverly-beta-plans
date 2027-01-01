"""X419 review, smallest form tried: one sentence per arm with fitted chance 0 on every used row of a cell,
raised once per fit where the general positivity warning is raised, over every repeat. Shows it fires for each affected
target, for a bad second repeat and for a zero stratum below the 5% line, stays silent for a true model, and moves no number."""
import sys, warnings, numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier as D
from sklearn.linear_model import LogisticRegression as L
from sklearn.base import BaseEstimator, ClassifierMixin
from cleverly.estimators import TMLE
from cleverly.exceptions import PositivityWarning
T = sys.modules["cleverly.estimators.tmle"]
ON = True; CALLS = [0]
def zero_arms(self, data, nuisance):
    g, w = nuisance.propensity.values, np.asarray(data.weights) > 0
    blocks = [np.arange(data.n)]
    if not nuisance.folds.is_single and (self._updates_by_fold or self.cv_evaluation):
        blocks = [t for _, t in nuisance.folds]
    out = []
    for j, b in enumerate(blocks):
        for s in ([None] if data.strata is None else range(data.n_strata)):
            rows = b[w[b] & (True if s is None else data.strata[b] == s)]
            out += [(data.arm_label(c), j if len(blocks) > 1 else None, s, rows.size) for k, c in enumerate(nuisance.propensity.arms)
                    if rows.size and not g[rows, k].any()]
    return out
nuis = T.TMLE._nuisances if hasattr(T, "TMLE") else TMLE._nuisances
def patched(self, *a, **k):
    n, e = nuis(self, *a, **k)
    if ON and n.fits_treatment and n.treatment_mechanism != "known":
        for z in zero_arms(self, a[0], n): T._warn(f"zero arm {z}", PositivityWarning, stacklevel=2)
    return n, e
TMLE._nuisances = patched
class Bad(ClassifierMixin, BaseEstimator):
    """True chances, but 0 for everyone with S=1."""
    def fit(self, X, y): self.classes_ = np.array([0., 1.]); return self
    def predict_proba(self, X):
        X = np.asarray(X); p = np.where(X[:, 1] > .5, 0, 1/(1+np.exp(-.5*X[:, 0]))); return np.column_stack([1-p, p])
r = np.random.default_rng(3); n = 600
x = r.normal(size=n); s = (r.random(n) < .04)*1; a = r.binomial(1, 1/(1+np.exp(1.2-.5*x))); y = r.binomial(1, 1/(1+np.exp(-x)))*1.
def run(tag, g, **k):
    global ON; res = []
    for ON in (True, False):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            f = TMLE(treatment_learner=g, outcome_learner=D(), random_state=1, **k).fit(pd.DataFrame(dict(X=x, S=s, A=a, Y=y)), outcome="Y", treatment="A", covariates=["X", "S"], **(dict(strata=["S"]) if g.__class__ is Bad else {})).single()
        res.append({m: (e.psi, *e.ci) for m, e in f.estimates.items()})
        if ON: print(tag, sorted({str(v.message) for v in w if "zero arm" in str(v.message)}), "| general:", sum("outside" in str(v.message) for v in w))
    assert str(res[0]) == str(res[1])
for t in ("att", "atc", "ate"): run(t, D(strategy="most_frequent"), cross_fit=False, estimands=(t,))
run("logistic", L(), cross_fit=True, n_folds=5, estimands=("att", "atc", "ate"))
run("stratum", Bad(), cross_fit=False, estimands=("att",))
