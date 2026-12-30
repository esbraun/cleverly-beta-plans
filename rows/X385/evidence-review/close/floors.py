import numpy as np
from collections import Counter
from cleverly._inference_status import LONGITUDINAL_ESTIMAND_FLOORS as F
from tests.studies import few_cluster_longitudinal_designs as D
from tests.studies import clustered_panel_laws as law
def mask(d,j,s):
    seed=D.draw_seed(d.name,'equal40',j,s,'property')
    x={k:v.to_numpy() for k,v in law.draw(d,j,'equal40',seed).items()}
    A=[]
    r=next(r for r in law.regimens(d) if r.name=='rule')
    ok=np.ones(len(x['W1']),bool)
    found=set()
    for t in range(1,d.nodes+1):
        a=x[f'A{t}']
        A.append(a)
        ok &= a==law.rule_level(r,d,t,x['W1'],x['W2'],x.get(f'L{t}',0))
        if t not in d.horizons(): continue
        for y in (['Y'] if d.outcome=='end' else
                  [f'Y{t}'] if d.outcome=='survival' else [f'R{t}',f'D{t}']):
            for k,z in [('r',ok),('s',np.all(np.isin(A,[0,d.top]),axis=0))]:
                live=z & np.isfinite(x[y])
                if not live.any() or not np.ptp(x[y][live]): continue
                for b in A:
                    for level in (0,d.top):
                        v=x[y][live & (b==level)]
                        if v.size and not np.ptp(v): found.add(k)
    return found
stats=Counter()
for d in law.DESIGNS_BY_NAME.values():
    if d.continuous: continue
    marks=[]
    cache={}
    for f in D.FAMILIES:
        def floor(k): return F[f,d.package,k]
        row=''
        for k in ('rule_mean','rule_contrast','stochastic_mean','stochastic_contrast'):
            j=floor(k)
            if j==40: row+='-'; continue
            for s in range(1000):
                if (j,s) not in cache: cache[j,s]=mask(d,j,s)
                if k[0] in cache[j,s]: row+='+'; break
            else: row+='.'
            stats[k,row[-1]]+=1
        for link in ('identity','log','logit'):
            b=floor('msm_'+link)<40
            row+='m' if b else '-'
            if b: stats['links',link]+=1
        if row[4]=='m' and '+' in row: stats['identity exposed']+=1
        marks.append(row)
    print(d.name,*marks,flush=True)
print(stats)
