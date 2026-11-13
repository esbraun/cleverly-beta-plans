"""Rev 5 exploratory, DIAGNOSIS laws only: a pooled-shape acceleration for stratum targets.

The per-fit acceleration a_hat = (1/6) sum u^3 / (sum u^2)^{3/2} (DiCiccio-Efron 1996 (6.6)) is
noisy in a small stratum and, on a heavy-tailed symmetric law, correlated with the estimate's error
(candidates.out: corr 0.51 on ``student``), so a skew correction built on it hurts that law.
This script builds the curve's third moment from a *pooled shape* instead   [derivation]:

    u_i = h_i r_i + c_i,   r_i = Y_i - Qhat(A_i, W_i, V_i),
    E[u_i^3 | A, W, V] = h_i^3 gamma_a s_{a,V}^3 + 3 h_i^2 c_i s_{a,V}^2 + c_i^3,

with gamma_a the standardized residual skewness of arm a pooled over ALL rows of that arm (every
stratum), and s_{a,V} the residual SD of arm a inside the target's stratum (local scale).  So only
the standardized shape is pooled, not the scale.  a_pool = (1/6) sum E[u^3] / (sum E[u^2])^{3/2}.

The reconstruction refits the planning fit's correct models outside cleverly (OLS on (A, W, V), or
the 18-cell means for ho_hurdle; logistic g on (W, V)); the frames are the probe's own (same seeds
as probe.py), so rows merge with p_<label>.csv on (r, estimand).  No TMLE refit.
Usage (from the 550f4ae export, PYTHONPATH as probe.py):
    python pooled_accel.py <out.csv> <label> <R>
"""
import sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

OFFSET = {"ho_hurdle": 2_000_000, "lognormal06": 3_000_000, "student": 4_000_000, "lognormal": 6_000_000}


def one(label, r):
    from tests.studies import small_sample_wald as S
    group = S.GROUP_BY_LABEL[label]
    f = S.sample(group.law, group.n, 2**41 + OFFSET[label] + r)
    y, a, w, v = (f[c].to_numpy(float) for c in ("Y", "A", "W", "V"))
    if group.law == "h2":
        key = (a * 100 + w * 10 + v).astype(int)
        means = pd.Series(y).groupby(key).transform("mean").to_numpy()
        q1 = pd.Series(y[a == 1]).groupby(key[a == 1] - 100).mean()
        q0 = pd.Series(y[a == 0]).groupby(key[a == 0]).mean()
        k0 = (w * 10 + v).astype(int)
        Q1, Q0 = q1.reindex(k0).to_numpy(), q0.reindex(k0).to_numpy()
        res = y - means
    else:
        X = np.column_stack([a, w, v])
        m = LinearRegression().fit(X, y)
        res = y - m.predict(X)
        Q1 = m.predict(np.column_stack([np.ones_like(a), w, v]))
        Q0 = m.predict(np.column_stack([np.zeros_like(a), w, v]))
    g = LogisticRegression(C=1e6, max_iter=2000).fit(np.column_stack([w, v]), a).predict_proba(np.column_stack([w, v]))[:, 1]
    g = np.clip(g, 0.01, 0.99)
    s2 = v == 2
    p = s2.mean()
    gam, sc = {}, {}
    for arm in (0, 1):
        ra = res[a == arm]
        gam[arm] = np.mean(ra**3) / np.mean(ra**2) ** 1.5
        rl = res[(a == arm) & s2]
        sc[arm] = np.sqrt(np.mean(rl**2)) if rl.size else np.nan
    rows = []
    for nm in ("ey[1][V=2]", "ey[0][V=2]", "ate[V=2]"):
        if nm.startswith("ey[1]"):
            h = s2 * a / (p * g); cq = Q1
        elif nm.startswith("ey[0]"):
            h = s2 * (1 - a) / (p * (1 - g)); cq = Q0
        else:
            h = s2 * (a / (p * g) - (1 - a) / (p * (1 - g))); cq = Q1 - Q0
        c = s2 * (cq - np.mean(cq[s2])) / p
        sa = np.where(a == 1, sc[1], sc[0]); ga = np.where(a == 1, gam[1], gam[0])
        e2 = h**2 * sa**2 + c**2
        e3 = h**3 * ga * sa**3 + 3 * h**2 * c * sa**2 + c**3
        rows.append(dict(r=r, estimand=nm, a_pool=float(np.sum(e3) / np.sum(e2) ** 1.5 / 6),
                         gamma1=gam[1], gamma0=gam[0]))
    return rows


if __name__ == "__main__":
    out, label, R = sys.argv[1], sys.argv[2], int(sys.argv[3])
    warnings.simplefilter("ignore")
    from joblib import Parallel, delayed
    res = Parallel(n_jobs=4)(delayed(one)(label, r) for r in range(R))
    pd.DataFrame([x for rows in res for x in rows]).to_csv(out, index=False)
    print("done", label, R)
