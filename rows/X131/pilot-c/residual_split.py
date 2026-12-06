"""Per-node residual split test: f_i = sum_t R_it (Y_it - lam_it) h(t, H_it), h learned on the other half."""
import sys, numpy as np
from scipy import stats
from sklearn.linear_model import LogisticRegression, LinearRegression
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X131/pilot-c")
import seqpit_check as S
K = S.K
rng = np.random.default_rng(11)
W, A, rows = S.draw(rng, 400_000)
mh = []
for k, (L, risk, C, Y, c, lam) in enumerate(rows):
    r2 = risk & C
    mh.append(LogisticRegression(C=1e6, max_iter=2000).fit(np.column_stack([W[r2], A[r2]]), Y[r2]))
lam_main = lambda k, L, A_, W_: mh[k].predict_proba(np.column_stack([W_, A_]))[:, 1]

def test(n, lam_of, seed):
    rng = np.random.default_rng(seed)
    W_, A_, rows_ = S.draw(rng, n)
    unit, X, resid = [], [], []
    for k, (L, risk, C, Y, c, lam) in enumerate(rows_):
        r2 = risk & C
        idx = np.flatnonzero(r2)
        lh = lam_of(k, L, A_, W_)
        unit.append(idx); X.append(np.column_stack([np.full(idx.size, k), W_[idx], A_[idx], L[idx]]))
        resid.append(Y[idx] - lh[idx])
    unit = np.concatenate(unit); X = np.vstack(X); resid = np.concatenate(resid)
    perm = rng.permutation(n); train = np.zeros(n, bool); train[perm[n // 2:]] = True
    tr = train[unit]
    h = LinearRegression().fit(X[tr], resid[tr]).predict(X[~tr])
    f = np.bincount(unit[~tr], weights=resid[~tr] * h, minlength=n)[~train]
    t = np.sqrt(f.size) * f.mean() / f.std(ddof=1)
    return stats.norm.sf(t) < 0.05
for name, fn in [("true", S.true_lam), ("drop L_k", lam_main)]:
    print(name, np.mean([test(2000, fn, s) for s in range(300)]))
