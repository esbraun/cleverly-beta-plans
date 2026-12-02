"""A3 review: the plan's own design (imputed other arm, selected cross-fitted e), P-mis and P-qg.

Usage: python ext.py LAW PIPELINE SEEDS R OUT
L1: Y~(a) = Y + (a - A) tau_hat, tau_hat a cross-fitted AIPW with e and HGB per arm.
L2: the plan's binary thinning / flip-up imputation with (P0_hat, P1_hat) from the same AIPW.
Also writes, per sample, the population-limit decomposition of P-qg's remainder (see limit()).
"""
import os
import sys, json, time, warnings
sys.path.insert(0, os.environ.get("CLEVERLY_TMLE", "/home/user/cleverly-tmle"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.special import expit
from sklearn.model_selection import StratifiedKFold
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from pilot2 import crossfit, COLS
from tests.studies import _learner_assessment_laws as L
from cleverly.validation._readings import band_readings, EquivalenceBands

warnings.simplefilter("ignore")
SLOPE = 0.5


def _p_qg(binary, n, seed):
    final = LogisticRegression(C=100.0, max_iter=5000) if binary else LinearRegression()
    return make_pipeline(FunctionTransformer(L._l1_basis), final), LogisticRegression(max_iter=2000)


L.PIPELINES = dict(L.PIPELINES)
L.PIPELINES["P-qg"] = L.Pipeline("P-qg", _p_qg, cross_fit=True)


def reference(real, e, seed, binary, K=10):
    X = real[COLS].to_numpy(float); A = real["A"].to_numpy(int); Y = real["Y"].to_numpy(float)
    q = np.empty((len(A), 2))
    for tr, te in StratifiedKFold(K, shuffle=True, random_state=seed + 1).split(X, A):
        for a in (0, 1):
            idx = tr[A[tr] == a]
            if binary:
                m = HistGradientBoostingClassifier(random_state=seed).fit(X[idx], Y[idx].astype(int))
                q[te, a] = m.predict_proba(X[te])[:, 1]
            else:
                m = HistGradientBoostingRegressor(random_state=seed).fit(X[idx], Y[idx])
                q[te, a] = m.predict(X[te])
    p1 = float(np.mean(q[:, 1] + A * (Y - q[:, 1]) / e))
    p0 = float(np.mean(q[:, 0] + (1 - A) * (Y - q[:, 0]) / (1 - e)))
    return p0, p1


def unit_means(real, p0, p1, binary):
    A = real["A"].to_numpy(float); Y = real["Y"].to_numpy(float)
    if not binary:
        tau = p1 - p0
        return np.column_stack([Y - A * tau, Y + (1 - A) * tau])
    m = np.empty((len(A), 2))
    if p1 >= p0:
        ratio, up = p0 / p1, (p1 - p0) / (1 - p0)
        m[:, 1] = np.where(A == 1, Y, Y + (1 - Y) * up)
        m[:, 0] = np.where(A == 1, Y * ratio, Y)
    else:
        ratio, up = p1 / p0, (p0 - p1) / (1 - p1)
        m[:, 0] = np.where(A == 0, Y, Y + (1 - Y) * up)
        m[:, 1] = np.where(A == 0, Y * ratio, Y)
    return m


def draw_y(real, p0, p1, binary, a_new, rng):
    A = real["A"].to_numpy(float); Y = real["Y"].to_numpy(float)
    if not binary:
        return Y + (a_new - A) * (p1 - p0)
    u = rng.random(len(A))
    if p1 >= p0:
        ratio, up = p0 / p1, (p1 - p0) / (1 - p0)
        y1 = np.where(A == 1, Y, np.maximum(Y, (u < up).astype(float)))
        y0 = np.where(A == 1, Y * (u < ratio), Y)
    else:
        ratio, up = p1 / p0, (p0 - p1) / (1 - p1)
        y0 = np.where(A == 0, Y, np.maximum(Y, (u < up).astype(float)))
        y1 = np.where(A == 0, Y * (u < ratio), Y)
    return np.where(a_new == 1, y1, y0)


def limit(real, e, m, binary, g_bound):
    """Population-limit remainder of P-qg on this sample's reassignment law.

    g_lim: main-terms logistic fitted to A~ ~ Bern(e) (expected-likelihood fit); Q_lim: the L1
    basis fitted to m_{a i} with arm weights e and 1 - e. Returns mean b, and the split of b
    into the part from the smooth surface M_a(W) (L1/L2 truth known) and the frozen part.
    """
    X = real[COLS].to_numpy(float); A = real["A"].to_numpy(float); n = len(A)
    XX = np.vstack([X, X]); yy = np.r_[np.ones(n), np.zeros(n)]; ww = np.r_[e, 1 - e]
    g = LogisticRegression(max_iter=5000, C=1e6).fit(XX, yy, sample_weight=ww).predict_proba(X)[:, 1]
    g = np.clip(g, g_bound, 1 - g_bound)
    D = np.vstack([np.column_stack([np.ones(n), X]), np.column_stack([np.zeros(n), X])])
    B = L._l1_basis(D)
    w_arm = np.r_[e, 1 - e]; target = np.r_[m[:, 1], m[:, 0]]
    if binary:
        Bt = np.vstack([B, B]); yt = np.r_[np.ones(2 * n), np.zeros(2 * n)]
        wt = np.r_[w_arm * target, w_arm * (1 - target)]
        mdl = LogisticRegression(C=100.0, max_iter=5000).fit(Bt, yt, sample_weight=wt)
        Q = mdl.predict_proba(B)[:, 1]
    else:
        Q = LinearRegression().fit(B, target, sample_weight=w_arm).predict(B)
    Q1, Q0 = Q[:n], Q[n:]
    w = X[:, :4]; bb = X[:, 4:]
    g0 = L.propensity(w, bb)
    mu1 = L.outcome_mean("L2" if binary else "L1", 1.0, w, bb, slope=SLOPE)
    mu0 = L.outcome_mean("L2" if binary else "L1", 0.0, w, bb, slope=SLOPE)
    # The smooth surface of the reassignment law, E[Y~(a) | W] over the real (A, Y) given W.
    p0, p1 = REF
    if not binary:
        tau = p1 - p0
        M1 = mu1 + (g0 - 1) * (mu1 - mu0 - tau)
        M0 = mu0 + g0 * (mu1 - mu0 - tau)
    elif p1 >= p0:
        ratio, up = p0 / p1, (p1 - p0) / (1 - p0)
        M1 = g0 * mu1 + (1 - g0) * (mu0 + (1 - mu0) * up)
        M0 = g0 * mu1 * ratio + (1 - g0) * mu0
    else:
        ratio, up = p1 / p0, (p0 - p1) / (1 - p1)
        M0 = (1 - g0) * mu0 + g0 * (mu1 + (1 - mu1) * up)
        M1 = (1 - g0) * mu0 * ratio + g0 * mu1
    k = (e - g)
    b = k * ((m[:, 1] - Q1) / g + (m[:, 0] - Q0) / (1 - g))
    b_surface = k * ((M1 - Q1) / g + (M0 - Q0) / (1 - g))
    b_heter = k * (((M1 - mu1) / g) + ((M0 - mu0) / (1 - g)))  # the imputation residue's share
    return dict(mean_b=float(b.mean()), mean_b_surface=float(b_surface.mean()),
                mean_b_residue=float(b_heter.mean()), frozen=float((b - b_surface).mean()),
                frozen_scale=float(b.std() / np.sqrt(n)), rmse_e_glim=float(np.sqrt(np.mean(k ** 2))))


REF = None


def main(law, pipeline, seeds, R, out):
    global REF
    binary = law == "L2"
    bands = EquivalenceBands()
    with open(out, "a") as fh:
        for s in seeds:
            real = L.draw_law(law, 1000, s, slope=SLOPE)
            props, best = crossfit(real, s)
            e = props["selected"][0]
            p0, p1 = reference(real, e, s, binary)
            REF = (p0, p1)
            m = unit_means(real, p0, p1, binary)
            taubar = m[:, 1] - m[:, 0]
            psi_n = float(taubar.mean())
            delta_n = float(np.sum((taubar - psi_n) ** 2) / len(taubar) ** 2)
            lim = limit(real, e, m, binary, 0.023) if pipeline == "P-qg" else {}
            rng = np.random.default_rng([s, 77, 1 if binary else 0])
            t0 = time.time(); psi = []; se = []
            for r in range(R):
                while True:
                    a = (rng.random(len(e)) < e).astype(float)
                    if 0 < a.sum() < len(a):
                        break
                f = real.copy(); f["A"] = a; f["Y"] = draw_y(real, p0, p1, binary, a, rng)
                res = L.fit(law, pipeline, f, int(s * 10000 + r))["ate"]
                psi.append(float(res.psi)); se.append(float(res.std_error))
            psi = np.array(psi); se = np.array(se)
            b, ratio, cov = band_readings(psi, se, psi_n, bands)
            sd = float(psi.std(ddof=1))
            rec = dict(law=law, pipeline=pipeline, sample=s, best=best, R=R, p0=p0, p1=p1, psi_n=psi_n,
                       delta_ratio=delta_n / sd ** 2, sd=sd, secs=time.time() - t0,
                       bias=[b.estimate, b.lower, b.upper], ratio=[ratio.estimate, ratio.lower, ratio.upper],
                       coverage=[cov.estimate, cov.lower, cov.upper],
                       lim={k: v / sd if k not in ("rmse_e_glim",) else v for k, v in lim.items()},
                       psi=psi.tolist(), se=se.tolist())
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            print(law, pipeline, s, best, round(psi_n, 4), [round(x, 3) for x in rec["bias"]],
                  [round(x, 3) for x in rec["ratio"]], [round(x, 3) for x in rec["coverage"]],
                  {k: round(v, 3) for k, v in rec["lim"].items()}, round(rec["secs"], 1), flush=True)


if __name__ == "__main__":
    law, pipeline = sys.argv[1], sys.argv[2]
    seeds = [int(x) for x in sys.argv[3].split(",")]
    main(law, pipeline, seeds, int(sys.argv[4]), sys.argv[5])
