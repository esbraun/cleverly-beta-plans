import sys, warnings, pickle; warnings.simplefilter('ignore')
sys.path.insert(0, '.')
import numpy as np
import cleverly.longitudinal.separable as S
cap = pickle.load(open(sys.argv[1], 'rb'))
inp, tg, start = cap['inputs'], cap['targets'], cap['start']
state, rec = S.walk_separable(start, inp, tg, warn=False, **cap['k'])
print('final', rec.failure, rec.trace[-1], rec.n_iter, 'M', len(tg))
score, scale = S.scores(state, inp, tg)
rel = np.abs(score)/scale
order = np.argsort(-rel)[:8]
for i in order:
    t = tg[i//2]; print(f'  {rel[i]:.2e}', t.label, t.levels, t.cause, t.horizon, S.FACTORS[i%2])
# effective cells per block: group units of observed level a by their start beta profile at level a
obs = inp.observed
for j, name in ((0,'D'),(1,'Y')):
    beta = start.beta_d if j==0 else start.beta_y
    for a in range(beta.shape[2]):
        idx = [m for m,t in enumerate(tg) if t.levels[j]==a]
        if not idx: continue
        units = np.where(obs==a)[0]
        prof = np.round(beta[units,:,a], 12)
        uniq, inv = np.unique(prof, axis=0, return_inverse=True)
        cov = [S._covariates(state, inp, tg[m])[j] for m in idx]
        rows = inp.rows_d() if j==0 else inp.rows_y()
        # build matrix: covariates x (group, k)
        T = beta.shape[1]
        A = np.zeros((len(idx), len(uniq)*T))
        for g in range(len(uniq)):
            u = units[inv.ravel()==g]
            for k in range(T):
                for r,c in enumerate(cov):
                    vals = c[u,k]
                    A[r, g*T+k] = vals.mean()
        sv = np.linalg.svd(A, compute_uv=False)
        print(f'block {name}@{a}: targets {len(idx)} groups {len(uniq)} cols {A.shape[1]} sv', np.array2string(sv/sv[0], precision=2))
