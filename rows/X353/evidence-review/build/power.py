import numpy as np,pandas as pd
from scipy.stats import binom
p=pd.read_csv('tmle/tests/studies/thin_node_supplement_pilot.csv')
r=np.random.default_rng(353)
def pred(n,k,t):
    return r.binomial(n,r.beta(k+.5,t-k+.5,50000))
joint=1.
for x in p.query("arm=='rule'").iloc[:10].itertuples():
    n=4000 if x.cell=='rare_mid' else 2400
    l=pred(n,x.lost,1000)
    f=pred(n-l,x.flagged,1000-x.lost)
    if x.cell=='primary':
        ok=binom.sf(pred(n,941,1000)-1,n,.9)<=.005
    else:
        h=pred(f,x.flagged_covered,x.flagged)
        ok=(binom.sf(h-1,f+l,.9)<=.005)&(l<=.01*n)
        if x.cell=='rare_mid':
            c=pred(h,627,690)
            ok &= binom.cdf(c+l,f+l,.9)<.005
    print(x.cell,round(ok.mean(),4))
    joint*=ok.mean()
print(round(joint,4))
