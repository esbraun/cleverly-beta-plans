"""(a) Two supported point records of one row that differ only in a compared `width` field. (b) E of LTMLE targets for a skewed outcome with no declared bounds, and with two valid bounds."""
import dataclasses, warnings, numpy as np, pandas as pd
import cleverly._support as U
@dataclasses.dataclass(frozen=True)
class W(U.Support):
    width: object = None
r = next(r for r in U.registered_rows() if r.id == "G01")
a, b = (W("supported", "Row G01 covers this configuration.", r.evidence, row="G01", limits=r.limits, width=k) for k in ("50/488", "50/470"))
print("equal widths:", U.combine_support([a, a]).label, "| different widths:", U.combine_support([a, b]).label, "-", U.combine_support([a, b]).reason)
import cleverly.longitudinal.sequential as S
from cleverly.longitudinal import LTMLE, SDR
from cleverly.learners import GLM
from sklearn.linear_model import LinearRegression
from sklearn.dummy import DummyClassifier
warnings.simplefilter("ignore"); orig = S.cross_fit_predictions; log = []
def spy(l, d, t, w, f, *a, fit_mask=None, **k):
    y = np.asarray(t, float)[fit_mask]
    if type(l).__name__ != "DummyClassifier": log.append((type(l).__name__, d.shape[1], y.size, round(float(y.min()), 3), round(float(y.max()), 3), round(float(min(y.sum(), (1-y).sum())), 1)))
    return orig(l, d, t, w, f, *a, fit_mask=fit_mask, **k)
S.cross_fit_predictions = spy
g = np.random.default_rng(1); n = 4000; X = g.normal(size=(n, 3)); A = g.binomial(1, .5, (n, 2)); Y = np.exp(7 + .3*X[:, 0] + g.normal(size=n))
f = pd.DataFrame({**{f"W{j}": X[:, j] for j in range(3)}, "A1": A[:, 0], "A2": A[:, 1], "Y": Y})
for E in (LTMLE, SDR):
    for q in (None, (0., 1e5), (0., 1e6)):
        log.clear()
        try: E({"always": (1, 1)}, outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=DummyClassifier(strategy="prior"), n_folds=1, q_bounds=q).fit(f, outcome="Y", treatment=["A1", "A2"], baseline=["W0", "W1", "W2"], time_varying=[[], []])
        except Exception as x: print(E.__name__, q, type(x).__name__, str(x)[:150]); continue
        print(E.__name__, q, "learner, d, m, min, max, E:", log)
