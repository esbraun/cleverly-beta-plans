"""Prototype: walk, then classical iterative TMLE (exact inner MLE, backtracking on the score norm),
then Newton on the full score Jacobian with backtracking. Best state kept."""
import sys, warnings; sys.path.insert(0, '.')
import numpy as np
import cleverly.longitudinal.separable as S
from cleverly.fluctuation._score import relative_score
from scipy.special import expit, xlogy

ORIG = S.walk_separable
STATS = {}

def _factor_fit(state, inp, tg, j, cov):
    """Exact MLE of the factor-j coefficients at fixed covariates; returns the (n,T,L) increment."""
    obs = inp.observed
    X = np.stack([np.where((obs == t.levels[j])[:, None], cov[m][j], 0.0) for m, t in enumerate(tg)])
    rows = inp.rows_d() if j == 0 else inp.rows_y()
    ev = inp.event_d if j == 0 else inp.event_y
    beta = state.beta_d if j == 0 else state.beta_y
    off = beta[inp.rows, :, obs]
    fin = np.isfinite(off) & rows
    w = np.where(fin, inp.weights[:, None], 0.0)
    lo, hi = inp.bounds
    Xf = X.reshape(len(tg), -1)
    def lin(c): return np.clip(np.where(fin, off, 0.0) + np.tensordot(c, X, 1), lo, hi)
    def loss(c):
        p = expit(lin(c)); return -np.sum(w * (xlogy(ev, p) + xlogy(1 - ev, 1 - p)))
    c = np.zeros(len(tg)); L = loss(c)
    for _ in range(100):
        p = expit(lin(c))
        g = Xf @ (w * (ev - p)).ravel()
        info = (Xf * (w * p * (1 - p)).ravel()) @ Xf.T
        step = np.linalg.lstsq(info, g, rcond=1e-13)[0]
        t = 1.0
        while True:
            Ln = loss(c + t * step)
            if Ln <= L or t < 1e-10: break
            t *= 0.5
        if Ln > L: break
        c, dec, L = c + t * step, L - Ln, Ln
        if dec <= 1e-14 * max(1.0, abs(L)): break
    delta = np.zeros_like(state.lam_d)
    for m, t in enumerate(tg):
        delta[:, :, t.levels[j]] += c[m] * cov[m][j]
    return delta

def _jac_step(state, inp, tg, score, eps=1e-6):
    cov = [S._covariates(state, inp, t) for t in tg]
    dirs = []
    for m, t in enumerate(tg):
        for j in (0, 1):
            dd = np.zeros_like(state.lam_d); dy = np.zeros_like(state.h_y)
            (dd if j == 0 else dy)[:, :, t.levels[j]] += cov[m][j]
            dirs.append((dd, dy))
    J = np.empty((score.size, len(dirs)))
    for k, (dd, dy) in enumerate(dirs):
        J[:, k] = (S.scores(state.moved(eps * dd, eps * dy, inp.bounds), inp, tg)[0] - score) / eps
    c = np.linalg.lstsq(J, -score, rcond=1e-10)[0]
    return sum(ci * d[0] for ci, d in zip(c, dirs)), sum(ci * d[1] for ci, d in zip(c, dirs))

def _line(state, inp, tg, dd, dy, norm, sigma):
    t = 1.0
    while t >= 1.0 / 64:
        cand = state.moved(t * dd, t * dy, inp.bounds)
        s, sc = S.scores(cand, inp, tg)
        n2 = float(np.sqrt(np.sum(s**2 / sigma)))
        if n2 < norm: return cand, s, sc, n2
        t *= 0.5
    return None

def walk(initial, inputs, targets, *, step_size, tol, max_steps=20_000, warn=True):
    S._NEWTON_PATIENCE = 0  # the walk alone, as planned
    state, rec = ORIG(initial, inputs, targets, step_size=step_size, tol=tol, max_steps=max_steps, warn=False)
    STATS.clear(); STATS['walk'] = (rec.failure, rec.trace[-1])
    if rec.converged:
        STATS['final'] = rec.trace[-1]; return state, rec
    sigma = rec.sigma
    score, scale = S.scores(state, inputs, targets)
    norm = float(np.sqrt(np.sum(score**2 / sigma)))
    best = (relative_score(score, scale), state, score, scale)
    for stage in ('iterative', 'jacobian'):
        k = since = 0
        state, score, scale = best[1], best[2], best[3]
        while best[0] > tol and k < 40 and since < 6:
            if stage == 'iterative':
                cov = [S._covariates(state, inputs, t) for t in targets]
                dd = _factor_fit(state, inputs, targets, 0, cov); dy = _factor_fit(state, inputs, targets, 1, cov)
            else:
                dd, dy = _jac_step(state, inputs, targets, score)
            state = state.moved(dd, dy, inputs.bounds)
            score, scale = S.scores(state, inputs, targets); k += 1
            r = relative_score(score, scale)
            if r < best[0]: best, since = (r, state, score, scale), 0
            else: since += 1
        STATS[stage] = (k, best[0])
    _, state, score, scale = best
    lo, hi = inputs.bounds
    STATS['clipped'] = int(sum((np.abs(np.where(np.isfinite(b), b, 0)) >= hi - 1e-9).sum() for b in (state.beta_d, state.beta_y)))
    STATS['final'] = relative_score(score, scale)
    from dataclasses import replace
    return state, replace(rec, score=score, score_scale=scale, converged=bool(relative_score(score, scale) <= tol),
                          failure=None if relative_score(score, scale) <= tol else 'proto_stalled')

def install():
    S.walk_separable = walk
