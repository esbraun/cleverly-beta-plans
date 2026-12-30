"""Coverage and variance ratio of each candidate, from the lines of pieces.py. python read.py FILES"""
import collections, json, sys
import numpy as np
from scipy.stats import t as T
rows = collections.defaultdict(list)
for p in sys.argv[1:]:
    for l in open(p):
        d = json.loads(l); rows[d['law'], d['n'], d['V'], d['ev'], d['kind'], d['scheme']].append(d)
print('law n V ev estimand scheme set | fits shown errors | kept share, fewest rows, share of mass in folds without the arm |')
print('   mean variance over simulated: main D F G | covers: main as reported, then Wald t for main D F G, and with the simulated variance | width over main: D F G')
for k, R in sorted(rows.items()):
    S = [d for d in R if d.get('shown')]
    sets = [('all', S), ('supported', [d for d in S if d['label'] == 'supported']), *((f'kept<{hi}', [d for d in S if lo <= d.get('kept', 9) < hi]) for lo, hi in ((0, .25), (.25, .4), (.4, .5), (.5, .6), (.6, .75)))]
    for tag, G in sets:
        if len(G) < 25 or (tag != 'all' and len(G) == len(S) and tag != 'supported'): continue
        g = lambda x: np.array([d[x] for d in G], float)
        psi, t = g('psi'), G[0]['t']; sv = psi.var(ddof=1); own = np.mean((g('lo') <= t) & (t <= g('hi')))
        line = ' '.join(map(str, k)) + f" {tag} | {len(R)} {len(G)} {sum('error' in d for d in R)}"
        q = T.ppf(.975, np.maximum(g('df'), 5)); cov = lambda v: np.mean(abs(psi-t) <= q*np.sqrt(v))
        vs = [g('var')] + ([g('D'), g('F'), g('G') if 'G' in G[0] else g('F')] if k[5] == 'fold' else [])
        ex = f"{g('kept').mean():.2f} {g('least').mean():.1f} {g('gone').mean():.3f} |" if k[5] == 'fold' else '|'
        if k[5] == 'fold' and 'G' in G[0]: line += f" withheld by df<5: {np.mean(g('dfG') < 5):.3f}"
        print(line, '|', ex, *(f'{v.mean()/sv:.2f}' for v in vs), f'| {own:.3f} |', *(f'{cov(v):.3f}' for v in vs[:3]), *(f'{np.mean(abs(psi-t) <= T.ppf(.975, np.clip(g("dfG"), 5, g("df").clip(5)))*np.sqrt(v)):.3f}' for v in vs[3:]), f'{np.mean(abs(psi-t) <= 1.96*sv**.5):.3f} |', *(f'{np.mean(np.sqrt(v/vs[0])):.3f}' for v in vs[1:]), f'| G at df>=5 covers {np.mean((abs(psi-t) <= T.ppf(.975, np.clip(g("dfG"), 5, g("df").clip(5)))*np.sqrt(vs[3]))[g("dfG") >= 5]):.3f}' if k[5] == 'fold' and 'G' in G[0] and np.any(g('dfG') >= 5) else '')
