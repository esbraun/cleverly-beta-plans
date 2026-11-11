import sys, warnings, pickle; warnings.simplefilter('ignore')
sys.path.insert(0, '.')
import numpy as np
import cleverly.longitudinal.separable as S
from scipy.special import logit
cap = pickle.load(open(sys.argv[1], 'rb'))
inp, tg, start = cap['inputs'], cap['targets'], cap['start']
state, rec = S.walk_separable(start, inp, tg, warn=False, **cap['k'])
print(rec.failure, rec.trace[-1])
obs = inp.observed
# groups: unique start profile over all levels/factors
prof = np.concatenate([start.beta_d.reshape(inp.n, -1), start.beta_y.reshape(inp.n, -1)], axis=1)
_, grp = np.unique(np.round(prof, 10), axis=0, return_inverse=True); grp = grp.ravel()
print('groups', np.bincount(grp))
for j, nm in ((0, 'D'), (1, 'Y')):
    b0 = start.beta_d if j == 0 else start.beta_y
    b1 = state.beta_d if j == 0 else state.beta_y
    rows = inp.rows_d() if j == 0 else inp.rows_y()
    ev = inp.event_d if j == 0 else inp.event_y
    for a in range(3):
        if not any(t.levels[j] == a for t in tg): continue
        print(f'block {nm}@{a}  (g,k): start  final  in-group-MLE  n_rows  resid')
        for g in range(grp.max()+1):
            for k in range(b0.shape[1]):
                u = (grp == g) & (obs == a) & rows[:, k]
                ui = np.where(grp == g)[0][0]
                mle = ev[u, k].mean() if u.any() else np.nan
                res = (ev[u, k] - S.expit(b1[ui, k, a])).sum()
                print(f'   ({g},{k}) {b0[ui,k,a]:+.4f} {b1[ui,k,a]:+.4f} {logit(mle):+.4f} {u.sum():5d} {res:+.3f}')
