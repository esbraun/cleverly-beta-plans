"""B1 probe: a change-of-measure sequential plug-in of Var D (E_g[r^2 X | H] = E_g[r(d(A)) X(d(A)) | H]).

For each fit, the per-node residuals e_t = Q^d_{t+1} - Q_t(A_t, H_t) and the cumulative ratios come
from the fit's own steps (checked: sum_t clever_t e_t + (Q^d_1 - psi) reproduces the influence curve).
sigma^2_d = mean((Q^d_1 - psi)^2) + mean(r_1(d A_1) S_1(d A_1, H_1)), where S_tau regresses e_tau^2 on
(A_tau, H_tau) and S_t regresses e_t^2 + r_{t+1}(d A_{t+1}) S_{t+1}(d A_{t+1}, H_{t+1}).  The contrast's
cross term runs the same recursion with power one (no ratio factor at the shifted dose).
The ratio at the shifted dose is the exact one ("exact") or the refitted classifier ("learned").
"""
import sys, warnings, time, numpy as np, pandas as pd
from multiprocessing import Pool
warnings.simplefilter("ignore")
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.base import clone
from tests.studies import canonical_mtp_pricing as P
from tests.studies import mtp_pricing_common as C
from tests.studies import canonical_mtp_boundaries as S
from tests.studies import mtp_boundaries_common as B

import os
VARLEARNER = os.environ.get("VARLEARNER", "d3")
_CFG = {"d3": dict(max_depth=3, max_iter=60, min_samples_leaf=50), "d5": dict(max_depth=5, max_iter=200, min_samples_leaf=20)}

def hgb(loss):
    return HistGradientBoostingRegressor(loss=loss, learning_rate=0.1, l2_regularization=1.0, early_stopping=False,
                                         random_state=0, **_CFG[VARLEARNER])

def recursion(X, Xd, targets, rd, power):
    """Backward ICE over nodes; returns mean of the first node's shifted term."""
    tau = len(X); carry = None
    for t in range(tau - 1, -1, -1):
        z = targets[t] if carry is None else targets[t] + carry
        if power == 2:
            m = hgb("poisson").fit(X[t], np.maximum(z, 0.0))
            pred = m.predict(Xd[t])
            carry = rd[t] * pred
        else:
            m = hgb("squared_error").fit(X[t], z)
            carry = m.predict(Xd[t])
    return float(np.mean(carry))

def pieces(rf):
    st = rf.steps
    e = [s.pseudo_outcome - s.targeted for s in st]
    om = [s.clever for s in st]
    base = rf.influence_curve_scaled - sum(o * x for o, x in zip(om, e))
    return e, base

def se_pair(fd, fn, X, Xd, rd):
    """Components of Var D_d, Var D_n and Cov(D_d, D_n): empirical, empirical diagonal, change of measure."""
    n = X[0].shape[0]
    ed, bd = pieces(fd); en, bn = pieces(fn)
    omd = [s.clever for s in fd.steps]; omn = [s.clever for s in fn.steps]
    Dd, Dn = fd.influence_curve_scaled, fn.influence_curve_scaled
    c = dict(n=n,
             vd_emp=np.mean(Dd**2), vn_emp=np.mean(Dn**2), cr_emp=np.mean(Dd * Dn),
             vd_base=np.mean(bd**2), cr_base=np.mean(bd * bn),
             vd_empdiag=float(np.mean(sum((o * x)**2 for o, x in zip(omd, ed)))),
             cr_empdiag=float(np.mean(sum(o * x * p * y for o, x, p, y in zip(omd, ed, omn, en)))),
             vd_comdiag=recursion(X, Xd, [x**2 for x in ed], rd, 2),
             cr_comdiag=recursion(X, Xd, [a * b for a, b in zip(ed, en)], rd, 1))
    var_d = c["vd_base"] + c["vd_comdiag"]
    cross = c["cr_base"] + c["cr_comdiag"]
    se_ey = np.sqrt(var_d / n)
    se_ate = np.sqrt(max(var_d + c["vn_emp"] - 2 * cross, 1e-300) / n)
    se_ate_emp = np.sqrt(max(var_d + c["vn_emp"] - 2 * c["cr_emp"], 1e-300) / n)
    return se_ey, se_ate, se_ate_emp, c

# ------------------------------------------------------------------ pricing
def pricing_designs(frame, tau=5):
    w1 = frame.W1.to_numpy()
    X, Xd, hist, mean, l_ = [], [], [], [], []
    for t in range(1, tau + 1):
        a = frame[f"A{t}"].to_numpy(); l = frame[f"L{t}"].to_numpy()
        h = np.column_stack([w1] + [frame[f"L{s}"].to_numpy() for s in range(1, t + 1)]
                            + [frame[f"A{s}"].to_numpy() for s in range(1, t)])
        gap = np.zeros(len(a)) if t == 1 else frame[f"A{t-1}"].to_numpy() - C.centre(frame[f"L{t-1}"].to_numpy())
        d = C.down_map(a, l)
        X.append(np.column_stack([a, h])); Xd.append(np.column_stack([d, h]))
        mean.append(C.price_mean(w1, l, gap)); l_.append(l)
    return X, Xd, mean, l_

def pricing_job(args):
    est, r, route = args
    frame, truth = P.draw_scenario(f"pricing_{est}_tau5", 5000, r)
    kw = {} if route == "exact" else {"treatment_learner": C.QuadraticLogistic()}
    t0 = time.time()
    res = P.fit(frame, 5, estimator=est, alpha=P.PRIMARY_ALPHA if est == "ltmle" else None, **kw)
    t1 = time.time()
    X, Xd, mean, l = pricing_designs(frame)
    fd, fn = res.fits["price_down"], res.fits["natural_prices"]
    if route == "exact":
        rd = [C.ratio("price_down", Xd[t][:, 0], mean[t], l[t]) for t in range(5)]
        check = 0.0
    else:
        rd = []; check = 0.0
        for t in range(5):
            stack = np.vstack([X[t], Xd[t]]); y = np.r_[np.zeros(len(X[t])), np.ones(len(X[t]))]
            m = C.QuadraticLogistic().fit(stack, y)
            u = m.predict_proba(Xd[t])[:, 1]; rd.append(u / (1 - u))
            u0 = m.predict_proba(X[t])[:, 1]
            check = max(check, float(np.max(np.abs(u0 / (1 - u0) - fd.node_ratio[:, t]) / np.maximum(fd.node_ratio[:, t], 1e-3))))
    se_ey, se_ate, se_ate_emp, comp = se_pair(fd, fn, X, Xd, rd)
    t2 = time.time()
    out = []
    for name, se_new, se_alt in (("ey_regimen[price_down]", se_ey, np.nan),
                                 ("ate_regimen[price_down vs natural_prices]", se_ate, se_ate_emp)):
        e = res[name]
        out.append(dict(study="pricing_tau5", est=est, route=route + "_" + VARLEARNER, rep=r, estimand=name, truth=truth[name],
                        psi=float(e.psi), se_wald=float(e.std_error), se_com=se_new, se_com_empcross=se_alt,
                        fit_s=t1 - t0, var_s=t2 - t1, ratio_check=check, **comp))
    return out

# ------------------------------------------------------------------ law B
def lawb_designs(frame):
    w1, w2, a1, l2, a2 = (frame[c].to_numpy() for c in ("W1", "W2", "A1", "L2", "A2"))
    u = B.upper(w2)
    d1, d2 = B._branches(a1, u), B._branches(a2, u)
    X = [np.column_stack([a1, w1, w2]), np.column_stack([a2, w1, w2, a1, l2])]
    Xd = [np.column_stack([d1, w1, w2]), np.column_stack([d2, w1, w2, a1, l2])]
    means = [B.mean1(w1, w2), B.mean2(w1, w2, a1, l2)]
    return X, Xd, means, u

def lawb_job(args):
    est, r, route, n, outcome = args
    frame = B.SAMPLERS["B"](n, 9_100_000 + r + (0 if est == "ltmle" else 500_000))
    pseudo = (B.UnitRangePseudo() if est == "sdr" else None) if outcome == "correct" else None
    kw = {}
    if route == "learned":
        kw = dict(ratio="classifier", treatment_learner=C.boosted(4))
    t0 = time.time()
    res = S.fit(frame, "B", (S.REFERENCE, "p4"), estimator=est, outcome=outcome, pseudo_learner=pseudo, **kw)
    t1 = time.time()
    X, Xd, means, u = lawb_designs(frame)
    fd, fn = res.fits["p4"], res.fits["natural"]
    if route == "exact":
        rd = [B.node_ratio("p4", t + 1, Xd[t][:, 0], means[t], u) for t in range(2)]
        r_obs = [B.node_ratio("p4", t + 1, X[t][:, 0], means[t], u) for t in range(2)]
        check = max(float(np.median(np.abs(r_obs[t] - fd.node_ratio[:, t]) / np.maximum(r_obs[t], 1e-3))) for t in range(2))
    else:
        rd = []; check = 0.0
        for t in range(2):
            stack = np.vstack([X[t], Xd[t]]); y = np.r_[np.zeros(n), np.ones(n)]
            m = C.boosted(4).fit(stack, y)
            uu = np.clip(m.predict_proba(Xd[t])[:, 1], 0, 1 - 1e-12); rd.append(uu / (1 - uu))
            u0 = np.clip(m.predict_proba(X[t])[:, 1], 0, 1 - 1e-12)
            check = max(check, float(np.median(np.abs(u0 / (1 - u0) - fd.node_ratio[:, t]) / np.maximum(fd.node_ratio[:, t], 1e-3))))
    se_ey, se_ate, se_ate_emp, comp = se_pair(fd, fn, X, Xd, rd)
    t2 = time.time()
    truth = {"ey_regimen[p4]": B.truth("p4", "B"), "ate_regimen[p4 vs natural]": B.contrast("p4")}
    out = []
    for name, se_new, se_alt in (("ey_regimen[p4]", se_ey, np.nan), ("ate_regimen[p4 vs natural]", se_ate, se_ate_emp)):
        e = res[name]
        out.append(dict(study=f"lawB_p4_{outcome}_n{n}", est=est, route=route + "_" + VARLEARNER, rep=r, estimand=name, truth=truth[name],
                        psi=float(e.psi), se_wald=float(e.std_error), se_com=se_new, se_com_empcross=se_alt,
                        fit_s=t1 - t0, var_s=t2 - t1, ratio_check=check, **comp))
    return out

def run(job, tasks, out, workers):
    with Pool(workers) as p:
        res = p.map(job, tasks, chunksize=2)
    pd.DataFrame([x for rs in res for x in rs]).to_parquet(out)
    print("done", out, len(res), flush=True)

if __name__ == "__main__":
    kind, route, R, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    if kind == "pricing":
        run(pricing_job, [(est, r, route) for r in range(R) for est in ("ltmle", "sdr")], out, workers)
    else:
        n = int(sys.argv[6]); outcome = sys.argv[7]
        run(lawb_job, [(est, r, route, n, outcome) for r in range(R) for est in ("ltmle", "sdr")], out, workers)
