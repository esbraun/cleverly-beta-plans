"""P07: adaptive IPTW promises I1-I8 (status, fit counts, refusals, redirection of the
learner tools, ratio domain handling, labels).

    OPENBLAS_NUM_THREADS=1 python p07_adaptive_iptw.py
"""
import traceback, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer
import cleverly
from cleverly import ATE, AdaptiveIPTWMethod, CausalStudy, CrossFitting, ModelSpec, PointTreatment

warnings.simplefilter("ignore")
C = {"g": 0, "q": 0}
class LG(LogisticRegression):
    def fit(self, *a, **k): C["g"] += 1; return super().fit(*a, **k)
class LR(LinearRegression):
    def fit(self, *a, **k): C["q"] += 1; return super().fit(*a, **k)

rng = np.random.default_rng(0); n = 1000
w = rng.normal(size=n); g = 1 / (1 + np.exp(-0.8 * w)); a = rng.binomial(1, g)
y = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * a + 0.7 * w))))
f = pd.DataFrame({"W": w, "A": a, "Y": y, "g1": g, "g0": 1 - g})


def attempt(name, fn):
    try:
        out = fn(); print(f"[{name}] ok: {str(out)[:230]}".replace("\n", " | ")); return out
    except Exception as e:  # noqa: BLE001
        tb = traceback.extract_tb(e.__traceback__)[-1]
        print(f"[{name}] {type(e).__name__}: {str(e)[:230]} @ {tb.filename.split('src/')[-1]}:{tb.lineno}".replace("\n", " | "))


def study(known=False):
    kw = {"treatment_probabilities": {0: "g0", 1: "g1"}} if known else {}
    return CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W"], **kw))


def meth(k=5, enabled=True, reduced=None, **kw):
    reduced = reduced if reduced is not None else LR()
    return AdaptiveIPTWMethod(models=ModelSpec(treatment_learner=LG()),
                              cross_fitting=CrossFitting(n_folds=k, enabled=enabled),
                              reduced_outcome_learner=reduced, **kw)


for k in (3, 5, 10):
    C.update(g=0, q=0)
    e = study().identify(ATE()); p = e.planned_fits(meth(k))
    r = e.estimate(method=meth(k), random_state=0)
    print(f"K={k}: treatment fits {C['g']} (K + K(K-1)/2 = {k + k*(k-1)//2}; K + K(K-1) = {k + k*(k-1)}), reduced fits {C['q']}, planned {p}")
attempt("K=2 cross-fit", lambda: study().identify(ATE()).estimate(method=meth(2), random_state=0))
r = attempt("estimated status", lambda: study().identify(ATE()).estimate(method=meth(), random_state=0))
attempt("estimated std_error", lambda: r.estimate.std_error)
attempt("estimated label", lambda: r.estimate.support.label)
spline = make_pipeline(SplineTransformer(n_knots=5), LinearRegression())
rk = attempt("known + spline", lambda: study(True).identify(ATE()).estimate(method=meth(reduced=spline), random_state=0))
attempt("known label/status/se", lambda: (rk.estimate.support.label, rk.inference_status, rk.estimate.std_error))
attempt("known + selecting(LinearRegression) label", lambda: study(True).identify(ATE()).estimate(method=meth(), random_state=0).estimate.support.label)
rr = attempt("repeats=3", lambda: study(True).identify(ATE()).estimate(method=meth(reduced=spline).with_overrides(repeats=3), random_state=0))
if rr is not None:
    attempt("repeated covariance()", lambda: rr.covariance())
    attempt("repeated contrast()", lambda: rr.contrast(["ate"], ["ate"]))
attempt("repeats=3 simultaneous known (multi estimand)", lambda: study(True).identify(cleverly.RiskRatio()).estimate(
    method=meth(reduced=spline).with_overrides(repeats=3, simultaneous=True), random_state=0))
for tool in ("learners", "score_equations", "truncation_curve"):
    attempt(f"diagnostics.{tool}", lambda tool=tool: getattr(r.diagnostics, tool)())
attempt("assess", lambda: r.assess())
attempt("sensitivity.capabilities", lambda: r.sensitivity.capabilities)
attempt("refute placebo", lambda: cleverly.validation.refute(r, tests=["placebo_treatment"]) if hasattr(cleverly, "validation") else None)
# all-ones arm for ratio domain
f2 = f.copy(); f2.loc[f2.A == 1, "Y"] = 1
s2 = CausalStudy(f2, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W"]))
attempt("rr with an all-one arm", lambda: s2.identify(cleverly.RiskRatio()).estimate(method=meth(), random_state=0))
attempt("or with an all-one arm", lambda: s2.identify(cleverly.OddsRatio()).estimate(method=meth(), random_state=0))
attempt("summary", lambda: str(r.summary()))
attempt("to_frame cols", lambda: list(r.to_frame().columns))
