"""X158-F6 library-path check of the continuous MSM's initial-Q residual.

Library: TMLE(msm=MSM.linear(doses=interval)), cross_fit=True (5 folds), outcome learner a
logistic regression of Y on (A, W1) (misspecified: no sin(a), no W2; eps = O(1)), the A1
oracle bin hazard. Per fit: the library's beta and SE (initial-Q residual, this branch), the
Y - Q* SE from the same fit (msm_coefficients called again with initial=None), and the probe's
reimplementation (msm_core_main.estimators 'wtd') on the library's own out-of-fold initial Q
and density, which must match the library's beta and its Y - Q* SE.
Seeds 700,000 + r (fresh). Usage: python check.py START COUNT OUT.jsonl
"""
import json
import sys
import warnings

sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/msm-resid")
import msm_core_main as C  # noqa: E402  (sets sys.path to the worktree)
import numpy as np  # noqa: E402
from sklearn.base import BaseEstimator, ClassifierMixin  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

import cleverly.targets.base as base  # noqa: E402
from cleverly.estimators import TMLE  # noqa: E402
from cleverly.learners.density import bin_edges, default_density_bins  # noqa: E402
from cleverly.msm import MSM  # noqa: E402

LW = C.LW
STAR = {}
_orig = base.msm_coefficients


def _both(*args, **kwargs):
    out = _orig(*args, **kwargs)
    if kwargs.get("initial") is not None:
        STAR["init"] = [v[1] for v in out.values()]
        STAR["star"] = [v[1] for v in _orig(*args, **dict(kwargs, initial=None)).values()]
    return out


base.msm_coefficients = _both


class LogitAW1(ClassifierMixin, BaseEstimator):
    """Logistic regression of Y on (A, W1): design columns A, W1, W2."""

    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X, dtype=float)
        self.m_ = LogisticRegression(C=1e6, max_iter=1000).fit(X[:, :2], y)
        self.classes_ = self.m_.classes_
        return self

    def predict_proba(self, X):
        return self.m_.predict_proba(np.asarray(X, dtype=float)[:, :2])


TRUTH = {name: C.truth(iv) for name, iv in C.INTERVALS.items()}


def one(seed, n=2000):
    frame = LW.alarm_sample(n, seed)
    a = frame["A"].to_numpy(); y = frame["Y"].to_numpy()
    edges = bin_edges(a, default_density_bins(n))
    row = dict(seed=seed, n=n)
    for name, iv in C.INTERVALS.items():
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = TMLE(msm=MSM.linear(doses=iv), outcome_learner=LogitAW1(),
                     treatment_learner=LW.OracleHazard(edges=edges), cross_fit=True,
                     n_folds=5, random_state=seed, max_iter=100, tol=1e-12).fit(
                frame, outcome="Y", treatment="A", treatment_kind="continuous",
                covariates=["W1", "W2"]).single()
        terms = ("msm[(intercept)]", "msm[a]")
        beta = [r[t].psi for t in terms]
        se_init = [r[t].std_error for t in terms]
        # the Y - Q* SE from the same fit, by the curve
        se_star = [float(np.std(ic, ddof=1) / np.sqrt(n)) for ic in STAR["star"]]
        se_init_ic = [float(np.std(ic, ddof=1) / np.sqrt(n)) for ic in STAR["init"]]
        msm = r.nuisance.msm
        k = msm.coarse
        nodes = np.asarray(msm.dose_values[:k]); mass = np.asarray(msm.coarse_weights[0])
        q = r.nuisance.outcome
        q_obs = q.observed
        q_nodes = np.column_stack([q.arms[c] for c in msm.arms[:k]])
        d = r.nuisance.density
        g_obs = d.density_at(a)
        g_nodes = np.column_stack([d.density_at(np.full(n, x)) for x in nodes])
        ref = C.estimators(y, a, q_obs, q_nodes, g_obs, g_nodes, nodes, mass, iv)["wtd"]
        row[name] = dict(beta=beta, se_init=se_init, se_init_ic=se_init_ic, se_star=se_star,
                         ref_beta=ref[0].tolist(), ref_se_star=ref[1].tolist(),
                         edges_match=bool(np.array_equal(d.edges, edges)))
    return row


if __name__ == "__main__":
    start, count, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    with open(path, "a") as fh:
        for i in range(start, start + count):
            fh.write(json.dumps(one(700_000 + i)) + "\n"); fh.flush()
