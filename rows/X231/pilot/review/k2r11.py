import pandas as pd,numpy as np
from scipy.stats import beta
T=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/snmm_cell_floor/primary/reps.csv.gz',low_memory=False).groupby('law').truth.agg(['min','max']);print(T.to_string())
for arm in ('spline_k2_r11','glm_k2_r11'):
    r=pd.read_csv(f'/home/user/cleverly-tmle/tests/canonical/snmm_few_folds/primary/kept/{arm}.csv.gz',low_memory=False)
    if arm.startswith('sp'): print(list(r.columns))
    r['truth']=r.law.map(T['min']);print('truth check',((((r.ci_lower<=r.truth)&(r.truth<=r.ci_upper))==r.covered.astype(bool))).mean())
    r=r[r.estimate.notna()&r.ci_lower.notna()]
    for lo_,hi_ in ((5,10),(10,20)):
      for law in ('r04','complement','product'):
        g=r[(r.law==law)&(r.n==500)&(r.k_eff>=lo_)&(r.k_eff<hi_)]
        f=np.sqrt(1/(1-1/g.k_eff));c0=((g.ci_lower<=g.truth)&(g.truth<=g.ci_upper)).mean()
        for tag,ff in (('full',f),('half of the widening',1+(f-1)/2)):
            L=g.estimate-(g.estimate-g.ci_lower)*ff;U=g.estimate+(g.ci_upper-g.estimate)*ff
            h=int(((L<=g.truth)&(g.truth<=U)).sum());n=len(g)
            print(arm,law,(lo_,hi_),n,'plain',round(c0,4),tag,round(h/n,4),'99% at 7200',np.round([beta.ppf(.005,h/n*7200,7200-h/n*7200+1),beta.ppf(.995,h/n*7200+1,7200-h/n*7200)],4))
