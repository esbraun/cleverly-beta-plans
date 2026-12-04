import pandas as pd, numpy as np
rng=np.random.default_rng(1)
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d=d[d.first_quartile & ~d.scenario.str.startswith('v2')]
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
for (sc,est),g in d.groupby(['scenario','estimand']):
    y=g.estimate.values; s=g.S.values; n=len(y); idx=rng.integers(0,n,(1000,n))
    bs=s[idx].mean(1)/y[idx].std(1,ddof=1); lo,hi=np.quantile(bs,[.005,.995])
    if lo<0.93 or hi>1.07: print(sc,est,'ratio %.3f 99%% (%.3f, %.3f)'%(s.mean()/y.std(ddof=1),lo,hi))
