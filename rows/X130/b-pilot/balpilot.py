"""Part B rev B2 pilot: bounded balance functions with a multiplier-bootstrap max-|z| critical value."""
import sys, numpy as np
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression

def gen(n, clustered, r):
    if clustered:
        G = n // 5; cl = np.repeat(np.arange(G), 5)
        W5 = r.standard_normal(G)[cl]; ug = r.normal(0, 0.5, G)[cl]
    else:
        cl = None; W5 = np.zeros(n); ug = 0.0
    W = r.standard_normal((n, 4)); B = r.integers(0, 2, n).astype(float)
    mu = 0.6*W[:, 0] - 0.5*W[:, 1] + 0.4*B + 0.5*W[:, 2]*B + 0.4*W5
    v = 1.25 if clustered else 1.0
    A = mu + ug + r.standard_normal(n)
    X = np.column_stack([W, B] + ([W5] if clustered else []))
    return X, A, mu, v, cl

def std(x):
    s = x.std()
    return (x - x.mean()) / s if s > 0 else x - x.mean()

def H_bounded(a_s, Xs_t):
    t = np.tanh(a_s)
    return np.column_stack([np.ones_like(a_s), t, t**2, Xs_t, t[:, None]*Xs_t])

def moments(r, A, d, X, binary):
    sd = A.std(); As = (A - A.mean())/sd; ds = (d - A.mean())/sd
    Xs = np.column_stack([X[:, j] - X[:, j].mean() if binary[j] else np.tanh(std(X[:, j])) for j in range(X.shape[1])])
    return r[:, None]*H_bounded(As, Xs) - H_bounded(ds, Xs)

def tests(phi, rng, cl=None, B=999):
    n, m = phi.shape
    c = phi - phi.mean(0)
    if cl is None:
        units = c
    else:
        G = cl.max() + 1; units = np.zeros((G, m)); np.add.at(units, cl, c)
    k = units.shape[0]
    se = np.sqrt((units**2).sum(0) * k/(k-1)) / n
    z = np.abs(phi.mean(0)/se)
    zmax = z.max()
    xi = rng.standard_normal((B, k))
    zb = np.abs((xi @ units) / n / se).max(1)
    p_boot = (1 + np.sum(zb >= zmax)) / (B + 1)
    bonf = zmax > norm.ppf(1 - 0.025/m)
    return p_boot <= 0.05, bonf

def oof_ratio(A, d, F, r, folds=5, C=1e4):
    """Cross-fitted stacked-label classifier ratio at the observed dose."""
    n = len(A); fold = r.permutation(np.arange(n) % folds); out = np.empty(n)
    for k in range(folds):
        tr, te = fold != k, fold == k
        Xs = np.vstack([np.column_stack([A[tr], F[tr]]), np.column_stack([d[tr], F[tr]])])
        y = np.r_[np.zeros(tr.sum()), np.ones(tr.sum())]
        m = LogisticRegression(C=C, max_iter=2000).fit(Xs, y)
        u = m.predict_proba(np.column_stack([A[te], F[te]]))[:, 1]
        out[te] = u/(1-u)
    return out

if __name__ == "__main__":
    mode = sys.argv[1]; reps = int(sys.argv[2]); n = int(sys.argv[3]); start = int(sys.argv[4])
    cnt = {"boot": 0, "bonf": 0}
    for s in range(start, start + reps):
        r = np.random.default_rng(30000 + s)
        clustered = mode.startswith("C")
        X, A, mu, v, cl = gen(n, clustered, r)
        d = A + 0.5
        binary = [0, 0, 0, 0, 1] + ([0] if clustered else [])
        if mode in ("oracle", "C-oracle-row", "C-oracle-cl"):
            ratio = np.exp(0.5*(A - mu)/v - 0.125/v)
        else:
            W, B = X[:, :4], X[:, 4]
            full = np.column_stack([W, B, W[:, 2]*B])
            if mode == "ok": F = full
            elif mode == "mis": F = np.delete(full, 1, axis=1)      # drops W2, as treatment_covariates would
            elif mode == "int": F = full[:, :5]                     # drops W3*B1
            ratio = oof_ratio(A, d, F, r)
        phi = moments(ratio, A, d, X, binary)
        b, f = tests(phi, r, cl if mode == "C-oracle-cl" else None)
        cnt["boot"] += b; cnt["bonf"] += f
    print(mode, n, start, reps, cnt["boot"], cnt["bonf"], flush=True)
