"""Variance-learner screen for the change-of-measure diagonal on law P tau5 (LTMLE, exact ratio, committed draws).
Truth for the diagonal: n Var(error) over the 1,000 committed draws, 2.07."""
import sys, warnings, numpy as np, pandas as pd
from multiprocessing import Pool
warnings.simplefilter("ignore")
from sklearn.ensemble import HistGradientBoostingRegressor
import comvar
from tests.studies import canonical_mtp_pricing as P, mtp_pricing_common as C
def hgbf(depth, iters, leaf, lr):
    return lambda loss: HistGradientBoostingRegressor(loss=loss, max_depth=depth, learning_rate=lr, max_iter=iters,
        min_samples_leaf=leaf, l2_regularization=1.0, early_stopping=False, random_state=0)
CFG = {"d3i60l50": hgbf(3, 60, 50, 0.1), "d5i200l20": hgbf(5, 200, 20, 0.1), "d8i400l10": hgbf(8, 400, 10, 0.1),
       "d6i300l20lr05": hgbf(6, 300, 20, 0.05)}
def gapped(frame, X, Xd):
    """Append the gaps A_s - centre(L_s), s <= t, the summaries the law reads."""
    out, outd = [], []
    for t in range(5):
        g = [frame[f"A{s}"].to_numpy() - C.centre(frame[f"L{s}"].to_numpy()) for s in range(1, t + 2)]
        gd = X[t][:, 0] * 0 + Xd[t][:, 0] - C.centre(frame[f"L{t+1}"].to_numpy())
        out.append(np.column_stack([X[t]] + g)); outd.append(np.column_stack([Xd[t]] + g[:-1] + [gd]))
    return out, outd
def job(r):
    frame, truth = P.draw_scenario("pricing_ltmle_tau5", 5000, r)
    res = P.fit(frame, 5, ("natural_prices", "price_down"), estimator="ltmle", alpha=P.PRIMARY_ALPHA)
    fd = res.fits["price_down"]
    X, Xd, mean, l = comvar.pricing_designs(frame)
    rd = [C.ratio("price_down", Xd[t][:, 0], mean[t], l[t]) for t in range(5)]
    ed, bd = comvar.pieces(fd)
    row = dict(rep=r, emp=float(np.mean(fd.influence_curve_scaled**2)), err=float(fd.psi_scaled - truth["ey_regimen[price_down]"]))
    q5 = fd.steps[4].initial; q5s = fd.steps[4].targeted
    for name in ("d3i60l50", "d5i200l20"):
        comvar.hgb = CFG[name]
        tg = [x**2 for x in ed]; tg[4] = q5 * (1 - q5)
        row["q1qinit_" + name] = comvar.recursion(X, Xd, tg, rd, 2)
    comvar.hgb = CFG["d5i200l20"]
    tg = [x**2 for x in ed]; tg[4] = q5s * (1 - q5s)
    row["q1qtarg_d5"] = comvar.recursion(X, Xd, tg, rd, 2)
    # empirical diagonal with the last node's squared residual replaced by Q5(1 - Q5): no regression at all
    om = [st.clever for st in fd.steps]
    row["emp_q1qinit"] = float(np.mean(sum((o * x)**2 for o, x in zip(om[:4], ed[:4])) + om[4]**2 * q5 * (1 - q5)))
    return row
if __name__ == "__main__":
    R = int(sys.argv[1]); w = int(sys.argv[2])
    with Pool(w) as p: rows = p.map(job, range(R))
    d = pd.DataFrame(rows); d.to_parquet(sys.argv[3])
    cols = [c for c in d.columns if c not in ("rep", "err")]
    print(pd.DataFrame({"mean": d[cols].mean(), "sd": d[cols].std(), "corr_err": [np.corrcoef(d[c], d.err)[0, 1] for c in cols]}).round(3))
