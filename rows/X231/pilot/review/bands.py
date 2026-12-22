"""Project the correction on the committed cell-floor draws: node-2 target, variance x 1/(1-1/K~) with K~ = k_eff."""
import pandas as pd,numpy as np
from scipy.stats import beta,binom
r=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/snmm_cell_floor/primary/reps.csv.gz',low_memory=False)
r=r[r.std_error.notna()&r.estimate.notna()&(r.k_eff>=5)&(r.k_eff<20)]
r['b']=np.where(r.k_eff<10,'5-10','10-20')
out=[]
for (b,arm,law,n),g in r.groupby(['b','arm','law','n']):
    sd=g.estimate.std();e=g.estimate-g.truth;f=np.sqrt(1/(1-1/g.k_eff))
    plain=np.sqrt((g.std_error**2).mean())/sd;corr=np.sqrt(((g.std_error*f)**2).mean())/sd
    lo=g.estimate-(g.estimate-g.ci_lower)*f;hi=g.estimate+(g.ci_upper-g.estimate)*f
    c=((lo<=g.truth)&(g.truth<=hi)).mean()
    rng=np.random.default_rng(0);B=[]
    x=g.estimate.to_numpy();s=(g.std_error*f).to_numpy()**2
    for _ in range(400):
        i=rng.integers(0,len(x),len(x));B.append(np.sqrt(s[i].mean())/x[i].std())
    out.append((b,arm,law,n,len(g),round(((g.ci_lower<=g.truth)&(g.truth<=g.ci_upper)).mean(),4),round(c,4),round(plain,3),round(corr,3),*np.quantile(B,[.005,.995]).round(3)))
d=pd.DataFrame(out,columns='band arm law n R cov_plain cov_corr rms_plain rms_corr lo hi'.split())
print(d[(d.arm!='glm_k1')&(d.band=='5-10')].to_string())
print(d[(d.arm!='glm_k1')].groupby(['band','arm'])[['cov_plain','cov_corr','rms_plain','rms_corr']].agg(['mean','min','max']).round(3).to_string())
