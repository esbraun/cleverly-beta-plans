# Independent re-implementation of the offers law (own code, not importing offers.py internals)
import numpy as np, time
from cleverly.datasets import offers_truth
ex=lambda x:1/(1+np.exp(-x))
def sim(n, rng, rule):
    ten=rng.standard_normal(n)
    L=(rng.random(n)<ex(0.2+0.5*ten)).astype(int)
    D=np.zeros(n)
    for t in range(3):
        a=rule(L)  # 0 none 1 disc 2 ship
        D+= (a==1)&(L==1)
        L=(rng.random(n)<ex(-0.4+1.0*L+2.2*(a==1)+0.5*(a==2)+0.3*ten)).astype(int)
    py=ex(-0.9+2.0*L+0.4*ten-0.5*D+0.5*L*ten)
    return py  # use conditional mean (Rao-Blackwellised) for lower variance
rules={'none':lambda L:np.zeros_like(L),'discount':lambda L:np.ones_like(L),'shipping':lambda L:2*np.ones_like(L),
 'win_back':lambda L:np.where(L==0,1,0),'win_back_ship':lambda L:np.where(L==0,1,2)}
t=offers_truth(); t96=offers_truth(96); t200=offers_truth(200)
rng=np.random.default_rng(12345)
for k,r in rules.items():
    vals=[sim(2_000_000,rng,r) for _ in range(5)]
    v=np.concatenate(vals); m=v.mean(); se=v.std()/np.sqrt(len(v))
    print(f"{k:14s} truth48 {t['ey_regimen['+k+']']:.6f} truth96 {t96['ey_regimen['+k+']']:.6f} truth200 {t200['ey_regimen['+k+']']:.6f} indepMC {m:.6f} se {se:.6f} z {(m-t['ey_regimen['+k+']'])/se:+.2f}")
