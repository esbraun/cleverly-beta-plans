"""Refit the calibration pilot's own draws (same sample and fit seeds) under learner arms.

python arms.py OUT LAWS R START N jobs
"""
import sys, json, time, warnings
import numpy as np
from multiprocessing import Pool
from scipy.special import expit, logit
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import PolynomialFeatures
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
from tests.studies import mediation_static_pilot as pilot
from cleverly.estimators.mediation import MediationTMLE


class TrueLogit(ClassifierMixin, BaseEstimator):
    """A correctly specified two-parameter logistic GLM: intercept and the true logit."""
    def __init__(self, name="S", role="h"):
        self.name = name; self.role = role
    def _f(self, X):
        p = np.clip(law.Oracle(self.name, self.role).probability(X), 1e-12, 1 - 1e-12)
        return logit(p)[:, None]
    def fit(self, X, y, sample_weight=None):
        self.m_ = LogisticRegression(penalty=None, max_iter=1000, tol=1e-10).fit(self._f(X), np.asarray(y).astype(int), sample_weight=sample_weight)
        self.classes_ = self.m_.classes_; return self
    def predict_proba(self, X): return self.m_.predict_proba(self._f(X))
    def predict(self, X): return self.m_.predict(self._f(X))


class FlexPseudo(RegressorMixin, BaseEstimator):
    """Per-arm spline least squares with every pairwise product of the W spline bases."""
    def fit(self, X, y, sample_weight=None):
        x = np.asarray(X, float); t = np.asarray(y, float)
        w = np.ones(len(t)) if sample_weight is None else np.asarray(sample_weight)
        self.arms_ = {}
        for arm in np.unique(x[:, 0]):
            rows = x[:, 0] == arm
            f, sp = law._spline_features(x[rows, 1:], None)
            poly = PolynomialFeatures(2, interaction_only=True, include_bias=False).fit(f)
            m = Ridge(alpha=1e-3).fit(poly.transform(f), t[rows], sample_weight=w[rows])
            self.arms_[float(arm)] = (sp, poly, m)
        return self
    def predict(self, X):
        x = np.asarray(X, float); out = np.empty(len(x))
        for arm, (sp, poly, m) in self.arms_.items():
            rows = x[:, 0] == arm
            if rows.any(): out[rows] = m.predict(poly.transform(law._spline_features(x[rows, 1:], sp)[0]))
        return out


def kwargs(m, arm):
    kw = law.learners(m, "truth")
    if arm in ("oracle", "glm", "glm_flex"):
        for role, key in (("h", "mediated_treatment_learner"), ("r", "mediated_intermediate_learner")):
            if key in kw:
                kw[key] = law.Oracle(m.name, role) if arm == "oracle" else TrueLogit(m.name, role)
    if arm in ("flex", "glm_flex"):
        kw["pseudo_learner"] = FlexPseudo()
    return kw

ARMS = ("oracle", "glm", "flex", "glm_flex")
CHOSEN = ARMS

def one(task):
    name, r, n = task
    warnings.simplefilter("ignore")
    m = law.LAWS[name]
    sample, fit = pilot.seeds(study.STREAMS["calibration_pilot"], name, "truth", r)
    if n != law.N:
        sample, fit = pilot.seeds("x5s-diag-n%d" % n, name, "truth", r)
    data = law.mediation_data(m, m.draw(n, sample))
    out = {"law": name, "replicate": r, "n": n, "arms": {}}
    arms = CHOSEN
    for arm in arms:
        t = time.process_time()
        try:
            kw = law.learners(m, "truth") if arm == "study" else kwargs(m, arm)
            est = MediationTMLE(functional="interventional" if m.has_z else "natural", n_folds=law.N_FOLDS,
                                g_bounds=law.BOUND, q_bounds=(0.0, 1.0) if m.continuous else None,
                                random_state=fit, **kw)
            res = est.fit(data)
            out["arms"][arm] = {"readings": pilot._readings(res, name, "truth"), "seconds": time.process_time() - t}
        except Exception as e:
            out["arms"][arm] = {"error": repr(e)[:200]}
    return out

if __name__ == "__main__":
    path, laws, R, start, n, jobs = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    CHOSEN = tuple(sys.argv[7].split(",")) if len(sys.argv) > 7 else ARMS
    tasks = [(name, r, n) for r in range(start, start + R) for name in laws]
    with Pool(jobs) as p, open(path, "a") as h:
        for rec in p.imap_unordered(one, tasks, chunksize=4):
            h.write(json.dumps(rec) + "\n"); h.flush()
