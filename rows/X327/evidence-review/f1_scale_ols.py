"""Finding 1 with ordinary least squares, which has no ridge to put a floor under the residual."""
import numpy as np
from sklearn.linear_model import LinearRegression
from common import *
from f1_scale import panel
def go(k, equal, small=False):
    d = panel(10.0**k, effect=0.0, equal=equal)
    s = dict(features=(), outcome_learner=LinearRegression(), regression_learner=LinearRegression())
    return fit(d, id="id", **s), fit(d, **s)
for equal in (True, False):
  for k in [0,-2,-3,-4,-4.5,-4.8,-5,-5.2,-5.5,-6,-8]:
    c, ro = go(k, equal)
    print(equal, f"1e{k:<5}", c.structural_diagnostics.largest_share[1].round(3) if hasattr(c.structural_diagnostics.largest_share[1],"round") else "", *(f"| {n[5:7]} clustered {c[n].std_error:.3e} rows {ro[n].std_error:.3e} ratio {c[n].std_error/ro[n].std_error:.3f}" for n in (SECOND, FIRST)), c[SECOND].inference)
