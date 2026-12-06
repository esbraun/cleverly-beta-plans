"""Does a hazard / retention that drops L_k (the coarse-filtration truth) pass the path PIT?"""
import sys, numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X131/pilot-c")
import seqpit_check as S
from cleverly.survival import _pit

K = S.K
def stack(W, A, rows):
    # per node design rows of at-risk units for hazard (risk & C) and retention (risk)
    Xh, yh, Xc, yc = [[] for _ in range(K)], [[] for _ in range(K)], [[] for _ in range(K)], [[] for _ in range(K)]
    for k, (L, risk, C, Y, c, lam) in enumerate(rows):
        Xc[k] = np.column_stack([W[risk], A[risk]]); yc[k] = C[risk]
        r2 = risk & C
        Xh[k] = np.column_stack([W[r2], A[r2]]); yh[k] = Y[r2]
    return Xh, yh, Xc, yc

rng = np.random.default_rng(11)
W, A, rows = S.draw(rng, 400_000)
Xh, yh, Xc, yc = stack(W, A, rows)
# flexible coarse fit: logistic on W, W^2, W^3, A, A*W  (approximates crude hazard given (W,A))
def feats(X):
    w, a = X[:, 0], X[:, 1]
    return np.column_stack([w, w**2, w**3, a, a*w, a*w**2])
mh = [LogisticRegression(C=1e6, max_iter=2000).fit(feats(Xh[k]), yh[k]) for k in range(K)]
mc = [LogisticRegression(C=1e6, max_iter=2000).fit(feats(Xc[k]), yc[k]) for k in range(K)]
mh_main = [LogisticRegression(C=1e6, max_iter=2000).fit(Xh[k], yh[k]) for k in range(K)]
mc_main = [LogisticRegression(C=1e6, max_iter=2000).fit(Xc[k], yc[k]) for k in range(K)]
lam_flex = lambda k, L, A_, W_: mh[k].predict_proba(feats(np.column_stack([W_, A_])))[:, 1]
cen_flex = lambda k, L, A_, W_: mc[k].predict_proba(feats(np.column_stack([W_, A_])))[:, 1]
lam_main = lambda k, L, A_, W_: mh_main[k].predict_proba(np.column_stack([W_, A_]))[:, 1]
cen_main = lambda k, L, A_, W_: mc_main[k].predict_proba(np.column_stack([W_, A_]))[:, 1]

from sklearn.linear_model import LinearRegression
def run(reps, lam_of, cens_of, seed, n=2000):
    rng = np.random.default_rng(seed); rej = np.zeros(4)
    for r in range(reps):
        W_, A_, rows_ = S.draw(rng, n)
        (sb, st, stime, sstat), (gb, gt, gtime, gstat) = S.clocks(W_, A_, rows_, lam_of, cens_of)
        a = _pit.pit_reading(sb, st, stime.astype(float), sstat, 1e9, "survival")
        b = _pit.pit_reading(gb, gt, gtime.astype(float), gstat, 1e9, "censoring")
        X = np.column_stack([W_, A_, W_**2, A_*W_])
        la = _pit.local_reading(sb, st, stime.astype(float), sstat, 1e9, "survival", X, LinearRegression(), r)
        lb = _pit.local_reading(gb, gt, gtime.astype(float), gstat, 1e9, "censoring", X, LinearRegression(), r)
        rej += [a.p_value < .05, b.p_value < .05, (la.p_value or 1) < .05, (lb.p_value or 1) < .05]
    return rej / reps
reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
print("cols: global event, global cens, local(W,A) event, local(W,A) cens")
print("true (with L_k)           ", run(reps, S.true_lam, S.true_c, 1))
print("coarse flex haz, true cen ", run(reps, lam_flex, S.true_c, 2))
print("true haz, coarse flex cen ", run(reps, S.true_lam, cen_flex, 3))
print("coarse main haz (LF2-like)", run(reps, lam_main, S.true_c, 4))
print("coarse main cen (LF3-like)", run(reps, S.true_lam, cen_main, 5))
print("pilot base_lam (plan)     ", run(reps//2, lambda k,L,A_,W_: expit(-2.0 + 0.8*(0.5*W_) - 0.5*A_ + 0.2*W_), S.true_c, 6))
