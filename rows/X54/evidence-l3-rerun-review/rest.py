"""The 2,384 configurations with no lost fit above their floor: how much coverage they can lose, and what the first rerun lost."""
import pandas as pd,numpy as np,json
a=pd.read_pickle('/tmp/ck/ret.pkl'); D='tests/canonical/few_cluster_longitudinal_msm/'
r=a[(~a.lossy)&(a.j>a.floor)]; print('configs',r.conf.nunique(),'cells',len(r)); print('room <.005/.01/.02',[(r.room<x).sum() for x in (.005,.01,.02)])
q=r[r.room<.012]; print(q.groupby(['key','j']).agg(floor=('floor','first'),room=('room','min'),cells=('room','size'),n=('n','sum'),df=('df','min')).round(4).to_string())
print('smallest reference df seen, probed cells above the floor'); print(r[r.n.notna()].groupby(['key','j']).agg(df=('df','min'),n=('n','sum'),room=('room','min')).sort_values('df').head(14).round(3).to_string())
n=pd.read_pickle('/tmp/ck/new.pkl'); o=pd.read_pickle('/tmp/ck/old.pkl'); R=set(json.load(open(D+'property-run.json'))['rerun']['configurations'])
p=pd.read_csv(D+'properties.csv',usecols=['cell','role','gated_decision','withheld_draws']); p=p[p.role=='positive']; p.index=p.cell.str.replace('__t_reference','')
x=n[n.conf.isin(R)].join(p.rename(columns={'gated_decision':'cov'})['cov']); x['w']=x.withheld_draws/x.decision_look
L=pd.read_parquet(D+'property-lost.parquet'); lc=set(L.fit+'-'+L.design+'__'+L.sizes+'__j'+L.clusters.astype(str)); x['lossy']=x.conf.isin(lc)
print('first rerun: withheld share of the coverage reds, min',x[x['cov']=='fail'].w.min(),'| control reds without a lost fit',((x.gated_decision=='fail')&~x.lossy).sum(),'| cells without a lost fit',(~x.lossy).sum())
