import numpy as np, pandas as pd
from scipy.special import expit


def make(n, T, seed=20261114, survival=False, censor=False, event=-2.5, causes=1, extra=0, levels=2):
    """The J2d panel: two baseline covariates (plus ``extra`` noise columns X1.., drawn after
    everything else), one time-varying covariate per node after the first, one binary treatment per
    node, and an end-of-study outcome or an absorbing event per node. ``causes=2`` adds a competing
    event D<t> per node; ``censor`` adds monotone censoring C<t>. Both options draw after the default
    stream, so the default panel is the stage-0 panel of 2026-11-18.  Rev 9 (copy of ../tfix.py):
    ``causes=3`` adds a second competing event E<t>; ``levels`` > 2 redraws every treatment with that
    many levels from its own stream after everything else (the outcome law is unchanged)."""
    rng = np.random.default_rng(seed)
    d = {'W1': rng.normal(size=n), 'W2': rng.normal(size=n)}
    prevA = np.zeros(n); L = np.zeros(n)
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
            Yt = rng.binomial(1, expit(event + lin*0.5)).astype(float); d[f'Y{t}'] = Yt
    if not survival:
        d['Y'] = rng.binomial(1, expit(-0.4 + lin*0.5)).astype(float)
    extra_rng = np.random.default_rng([seed, 1])
    order = ['W1', 'W2']
    for t in range(1, T+1):
        if t >= 2:
            order.append(f'L{t}')
        order.append(f'A{t}')
        if censor:
            d[f'C{t}'] = extra_rng.binomial(1, 0.97, size=n).astype(float); order.append(f'C{t}')
        if survival:
            order.append(f'Y{t}')
            if causes >= 2:
                d[f'D{t}'] = (extra_rng.random(n) < 0.03).astype(float) * (1.0 - d[f'Y{t}']); order.append(f'D{t}')
            if causes >= 3:
                d[f'E{t}'] = (extra_rng.random(n) < 0.03).astype(float) * (1.0 - d[f'Y{t}']) * (1.0 - d[f'D{t}']); order.append(f'E{t}')
    if not survival:
        order.append('Y')
    for k in range(extra):
        d[f'X{k+1}'] = extra_rng.normal(size=n)
    if levels > 2:
        level_rng = np.random.default_rng([seed, 7])
        for t in range(1, T+1):
            d[f'A{t}'] = level_rng.integers(0, levels, size=n).astype(float)
    order = [f'X{k+1}' for k in range(extra)] + order
    f = pd.DataFrame({c: d[c] for c in order})
    if survival or censor:
        # Absorbing: nan after an event (any cause) or a censoring.
        stop = np.zeros(n, bool)
        for t in range(1, T+1):
            # Censored at t: nothing after C<t> is seen. An event at t: nothing after the node.
            if f'C{t}' in f.columns:
                cut = (f[f'C{t}'].to_numpy() == 0) & ~stop
                f.loc[cut, order[order.index(f'C{t}') + 1:]] = np.nan
                stop = stop | cut
            names = [c for c in (f'Y{t}', f'D{t}', f'E{t}') if c in f.columns]
            if names:
                hit = np.zeros(n, bool)
                for c in names:
                    hit |= f[c].to_numpy() == 1
                hit &= ~stop
                f.loc[hit, order[max(order.index(c) for c in names) + 1:]] = np.nan
                stop = stop | hit
    return f, cols_tv
