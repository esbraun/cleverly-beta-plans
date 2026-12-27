"""One line per finding of the challenge: what a kept result or a second estimate does after the caller's edit."""
import contextvars, copy, warnings; warnings.simplefilter("ignore")
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from cleverly import ATE, CausalStudy, LongitudinalTreatment, PointTreatment, RegimeMean
from cleverly.data import CausalData
from cleverly.datasets import make_linear_ate, make_longitudinal
from cleverly.estimators import TMLE
from cleverly.learners.crossfit import Folds
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal.data import LongitudinalData
W = ["W1", "W2", "W3", "W4"]; f, _ = make_linear_ate(n=600, seed=3)
roles = dict(outcome="Y", treatment="A", covariates=W)
K = dict(estimands=("ate",), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
psi = lambda r: [round(float(e.psi), 6) for e in list(r.estimates.values())[:2]]
again = lambda r: psi(r.estimator.refit(r.data)) if hasattr(r.estimator, "refit") else None
def show(tag, a, b): print(f"{tag:62s} {a} -> {b}  {'MOVES' if a != b else 'same'}")
def go(tag, fn):
    try: fn(tag)
    except Exception as e: print(f"{tag:62s} {type(e).__name__}: {str(e)[:120]}")

class Drawing(Ridge):
    """Breaks scikit-learn's rule that a constructor only stores its arguments."""
    def __init__(self): super().__init__(alpha=float(np.random.uniform(0, 500)))
class DrawingIfUnset(Ridge):
    """Draws only when no value is given, so a clone keeps the value."""
    def __init__(self, alpha=None): super().__init__(alpha=float(np.random.uniform(0, 500)) if alpha is None else alpha)
def b1(tag):
    for kind in (Drawing, DrawingIfUnset):
        out = []
        for _ in range(2):
            np.random.seed(31); r = TMLE(outcome_learner=kind(), **K).fit(f, **roles).single(); out.append(psi(r)[0])
        print(f"{tag} {kind.__name__:16s} fit twice from one seed {out}; refit of the result {again(r)}")
go("B1", b1)
LC = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
L, _ = make_longitudinal(n=500, seed=12)
LK = dict(outcome_learner=LogisticRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(), random_state=5, n_folds=2, simultaneous=False)
def b3(tag):
    u = np.array([1, 1]); v = u.view(); u.flags.writeable = False
    d = LongitudinalTreatment(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
    e = CausalStudy(L, design=d).identify(RegimeMean({"always": u, "never": np.array([0, 0])})); a = psi(e.estimate(**LK)); v[1] = 0
    show(tag, a, psi(e.estimate(**LK)))
go("B3 read-only regimen with a writable view", b3)
def b4(tag):
    a = np.arange(600) % 2; r0 = TMLE(outcome_learner=RandomForestRegressor(20, random_state=0), estimands=("ate",), treatment_learner=LogisticRegression(), n_folds=2, q_bounds=(-40.0, 40.0), random_state=0).fit(f, **roles).single()
    r = r0.estimator.refit(r0.data, frozen_folds=[Folds(a, 2)]); x = again(r); np.random.default_rng(4).shuffle(a); show(tag, x, again(r))
go("B4 fold labels given to TMLE.refit", b4)
def b5(tag):
    X = np.column_stack([f["A"], f[W]])
    for name, wrap in (("", lambda m: m), (" in a pipeline", lambda m: make_pipeline(StandardScaler(), m))):
        inner = LinearRegression().fit(X, f["Y"]); r = TMLE(outcome_learner=wrap(FrozenEstimator(inner)), **K).fit(f, **roles).single()
        x = again(r); inner.fit(X[:60], 2 * f["Y"][:60]); show(tag + name, x, again(r))
go("B5 frozen learner's model fitted again", b5)
def m1(tag):
    base = CausalData.from_frame(f, **roles); e = TMLE(outcome_learner=Ridge(), **K)
    for name, col in (("with_treatment", "A"), ("with_outcome", "Y")):
        v = f[col].to_numpy(dtype=float).copy(); r = e.fit(getattr(base, name)(v)).single(); x = again(r); v[:] = 1 - v if col == "A" else 0 * v + np.arange(600); show(f"{tag} {name}", x, again(r))
    p = np.clip(f["A"].to_numpy() * 0.0 + 0.5, 0, 1); m = np.column_stack([1 - p, p]); r = e.fit(base.with_known_mechanism(m)).single(); x = again(r); m[:300] = [0.2, 0.8]; show(f"{tag} with_known_mechanism", x, again(r))
    c = {n: np.full(500, 0.95) for n in ("C1", "C2")}; t = {n: np.full((500, 2), 0.5) for n in ("A1", "A2")}
    d = LongitudinalData.from_frame(L, **LC)
    d = d.with_known_mechanisms(treatment_probabilities=None, censoring_probabilities=c) ; r = LTMLE({"always": [1, 1]}, **LK).fit(d); x = again(r); c["C1"][:250] = 0.45; show(f"{tag} with_known_mechanisms, censoring", x, again(r))
    d = LongitudinalData.from_frame(L, **LC); v = np.array(d.treatment); r = LTMLE({"always": [1, 1]}, **LK).fit(d.with_treatment(v)); x = again(r); v[:250] = np.where(np.isnan(v[:250]), np.nan, 1 - v[:250]); show(f"{tag} longitudinal with_treatment", x, again(r))
go("M1", m1)
def m2(tag):
    rs = np.random.RandomState(7); a = psi(TMLE(outcome_learner=RandomForestRegressor(10, random_state=rs), **{**K, "treatment_learner": RandomForestClassifier(10, min_samples_leaf=20, random_state=rs)}).fit(f, **roles).single())
    print(f"{tag} {a}  caller's state still at its start: {rs.randint(1 << 30) == np.random.RandomState(7).randint(1 << 30)}")
go("M2 one RandomState in two learners, estimate", m2)
class Writer(BaseEstimator, RegressorMixin):
    """Writes into every input it is given."""
    def fit(self, X, y, sample_weight=None):
        X -= X.mean(axis=0); y = np.array(y); self.m_ = LinearRegression().fit(X, y); return self
    def predict(self, X): X += 0.0; X[:, 1:] *= 1.0; return self.m_.predict(X)
def writer(tag):
    s = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(W))); before = s.data.covariates.copy()
    r = s.identify(ATE()).estimate(outcome_learner=Writer(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
    print(f"{tag} {psi(r)}  covariates intact {np.array_equal(before, s.data.covariates)}")
go("Extra: a learner that writes into its input, estimate", writer)
try:
    from cleverly.learners._settled import already_settled, settled
    def m3(tag):
        o = Ridge(); e = TMLE(outcome_learner=o, **K); memo = {}; held = settled(e, memo).outcome_learner
        one = lambda: e.fit(f, **roles).single().estimator.outcome_learner
        with already_settled(memo), ThreadPoolExecutor(1) as pool:
            plain, carried = pool.submit(one).result(), pool.submit(contextvars.copy_context().run, one).result()
        print(f"{tag} plain thread {plain is held}, copied context {carried is held}; caller's own learner reached: {plain is o or carried is o}")
    go("M3 memo's copy reused in", m3)
except ImportError: pass
