"""P13: gaps from findings review 1: progress exception stops the call (P31); n_jobs path agreement;
arm-relabel symmetry; draw mode keeps every arm on a rare multi-arm treatment (P12); an estimator-leak
mutation control for the placebo (T10); facade refusals on blip / ATMLE / EP families (P34) where buildable."""
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.validation import refute, RefutationCheckpoint
import tempfile

rng = np.random.default_rng(0); n = 1500
W = rng.normal(size=(n, 3)); A = rng.binomial(1, 1 / (1 + np.exp(-0.5 * W[:, 0])))
df = pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "W3": W[:, 2], "A": A, "Y": A + W[:, 0] + rng.normal(size=n)})
D = lambda: PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))
fit = lambda **k: CausalStudy(df, design=D()).estimate(ATE(**k.pop("ate", {})), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=5, q_bounds=(-12, 12), random_state=1, **k)

# P31: an exception in progress stops the call and is not recorded as a failed draw.
class Stop(Exception): pass
def boom(p): raise Stop("stop")
try:
    refute(fit(), tests=("bootstrap_stability",), n_replicates=5, progress=boom, random_state=2); print("P31: not stopped")
except Stop: print("P31: progress exception propagates: pass")

# n_jobs agreement.
a = refute(fit(), random_state=2, n_replicates=5); b = refute(fit(n_jobs=4), random_state=2, n_replicates=5)
print("n_jobs 1 vs 4 identical:", all(x.values == y.values for x, y in zip(a.tests, b.tests)))

# Arm relabel symmetry: ATE(reference=1) placebo draws are the negation of reference=0 draws.
c = refute(fit(ate=dict(reference=1)), random_state=2, n_replicates=5)
print("symmetry placebo:", np.allclose(np.array(a["placebo"].values), -np.array(c["placebo"].values), atol=1e-10),
      "subset:", np.allclose(np.array(a["subset"].values), -np.array(c["subset"].values), atol=1e-10))

# P12: draw mode on a rare multi-arm treatment keeps every arm.
A3 = rng.choice([0, 1, 2], size=n, p=[0.6, 0.39, 0.01])
m = CausalStudy(df.assign(A=A3), design=D()).estimate(ATE(reference=0), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=1)
key = [k for k in m.to_frame()["estimand"] if "2" in k][0]
try:
    r = refute(m, estimand=key, tests=("placebo",), placebo_mode="draw", n_replicates=20, random_state=3)
    print("draw mode rare arm:", key, "ran", len(r["placebo"].values), "refits, t", round(r["placebo"].statistic, 3))
except Exception as e: print("draw mode rare arm:", type(e).__name__, str(e)[:160])

# T10 estimator-leak mutation: an outcome learner that swaps in the original treatment (looked up by W1).
lookup = dict(zip(np.round(df.W1, 12), df.A.astype(float)))
class Leaky(BaseEstimator, RegressorMixin):
    def fit(self, X, y, sample_weight=None):
        self.m_ = LinearRegression().fit(self._swap(X), y); return self
    def predict(self, X): return self.m_.predict(self._swap(X))
    def _swap(self, X):
        X = np.array(X, dtype=float, copy=True)
        w1 = None
        for j in range(X.shape[1]):
            vals = np.round(X[:, j], 12)
            if np.mean([v in lookup for v in vals[:50]]) > 0.9: w1 = vals
        if w1 is None: return X
        orig = np.array([lookup.get(v, 0.0) for v in w1])
        for j in range(X.shape[1]):
            if set(np.unique(X[:, j])) <= {0.0, 1.0} and X[:, j].std() > 0:
                X[:, j] = orig if X[:, j].mean() not in (0.0, 1.0) else X[:, j]
        return X
leak = CausalStudy(df, design=D()).estimate(ATE(), outcome_learner=Leaky(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=1)
honest = CausalStudy(df, design=D()).estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=1)
for label, f in (("honest", honest), ("leaky", leak)):
    p = refute(f, tests=("placebo",), random_state=3)["placebo"]
    print(f"placebo {label}: fit ate {f['ate'].psi:.3f}, placebo mean {np.mean(p.values):+.3f}, t {p.statistic:+.2f}, p {p.statistic_pvalue:.2g}")
