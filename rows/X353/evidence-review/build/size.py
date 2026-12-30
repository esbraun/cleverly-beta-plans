import numpy as np,pandas as pd
from scipy.stats import binom,beta
p=pd.read_csv('tmle/tests/studies/thin_node_supplement_pilot.csv')
r=np.random.default_rng(353)
for name in ('rare_mid','rare','rare_zero'):
    x=p[(p.cell==name)&(p.arm=='rule')].iloc[0]
    n=4000 if name=='rare_mid' else 2400
    a,b,c=x.flagged_covered,x.flagged,x.lost
    probs=r.dirichlet(np.array([a,b-a,c,1000-b-c])+.5,50000)
    h,m,l,_=r.multinomial(n,probs).T
    base=binom.sf(h-1,h+m,.9)<=.005
    safe=(binom.sf(h-1,h+m+l,.9)<=.005)&(l<=n*.01)
    print(name,base.mean(),safe.mean(),(l>n*.01).mean())
k=np.arange(1,736)
low=(2*.005**(1/k)-1)*k/735
print('gain',round(low[62],5),round(binom.pmf(k,735,.085)[low>.085].sum(),4),
      round(beta.ppf(.005,63,673),5))
