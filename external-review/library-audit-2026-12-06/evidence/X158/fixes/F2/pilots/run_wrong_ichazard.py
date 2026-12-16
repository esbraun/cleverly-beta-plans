"""usage: wrong.py link start R -> wrong-outcome (Q on A, W) + interval-normal hazard, n=2000, property_pilot stream."""
import sys, json, time, warnings
warnings.simplefilter("ignore")
import numpy as np
from scipy.stats import norm
sys.path.insert(0, "/tmp/claude-0/-home-user/82527caa-359b-5aaf-b864-f549ed39ef20/scratchpad/f2n")
import ichazard
import cleverly.estimators._nuisance as nm
from cleverly.estimators import TMLE
from cleverly.learners.density import bin_edges, default_density_bins
from cleverly.msm import solve_projection
from sklearn.base import BaseEstimator, RegressorMixin, ClassifierMixin
from sklearn.linear_model import LinearRegression
from tests.studies import stratified_alternating_law as law
from tests.studies import stratified_incremental_msm_properties as P
from tests.studies.canonical_stratified_incremental_msm import STUDY
from tests.studies.evidence.seeds import stream_seed


class AW(BaseEstimator, RegressorMixin, ClassifierMixin):
    cleverly_learner_family = "donsker"
    def __init__(self, link="identity"): self.link = link
    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X, float)[:, :2]
        self.model_ = (LinearRegression() if self.link == "identity" else P.logistic()).fit(X, y)
        if self.link != "identity": self.classes_ = self.model_.classes_
        return self
    def predict(self, X): return self.model_.predict(np.asarray(X, float)[:, :2])
    def predict_proba(self, X): return self.model_.predict_proba(np.asarray(X, float)[:, :2])


CAP, LOG = {}, []
_orig = nm.fit_conditional_density
def patched(*a, **k):
    out = _orig(*a, **k); CAP["d"] = out[0]; return out
nm.fit_conditional_density = patched
_hfit = ichazard.IntervalNormalHazard.fit
def logged(self, X, y, sample_weight=None):
    out = _hfit(self, X, y, sample_weight); LOG.append([self.converged_, self.n_iter_, self.gradient_]); return out
ichazard.IntervalNormalHazard.fit = logged


def projection(result, frame, stratum, term):
    msm = result.nuisance.msm
    raw = np.column_stack([result.nuisance.scaler.unscale_levels(result.nuisance.outcome.arms[a]) for a in msm.arms])
    inside = np.arange(len(frame)) if stratum is None else np.flatnonzero(frame["V"].to_numpy() == stratum)
    beta = solve_projection(msm.design[inside], msm.weights[inside], raw[inside], np.ones(inside.size), msm.link).beta
    return float(beta[term])


link, start, R = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); n = 2000
inv, slope = law._link(link)
nodes, wts = law.quadrature(nodes_per_piece=32)
phi = np.column_stack([np.ones_like(nodes), nodes])
truth = law.l2_truths(link)
for r in range(start, start + R):
    seed = stream_seed(STUDY, "property_pilot", "double_robustness", f"dose_wrong_{link}", r)
    fr = law.l2_sample(n, seed)
    edges = np.asarray(bin_edges(fr["D"].to_numpy(float), default_density_bins(n)), dtype=float)
    LOG.clear(); t0 = time.time()
    res = TMLE(msm=P.l2_msm(link), outcome_learner=AW(link), treatment_learner=ichazard.IntervalNormalHazard(edges=edges),
               cross_fit=False, simultaneous=False, max_iter=100, tol=1e-10, random_state=0,
               ).fit(fr, outcome="Yc" if link == "identity" else "Yd", treatment="D",
                     treatment_kind="continuous", covariates=["W", "V"], strata=["V"]).single()
    sec = time.time() - t0
    dens = CAP["d"]
    assert np.array_equal(np.asarray(dens.edges, float), edges)
    a, w, v = (fr[c].to_numpy(float) for c in ("D", "W", "V"))
    y = fr["Yc" if link == "identity" else "Yd"].to_numpy(float)
    qfit = AW(link).fit(np.column_stack([a, w, v]), y)
    rec = {"r": r, "sec": sec, "hfits": list(LOG)}
    for s in (None, 0, 1, 2):
        idx = np.ones(n, bool) if s is None else (v == s)
        beta = law.l2_beta(link, s)
        m = inv(phi @ beta)
        M = np.einsum("j,jp,jq,j->pq", slope(m), phi, phi, wts)
        mom = np.zeros(2)
        for wi in (0, 1, 2):
            for vi in (0, 1, 2):
                rows = np.flatnonzero(idx & (w == wi) & (v == vi))
                if rows.size == 0: continue
                gh = dens._density_on(rows[:1], nodes)[0]
                g0 = norm.pdf(nodes - law.dose_mean(wi, vi))
                X = np.column_stack([nodes, np.full_like(nodes, wi), np.full_like(nodes, vi)])
                qh = qfit.predict(X) if link == "identity" else qfit.predict_proba(X)[:, 1]
                q0 = law.l2_outcome(link, nodes, wi, vi)
                mom += rows.size / idx.sum() * (phi.T @ (wts * (1 - g0 / gh) * (qh - q0)))
        rem = np.linalg.solve(M, mom)
        sfx = "" if s is None else f"[V={s}]"
        for k, term in enumerate(("(intercept)", "a")):
            nmk = f"msm[{term}]{sfx}"
            e = res[nmk]
            rec[nmk] = {"est": float(e.psi) - truth[nmk], "se": float(e.std_error), "rem": float(rem[k]),
                        "proj": projection(res, fr, s, k) - truth[nmk]}
    print(json.dumps(rec), flush=True)
