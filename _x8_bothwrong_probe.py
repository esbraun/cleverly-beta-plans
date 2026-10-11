"""X8 remediation: population limits of candidate both-wrong logit-MSM controls on L1."""
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

from tests.unit import test_stratified_alternating_design as d

law = d.law
A, W, V, Y, PROBS = d.A, d.W, d.V, d.Y, d.PROBS


def fitted_g(columns):
    x = np.column_stack(columns) if columns else np.zeros((A.size, 1))
    model = LogisticRegression(C=1e12, max_iter=10000, tol=1e-12).fit(x, A, sample_weight=PROBS)
    return model.predict_proba(x)[:, 1]


def fitted_q(columns_of):
    x = np.column_stack(columns_of(A)) if columns_of(A) else None
    model = LogisticRegression(C=1e12, max_iter=10000, tol=1e-12).fit(x, Y, sample_weight=PROBS)
    return (model.predict_proba(np.column_stack(columns_of(np.ones_like(A))))[:, 1],
            model.predict_proba(np.column_stack(columns_of(np.zeros_like(A))))[:, 1])


constant = np.full_like(W, float(np.sum(PROBS * Y)))
candidates = {
    "intercept/intercept": (constant, constant, np.full_like(W, float(np.sum(PROBS * A)))),
    "intercept/g on W==1": (constant, constant, fitted_g([(W == 1).astype(float)])),
    "intercept/g on W^2-2W": (constant, constant, fitted_g([W * W - 2 * W])),
    "Q on A,V / g intercept": (*fitted_q(lambda a: [a, V]), np.full_like(W, float(np.sum(PROBS * A)))),
    "Q on A,V / g on V": (*fitted_q(lambda a: [a, V]), fitted_g([V])),
    "Q on A / g on W==1": (*fitted_q(lambda a: [a]), fitted_g([(W == 1).astype(float)])),
    "Q on A,V / g on W==1,V": (*fitted_q(lambda a: [a, V]), fitted_g([(W == 1).astype(float), V])),
}
for name, (p1, p0, g) in candidates.items():
    out = []
    for s in law.STRATA:
        target = f"msm[a][V={s}]"
        limit = d._linked_msm_limit(p1, p0, g, s, s)
        out.append((limit - law.TRUTH_MSM["logit"][target]) / d._sd(target, "logit"))
    print(f"{name:28s}", " ".join(f"{x:+.2f}" for x in out))
