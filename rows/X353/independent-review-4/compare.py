import pandas as pd,numpy as np
from pathlib import Path
f=Path('plans/rows/X353/probes/floors')
u=Path('scratch/read/union')
a=pd.read_csv('scratch/all.csv',index_col=0)
t=pd.read_csv(u/'gates.csv')
want=sorted(f'{r.fit}-{r.design}-{r.estimand}__{r.sizes}__j{r.clusters}' for r in t.itertuples() if r.gated and not r.deferred)
b=pd.read_csv(f/'six-cells.csv',index_col=0)
print(len(a),len(want),len(b),list(b.index)==want)
a=a.loc[want]
print(a.look.value_counts(),a.lost.value_counts())
print(a.nsmallest(5,'G1_pass_bound').G1_pass_bound.to_string(),a.nlargest(5,'C2_pass_bound').C2_pass_bound.to_string())
a[b.columns].to_csv('scratch/terminal.csv',float_format='%.4f',lineterminator='\n')
for k in b:
 if k in ['decision','look','lost']:
  print(k,(a[k]!=b[k]).sum());continue
 delta=b[k]-a[k]
 print(k,delta.min(),delta.max(),(b[k]!=a[k].round(4)).sum(),(delta.abs()>.0001).sum())
 print(delta.round(5).value_counts().head(4))
print(b.groupby(['look','lost']).lost_pass_bound.unique())
p=next((u/'keys').glob('*/property-moments.parquet'))
print(pd.read_parquet(p).columns)
print(pd.read_csv('tmle/tests/canonical/few_cluster_longitudinal_designs/pilot-cells.csv.gz',nrows=2).to_string())
print(t[t.gated & ~t.deferred].groupby(['design','sizes','estimand']).licensed.agg(['sum','size']).to_string())
for c in [a[b.columns].round(5),a[b.columns].round(5).round(4)]:
 data=c.to_csv(float_format='%.4f',lineterminator='\n')
 print('double',data.encode()==(f/'six-cells.csv').read_bytes(),sum(x!=y for x,y in zip(data.splitlines(),(f/'six-cells.csv').read_text().splitlines())))
