"""How far rounding alone lifts the paired SE in identical clusters, and how often a redundant pair is then refused.
argv: group. Pairs are exactly linear (S on a 1/8 grid), so nothing is lost."""
from lib import *
import inspect
from collections import Counter
g=sys.argv[1]
if hasattr(ec,'_PAIR_ROUNDING'):
    raw=ec._pair_lost; ns=vars(ec).copy(); seen=[]
    exec(inspect.getsource(raw).replace('if own <= _PAIR_ROUNDING:','global OWN; OWN=own\n    if own==0:'),ns)
    def spy(*x):
        r=raw(*x); u=ns['_pair_lost'](*x); seen.append((x[-1],ns['OWN']/2.22e-16,r[0],u[1])); return r
    ec._pair_lost=spy
else: seen=[]
k,m,j,scale={'a':(4,40,40,'log_ratio'),'b':(5,60,80,'log_ratio'),'c':(8,96,40,'log_ratio'),'d':(5,60,80,'difference'),'e':(2,30,80,'log_ratio'),'f':(5,60,400,'log_ratio')}[g]
c=Counter(); own=[]; bad=[]
for seed in range(40 if g!='f' else 12):
    rng=np.random.default_rng(seed); v=np.sort(rng.choice(np.arange(-12,13),k,replace=False))/8
    one=frame(pattern(m,*v),seed=seed,binary=seed%2==0)
    d=pd.concat([one]*j,ignore_index=True).assign(psu=np.repeat(np.arange(j),m))
    for name,z in (('minus',-d.S),('offset',d.S+.25)):
        seen.clear(); o=read(d.assign(Z=z),scale,cluster='psu'); c[o[0]]+=1
        if seen:
            own.append(seen[-1][1])
            if o[0]=='refused': bad.append((seed,name,'held %s own %.1f eps share %.1g ratio %.2g'%seen[-1]))
print(TREE,g,(k,m,j,scale),dict(c),'own/eps quantiles',np.round(np.quantile(own,[0,.25,.5,.75,.9,1]),3) if own else ''); print(*bad[:12],sep='\n')
