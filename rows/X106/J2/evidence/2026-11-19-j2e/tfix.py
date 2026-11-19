import numpy as np, pandas as pd
from scipy.special import expit
def make(n, T, seed=20261114, survival=False, censor=False):
    rng = np.random.default_rng(seed)
    d = {'W1': rng.normal(size=n), 'W2': rng.normal(size=n)}
    alive = np.ones(n, bool); prevA = np.zeros(n); L = np.zeros(n)
    cols_tv = []
    lin = 0.3*d['W1']
    for t in range(1, T+1):
        tv = []
        if t >= 2:
            L = 0.5*L + 0.3*prevA + 0.3*d['W1'] + rng.normal(size=n); d[f'L{t}'] = L.copy(); tv.append(f'L{t}')
        A = rng.binomial(1, expit(0.2*d['W1'] - 0.2*d['W2'] + 0.3*L + 0.4*prevA)).astype(float)
        d[f'A{t}'] = A; cols_tv.append(tv); prevA = A
        lin = lin + 0.2*A + 0.1*L
        if survival:
            Yt = rng.binomial(1, expit(-2.5 + lin*0.5)).astype(float); d[f'Y{t}'] = Yt
    if not survival:
        d['Y'] = rng.binomial(1, expit(-0.4 + lin*0.5)).astype(float)
    f = pd.DataFrame(d)
    if survival:
        ys = [f'Y{t}' for t in range(1, T+1)]
        ev = np.zeros(n, bool)
        order = [c for c in f.columns]
        # absorbing: nan after event
        for t in range(1, T+1):
            idx = order.index(f'Y{t}')
            later = order[idx+1:]
            hit = ev | (f[f'Y{t}'].to_numpy() == 1)
            f.loc[hit, later] = np.nan
            ev = hit
    return f, cols_tv
