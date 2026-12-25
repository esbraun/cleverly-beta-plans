"""What a kept result says before and after its caller changes a learner, by family."""
import sys, warnings, copy
warnings.simplefilter("ignore"); sys.path.insert(0, sys.argv[1])
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE, DRTMLE
from cleverly.longitudinal import LTMLE
from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard
from cleverly.sensitivity.missingness import missingness_tilt
from cleverly.validation._interpretation import fit_configuration
from cleverly.datasets import make_linear_ate, make_longitudinal
from cleverly.datasets.synthetic import make_linear_ate
from tests.studies import missingness_tilt_law as law
import tests.unit._capability_sweep_support as S
LR = lambda **k: LogisticRegression(max_iter=2000, **k)
def show(tag, a, b): print(f"{tag:58s} | {a} | {b} | {'MOVED' if str(a) != str(b) else 'same'}")
def psi(r): return {k: round(float(v.psi), 5) for k, v in list(r.estimates.items())[:1]}

# 1 point fit, in sample: attribute replaced
e = TMLE(estimands=("ate",), cross_fit=False, outcome_learner=RandomForestClassifier(50, min_samples_leaf=20, random_state=0), treatment_learner=LR(), missingness_learner=LR(), random_state=0)
r = e.fit(law.sample(3000, 328), outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta").single()
def lic(r):
    r.assessment_cache.clear(); return fit_configuration(r, "ate").in_sample_adaptive, missingness_tilt(r, [1.0]).descriptive == ()
a = lic(r); s0 = str(r.summary()); rf = lambda r: psi(r.estimator.refit(r.data)); p0 = rf(r)
e.outcome_learner = LR()
show("point, attribute replaced: (in_sample_adaptive, tilt licensed)", a, lic(r)); show("  summary", hash(s0), hash(str(r.summary()))); show("  refit", p0, rf(r))
# 2 other setting
f, _ = make_linear_ate(n=600, seed=3)
e = TMLE(estimands=("ate",), outcome_learner=Ridge(1.0), treatment_learner=LR(), random_state=0, q_bounds=(-20., 20.))
r = e.fit(f, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "W4"]).single()
s0, p0 = str(r.summary()), rf(r)
e.outcome_learner.set_params(alpha=1e4); show("point, set_params: refit", p0, rf(r))
e.outcome_learner.set_params(alpha=1.0); e.cross_fit = False; e.g_bounds = (0.2, 0.8)
show("point, cross_fit and g_bounds set on the estimator: refit", p0, rf(r)); show("  summary", hash(s0), hash(str(r.summary())))
# 3 longitudinal
fr, _ = make_longitudinal(n=500, seed=12)
pipe = make_pipeline(PolynomialFeatures(3), Ridge(1.0)); t = LR()
regs = {"always": 1, "never": 0}
e = LTMLE(regs, outcome_learner=pipe, pseudo_learner=pipe, treatment_learner=t, censoring_learner=t, random_state=5, simultaneous=False)
r = e.fit(fr, outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
from cleverly.longitudinal.estimator import longitudinal_truncation_curve as ltc
s0, p0 = str(r.summary()), rf(r); c0 = [round(x, 6) for x in np.asarray(ltc(r, [(0.05, 1.0)])["psi"], float)[:2]]
cfg = lambda r: fit_configuration(r, next(iter(r.estimates))).learners[0][:60]
g0 = cfg(r); pipe.set_params(polynomialfeatures__degree=1)
show("longitudinal, set_params: refit", p0, rf(r)); show("  summary", hash(s0), hash(str(r.summary()))); show("  configuration learner", g0[-25:], cfg(r)[-25:])
show("  truncation curve (keeps clones today)", c0, [round(x, 6) for x in np.asarray(ltc(r, [(0.05, 1.0)])["psi"], float)[:2]])
# 4 exact times
cox = CoxHazard("main"); e = ContinuousSurvivalTMLE(horizons=(0.5, 1.0), hazard_library=(cox,), censoring_library=(CoxHazard("main"),), cross_fit=False, random_state=0)
r = e.fit(S._continuous_frame(), time="time", event="event", treatment="A", baseline=["W"])
rfc = lambda r: psi(r.estimator.refit(r.data, random_state=0)); p0 = rfc(r)
print("cox attributes", vars(cox))
for k, v in (("terms", "interactions"), ("kind", "interactions")):
    if hasattr(cox, k): setattr(cox, k, "treatment" if False else "interaction"); break
try: show("exact times, hazard learner edited: refit", p0, rfc(r))
except Exception as x: show("exact times, hazard learner edited: refit", p0, f"{type(x).__name__}")
# 5 trial with external data
r = S.fit_atmle(); from cleverly.validation._learner_families import ATMLERefitter
p0 = psi(ATMLERefitter(r).refit(r.data)); print("trial learners shared with method:", [any(v is getattr(r.method.models, n) for n in ("outcome_learner", "treatment_learner")) for v in r.learners.values()], p0)
