"""X163 probe 09: LongitudinalResult surface, options (repeats, bootstrap, markov, node bounds, targeting),
planned_fits against counted learner fits, RegimeMean on the study."""
import warnings, traceback
import numpy as np, pandas as pd
from sklearn.base import clone
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast, RegimeMean
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE

warnings.simplefilter("ignore")
COUNT = {"fit": 0}
class CLR(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["fit"] += 1; return super().fit(X, y, sample_weight=sample_weight)
class CLin(LinearRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["fit"] += 1; return super().fit(X, y, sample_weight=sample_weight)
frame, truth = make_longitudinal(n=2000, seed=4)
kw = dict(outcome_learner=CLR(max_iter=1000), pseudo_learner=CLin(), treatment_learner=CLR(max_iter=1000), censoring_learner=CLR(max_iter=1000))
spec = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
K = "ate_regimen[always vs never]"
def T(name, f):
    try:
        v = f(); print(f"{name:35s} -> {str(v)[:230]!s}".replace("\n", " "))
    except Exception as e:
        print(f"{name:35s} !! {type(e).__name__}: {str(e)[:230]}".replace("\n", " "))
r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=3, random_state=0, **kw).fit(frame, **spec)
for a in ["coefficients", "converged", "covariance", "estimand_floor_reasons", "estimand_floors", "fits", "fitted_learners",
          "fold_mechanisms", "folds", "inference_status", "influence_curves", "mechanism", "msm_fits", "n", "n_repeats", "psi",
          "repeat_spread", "replay_recipe", "replayability", "sensitivity", "split_plan", "fit_warnings", "simultaneous"]:
    T(a, lambda a=a: (lambda v: v() if callable(v) else v)(getattr(r, a)))
T("contrast('always','never')", lambda: r.contrast("always", "never"))
T("ratio('always','never')", lambda: r.ratio("always", "never"))
T("covariance shape vs IC", lambda: (np.shape(r.covariance() if callable(r.covariance) else r.covariance), np.shape(r.influence_curves() if callable(r.influence_curves) else r.influence_curves)))
T("summary(detail='full') len", lambda: len(r.summary(detail="full")))
T("plot", lambda: type(r.plot()).__name__)
import matplotlib.pyplot as plt; T("open figures after plot", lambda: len(plt.get_fignums()))
# ratio estimate inside CI
rr = None
try:
    rr = r.ratio("always", "never"); print("ratio point in ci:", rr.ci[0] <= rr.psi <= rr.ci[1], rr.psi, rr.ci)
except Exception as e: print("ratio err", e)
# planned_fits vs counted
st = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"), baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2")))
est = RegimeContrast({"always": 1, "never": 0}, reference="never")
for extra in ({}, {"repeats": 3}, {"n_bootstrap": 5}):
    try:
        plan = st.planned_fits(est, n_folds=3, random_state=0, **kw, **extra)
        COUNT["fit"] = 0
        rs = st.estimate(est, n_folds=3, random_state=0, **kw, **extra)
        tot = getattr(plan, "total", None) or getattr(plan, "fits", None) or plan
        print(f"planned_fits {extra}: plan={str(tot)[:160]} counted={COUNT['fit']}")
    except Exception as e:
        print(f"planned_fits {extra} !! {type(e).__name__}: {str(e)[:250]}")
# options
for name, extra in [("repeats=3", {"repeats": 3}), ("bootstrap 20", {"n_bootstrap": 20}), ("markov_order via fit?", None),
                    ("node_bounds", {"node_bounds": {1: (0.05, 0.95)}}), ("targeting one_step", {"targeting": "one_step"}),
                    ("isotonic", {"isotonic": True}), ("ratio_trim", {"ratio_trim": 0.99}), ("q_bounds", {"q_bounds": (0.001, 0.999)}),
                    ("variance policy_weighted", {"variance": "policy_weighted"}), ("stopping absolute", {"stopping": "absolute"}),
                    ("iterate best", {"iterate": "best"}), ("g_bounds 0.05", {"g_bounds": (0.05, 1.0)}), ("alpha_sig .1", {"alpha_sig": 0.1}),
                    ("band_scale identity", {"band_scale": "identity"}), ("simultaneous False", {"simultaneous": False})]:
    if extra is None: continue
    try:
        x = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=3, random_state=0, **kw, **extra).fit(frame, **spec)
        p = x[K]; print(f"{name:28s} psi {p.psi:.4f} se {p.std_error:.4f} ci {np.round(p.ci,4)} {p.support.label} | {p.support.reason[:90]}")
    except Exception as e:
        print(f"{name:28s} !! {type(e).__name__}: {str(e)[:200]}")
# markov order: where is it?
import inspect
print("markov in LTMLE sig:", "markov" in str(inspect.signature(LTMLE.__init__)), "fit:", "markov" in str(inspect.signature(LTMLE.fit)))
# RegimeMean on study
T("RegimeMean study", lambda: st.estimate(RegimeMean({"always": 1}), n_folds=3, random_state=0, **kw).to_frame()[["estimand", "psi", "support"]].to_dict("records"))
