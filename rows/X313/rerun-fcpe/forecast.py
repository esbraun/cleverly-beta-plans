import pandas as pd, glob, numpy as np
from scipy.stats import t
w=pd.read_pickle('/tmp/fcpe_red.pkl'); w['ec']=w.cell.str.rsplit('__',n=1).str[0]
new=pd.concat([pd.read_parquet(f) for f in glob.glob('/tmp/fc/out/*.parquet')])
print(new.columns.tolist())
new=new[new.cell.str.endswith('__t_reference')].assign(ec=lambda d:d.cell.str.rsplit('__',n=1).str[0])
D='/home/user/cleverly-tmle/tests/canonical/few_cluster_point_estimands/'
old=pd.read_parquet(D+'property-audit-rows.parquet',columns=['estimate_cell','replicate','std_error','iid_std_error','estimate','reference_df'],filters=[('replicate','<',30)]).rename(columns={'estimate_cell':'ec'})
m=new.merge(old,on=['ec','replicate'],suffixes=('','_old')); print(len(new),len(m),'est same',np.nanmax(abs(m.estimate-m.estimate_old)))
g=m.dropna(subset=['std_error','std_error_old']).groupby('ec').agg(a=('std_error','mean'),b=('std_error_old','mean'),k=('replicate','size'))
g['r']=g.a/g.b
f=w.merge(g,on='ec'); f['up']=f.paired_positive_se_ratio_ci_upper*f.r; f['lo']=f.paired_se_ratio_ci_upper/f.r
f['clears']=(f.up<=1.2)
f['J']=f.J.astype(int); print(len(f),f.clears.sum())
print(f.groupby('J').agg(n=('clears','size'),clear=('clears','mean'),r=('r','median'),up=('up','median'),up90=('up',lambda x:x.quantile(.9))))
key=f.groupby(['cfg','opt','est']).agg(n=('clears','size'),left=('clears',lambda x:(~x).sum()),worst=('up','max'))
print(len(key),(key.left==0).sum()); hi=f[f.J>=9]; k2=hi.groupby(['cfg','opt','est']).clears.all(); print('J>=9 keys',len(k2),k2.sum())
print(f.groupby('cfg').agg(n=('clears','size'),clear=('clears','mean'),r=('r','median')))
print(f.groupby('est').agg(n=('clears','size'),clear=('clears','mean'),r=('r','median')).sort_values('clear').to_string()[:4000])
f.to_csv('/tmp/fc/forecast.csv',index=False)
a=new.dropna(subset=['std_error']).assign(J=lambda d:d.clusters)
print('coverage new by J',a.groupby('J').covered.mean().round(3).to_dict())
c=a.assign(ck=a.ec.str.extract(r'^(.*?)-')[0]).groupby(['ck','J']).covered.mean().unstack().round(3); print(c.to_string())
# the same draws under the committed rule, so the change in coverage is read without the noise between draws
o=pd.read_parquet(D+'property-audit-rows.parquet',columns=['estimate_cell','replicate','truth','estimate','std_error','reference_df'],filters=[('replicate','<',30)]).rename(columns={'estimate_cell':'ec'})
o['hit']=(abs(o.estimate-o.truth)<=o.std_error*t.ppf(.975,o.reference_df))
z=a.merge(o[['ec','replicate','hit']],on=['ec','replicate']); z['ck']=z.ec.str.extract(r'^(.*?)-')[0]
print('old and new coverage on the same draws'); print(z.groupby('J')[['hit','covered']].mean().round(3).T.to_string()); print(z.groupby('ck')[['hit','covered']].mean().round(3).to_string())
