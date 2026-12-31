from schema import *
from scipy.stats import beta,t
import numpy as np, re,ast,warnings
import pyarrow as pa,pyarrow.compute as pc
pa.set_cpu_count(1);pa.set_io_thread_count(1)
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
p=read(d,'properties','role cell clusters passed all_draw_ci_upper all_draw_coverage se_ratio_ci_lower se_ratio_ci_upper shown_coverage withheld_by_trigger withheld_draws failed_replicates'.split())
p=p[(p.role=='positive')&p.cell.str.contains('projection_log_ratio')].copy()
p['law']=p.cell.str.split('__').str[1]
p['J']=p.clusters.astype(int)
r=p[~p.passed]
folder=Path('plans/rows/X392/study-reading')
dg=(folder/'dg.py').read_text()
designs=set(ast.literal_eval('('+dg.split('J in(')[1].split(']')[0]))
print(designs)
for line in (folder/'diagnosis.txt').read_text().splitlines():
    if line.startswith('status'):print(line[:14],sum(ast.literal_eval(line[line.index('{'):]).values()))
miss=r[~r.apply(lambda row:(row.law,row.J) in designs,axis=1)]
print('missed',len(miss),miss.cell.tolist())
print(r.all_draw_ci_upper.max(),sum(r.se_ratio_ci_lower>1),sum(r.se_ratio_ci_upper<1),sum(r.failed_replicates>0))
print(r.nsmallest(1,'all_draw_coverage').T)
print('trigger',pd.Series([s for w in r.withheld_by_trigger for s in w.split(';')]).str.split('=',expand=True).rename(columns={0:'cause',1:'n'}).astype({'n':int}).groupby('cause').sum())
print(r[r.J==9].T)
rows=[]
for t1 in pq.ParquetFile(d/'property-audit-rows.parquet').iter_batches(columns=['estimate_cell','trigger','reference_df','estimate','truth','std_error','replicate','package_kind'],batch_size=16384,use_threads=False):
    w=t1.filter(pc.match_substring(t1.column(0),'projection_log_ratio'))
    if len(w):rows.append(w)
a=pa.Table.from_batches(rows).to_pandas(use_threads=False)
a=a[a.trigger.isna()].copy()
j=a.estimate_cell.str.split('__j').str[1].astype(int)
df=a.reference_df
print('df',len(a),sum(df<j-2),sum(df>j-2),df.min(),a.package_kind.value_counts())
z=(a.estimate-a.truth).abs()/a.std_error
change=(z<=t.ppf(.975,df))!=(z<=t.ppf(.975,j-2))
print('hits changed',sum(change),a[change].iloc[0].to_dict())

