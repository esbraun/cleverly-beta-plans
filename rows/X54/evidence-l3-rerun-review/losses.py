"""Finding 2: do the committed loss rows reconcile with the moments, and what do the reviewer's two mutations change?"""
import sys,json; sys.path.insert(0,'.')
import numpy as np,pandas as pd
D='tests/canonical/few_cluster_longitudinal_msm/'; B='/tmp/base/'
L=pd.read_parquet(D+'property-lost.parquet'); O=pd.read_parquet(B+'property-lost.parquet'); print(L.columns.tolist(),len(L),len(O)); print(L.head(3).to_string())
R=set(json.load(open(D+'property-run.json'))['rerun']['configurations'])
cf=lambda f:f.fit+'-'+f.design+'__'+f.sizes+'__j'+f.clusters.astype(str)
L['conf']=cf(L);O['conf']=cf(O); print('rerun losses',L.conf.isin(R).sum(),L[L.conf.isin(R)].conf.nunique(),'first run',O.conf.isin(R).sum()); print('retained rows equal',L[~L.conf.isin(R)].reset_index(drop=True).equals(O[~O.conf.isin(R)].reset_index(drop=True)))
m=pd.read_parquet(D+'property-moments.parquet',columns=['cell','block','present','rid1','rid2']); g=m.groupby('cell')[['present','rid1','rid2']].sum()
e=pd.Series(g.index,index=g.index).str.extract(r'^([^-]+-[^-]+)-(.*)(__[^_]+(?:_step)?__j[0-9]+)$'); g['conf']=e[0]+e[2]; g['est']=e[1]
t=pd.read_csv(D+'property-timing.csv'); t['conf']=cf(t); N=t.set_index('conf').replicates
def check(L):
    L=L.assign(estimand=L.estimand.fillna('')); w=L[L.estimand==''].groupby('conf').replicate.agg(['size','sum',lambda s:(s.astype(float)**2).sum()]); w.columns=['n','s','q']
    p=L[L.estimand!=''].groupby(['conf','estimand']).replicate.agg(['size','sum',lambda s:(s.astype(float)**2).sum()]); p.columns=['n','s','q']
    a=w.reindex(g.conf).fillna(0).to_numpy()+p.reindex(pd.MultiIndex.from_arrays([g.conf,g.est])).fillna(0).to_numpy()
    n=g.conf.map(N).to_numpy(float); return [(np.abs(x)>.5).sum() for x in (g.present.to_numpy()+a[:,0]-n, g.rid1.to_numpy()+a[:,1]-n*(n-1)/2, g.rid2.to_numpy()+a[:,2]-(n-1)*n*(2*n-1)/6)]
import time; s=time.time(); print('committed',check(L),round(time.time()-s,2),'s'); print('base losses',check(O)); print('no rerun losses',check(L[~L.conf.isin(R)]))
