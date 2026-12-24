"""Joint test: the statistic read against its own working law (plan section 2)."""
import numpy as np; from scipy import stats
def reference(G, N=None, small=4e-3, seed=0, W=8):
    """(w' S^-1 w) of N draws of S and W directions each: S the corrected variance matrix of whitened units G (g,q,q), w uniform on the sphere."""
    q = G.shape[1]; tr = np.trace(G, axis1=1, axis2=2); big = tr > small; rest = G[~big].sum(0); H = G[big]
    N = N or (20000 if len(H) <= 250 else 5000)
    e, Q = np.linalg.eigh(H); e = np.clip(e, 0, 1); rt = (Q*np.sqrt(e)[:, None, :])@np.swapaxes(Q, 1, 2)
    im = np.where(1-e > 1e-10, 1/np.sqrt(np.maximum(1-e, 1e-300)), 0); A = (Q*im[:, None, :])@np.swapaxes(Q, 1, 2)
    rng = np.random.default_rng(seed); out = []
    if not len(H): return np.ones(1)  # S is its expectation: the chi-square
    e0, Q0 = np.linalg.eigh(rest); R0 = (Q0*np.sqrt(np.clip(e0, 0, None)))@Q0.T  # semidefinite: the small units need not span the terms
    for a in range(0, N, 250):
        m = min(250, N-a); u = np.einsum('gpq,mgq->mgp', rt, rng.normal(size=(m, len(H), q))); T = u.sum(1)+rng.normal(size=(m, q))@R0
        s = np.einsum('gpq,mgq->mgp', A, u-np.einsum('gpq,mq->mgp', H, T)); S = rest+np.einsum('mgp,mgq->mpq', s, s)
        w = rng.normal(size=(m, W, q)); w /= np.linalg.norm(w, axis=2, keepdims=True); out.append(np.einsum('mkp,mkp->mk', w, np.swapaxes(np.linalg.solve(S, np.swapaxes(w, 1, 2)), 1, 2)).ravel())
    return np.concatenate(out)
def pvalue(t, G, **k): return float(np.mean(stats.chi2.sf(t/reference(G, **k), G.shape[1])))
def crit(f, q, a):
    lo, hi = 0., 1e5
    for _ in range(60):
        md = (lo+hi)/2; lo, hi = (md, hi) if np.mean(stats.chi2.sf(md/f, q)) > a else (lo, md)
    return hi
def size(X, code, w=None, R=20000, name="", fit_df=None):
    """Rejection of a true null for the terms X (n,q), normal errors, units code, weights w, the exact corrected curve."""
    n, q = X.shape; w = np.ones(n) if w is None else w; J = code.max()+1; U = w[:, None]*X; B = U.T@X; iB = np.linalg.inv(B)
    def tot(x):
        o = np.zeros((J,)+x.shape[1:]); np.add.at(o, code, x); return o
    V = tot(np.einsum('ip,iq->ipq', U, U)); L = np.linalg.inv(np.linalg.cholesky(V.sum(0))); G = L@V@L.T; f = reference(G)
    Lg = tot(np.einsum('ip,iq->ipq', U, X))@iB; O = V-Lg@V-V@np.swapaxes(Lg, 1, 2)+Lg@V.sum(0)@np.swapaxes(Lg, 1, 2)
    def root(M, p, top):
        e, Q = np.linalg.eigh((M+np.swapaxes(M, 1, 2))/2); ok = e > 1e-10*top; return (Q*np.where(ok, np.where(ok, e, 1.)**p, 0.)[:, None, :])@np.swapaxes(Q, 1, 2)
    top = np.linalg.eigvalsh(V)[:, -1:]; h, hi = root(O, .5, top), root(O, -.5, top); A = h@root(hi@V@hi, .5, 1e-6)@hi
    hot = lambda a: 0 if fit_df is None else stats.f.ppf(1-a, q, fit_df-q+1)*q*fit_df/(fit_df-q+1)  # the bound below 40 clusters
    c = {a: (max(crit(f, q, a), hot(a)), stats.chi2.ppf(1-a, q)) for a in (.05, .01)}; rej = np.zeros((2, 2)); order = np.argsort(code, kind='stable'); st = np.flatnonzero(np.r_[True, np.diff(code[order]) > 0]); rng = np.random.default_rng(3)
    for _ in range(R//500):
        e = rng.normal(size=(500, n)); s = e@U; r = e-(s@iB)@X.T
        S = np.add.reduceat((r[:, :, None]*U[None])[:, order], st, axis=1); S = np.einsum('gpq,mgq->mgp', A, S); C = np.einsum('mgp,mgq->mpq', S, S); T = np.einsum('mp,mp->m', s, np.linalg.solve(C, s[..., None])[..., 0])
        for i, a in enumerate((.05, .01)): rej[i] += (T > c[a][0]).sum(), (T > c[a][1]).sum()
    rej /= R//500*500; print(f"{name}: reference {rej[0, 0]:.4f} and {rej[1, 0]:.4f} at 0.05 and 0.01, chi-square {rej[0, 1]:.4f} and {rej[1, 1]:.4f}", flush=True)
if __name__ == "__main__":
    import sys
    rng = np.random.default_rng(1); which = sys.argv[1]
    if which == "thin":
        for K, q, m in ((5, 2, 1), (5, 5, 1), (5, 8, 1), (4, 5, 1), (9, 5, 1), (5, 5, 2), (5, 8, 4), (4, 8, 4)):
            n = 400; X = np.concatenate([np.array([[float(i//K == j) for j in range(m)] for i in range(n)]), rng.normal(size=(n, q-m))], 1); size(X, np.arange(n), name=f"rows, terms {q}, thin {m} of {K} units")
    if which == "dense":
        for J in (60, 100):
            for q in (3, 5, 8): size(rng.normal(size=(J*4, q))+rng.normal(size=(J, q))[np.repeat(np.arange(J), 4)], np.repeat(np.arange(J), 4), name=f"{J} clusters of 4, terms {q}", R=10000)
    if which == "other":
        n = 400; X = np.array([[float(i//42 == j) for j in range(3)] for i in range(n)]); size(X, np.arange(n), name="rows, terms 3, all thin, 42 rows each")
        for q, m, sd in ((8, 4, .5), (5, 1, 1.)):
            K = 12; X = np.concatenate([np.array([[float(i//K == j) for j in range(m)] for i in range(n)]), rng.normal(size=(n, q-m))], 1); size(X, np.arange(n), np.exp(sd*rng.normal(size=n)), name=f"rows with lognormal weights of log SD {sd}, terms {q}, thin {m} of {K}")
    if which == "few":
        for J, q, t in ((24, 4, 0), (24, 2, 1), (24, 4, 1), (30, 5, 1), (38, 6, 0), (38, 6, 1)):
            c = np.repeat(np.arange(J), 10); X = rng.normal(size=(10*J, q))+rng.normal(size=(J, q))[c]
            if t: X[:, 0] = (c < 5)*1.
            size(X, c, name=f"{J} clusters of 10, terms {q}, {'one on five clusters' if t else 'dense'}", fit_df=J-2)
    if which == "weights":
        for J, q, sd in ((60, 8, .5), (60, 5, 1.)):
            c = np.repeat(np.arange(J), 4); size(rng.normal(size=(4*J, q))+rng.normal(size=(J, q))[c], c, np.exp(sd*rng.normal(size=J))[c], name=f"{J} clusters of 4, cluster weights of log SD {sd}, dense terms {q}", R=10000)
