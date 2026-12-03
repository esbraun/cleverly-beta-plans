# Redraw vs chi-square member rates on cross-fitted learned scores (null and M1 mismatch).
# usage: learned.py LAW R seed n   LAW in {L0, L1}; L0 logistic is F1's law.
import sys, numpy as np
from scipy.stats import chi2
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, "/home/user/cleverly-tmle/src")
from cleverly.validation._weight_calibration import groups
law, R, seed, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
rng = np.random.default_rng(seed); B = 2000; m = 4
def wald(d, s, code, G, denom=None):
    den = s if denom is None else denom
    M = np.bincount(code, weights=d / den - 1, minlength=G); V = np.bincount(code, weights=(1 - s) / s, minlength=G)
    return float(np.sum(M * M / V)), V
def ref(s, code, G, V):
    oh = np.zeros((s.size, G)); oh[np.arange(s.size), code] = 1 / s
    base = np.bincount(code, minlength=G).astype(float); out = []
    for b0 in range(0, B, 500):
        Ds = (rng.random((500, s.size)) < s).astype(float); M = Ds @ oh - base; out.append((M * M / V).sum(1))
    return np.concatenate(out)
def find(k): return 20 * m * (1 + k) < B + 1
res = {k: [] for k in ("r1", "r0", "c1", "c0", "r1_05", "c1_05", "fam_r", "fam_c", "mut")}
for r in range(R):
    W1, W2 = rng.standard_normal((2, n)); lp = -1 + 0.8 * (W1 + W2) + (0.8 * W1 * W2 if law == "L1" else 0)
    A = (rng.random(n) < expit(lp)).astype(float)
    X = np.column_stack([W1, W2]); s = np.empty(n); f = rng.permutation(n) % 10
    for k in range(10):
        tr = f != k; s[~tr] = LogisticRegression(C=np.inf, max_iter=2000).fit(X[tr], A[tr]).predict_proba(X[~tr])[:, 1]
    fl = {}
    for arm, (d, sc) in (("1", (A, s)), ("0", (1 - A, 1 - s))):
        code = groups(sc, np.ones(n), 10.0); G = code.max() + 1
        Wst, V = wald(d, sc, code, G); Ws = ref(sc, code, G, V); k = int((Ws >= Wst).sum())
        res["r" + arm].append(find(k)); res["c" + arm].append(chi2.sf(Wst, G) < 0.05 / m)
        if arm == "1":
            res["r1_05"].append((1 + k) / (B + 1) < 0.05); res["c1_05"].append(chi2.sf(Wst, G) < 0.05)
            Wm, _ = wald(d, sc, code, G, denom=1 - sc); km = int((Ws >= Wm).sum()); res["mut"].append(find(km))
    res["fam_r"].append(res["r1"][-1] or res["r0"][-1]); res["fam_c"].append(res["c1"][-1] or res["c0"][-1])
o = {k: np.array(v, float) for k, v in res.items()}
print(f"{law} learned n={n} R={R} seed={seed}: " + " ".join(f"{k} {v.mean():.4f}" for k, v in o.items()))
