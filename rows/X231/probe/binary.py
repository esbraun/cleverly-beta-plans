"""X231 paired probe: a binary outcome near the floor, where an unclustered SNMM reads the normal reference.

The audit's in-class law with a Bernoulli outcome. A2 = 0 is rare at A1 = 1, with K >= 6 rows; the
blips are 0.1 and 0.1 + 0.2 A1 with a direct effect of 0.1 of A1.
"""
import sys, warnings, json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
from scipy.stats import binom
from cleverly.exceptions import CleverlyError
from cleverly.inference.influence import influence_variance
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean
P = .0005141505829491666; N = 2000; TRUTH = np.array([.1 + .0, .1, .2]); NAMES = ('blip[A1:1:intercept]', 'blip[A2:1:intercept]', 'blip[A2:1:A1]')
def frame(rng):
    # P(A1 = 1 | W) = .25 + .5 W, P(A2 = 0 | A1 = 1) = 2P, P(A2 = 1 | A1 = 0) = .5, K | K >= 6
    st = np.array([(w, a, b) for w in (0, 1) for a in (0, 1) for b in (0, 1)]); w, a, b = st.T
    p = .25 + .5 * w; g = np.where(a == 1, 1 - 2 * P, .5)
    joint = .5 * np.where(a == 1, p, 1 - p) * np.where(b == 1, g, 1 - g); hit = (a == 1) & (b == 0); m = joint[hit].sum()
    k = max(int(binom.ppf(rng.uniform(binom.cdf(5, N, m), 1), N, m)), 6)
    idx = np.r_[rng.choice(8, k, p=joint * hit / m), rng.choice(8, N - k, p=joint * ~hit / (1 - m))]
    w, a, b = st[rng.permutation(idx)].T; l = rng.binomial(1, .3 + .4 * w)
    y = rng.binomial(1, .15 + .1 * w + .1 * l + .1 * a + (.1 + .2 * a) * b)
    import pandas as pd
    return pd.DataFrame(dict(W=w, A1=a, L2=l, A2=b, Y=y)), k
def one(i):
    rng = np.random.default_rng([231231, i]); f, k = frame(rng)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            r = StructuralNestedMean(blip_features={1: [], 2: ['A1']}, outcome_learner=GLM(family='binomial'), treatment_learner=GLM(family='binomial'), n_folds=5, random_state=i, simultaneous=False).fit(f, outcome='Y', treatment=['A1', 'A2'], baseline=['W'], time_varying=[[], ['L2']])
    except CleverlyError as e: return dict(err=str(e)[:70])
    out = {}
    for j, name in enumerate(NAMES):
        e = r[name]; c = r.psi_curve[:, j]; plain = replace(e, influence_curve=c, variance=influence_variance(c))
        t = replace(e, curve_t_reference=True)
        out[name] = [e.psi - TRUTH[j]] + [v for x in (plain, e, t) for v in (x.std_error, float(x.ci[0] <= TRUTH[j] <= x.ci[1]), x.ci[1] - x.ci[0])]
    return dict(k=k, scale=str(r[NAMES[0]].interval_scale), e=out)
if __name__ == '__main__':
    from collections import Counter
    R = int(sys.argv[1])
    with ProcessPoolExecutor(4) as ex: rows = list(ex.map(one, range(R), chunksize=20))
    json.dump(rows, open('/tmp/x231_binary.json', 'w')); ok = [x for x in rows if 'e' in x]
    print('returned', len(ok), 'of', R, Counter(x['err'] for x in rows if 'err' in x).most_common(3), Counter(x['scale'] for x in ok))
    for name in NAMES:
        a = np.array([x['e'][name] for x in ok]); sd = a[:, 0].std()
        print(name, 'bias/sd', round(a[:, 0].mean() / sd, 3))
        for q, arm in enumerate(('plain', 'corrected', 'corrected, curve df')):
            s, c, w = a[:, 1 + 3 * q:4 + 3 * q].T; print(f'   {arm:20s} coverage {c.mean():.4f}  rms SE ratio {np.sqrt((s**2).mean()) / sd:.3f}  width {w.mean():.3f}')
