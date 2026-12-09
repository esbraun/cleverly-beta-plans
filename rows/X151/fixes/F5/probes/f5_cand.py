"""X151-F5 probe 2: where the propensity learner sends the sparse arm's weights, and candidate fixes.

Law: D2's mix law (100 clusters of 20, k clusters at propensity 0.9, the rest at LO; the outcome
ignores the cluster), with LO and k free; truths do not depend on the propensity (D2 truths.json).
Per replicate and treatment-learner variant: psi, the library SE (F1 lead), the treated arm's Kish
count of its IPW weights, and offline variance candidates on the same fit:
  iso  - the residual part re-weighted by the isotonic calibration of A on g_n (psi unchanged)
  hc3  - each arm row's residual inflated by 1/(1 - h_i), h_i its share of the arm's 1/g mass
Variants: lib (sklearn LogisticRegression, C=1), gu (C=inf, all covariates), gv (C=inf on v
only: the correct and parsimonious propensity), cal (CalibratedClassifierCV isotonic, cv=5).
Usage: python f5_cand.py K LO R OUT.csv variants [tag]
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, zlib, json, warnings
import numpy as np, pandas as pd
D2 = "/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2"
sys.path.insert(0, D2)
import d2, cells as C  # noqa: E402
from sklearn.base import BaseEstimator, ClassifierMixin  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.calibration import CalibratedClassifierCV  # noqa: E402
from sklearn.isotonic import IsotonicRegression  # noqa: E402

T = json.load(open(os.path.join(D2, "truths.json")))["mix30"]
EST = ("ate", "ey1", "ey0", "att")


class LastColLR(ClassifierMixin, BaseEstimator):
    """Unpenalised logistic regression on the last column (v) only."""
    def fit(self, X, y):
        self.m_ = LogisticRegression(C=np.inf, max_iter=2000).fit(np.asarray(X)[:, -1:], y)
        self.classes_ = self.m_.classes_; return self
    def predict_proba(self, X):
        return self.m_.predict_proba(np.asarray(X)[:, -1:])


def glearner(v):
    if v == "lib": return LogisticRegression(max_iter=2000)
    if v == "gu": return LogisticRegression(C=np.inf, max_iter=2000)
    if v == "gv": return LastColLR()
    if v == "cal": return CalibratedClassifierCV(LogisticRegression(max_iter=2000), method="isotonic", cv=5)
    raise ValueError(v)


def one(args):
    k, lo, rep, variants, tag = args
    C.MIX30 = (k, 0.9, lo)
    cell = [x for x in C.build_cells() if x["name"] == "iid_mix30"][0]
    rng = np.random.default_rng(np.random.SeedSequence([zlib.crc32(f"f5c:{tag}:{k}:{lo}".encode()), rep]))
    d, cov, cl, w = d2.point_draw(cell, rng)
    from cleverly.estimators import TMLE
    from cleverly.inference.cluster import influence_variance
    A = d["A"].to_numpy().astype(bool); Y = d["Y"].to_numpy(); n = len(d)
    rows = []
    for v in variants:
        q, _ = d2.learners()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = TMLE(outcome_learner=q, treatment_learner=glearner(v), random_state=rep, estimands=EST).fit(
                d, outcome="Y", treatment="A", covariates=cov, id="cl").single()
        fl = r.fluctuations["mean"].targeted.arms
        Q = {1: np.asarray(fl[1.0], float), 0: np.asarray(fl[0.0], float)}
        g1 = np.asarray(r.nuisance.propensity.values, float)[:, 1]
        lb = 5 / (np.sqrt(n) * np.log(n)); g1 = np.clip(g1, lb, 1 - lb)
        iso = np.clip(IsotonicRegression(out_of_bounds="clip").fit(g1, A.astype(float)).predict(g1), lb, 1 - lb)
        kt = (np.sum(1 / g1[A]))**2 / np.sum(1 / g1[A]**2)
        kc = (np.sum(1 / (1 - g1[~A])))**2 / np.sum(1 / (1 - g1[~A])**2)
        ht = (1 / g1) / np.sum(1 / g1[A]); hc = (1 / (1 - g1)) / np.sum(1 / (1 - g1[~A]))
        for e in EST:
            est = r[e]; psi = float(est.psi); ic = np.asarray(r.influence_curves[e], float)
            row = dict(k=k, lo=lo, rep=rep, variant=v, est=e, psi=psi, se=float(est.std_error),
                       lo_ci=float(est.ci[0]), hi_ci=float(est.ci[1]), label=str(est.support.label),
                       df=float(est.reference_df) if est.reference_df is not None else np.inf,
                       kish_t=kt, kish_c=kc, gbar_low_t=float(g1[A & (d["v"].to_numpy() < 0.5)].mean()) if (A & (d["v"].to_numpy() < 0.5)).any() else np.nan)
            if e != "att":
                P = {"ate": Q[1] - Q[0], "ey1": Q[1], "ey0": Q[0]}[e] - psi
                R = ic - P
                s = np.where(A, g1 / iso, (1 - g1) / (1 - iso))
                infl = np.where(A, 1 / (1 - ht), 1 / (1 - hc))
                row["se_iso"] = float(np.sqrt(influence_variance(P + R * s, cl)))
                row["se_hc3"] = float(np.sqrt(influence_variance(P + R * infl, cl)))
            rows.append(row)
    return rows


if __name__ == "__main__":
    from multiprocessing import Pool
    k, lo, R, out = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    variants = sys.argv[5].split(",")
    tag = sys.argv[6] if len(sys.argv) > 6 else "a"
    with Pool(int(os.environ.get("JOBS", "4"))) as p:
        rows = [x for rs in p.imap_unordered(one, [(k, lo, r, variants, tag) for r in range(R)], chunksize=4) for x in rs]
    pd.DataFrame(rows).to_csv(out, index=False)
