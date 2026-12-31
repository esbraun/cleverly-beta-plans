from schema import *
import numpy as np, warnings,pyarrow as pa,pyarrow.compute as pc
from scipy.stats import t,beta
from tests.studies import few_cluster_point_estimands as study
from tests.studies.evidence.seeds import replicate_seed
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
pa.set_cpu_count(1);pa.set_io_thread_count(1)
o='projection_log_ratio'
s=read(d,'properties','cell role truth truth_min truth_max passed paired_se_ratio paired_se_ratio_ci_upper paired_positive_se_ratio_ci_upper shown_draws withheld_draws all_draw_coverage all_draw_ci_lower all_draw_ci_upper shown_coverage shown_ci_lower shown_ci_upper failed_replicates replicates requested_draws'.split())
s=s[s.cell.str.contains(o)].copy()
s['law']=s.cell.str.split('__').str[1]
s['estimand']=s.cell.str.split('-').str[2].str.split('__').str[0]
for law,g in s.groupby('law'):
    ref=study.truths(o,study.law(law))
    for col in ('truth','truth_min','truth_max'):assert np.allclose(g[col],g.estimand.map(ref),rtol=1e-12,atol=1e-12)
    print(law,ref)
assert (s.requested_draws==8000).all()
m=pd.read_parquet(d/'property-moments.parquet',use_threads=False)
m=m[m.cell.str.contains(o)].groupby('cell').sum()
for arm,g in s.groupby(s.cell.str.rsplit('__',n=1).str[1]):
    r=m.loc[g.cell.str.rsplit('__',n=1).str[0]].reset_index(drop=True)
    g=g.reset_index(drop=True)
    h=r['hits__'+arm]
    n=r['shown__'+arm]
    print(arm,len(g),sum(h),sum(n))
    for name,value in dict(shown_draws=n,withheld_draws=r.present-n,all_draw_coverage=h/8000,all_draw_ci_lower=beta.ppf(.005,h,8001-h),all_draw_ci_upper=beta.ppf(.995,h+1,8000-h),shown_coverage=h/n,shown_ci_lower=beta.ppf(.005,h,n+1-h),shown_ci_upper=beta.ppf(.995,h+1,n-h)).items():
        if not np.allclose(value,g[name],equal_nan=True,rtol=1e-10,atol=1e-12):print('diff',name,(value-g[name]).abs().max())
c=s[(s.role=='control')&~s.passed&(s.paired_se_ratio>=1)]
print('control>=1 fails',len(c),c.iloc[0][['cell','paired_se_ratio','paired_se_ratio_ci_upper']].to_dict())
a=read(d,'pilot-clause-one')
print('licensed',a[(a.kind=='log_crr_projection')&a.licensed].groupby(['family','estimand']).law.agg(list))
print(a[(a.kind.str.startswith('msm'))&a.licensed].groupby(['kind','estimand']).size())
print('pilot criterion differences',sum(a.licensed!=(a.worst_ratio<=.70)))
def readblock(z):
    rows=[]
    for batch in pq.ParquetFile(z/'property-audit-rows.parquet').iter_batches(columns=['estimate_cell','replicate','trigger','reference_df','truth','estimate','std_error','package_kind'],batch_size=16384,use_threads=False):
        w=batch.filter(pc.match_substring(batch.column(0),o))
        if len(w):rows.append(w)
    return pa.Table.from_batches(rows).to_pandas(use_threads=False)
a=readblock(d);old=readblock(b)
assert a[['estimate_cell','replicate']].equals(old[['estimate_cell','replicate']])
print('status transitions',pd.crosstab(old.trigger.fillna('shown'),a.trigger.fillna('shown')))
j=a.estimate_cell.str.split('__j').str[1].astype(int)
up=j>=np.where(a.estimate_cell.str.contains('stacked'),10,9)
print('above',up.sum(),'no package kind',a[up].package_kind.isna().sum())
a=a[a.trigger.isna()]
j=j.loc[a.index]
print('df smaller',sum(a.reference_df<j-2-1e-8),'shown',len(a))
z=(a.estimate-a.truth).abs()/a.std_error
print('audit hits',sum(z<=t.ppf(.975,a.reference_df)),sum(z<=t.ppf(.975,j-2)))
sizes=[np.random.default_rng(replicate_seed(study.STUDY,study.SCENARIO,i)).integers(2,19,size=10).sum() for i in range(3000)]
print('primary sizes',min(sizes),max(sizes),np.mean(sizes),sizes.count(100))

