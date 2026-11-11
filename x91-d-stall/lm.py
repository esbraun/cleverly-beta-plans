import sys, warnings, pickle, time; warnings.simplefilter('ignore')
sys.path.insert(0, '.')
import numpy as np
import cleverly.longitudinal.separable as S
cap = pickle.load(open(sys.argv[1], 'rb'))
inp, tg, start = cap['inputs'], cap['targets'], cap['start']
state, rec = S.walk_separable(start, inp, tg, warn=False, **cap['k'])
sigma = rec.sigma
M = len(tg)
def dirs_of(state):
    cov = [S._covariates(state, inp, t) for t in tg]
    out = []
    for m, t in enumerate(tg):
        for j in (0, 1):
            dd = np.zeros_like(state.lam_d); dy = np.zeros_like(state.h_y)
            (dd if j == 0 else dy)[:, :, t.levels[j]] += cov[m][j]
            out.append((dd, dy))
    return out
def jac(state, score, dirs, eps=1e-7):
    J = np.zeros((2*M, 2*M))
    for k, (dd, dy) in enumerate(dirs):
        s2, _ = S.scores(state.moved(eps*dd, eps*dy, inp.bounds), inp, tg)
        s1, _ = S.scores(state.moved(-eps*dd, -eps*dy, inp.bounds), inp, tg)
        J[:, k] = (s2 - s1) / (2*eps)
    return J
def merit(s): return float(np.sum(s**2 / sigma))
score, scale = S.scores(state, inp, tg)
print('start rel', S.relative_score(score, scale), 'merit', merit(score))
lam = 1e-3
W = 1/np.sqrt(sigma)
for it in range(40):
    dirs = dirs_of(state)
    J = jac(state, score, dirs)
    Jw = W[:, None]*J; sw = W*score
    accepted = False
    for _ in range(30):
        A = Jw.T @ Jw; g = Jw.T @ sw
        c = -np.linalg.solve(A + lam*np.diag(np.maximum(np.diag(A), 1e-30)) + 1e-300*np.eye(2*M), g)
        dd = sum(ci*d[0] for ci, d in zip(c, dirs)); dy = sum(ci*d[1] for ci, d in zip(c, dirs))
        cand = state.moved(dd, dy, inp.bounds)
        s2, sc2 = S.scores(cand, inp, tg)
        if merit(s2) < merit(score):
            state, score, scale = cand, s2, sc2; lam = max(lam/10, 1e-12); accepted = True; break
        lam *= 10
    sv = np.linalg.svd(J, compute_uv=False)
    print(it, f'rel {S.relative_score(score, scale):.3e} merit {merit(score):.3e} lam {lam:.1e} acc {accepted} |c| {np.abs(c).max():.2e} gradnorm {np.linalg.norm(g):.2e} sv[-6:] {np.array2string(sv[-6:]/sv[0], precision=1)}', flush=True)
    if S.relative_score(score, scale) < 1e-11 or not accepted: break
pickle.dump(state, open(sys.argv[1] + '.lm', 'wb'))
