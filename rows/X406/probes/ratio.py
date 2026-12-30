"""Mean variance over simulated variance with a bootstrap error. python ratio.py FILES"""
import json, sys
import numpy as np
from scipy.stats import t as T
R = [json.loads(l) for p in sys.argv[1:] for l in open(p)]; R = [d for d in R if d.get('shown')]
psi = np.array([d['psi'] for d in R]); r = np.random.default_rng(1)
for k, name in (('var', 'today'), ('G', 'new')):
    v = np.array([d[k] for d in R]); b = []
    for _ in range(2000):
        i = r.integers(0, len(R), len(R)); b.append(v[i].mean()/psi[i].var(ddof=1))
    q = T.ppf(.975, np.maximum([min(d['df'], d['dfG']) if k == 'G' else d['df'] for d in R], 5))
    c = np.mean(abs(psi-R[0]['t']) <= q*np.sqrt(v))
    print(f"{name}: {len(R)} fits, ratio {v.mean()/psi.var(ddof=1):.4f} (error {np.std(b):.4f}), Wald coverage {c:.4f} (error {(c*(1-c)/len(R))**.5:.4f})")
w = np.array([(d['G']/d['var'])**.5 for d in R]); print(f"width new over today {w.mean():.4f} (error {w.std()/len(w)**.5:.4f})")
