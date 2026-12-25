"""Pair the refits of probe-x319.py with the committed audit rows: python probe-x319-read.py OUT"""
import sys; import numpy as np,pandas as pd; from scipy import stats
D='tests/canonical/few_cluster_longitudinal_msm/'
n=pd.read_parquet(sys.argv[1]); s=n['cell'].str.rsplit('__',n=1); n=n.assign(estimate_cell=s.str[0],arm=s.str[1])
c=n[n.arm=='iid_t_control'].set_index(['estimate_cell','replicate']).std_error.rename('iid_new')
p=n[n.arm=='t_reference'].set_index(['estimate_cell','replicate'])[['estimate','std_error','reference_df','trigger','package_kind']].join(c).reset_index()
a=pd.read_parquet(D+'property-audit-rows.parquet',filters=[('replicate','<=',int(p.replicate.max()))])
j=p.merge(a,on=['estimate_cell','replicate'],suffixes=('_n',''),how='left',indicator=True); print(j._merge.value_counts().to_dict(),len(p),'max estimate move',(j.estimate_n-j.estimate).abs().max())
j=j[j._merge=='both']
crit=lambda d: stats.t.ppf(.975,np.where(np.isfinite(d),d,1e9))
j['r']=j.std_error_n/j.std_error; j['w']=j.std_error_n*crit(j.reference_df_n)/(j.std_error*crit(j.reference_df))
z=(j.estimate-j.truth).abs(); old=j.std_error.notna()&j.reference_df.notna(); new=j.std_error_n.notna()&j.reference_df_n.notna()
j['co']=old&(z<=j.std_error*crit(j.reference_df)); j['cn']=new&(z<=j.std_error_n*crit(j.reference_df_n)); j['lost']=old&~new; j['iid']=j.iid_new/j.iid_std_error
print('pairs',len(j),'newly withheld',j.lost.mean(),'covers old/new',j.co.mean(),j.cn.mean(),'gain',(j.cn&~j.co).sum(),'lose',(j.co&~j.cn).sum(),'of those shown',(j.co&~j.cn&~j.lost).sum())
print('trigger new',j.trigger_n.fillna('').value_counts().head(8).to_dict())
g=j.groupby('estimate_cell').agg(r=('r','median'),w=('w','median'),iid=('iid','median'),lost=('lost','mean'),n=('r','size'),co=('co','mean'),cn=('cn','mean')); print(g[['r','w','iid','lost']].describe(percentiles=[.01,.05,.5,.95,.99]).round(3).to_string())
q=pd.read_csv(D+'properties.csv',usecols=['cell','coverage_bound','se_ratio_bound','se_ratio','all_draw_coverage','paired_ratio_bound','gated_decision']); q[['estimate_cell','arm']]=q['cell'].str.rsplit('__',n=1,expand=True).values
t=q[q.arm=='t_reference'].set_index('estimate_cell').join(q[q.arm=='iid_t_control'].set_index('estimate_cell')[['se_ratio_bound','paired_ratio_bound']],rsuffix='_c')
g=g.join(t); g['sb']=g.se_ratio_bound_c*g.r; g['pb']=g.paired_ratio_bound_c*g.iid/g.r
print('SE upper bound >1.2 after shift',(g.sb>1.2).sum(),'before',(g.se_ratio_bound_c>1.2).sum(),'of',len(g),'| paired >.8 after',(g.pb>.8).sum(),'before',(g.paired_ratio_bound_c>.8).sum())
b=(g.sb>1.2)&~(g.se_ratio_bound_c>1.2); print(g[b][['r','sb','se_ratio_bound_c','n']].sort_values('sb').tail(25).to_string())
print('cells with lost',(g.lost>0).sum()); k=g[g.lost>0].index.str.extract(r'^([^-]+)-([^-]+)-.*__(j\d+)$'); print(k.value_counts().head(25).to_string())
print('narrower cells w<.98',(g.w<.98).sum(), g[g.w<.98][['r','w','coverage_bound','all_draw_coverage']].sort_values('w').head(15).to_string())
g['cov_old']=g.co; m=(g.w<.95)|(g.sb>1.15)
x=pd.Series(g.index[m]).str.extract(r'^(?P<fit>[^-]+)-(?P<design>[^-]+)-.*__(?P<sizes>[^_]+(?:_step)?)__j(?P<j>\d+)$').drop_duplicates()
if len(sys.argv)>2: x.to_csv(sys.argv[2],index=False)
print('suspect cells',m.sum(),'fits',len(x)); print(g[m][['n','r','w','cov_old','cn','coverage_bound','se_ratio_bound_c','sb']].sort_values('w').round(3).to_string() if len(sys.argv)>3 else '')
