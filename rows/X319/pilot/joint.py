"""Joint test: the statistic read against its own working law (plan section 2)."""
import numpy as np; from scipy import stats
def reference(G, N=2000, small=2e-3, seed=0):
    """(w' S^-1 w) of N draws: S the corrected variance matrix of whitened units G (g,q,q), w uniform on the sphere."""
    q = G.shape[1]; tr = np.trace(G, axis1=1, axis2=2); big = tr > small; rest = G[~big].sum(0); H = G[big]
    e, Q = np.linalg.eigh(H); e = np.clip(e, 0, 1); rt = (Q*np.sqrt(e)[:, None, :])@np.swapaxes(Q, 1, 2)
    im = np.where(1-e > 1e-10, 1/np.sqrt(np.maximum(1-e, 1e-300)), 0); A = (Q*im[:, None, :])@np.swapaxes(Q, 1, 2)
    rng = np.random.default_rng(seed); out = []; R0 = np.linalg.cholesky(rest+1e-15*np.eye(q)).T
    for a in range(0, N, 250):
        m = min(250, N-a); u = np.einsum('gpq,mgq->mgp', rt, rng.normal(size=(m, len(H), q))); T = u.sum(1)+rng.normal(size=(m, q))@R0
        s = np.einsum('gpq,mgq->mgp', A, u-np.einsum('gpq,mq->mgp', H, T)); S = rest+np.einsum('mgp,mgq->mpq', s, s)
        w = rng.normal(size=(m, q)); w /= np.linalg.norm(w, axis=1, keepdims=True); out.append(np.einsum('mp,mp->m', w, np.linalg.solve(S, w[..., None])[..., 0]))
    return np.concatenate(out)
def pvalue(t, G, **k): return float(np.mean(stats.chi2.sf(t/reference(G, **k), G.shape[1])))
if __name__ == "__main__":  # size on exact finite designs: thin blocks of K rows beside dense terms, normal errors, full matrix
    rng = np.random.default_rng(1)
    for K, q, m in ((5, 2, 1), (5, 5, 1), (5, 8, 1), (4, 5, 1), (9, 5, 1), (5, 5, 2), (5, 8, 4), (4, 8, 4), (9, 8, 4)):
        n = 1000; X = np.concatenate([np.array([[float(i//K == j) for j in range(m)] for i in range(n)]), rng.normal(size=(n, q-m))], 1)
        L = np.linalg.cholesky(X.T@X); Z = np.linalg.solve(L, X.T).T; h = (Z**2).sum(1); G = np.einsum('ip,iq->ipq', Z, Z); f = reference(G); c = {}
        lo, hi = 0, 1e4
        def crit(a):
            lo, hi = 0., 1e5
            for _ in range(60):
                md = (lo+hi)/2
                if np.mean(stats.chi2.sf(md/f, q)) > a: lo = md
                else: hi = md
            return hi
        c05, c01 = crit(.05), crit(.01); r5 = r1 = 0; R = 20000
        for a in range(0, R, 500):
            e = rng.normal(size=(500, n)); s = e@Z; r = (e-s@Z.T)/np.sqrt(1-h); S = np.einsum('ri,ip,iq->rpq', r**2, Z, Z); T = np.einsum('rp,rp->r', s, np.linalg.solve(S, s[..., None])[..., 0]); r5 += (T > c05).sum(); r1 += (T > c01).sum()
        print(f"terms {q} thin {m} of {K} units: size {r5/R:.4f} at 0.05, {r1/R:.4f} at 0.01", flush=True)
