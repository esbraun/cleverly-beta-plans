"""A3 rev 2 checks: U_n from draw-averaged refit nuisances; stress arm; leak; P-ok2; P-ok on binary.

Usage: python rev2.py LAW PIPELINE SEEDS R MODE OUT   (MODE: sel | nopair | insample_hgb)
"""
import os
import sys, json, time, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, os.environ.get("CLEVERLY_TMLE", "/home/user/cleverly-tmle"))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from scipy import stats
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import log_loss
import pilot2
import ext
from ext import L, COLS, reference, unit_means, draw_y
from cleverly.validation._readings import band_readings, EquivalenceBands

BOUND = 5 / (np.sqrt(1000) * np.log(1000))
CLIP = (BOUND, 1 - BOUND)
pilot2.CLIP = CLIP


def _p_ok2(binary, n, seed):
    outcome, _ = L._p_ok(binary, n, seed)
    g = HistGradientBoostingClassifier(max_depth=2, max_iter=100, learning_rate=0.1,
                                       min_samples_leaf=40, early_stopping=False, random_state=seed)
    return outcome, g


L.PIPELINES["P-ok2"] = L.Pipeline("P-ok2", _p_ok2, cross_fit=True)


def propensity(real, s, mode):
    X = real[COLS].to_numpy(float); A = real["A"].to_numpy(int)
    if mode == "insample_hgb":
        p = HistGradientBoostingClassifier(early_stopping=True, random_state=s).fit(X, A).predict_proba(X)[:, 1]
        return np.clip(p, *CLIP), "hgb-insample", {}
    if mode == "nopair":
        lib = ("main", "spline", "hgb")
        folds = list(StratifiedKFold(10, shuffle=True, random_state=s).split(X, A))
        out = {}
        for kind in lib:
            p = np.empty(len(A))
            for tr, te in folds:
                p[te] = pilot2.make(kind, s).fit(X[tr], A[tr]).predict_proba(X[te])[:, 1]
            out[kind] = (np.clip(p, *CLIP), log_loss(A, np.clip(p, 1e-6, 1 - 1e-6)))
        best = min(lib, key=lambda k: out[k][1])
        return out[best][0], best, {k: round(v[1], 4) for k, v in out.items()}
    props, best = pilot2.crossfit(real, s)
    return props["selected"][0], best, {k: round(v[1], 4) for k, v in props.items() if k != "selected"}


def place(lo, hi, band):
    if band[0] <= lo and hi <= band[1]:
        return "in"
    if lo > band[1] or hi < band[0]:
        return "OUT"
    return "?"


def main(law, pipeline, seeds, R, mode, out):
    binary = law == "L2"
    bands = EquivalenceBands()
    with open(out, "a") as fh:
        for s in seeds:
            real = L.draw_law(law, 1000, s, slope=0.5)
            e, best, losses = propensity(real, s, mode)
            p0, p1 = reference(real, e, s, binary)
            m = unit_means(real, p0, p1, binary)
            taub = m[:, 1] - m[:, 0]; psi_n = float(taub.mean()); n = len(e)
            rng = np.random.default_rng([s, 91, 1 if binary else 0])
            G = np.zeros(n); Q1 = np.zeros(n); Q0 = np.zeros(n); PL = []
            psi = []; se = []; t0 = time.time()
            for r in range(R):
                while True:
                    a = (rng.random(n) < e).astype(float)
                    if 0 < a.sum() < n:
                        break
                f = real.copy(); f["A"] = a; f["Y"] = draw_y(real, p0, p1, binary, a, rng)
                res = L.fit(law, pipeline, f, int(s * 10000 + r))
                est = res["ate"]; psi.append(float(est.psi)); se.append(float(est.std_error))
                nu = res.nuisance; sc = nu.scaler
                q1 = sc.lower + sc.range * np.asarray(nu.outcome.arms[1.0])
                q0 = sc.lower + sc.range * np.asarray(nu.outcome.arms[0.0])
                g = np.clip(nu.propensity.arm(1.0), *CLIP)
                G += g; Q1 += q1; Q0 += q0; PL.append(float(np.mean(q1 - q0)))
            G /= R; Q1 /= R; Q0 /= R
            b = (e - G) * ((m[:, 1] - Q1) / G + (m[:, 0] - Q0) / (1 - G))
            U = float(np.sum((taub - psi_n + b - b.mean()) ** 2) / n ** 2)
            delta = float(np.sum((taub - psi_n) ** 2) / n ** 2)
            psi = np.array(psi); se = np.array(se); sd = float(psi.std(ddof=1))
            b0, r0, c0 = band_readings(psi, se, psi_n, bands)
            bU, _, _ = band_readings(psi, se, psi_n, bands, truth_variance=U)
            # SE ratio against sqrt(s^2 + U): rescale the plain ratio and its interval
            k = sd / np.sqrt(sd ** 2 + U)
            rU = (r0.estimate * k, r0.lower * k, r0.upper * k)
            z = np.random.default_rng([s, 92]).standard_normal(R)
            hits = int(np.sum(np.abs(psi - psi_n - np.sqrt(U) * z) <= 1.959964 * se))
            clo = 0.0 if hits == 0 else stats.beta.ppf(0.025, hits, R - hits + 1)
            chi = 1.0 if hits == R else stats.beta.ppf(0.975, hits + 1, R - hits)
            rec = dict(law=law, pipeline=pipeline, mode=mode, sample=s, best=best, losses=losses, R=R,
                       psi_n=psi_n, sd=sd, U_over_s2=U / sd ** 2, delta_over_s2=delta / sd ** 2,
                       mean_b_sd=float(b.mean()) / sd,
                       rmse_g_e=float(np.sqrt(np.mean((G - e) ** 2))),
                       recovery=float(1 - np.mean((G - e) ** 2) / np.var(e)),
                       plugin_bias_sd=(float(np.mean(PL)) - psi_n) / sd,
                       plain=dict(bias=[b0.estimate, b0.lower, b0.upper], ratio=[r0.estimate, r0.lower, r0.upper],
                                  cov=[c0.estimate, c0.lower, c0.upper]),
                       U=dict(bias=[bU.estimate, bU.lower, bU.upper], ratio=list(rU), cov=[hits / R, clo, chi]),
                       secs=time.time() - t0, psi=psi.tolist(), se=se.tolist())
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            pu = rec["U"]
            print(law, pipeline, mode, s, best, "U/s2 %.3f meanb %.2f rec %.2f plug %.2f" % (rec["U_over_s2"], rec["mean_b_sd"], rec["recovery"], rec["plugin_bias_sd"]),
                  "| plain bias %.2f [%.2f,%.2f] %s" % (*rec["plain"]["bias"], place(*rec["plain"]["bias"][1:], (-.2, .2))),
                  "| U bias [%.2f,%.2f] %s ratio %.3f [%.2f,%.2f] %s cov %.3f [%.3f,%.3f] %s" % (
                      pu["bias"][1], pu["bias"][2], place(*pu["bias"][1:], (-.2, .2)),
                      *pu["ratio"], place(*pu["ratio"][1:], (.85, 1.15)),
                      *pu["cov"], place(*pu["cov"][1:], (.88, .99))),
                  "%.0fs" % rec["secs"], flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], int(sys.argv[4]), sys.argv[5], sys.argv[6])
