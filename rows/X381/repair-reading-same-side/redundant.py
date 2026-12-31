"""Exactly redundant pairs in identical clusters, against main: the new check may only refuse what was lost.
argv: which part (k = values, spread, weights)."""
from lib import *
from collections import Counter
part=sys.argv[1]; seen=Counter(); rows=[]
def fit(tag,d,scale,**k):
    o=read(d,scale,cluster='psu',**k); print(TREE,*tag,scale,o[0],'%.10e %.1e'%o[1:3],o[3],flush=True)
def stack(one,j): 
    return pd.concat([one]*j,ignore_index=True).assign(psu=np.repeat(np.arange(j),len(one)))
def one_of(k,seed,m=None,spread=1.,binary=True):
    v=np.linspace(-1,1,k)*spread if seed%2==0 else np.sort(np.random.default_rng(seed).choice(np.arange(-8,9),k,replace=False))/8*spread
    return frame(pattern(m or 12*k,*v),seed=seed,binary=binary)
PAIRS={'minus':lambda s:-s,'offset':lambda s:s+.25,'affine':lambda s:.5*s+.125}
if part=='k':
    for k in (2,3,4,5):
        for seed in (4,5):
            for name,f in PAIRS.items():
                for scale in SCALES:
                    d=stack(one_of(k,seed),40); fit(('k=%d seed=%d'%(k,seed),name),d.assign(Z=f(d.S)),scale)
    for seed in (4,5):   # four cells, not linear, both scores of three or four values
        d=stack(one_of(4,seed),40); r=d.S.rank(method='dense').to_numpy()
        for name,m in (('swap',{1:.5,2:-.25,3:.75,4:0.}),('square',{1:.25,2:.0,3:.0,4:1.})):
            for scale in SCALES: fit(('4cells seed=%d'%seed,name),d.assign(Z=[m[int(x)] for x in r]),scale)
if part=='spread':
    for spread in (.01,.03,.1,.3,1.,3.):
        for name in ('minus','offset'):
            for seed in (4,5):
                d=stack(one_of(6,seed,60,spread),40); fit(('spread=%g seed=%d'%(spread,seed),name),d.assign(Z=PAIRS[name](d.S)),'log_ratio')
if part=='weights':
    for f in (1e2,1e5,1e6,1e8):
        for j in (40,81):
            for seed in (5,7):
                for name in ('minus','offset'):
                    d=stack(one_of(2,seed,30),j); d['wt']=np.where(d.S==d.S.max(),1.,f)
                    for scale in SCALES: fit(('w=%g j=%d seed=%d'%(f,j,seed),name),d.assign(Z=PAIRS[name](d.S)),scale,weights='wt')
