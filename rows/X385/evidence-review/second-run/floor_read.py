import pandas as pd
from scipy.stats import beta
q='ey_regimen[treat then continue if l2 positive]'
c=pd.read_parquet('/tmp/w/lib/tests/canonical/few_cluster_floor_ltmle/replicates.parquet'); D={'committed':c}
for w in ['lib','bld']: D[w]=pd.read_parquet(f'/tmp/w/rep/floor_{w}.parquet')
for w,d in D.items():
    for e,g in d.groupby('estimand'):
        h=int(g.covered.sum()); nn=g.ci_lower.isna().sum(); print(w,e[:45],len(g),h,'na',nn,'lo',round(beta.ppf(.005,h,len(g)-h+1),5),'shown',round(beta.ppf(.005,h,len(g)-nn-h+1),5),'se/sd',round(g.std_error.mean()/(g.estimate-g.truth).std(),4))
a,b=[D[w][D[w].estimand==q].set_index('replicate') for w in('lib','bld')]
print('ids',list(b.index[b.ci_lower.isna()]),'max diff est',abs(a.estimate-b.estimate).max(), 'committed diff',abs(a.estimate-c[c.estimand==q].set_index('replicate').estimate).max())
