"""The range-logit limit of a moved bound end, on one fit (cleverly-tmle 856bc1a3).

Run in a cleverly-tmle checkout: PYTHONPATH=src python repro.py
"""

import numpy as np
import pandas as pd
from cleverly.estimators import TMLE
from cleverly.inference.cluster import influence_variance
from cleverly.sensitivity import omitted_variable as ov
from scipy.special import expit
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression

rng = np.random.default_rng(1)
n = 2000
w = rng.normal(size=(n, 2))
a = rng.binomial(1, expit(0.4 * w[:, 0])).astype(float)
y = rng.binomial(1, expit(-0.5 + 0.8 * a + 0.5 * w[:, 1])).astype(float)
frame = pd.DataFrame(w, columns=["W1", "W2"]).assign(A=a, Y=y)
learner = LogisticRegression(C=np.inf, max_iter=2000)
fit = TMLE(
    outcome_learner=learner,
    treatment_learner=learner,
    simultaneous=False,
    estimands=("ate", "ey1"),
    cross_fit=False,
    random_state=0,
).fit(frame, outcome="Y", treatment="A")
result = fit.single()
estimate, elements = result["ey1"], ov.sensitivity_elements(result, "ey1")
own, bias = np.asarray(estimate.influence_curve), np.asarray(elements.psi_max_bias)
z = norm.ppf(0.95)
print("ey1", round(estimate.psi, 4), estimate.interval_scale, estimate.support.label)
print("cf | lower end, shipped distance / normal | upper end, shipped distance / normal")
for cf in (0.0, 0.03, 0.1, 0.2, 0.3, 0.4, 0.45, 0.5, 0.6):
    b = ov.omitted_variable_bounds(result, "ey1", cf_y=cf, cf_d=cf)
    s = b.confounding_strength
    low = z * np.sqrt(influence_variance(own - s * bias, None))
    high = z * np.sqrt(influence_variance(own + s * bias, None))
    print(
        f"{cf:.2f} | {b.lower:.4f} {b.lower - b.ci_lower:.4f} / {low:.4f} ="
        f" {(b.lower - b.ci_lower) / low:.3f} | {b.upper:.4f} {b.ci_upper - b.upper:.4f}"
        f" / {high:.4f} = {(b.ci_upper - b.upper) / high:.3f}"
    )
