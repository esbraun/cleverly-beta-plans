"""X178 probe 5: CoverageStudy summaries against a hand computation, failures and checkpoints.

(a) coverage, bias, SE ratio, MC SD, rejection rate recomputed from the records (exact);
(b) a learner that raises LinAlgError on some draws: the failure note's denominator;
(c) DirectoryCheckpoint: resume, and what it does with a file a different study wrote.
"""
import pickle, tempfile, warnings, os
warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import nonlinear_dgp
from cleverly.estimators import TMLE
from cleverly.validation import CoverageStudy, DirectoryCheckpoint

class Flaky(LinearRegression):
    """Raises LinAlgError on draws whose first outcome is positive (about half)."""
    def fit(self, X, y, sample_weight=None):
        if np.asarray(y)[0] > 0.5:
            raise np.linalg.LinAlgError("planted failure")
        return super().fit(X, y, sample_weight=sample_weight)

def est(learner=LinearRegression):
    return lambda: TMLE(outcome_learner=learner(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False)

res = CoverageStudy(dgp=nonlinear_dgp(), estimator=est(), n=300, n_replicates=40, estimands=("ate",), seed=0).run()
s = res["ate"]; recs = [r for r in res.replications if r.estimand == "ate"]
est_ = np.array([r.estimate for r in recs]); lo = np.array([r.lower for r in recs]); hi = np.array([r.upper for r in recs]); se = np.array([r.std_error for r in recs]); tr = np.array([r.truth for r in recs])
hand = {"coverage": np.mean((lo <= tr) & (tr <= hi)), "bias": est_.mean() - tr.mean(), "mc_sd": est_.std(ddof=1),
        "se_ratio": se.mean() / est_.std(ddof=1), "rmse": np.sqrt(np.mean((est_ - tr) ** 2)), "root_n_bias": np.sqrt(300) * (est_.mean() - tr.mean())}
lib = {"coverage": s.coverage, "bias": s.bias, "mc_sd": s.monte_carlo_se, "se_ratio": s.se_ratio, "rmse": s.rmse, "root_n_bias": s.root_n_bias}
print("(a)", {k: (round(hand[k], 12), round(lib[k], 12), bool(np.isclose(hand[k], lib[k], rtol=1e-12, atol=0))) for k in hand})
# interval centred on estimate +- z se?
z = (hi - est_) / se; print("    interval half-width / se:", np.unique(np.round(z, 6)))

flaky = CoverageStudy(dgp=nonlinear_dgp(), estimator=est(Flaky), n=300, n_replicates=20, estimands=("ate",), seed=0).run()
print("(b) declared 20, failed", flaky.n_failed, "n_replicates", flaky.n_replicates)
print("   ", [l for l in str(flaky.summary()).splitlines() if "of" in l and ("raised" in l or "failed" in l)])

with tempfile.TemporaryDirectory() as d:
    cp = DirectoryCheckpoint(d)
    a = CoverageStudy(dgp=nonlinear_dgp(), estimator=est(), n=300, n_replicates=5, estimands=("ate",), seed=0, checkpoint=cp).run()
    b = CoverageStudy(dgp=nonlinear_dgp(), estimator=est(), n=300, n_replicates=5, estimands=("ate",), seed=0, checkpoint=cp).run()
    print("(c) resume identical:", a.replications == b.replications)
    # another configuration (n=900) with the same seed reads the n=300 results (documented)
    c = CoverageStudy(dgp=nonlinear_dgp(), estimator=est(), n=900, n_replicates=5, estimands=("ate",), seed=0, checkpoint=cp).run()
    print("    n=900 study reads n=300 files:", c.replications == a.replications, "reported n:", c.n)
    # a file whose payload is a stranger object loads without any check
    with open(os.path.join(d, "replication-000000000.pkl"), "wb") as h:
        pickle.dump({"not": "a replication"}, h)
    try:
        CoverageStudy(dgp=nonlinear_dgp(), estimator=est(), n=300, n_replicates=5, estimands=("ate",), seed=0, checkpoint=cp).run()
        print("    stranger payload: ran")
    except Exception as e:
        print("    stranger payload:", type(e).__name__, str(e)[:160])
    import cleverly; print("    version recorded in file?", b"cleverly" in open(os.path.join(d, "replication-000000001.pkl"), "rb").read() and cleverly.__version__.encode() in open(os.path.join(d, "replication-000000001.pkl"), "rb").read())
