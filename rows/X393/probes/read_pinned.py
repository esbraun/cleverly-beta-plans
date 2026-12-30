"""The intervals that an open refit takes under submodel_alpha=.99: main's SE against the default fit's."""
import sys,json,glob
import numpy as np
D=sys.argv[1]
def L(p): return {(r['cell'],r['seed'],r['rare']):r for f in sorted(glob.glob(f'{D}/{p}-pinned-*')) if not f.endswith('.err') for l in open(f) for r in [json.loads(l)]}
M,U,A=L('main'),L('rule'),L('auto'); g={}
for k in M:
    if 'error' in M[k]['out'] or 'error' in A[k]['out']: continue
    for n,v in M[k]['out'].items():
        if v[3] is None: continue
        kept=U[k]['out'][n][3] is not None; a=A[k]['out'].get(n)
        q=g.setdefault((M[k]['full'],'kept' if kept else 'taken'),[]); q.append((np.sqrt(v[2]/a[2])-1,abs(v[0]-a[0])/np.sqrt(a[2])) if a and a[3] is not None else None)
for k,q in sorted(g.items()):
    e=np.array([x for x in q if x is not None]); print('full converged',k,'intervals',len(q),'default fit withholds',sum(x is None for x in q),
      'SE error quantiles 0 5 25 50 75 95 100',np.round(np.quantile(e[:,0],[0,.05,.25,.5,.75,.95,1]),3) if len(e) else '','beyond 1%%: %d, beyond 10%%: %d'%((abs(e[:,0])>.01).sum(),(abs(e[:,0])>.1).sum()) if len(e) else '','median shift/SE %.3f'%np.median(e[:,1]) if len(e) else '')
