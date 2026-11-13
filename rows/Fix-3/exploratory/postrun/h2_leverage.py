"""Post-run probe: does the saturated learner's leverage explain H2's SE shortfall?

Exploratory. Same disjoint seeds as confirm.py's ho_hurdle draws (2**40 + 3_000_000 + r).
For each draw: the study's fit (h2_fit) and, beside it, a hand-built stratum-2 curve with the
cell-mean outcome fit (TMLE's fluctuation is zero on a saturated fit with g constant in each
cell) and a logistic g on (W, V). The hand-built SE is checked against the fit's. The
leverage-adjusted curve divides each residual by sqrt(1 - 1/n_cell), the cell mean's leverage
(the HC2 form); its SE is the fit's SE times the ratio of the two hand-built SEs. A diagnostic
of the mechanism, not a proposed interval. python h2_leverage.py <out.csv> <R>
"""
import sys, os, warnings
import numpy as np, pandas as pd
sys.path.insert(0, os.getcwd())
from sklearn.linear_model import LogisticRegression
from tests.studies import small_sample_laws as L

NAMES = ("ey[1][V=2]", "ey[0][V=2]", "ate[V=2]")


def one(r):
    seed = 2**40 + 3_000_000 + r
    f = L.h2_sample(2000, seed)
    try:
        fit = L.h2_fit(f)
    except Exception as exc:  # noqa: BLE001
        return []
    g = LogisticRegression(C=1e6, max_iter=2000).fit(f[["W", "V"]], f.A).predict_proba(f[["W", "V"]])[:, 1]
    s = f.V.to_numpy() == 2
    y, a, w = f.Y.to_numpy()[s], f.A.to_numpy()[s], f.W.to_numpy()[s]
    g = g[s]
    q = {}; cnt = {}
    for arm in (0, 1):
        for lv in (0, 1, 2):
            m = (a == arm) & (w == lv)
            q[arm, lv] = y[m].mean(); cnt[arm, lv] = m.sum()
    q1 = np.array([q[1, x] for x in w]); q0 = np.array([q[0, x] for x in w])
    qa = np.where(a == 1, q1, q0)
    lev = np.array([1.0 / cnt[aa, ww] for aa, ww in zip(a, w)])
    res = y - qa
    rows = []
    for nm in NAMES:
        if nm.startswith("ey[1]"):
            h = a / g; plug = q1
        elif nm.startswith("ey[0]"):
            h = (1 - a) / (1 - g); plug = q0
        else:
            h = a / g - (1 - a) / (1 - g); plug = q1 - q0
        psi = plug.mean()
        ic = h * res + plug - psi
        ic_adj = h * res / np.sqrt(1 - np.minimum(lev, 0.999)) + plug - psi
        m = s.sum()
        se_hand = np.sqrt(np.sum(ic**2)) / m
        se_adj = np.sqrt(np.sum(ic_adj**2)) / m
        est = fit[nm]
        rows.append(dict(r=r, name=nm, truth=L.h2_truths()[nm], psi=float(est.psi), psi_hand=psi,
                         se=float(est.plugin_std_error), se_hand=se_hand, se_adj_ratio=se_adj / se_hand,
                         nu=float(est.small_sample_df)))
    return rows


if __name__ == "__main__":
    out, R = sys.argv[1], int(sys.argv[2])
    warnings.simplefilter("ignore")
    from joblib import Parallel, delayed
    for lo in range(0, R, 500):
        res = Parallel(n_jobs=4)(delayed(one)(r) for r in range(lo, min(lo + 500, R)))
        pd.DataFrame([x for rows in res for x in rows]).to_csv(out, mode="a", header=not os.path.exists(out), index=False)
        print("done", min(lo + 500, R), flush=True)
