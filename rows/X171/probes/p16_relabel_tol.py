"""X171 p16: is the p15 arm-relabel difference (max 0.00175) solver tolerance?

Run from a cleverly-tmle clone: python <plans>/rows/X171/probes/p16_relabel_tol.py <mode>
mode "default": as p15.  mode "unpen": the default treatment and continuation libraries keep
only their unpenalized logistic members (lasso members removed; CoxHazard("main") is already
unpenalized), with tight solver and targeting tolerances.  mode "tight": every sklearn LogisticRegression gets tol=1e-12 and a
large max_iter, and the targeting walk gets tol=1e-12.  If the tight relabel difference falls by
orders of magnitude, the p15 difference is optimizer tolerance, not an asymmetry of the method.
"""
import sys, os, warnings
import numpy as np
sys.path.insert(0, os.getcwd())
mode = sys.argv[1]
if mode in ("tight", "unpen"):
    import sklearn.linear_model as lm
    Orig = lm.LogisticRegression
    class Tight(Orig):
        def __init__(self, *a, **k):
            k["tol"] = 1e-12; k["max_iter"] = max(k.get("max_iter", 100), 200000)
            super().__init__(*a, **k)
    Tight.__name__ = "LogisticRegression"
    Tight.__init__.__signature__ = __import__("inspect").signature(Orig.__init__)
    lm.LogisticRegression = Tight
    import sklearn.linear_model._logistic as lg
    lg.LogisticRegression = Tight
from cleverly.survival import ContinuousLongitudinalTMLE, CoxHazard
if mode == "unpen":
    from cleverly.survival import engine as E, _longitudinal_nuisance as N
    E.LASSO_C = ()
    orig_init = N._SoftLogistic.__init__
    def init(self, C, random_state):
        orig_init(self, np.inf, random_state)
    N._SoftLogistic.__init__ = init
from tests.studies import continuous_time_longitudinal_law as laws
warnings.simplefilter("ignore")
base = laws.sample_ct(600, 7)
cox = [CoxHazard("main")]
extra = dict(tol=1e-12, max_iter=20000) if mode in ("tight", "unpen") else {}
def fit(frame, regimes):
    e = ContinuousLongitudinalTMLE([10.0, 20.0], regimes=regimes, reference="never",
        causes=laws.CAUSES, cross_fit=False, random_state=0, hazard_library=cox,
        visit_library=cox, censoring_library=cox, **extra)
    return {k: v.psi for k, v in e.fit(frame, **laws.COLUMNS).items()}
flip = base.copy(); flip["A"] = 1 - flip["A"]
a = fit(base, {"always": 1, "never": 0}); b = fit(flip, {"always": 0, "never": 1})
d = {k: abs(a[k] - b[k]) for k in a}
print(mode, "max abs relabel diff:", max(d.values()), "worst key:", max(d, key=d.get))
