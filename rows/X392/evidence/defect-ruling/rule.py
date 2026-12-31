import pandas as pd,numpy as np
from scipy.stats import t
C=['fit','law','clusters','rep','est','psi','se','status','low','high']
R=pd.read_csv('tests/diagnostics/x392_withheld_intervals/reading.csv')
S=pd.read_csv('tests/canonical/few_cluster_point_estimands/properties.csv')
S=S[(S.role=='positive')&S.cell.str.contains('-projection_log_ratio-',regex=False)]
truth={}
for c,v in zip(S.cell,S.truth):
    f,rest=c.split('-projection_log_ratio-');e,l,j,_=rest.split('__');truth[f,l,int(j[1:]),e]=v
red={(r.fit,r.law,r.clusters,r.estimand) for r in R.itertuples() if r.red}
for v in('before','after'):
    d=pd.DataFrame(pd.read_pickle(f'x392-diagnosis/{v}.pkl'),columns=C);d=d[d.est!='']
    d=d[[k in red for k in zip(d.fit,d.law,d.clusters,d.est)]]
    d['truth']=[truth[k] for k in zip(d.fit,d.law,d.clusters,d.est)]
    q=t.ppf(.975,d.clusters-2);w=d.low.isna()
    d['hit']=np.where(w,(d.psi-d.truth).abs()<=q*d.se,(d.low<=d.truth)&(d.truth<=d.high))
    print(v,'withheld',w.sum(),d[w].status.value_counts().to_dict(),'nan se',d.se.isna().sum(),'hit of withheld if reported',round(d[w].hit.mean(),3))
    a=d.groupby(['fit','law','clusters','est']).hit.mean();print('if nothing withheld: mean,min',a.mean().round(3),a.min(),'cells<.9:',(a<.9).sum())
S['fam']=S.cell.str.split('-').str[0]
for k in('se_ratio','shown_se_ratio'):print(k,S[S.shown_se_ratio.notna()].groupby('clusters')[k].agg(['min','median','max']).round(3).to_string())
