import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd
from dataclasses import replace
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.datasets import make_linear_ate
from cleverly.sensitivity import omitted_variable_bounds, sensitivity_elements, robustness_value
from tests.unit import test_omitted_variable_plugin_refusals as t
from tests.unit._exact_sensitivity_support import binary_oracle_fit

def limit(bound, acc="ci_lower"):
    return lambda: getattr(bound, acc)

# 200: qualifying LogisticRegression fails check
check("200 score_not_zero (max_iter=1)", limit(t.bound_of(t.fit_binary(LogisticRegression(max_iter=1)))), "CapabilityError","inference_gap","score of the LogisticRegression")
rng = np.random.default_rng(0); n=200
x = rng.normal(size=n); x = np.sign(x)*(np.abs(x)+1.0); z = rng.normal(size=n); arm=(x>0).astype(float)
fr = pd.DataFrame({"Y":0.5*arm+0.3*z+0.5*rng.normal(size=n),"A":arm,"X":1000.0*x,"Z":z})
check("200 singular", limit(t.bound_of(t.fit_binary(LogisticRegression(C=1e12,max_iter=10000,tol=1e-14), fr, g_bounds=(0.01,0.99)))), "CapabilityError","inference_gap","singular")
res = t.fit_binary(LogisticRegression(max_iter=1000))
# state-edited
fits = res.repeats[0].nuisance.treatment_fits
(fit,) = fits
check("200 mismatch (edited stored coef)", limit(t.bound_of(t.with_nuisance(res, treatment_fits=(replace(fit, coef=fit.coef+1e-4),)))), "CapabilityError","inference_gap","does not equal")
check("200 treatment_design (edited covariates)", limit(t.bound_of(t.with_nuisance(res, treatment_covariates=("W1","W2")))), "CapabilityError","inference_gap","covariates")
r3 = t.fit_three_arm()
f3 = r3.repeats[0].nuisance.treatment_fits
check("200 missing_arm (edited classes)", limit(t.bound_of(t.with_nuisance(r3, treatment_fits=(f3[0], replace(f3[1], classes=np.array([0.0,1.0])))), "ey[1.0]")), "CapabilityError","inference_gap","hold no unit of arm")
# plain qualifying twin passes
b = t.bound_of(t.fit_binary(LogisticRegression(solver="newton-cholesky", tol=1e-10)))
print("   control: qualifying fit ci_lower finite:", np.isfinite(b.ci_lower))
# treatment_design via real public route: screen_treatment
try:
    from tests.unit.test_omitted_variable_plugin_refusals import binary_frame
    frame = binary_frame()
    span = np.column_stack([np.ones(len(frame)), frame[["W1","W2","W3","W4","Y"]].to_numpy(dtype=float)])
    zz = np.random.default_rng(5).normal(size=len(frame))
    for a in (0.0,1.0):
        rows = frame["A"].to_numpy()==a
        zz[rows] -= span[rows] @ np.linalg.lstsq(span[rows], zz[rows], rcond=None)[0]
    frame = frame.assign(Z=zz)
    rr = t.fit_binary(LogisticRegression(max_iter=1000), frame, screen_treatment=True, min_retain=1)
    check("200 treatment_design (public: screen_treatment drops Z)", limit(t.bound_of(rr)), "CapabilityError","inference_gap","covariates")
except Exception as e: print("screen route failed", type(e), e)

# 203 sigma2 = 0
ef = binary_oracle_fit()[0]
targeted = ef.repeats[0].fluctuations["mean"].targeted.observed
zf = replace(ef, data=replace(ef.data, outcome=targeted))
el = sensitivity_elements(zf); print("   sigma2", el.sigma2, "nu2", el.nu2)
bd = omitted_variable_bounds(zf)
for acc in ("ci_lower","ci_upper","robustness_value_ci","plugin_interval_lower","plugin_interval_upper","robustness_value_plugin_interval"):
    check("203 sigma2=0 "+acc, limit(bd,acc), "CapabilityError","inference_gap","max_bias is zero")
print("   robustness_value (point):", bd.robustness_value, "(None expected)")
