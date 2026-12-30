import numpy as np
from scipy.stats import binom,betabinom
from tests.studies import thin_node_supplement as s
from tests.studies import thin_node_supplement_pilot as p
import warnings
warnings.simplefilter('ignore')
for name in ['rare_zero','rare_high','rare','rare_mid','rare_low']:
    c=s.CELLS[name]
    none=[]; cens=[]
    for i in range(2000):
        rng=np.random.default_rng(s.seed_of(p.STREAM,name,i))
        w=rng.binomial(1,.5,s.N)
        a=rng.binomial(1,np.where(w==1,*c.treated))
        rng.random(s.N)
        seen=rng.random(s.N)>.03
        if not a.any():none.append(i)
        elif not np.any(a*seen):cens.append(i)
    print(name,none,cens)
    if name=='rare_zero':
        for i in cens:
            f=s.draw(c,np.random.default_rng(s.seed_of(p.STREAM,name,i)))
            try:s.key_records(c,f)
            except Exception as e:print(i,int(f.A1.sum()),type(e).__name__,str(e)[:135])
            else:print(i,'success')
    n=c.replicates
    q=(1-.003*.97)**2000
    k=len(none)+len(cens)
    print('known',q,binom.sf(10,2000,q),binom.cdf(n//100,n,q),'predictive',betabinom.cdf(n//100,n,k+.5,2000-k+.5))
for n,k in [(2400,11),(2400,6),(4000,6),(6000,3)]:print(n,k,betabinom.cdf(n//100,n,k+.5,2000-k+.5))
