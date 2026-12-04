"""Real-refit confirmation of the plan's construction (rev A3-2 readings: U_n from draw-averaged refit
nuisances) at any n. Selected e = cross-fitted pairwise logistic (selected in 20 of 20 rev2 samples).
Usage: python refit.py PIPELINE N SEEDS R IMP OUT    (IMP: plan | null)"""
import os
import sys, json, time, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from engine import *
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.linear_model import LinearRegression
from cleverly.validation._readings import band_readings, EquivalenceBands


def _p_qg(binary, n, seed):
    final = LogisticRegression(C=100.0, max_iter=5000) if binary else LinearRegression()
    return make_pipeline(FunctionTransformer(L._l1_basis), final), LogisticRegression(max_iter=2000)


L.PIPELINES = dict(L.PIPELINES)
L.PIPELINES["P-qg"] = L.Pipeline("P-qg", _p_qg, cross_fit=True)


def _p_ok2(binary, n, seed):
    outcome, _ = L._p_ok(binary, n, seed)
    g = HistGradientBoostingClassifier(max_depth=2, max_iter=100, learning_rate=0.1,
                                       min_samples_leaf=40, early_stopping=False, random_state=seed)
    return outcome, g


L.PIPELINES["P-ok2"] = L.Pipeline("P-ok2", _p_ok2, cross_fit=True)


def draw_y(A, Y, p0, p1, a_new, rng, imp):
    if imp == "null":
        return Y.copy()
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


def main(pipeline, n, seeds, R, imp, out, slope=0.5):
    lo = bound(n); bands = EquivalenceBands()
    with open(out, "a") as fh:
        for s in seeds:
            real = L.draw_law("L2", n, s, slope=slope)
            X = real[COLS].to_numpy(float); A = real["A"].to_numpy(float); Y = real["Y"].to_numpy(float)
            e = np.clip(crossfit_e(X, A.astype(int), s), lo, 1 - lo)
            q, p0, p1 = reference_fits(X, A.astype(int), Y, e, s)
            m = unit_means(imp, A, Y, ref=(p0, p1))
            taub = m[:, 1] - m[:, 0]; psi_n = float(taub.mean())
            rng = np.random.default_rng([s, 91, n])
            G = np.zeros(n); Q1 = np.zeros(n); Q0 = np.zeros(n); psi = []; se = []; t0 = time.time()
            for r in range(R):
                while True:
                    a = (rng.random(n) < e).astype(float)
                    if 0 < a.sum() < n:
                        break
                f = real.copy(); f["A"] = a; f["Y"] = draw_y(A, Y, p0, p1, a, rng, imp)
                res = L.fit("L2", pipeline, f, int(s * 10000 + r))
                est = res["ate"]; psi.append(float(est.psi)); se.append(float(est.std_error))
                nu = res.nuisance; sc = nu.scaler
                Q1 += sc.lower + sc.range * np.asarray(nu.outcome.arms[1.0])
                Q0 += sc.lower + sc.range * np.asarray(nu.outcome.arms[0.0])
                G += np.clip(nu.propensity.arm(1.0), lo, 1 - lo)
            G /= R; Q1 /= R; Q0 /= R
            b = (e - G) * ((m[:, 1] - Q1) / G + (m[:, 0] - Q0) / (1 - G))
            U = float(np.sum((taub - psi_n + b - b.mean()) ** 2) / n ** 2)
            psi = np.array(psi); se = np.array(se); sd = float(psi.std(ddof=1))
            b0, r0, c0 = band_readings(psi, se, psi_n, bands)
            bU, _, _ = band_readings(psi, se, psi_n, bands, truth_variance=U)
            rec = dict(pipeline=pipeline, n=n, seed=s, R=R, imp=imp, psi_n=psi_n, sd=sd, U_over_s2=U / sd ** 2,
                       plain=[b0.estimate, b0.lower, b0.upper], withU=[bU.estimate, bU.lower, bU.upper],
                       ratio=[r0.estimate, r0.lower, r0.upper], cov=[c0.estimate, c0.lower, c0.upper],
                       mean_b_sd=float(b.mean()) / sd, secs=time.time() - t0)
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            print(pipeline, n, s, "bias %.2f plain [%.2f,%.2f] U [%.2f,%.2f] sqrtU/s %.3f  %.0fs" % (
                b0.estimate, b0.lower, b0.upper, bU.lower, bU.upper, np.sqrt(U) / sd, rec["secs"]), flush=True)


if __name__ == "__main__":
    a, bb = sys.argv[3].split("-")
    main(sys.argv[1], int(sys.argv[2]), range(int(a), int(bb) + 1), int(sys.argv[4]), sys.argv[5], sys.argv[6])
