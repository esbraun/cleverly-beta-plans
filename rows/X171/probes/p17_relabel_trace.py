"""X171 p17: where the arm-relabel difference starts (p15, p16).

Run from a cleverly-tmle clone: python <plans>/rows/X171/probes/p17_relabel_trace.py
Unpenalized default libraries (as p16 "unpen"), in-sample, law CT n = 600. Arguments: "indicator" adds a first-visit indicator to the window (the candidate fix); "tight" sets every logistic fit to tol=1e-12. Compares, between the
original coding and A -> 1 - A with the regimes' levels swapped: the initial (pre-targeting)
estimates, the targeted risks, and each nuisance model's fitted coefficients.
"""
import sys, os, warnings
import numpy as np
sys.path.insert(0, os.getcwd())
if "tight" in sys.argv:
    # every sklearn LogisticRegression at tol=1e-12, as p16 "tight"
    import inspect, sklearn.linear_model as lm, sklearn.linear_model._logistic as lg
    Orig = lm.LogisticRegression
    class Tight(Orig):
        def __init__(self, *a, **k):
            k["tol"] = 1e-12; k["max_iter"] = max(k.get("max_iter", 100), 200000)
            super().__init__(*a, **k)
    Tight.__name__ = "LogisticRegression"
    Tight.__init__.__signature__ = inspect.signature(Orig.__init__)
    lm.LogisticRegression = lg.LogisticRegression = Tight
from cleverly.survival import ContinuousLongitudinalTMLE, CoxHazard
from cleverly.survival import engine as E, _longitudinal_nuisance as N
from tests.studies import continuous_time_longitudinal_law as laws
E.LASSO_C = ()
orig_init = N._SoftLogistic.__init__
N._SoftLogistic.__init__ = lambda self, C, rs: orig_init(self, np.inf, rs)
if "indicator" in sys.argv:
    # Candidate fix: a first-visit indicator column in the window, so the 0 filler for
    # A(s_{k-1}) at baseline is absorbed instead of meaning "previously at coded level 0".
    orig_design = N.design
    def design(data, coded, visits, slot=None):
        X = orig_design(data, coded, visits, slot)
        return np.column_stack([X, (data.visit_index[visits] == 0).astype(float)])
    N.design = design
    import cleverly.survival.longitudinal as LL
    if getattr(LL, "nuisance", None) is N:
        pass
warnings.simplefilter("ignore")
base = laws.sample_ct(600, 7)
cox = [CoxHazard("main")]
def fit(frame, regimes):
    e = ContinuousLongitudinalTMLE([10.0, 20.0], regimes=regimes, reference="never",
        causes=laws.CAUSES, cross_fit=False, random_state=0, hazard_library=cox,
        visit_library=cox, censoring_library=cox)
    return e.fit(frame, **laws.COLUMNS)
flip = base.copy(); flip["A"] = 1 - flip["A"]
ra = fit(base, {"always": 1, "never": 0}); rb = fit(flip, {"always": 0, "never": 1})
ia, ib = ra.initial_estimates, rb.initial_estimates
ia = dict(ia.items()) if hasattr(ia, "items") else ia
ib = dict(ib.items()) if hasattr(ib, "items") else ib
def num(v):
    return getattr(v, "psi", v)
for name, a, b in (("initial", ia, ib), ("targeted", dict(ra.items()), dict(rb.items()))):
    keys = [k for k in a if "cif" in k or "risk" in k] or list(a)
    d = {k: abs(num(a[k]) - num(b[k])) for k in a if k in b}
    print(name, "max abs diff", max(d.values()), max(d, key=d.get))
    for k in keys[:4]:
        print("  ", k, num(a[k]), num(b[k]))
da, db = ra.diagnostics, rb.diagnostics
try:
    na, nb = da.nuisance_models(), db.nuisance_models()
    print(type(na)); print(na if not hasattr(na, "to_string") else na.to_string()[:3000])
    print(nb if not hasattr(nb, "to_string") else nb.to_string()[:3000])
except Exception as e:
    print("nuisance_models:", type(e).__name__, e)
