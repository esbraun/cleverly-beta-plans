"""Classical iterative TMLE: fix covariates, solve each factor's logistic MLE in c exactly, recompute."""
import sys, warnings, pickle, time; warnings.simplefilter('ignore')
sys.path.insert(0, '.')
import numpy as np
import cleverly.longitudinal.separable as S
from scipy.special import expit, xlogy

def factor_design(state, inp, tg, j):
    cov = [S._covariates(state, inp, t) for t in tg]
    obs = inp.observed
    # design at observed level, (M, n, T); and full-level increments per unit coefficient
    X = np.stack([np.where((obs == t.levels[j])[:, None], cov[m][j], 0.0) for m, t in enumerate(tg)])
    full = []
    for m, t in enumerate(tg):
        d = np.zeros_like(state.lam_d); d[:, :, t.levels[j]] = cov[m][j]; full.append(d)
    return X, full

def inner_mle(state, inp, tg, j, max_iter=100, tol=1e-14):
    X, full = factor_design(state, inp, tg, j)
    rows = inp.rows_d() if j == 0 else inp.rows_y()
    ev = inp.event_d if j == 0 else inp.event_y
    beta = state.beta_d if j == 0 else state.beta_y
    off = beta[inp.rows, :, inp.observed]
    fin = np.isfinite(off) & rows
    w = inp.weights[:, None] * fin
    M = len(tg)
    Xf = X.reshape(M, -1)
    lo, hi = inp.bounds
    def lin(c):
        return np.clip(off + np.tensordot(c, X, 1), lo, hi)
    def loss(c):
        p = expit(lin(c)); return -np.sum(np.where(fin, w * (xlogy(ev, p) + xlogy(1 - ev, 1 - p)), 0.0))
    c = np.zeros(M); L = loss(c)
    for it in range(max_iter):
        p = expit(lin(c))
        g = Xf @ np.where(fin, w * (ev - p), 0.0).ravel()
        I = (Xf * np.where(fin, w * p * (1 - p), 0.0).ravel()) @ Xf.T
        step = np.linalg.lstsq(I, g, rcond=1e-13)[0]
        t = 1.0
        while True:
            Ln = loss(c + t * step)
            if Ln <= L + 1e-4 * t * (-g @ step) * 0 or t < 1e-10: break
            t *= 0.5
        c = c + t * step; dec = L - Ln; L = Ln
        if np.max(np.abs(g)) / inp.n < tol or dec < 1e-15 * max(1, abs(L)): break
    return c, full

def iterate(state, inp, tg, tol=1e-10, outer=50, verbose=True):
    for k in range(outer):
        s, sc = S.scores(state, inp, tg); rel = S.relative_score(s, sc)
        if verbose: print(f'  outer {k} rel {rel:.3e}', flush=True)
        if rel <= tol: return state, rel, k
        cd, fd = inner_mle(state, inp, tg, 0)
        cy, fy = inner_mle(state, inp, tg, 1)
        dd = sum(c * f for c, f in zip(cd, fd)); dy = sum(c * f for c, f in zip(cy, fy))
        state = state.moved(dd, dy, inp.bounds)
    s, sc = S.scores(state, inp, tg)
    return state, S.relative_score(s, sc), outer

if __name__ == '__main__':
    cap = pickle.load(open(sys.argv[1], 'rb'))
    inp, tg, start = cap['inputs'], cap['targets'], cap['start']
    mode = sys.argv[2] if len(sys.argv) > 2 else 'fromstart'
    if mode == 'fromwalk':
        start, rec = S.walk_separable(start, inp, tg, warn=False, **cap['k'])
    t0 = time.time()
    st, rel, k = iterate(start, inp, tg)
    lv0, ic0 = S.influence(cap['start'], inp, tg)
    lv, ic = S.influence(st, inp, tg)
    print(sys.argv[1], mode, 'final rel', rel, 'outer', k, f'{time.time()-t0:.1f}s')
    pickle.dump(st, open(sys.argv[1] + '.iter_' + mode, 'wb'))
