"""The df candidates under normal cluster totals whose variance grows as size^1 (independent rows) or size^2 (fully
shared), while the rule reads size^1. One arm by cluster, other arm small-noise; two and three arms for the contrast."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import stats
from read import bm
rng = np.random.default_rng(7); N = 40000; LN = lambda a, s: np.exp(s * stats.norm.ppf((np.arange(a) + .5) / a))
def case(name, arms, rest, pw):
    J = sum(map(len, arms)) + rest; m = np.concatenate([*arms, np.full(rest, np.mean(arms[0]))]); s = m / m.sum()
    H = (np.eye(J) - np.outer(s, np.ones(J))) / (1 - s)[:, None]; M = (J - 1) / J * H.T @ H; k = 0; est = 0; R = np.zeros((N, J)); L = []; Q = []
    for a in arms:
        i = slice(k, k + len(a)); k += len(a); l = np.zeros(J); l[i] = a / a.sum(); tv = a ** pw / (a ** pw).sum()
        U = rng.normal(size=(N, len(a))) * np.sqrt(tv); S = U.sum(1); r = -l * S[:, None]; r[:, i] += U; est = est + S; R += r; L.append(l)
    covs = [np.diag(l) - np.outer(l, l) for l in L]; E = [np.trace(M @ c) for c in covs]; mult = 1 + np.mean([np.clip(1 / e, 1, 2) - 1 for e in E])
    lv = [(1 - (l * l).sum()) / max(1 - (l * l).sum(), .5) for l in L]; A = sum(v * M @ c for v, c in zip(lv, covs)); D = J - 2
    ex = np.trace(A) ** 2 / (A * A.T).sum(); cl = bm(sum(L)); v = np.einsum("ij,jk,ik->i", R, M, R) * mult
    f = lambda d: np.mean(np.abs(est) <= stats.t.ppf(.975, max(min(d, D), 1)) * np.sqrt(v))
    print(f"{name:44s}|size^{pw}| SE/SD {np.sqrt(v.mean() / est.var()):.2f} | exact {ex:5.1f} {f(ex):.3f} | closed {cl:5.1f} {f(cl):.3f} | smaller {f(min(ex, cl)):.3f} | J-2 {f(D):.3f}")
for pw in (1, 2):
    for K in (3, 4, 5): case(f"two of three arms, {K} equal clusters each", [np.ones(K)] * 2, K, pw)
    case("one arm, 15 equal of 30", [np.ones(15)], 15, pw)
    case("one arm, 15 of 30, log SD of size 0.7", [LN(15, .7)], 15, pw)
    case("both arms, 15 and 15, log SD 0.7", [LN(15, .7)] * 2, 0, pw)
    case("one arm, 10 of 60, log SD 1", [LN(10, 1)], 50, pw)
    for sh in (.3, .45, .6, .8): case(f"one arm, a cluster with {sh:.0%}, 20 equal", [np.r_[sh / (1 - sh) * 20, np.ones(20)]], 40, pw)
