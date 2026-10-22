import sys, time, numpy as np, pandas as pd, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import canonical_drtmle as cd
from sklearn.linear_model import LinearRegression
from tests.studies.canonical_drtmle import ColumnLogistic, FixedFoldDRTMLE

from sklearn.base import BaseEstimator, ClassifierMixin
from scipy.special import expit

class FixedOutcome(BaseEstimator, ClassifierMixin):
    """Data-independent wrong outcome model: expit(0.2 A - W1), no W1*W2 term."""
    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0]); return self
    def predict_proba(self, X):
        X = np.asarray(X, dtype=float); p = expit(0.2 * X[:, 0] - X[:, 1])
        return np.column_stack([1 - p, p])

class OracleMechanism(BaseEstimator, ClassifierMixin):
    """The law's own mechanism expit(-W1 + 2 W1 W2), data-independent."""
    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0]); return self
    def predict_proba(self, X):
        X = np.asarray(X, dtype=float); p = expit(-X[:, 0] + 2.0 * X[:, 2])
        return np.column_stack([1 - p, p])

def fit(frame, scenario, mode):
    if scenario == "c2only":
        o, t = FixedOutcome(), OracleMechanism()
    else:
        o, t = cd._learners(scenario)
    cf = mode != "insample"
    kw = dict(outcome_learner=o, treatment_learner=t, reduced_outcome_learner=LinearRegression(),
        reduced_treatment_learner=ColumnLogistic(), cross_fit=cf, estimands=cd.ESTIMANDS,
        g_bounds=cd.G_BOUNDS, max_outer=cd.MAX_OUTER, tol=1e-10, random_state=0,
        guard=("Q","g"), reduction="univariate", update_order="drtmle")
    if cf:
        est = FixedFoldDRTMLE(frame["fold"].to_numpy(dtype=np.int64), n_folds=cd.N_FOLDS,
            stratify_folds=cd.STRATIFY_FOLDS, reduced_crossfit=mode, **kw)
    else:
        from cleverly.estimators.drtmle import DRTMLE
        est = DRTMLE(**kw)
    r = est.fit(frame, outcome="Y", treatment="A", covariates=["W1","W2","W12"]).single()
    return r

scenario, n, start, stop, mode, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
rows=[]
for rep in range(start, stop):
    frame, tr = cd.draw_scenario("treatment_correct" if scenario == "c2only" else scenario, n, rep)
    t0=time.time()
    try:
        r = fit(frame, scenario, mode)
        for e in cd.ESTIMANDS:
            x=r.estimates[e]; rows.append(dict(rep=rep, est=e, psi=float(x.psi), se=float(x.std_error), truth=tr[e], sec=time.time()-t0))
    except Exception as ex:
        rows.append(dict(rep=rep, est="error", psi=np.nan, truth=np.nan, sec=time.time()-t0, err=repr(ex)[:200]))
pd.DataFrame(rows).to_csv(out, index=False)
