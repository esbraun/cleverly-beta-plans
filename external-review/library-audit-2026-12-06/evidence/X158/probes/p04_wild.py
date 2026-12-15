"""Wild estimates: linear fluctuation and tiny bandwidths; truth by quadrature."""
import warnings, numpy as np, pandas as pd, sys
warnings.simplefilter("ignore")
from scipy import integrate
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
from common import law
def truth(curve, cont):
    rng = np.random.default_rng(99); w1 = rng.normal(size=200000); w2 = rng.binomial(1, .4, 200000)
    def theta(a):
        lin = -0.5 + 0.6*np.sin(a) + 0.5*w1 - 0.4*w2
        return lin.mean() if cont else (1/(1+np.exp(-lin))).mean()
    out = {}
    for h in curve.bandwidths:
        for a0 in curve.doses:
            lo, hi = max(a0-h, curve.support[0]), min(a0+h, curve.support[1])
            out[(h,a0)] = integrate.quad(lambda a: curve.weight(h, a0, np.array([a]))[0]*theta(a), lo, hi, limit=200)[0]
    return out
def show(label, n, curve, cont, **kw):
    f = law(n, 2, cont=cont)
    base = dict(outcome_learner=LinearRegression() if cont else LogisticRegression(max_iter=5000), treatment_learner=LogisticRegression(max_iter=5000), density_bins=10, random_state=0)
    base.update(kw)
    if cont and "q_bounds" not in kw: base["q_bounds"] = (f.Y.min()-1, f.Y.max()+1)
    r = DoseResponseTMLE(curve, **base).fit(f, outcome="Y", treatment="A", covariates=["W1","W2"])
    t = truth(curve, cont); fr = r.to_frame()
    print(f"## {label} n={n} quadrature_shift={r.quadrature_shift:.3g}")
    for (_, row), key in zip(fr.iterrows(), r):
        tt = t[(row.bandwidth, row.dose)]
        print(f"  h={row.bandwidth} a={row.dose} psi={row.psi:.4f} se={row.std_err:.4f} ci=[{row.ci_lower:.3f},{row.ci_upper:.3f}] band=[{row.band_lower:.3f},{row.band_upper:.3f}] truth={tt:.4f} z={(row.psi-tt)/row.std_err:.2f} kish={row.kish:.0f} {row.support}")
C = DoseResponse(doses=[1.0, 2.5, 4.0], bandwidths=[0.8, 1.2], support=(0.5, 4.5))
show("continuous linear", 1200, C, True, fluctuation="linear")
show("binary linear", 1200, C, False, fluctuation="linear")
show("binary logistic", 1200, C, False)
show("continuous linear", 8000, C, True, fluctuation="linear")
T = DoseResponse(doses=[1.0, 2.5, 4.0], bandwidths=[0.05], support=(0.5, 4.5))
show("binary logistic tiny h", 1200, T, False)
show("binary logistic tiny h", 20000, T, False)
show("continuous linear tiny h", 20000, T, True, fluctuation="linear")
