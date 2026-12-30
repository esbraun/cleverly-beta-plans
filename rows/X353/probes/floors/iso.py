"""Replay 100 draws of one configuration and compare every estimate with the committed audit."""
import sys,warnings; warnings.simplefilter('ignore')
import numpy as np,pandas as pd,pyarrow.parquet as pq
sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X353/probes/floors')
from tests.studies import few_cluster_longitudinal_designs as S, few_cluster_longitudinal_looks as K
name,size,j=sys.argv[1],sys.argv[2],int(sys.argv[3]); fits=(sys.argv[4],); reps=int(sys.argv[5]); old=len(sys.argv)>6
key=(name,size,j); spec=S.S_L2
rows=S.key_rows(key,stream=K.stream_of(key),replicates=reps,requested=400,fits=fits,spec=spec,exclude=frozenset())
rows.attrs={}
a=S.audit_rows(rows,below=reps)
import pathlib
REF=pathlib.Path('/home/user/cleverly-tmle/tests/canonical/few_cluster_longitudinal_designs')
parts=[]
for p in sorted(REF.glob('property-audit*parquet')):
    for g in range(pq.ParquetFile(p).num_row_groups):
        t=pq.ParquetFile(p).read_row_group(g).to_pandas()
        c=t.estimate_cell
        t=t[c.str.startswith(f'{fits[0]}-{name}-')&c.str.endswith(f'__{size}__j{j}')&(t.replicate<reps)]
        if len(t): parts.append(t)
b=pd.concat(parts)
m=a.merge(b,on=['estimate_cell','replicate'],suffixes=('','_b'))
print(len(a),len(b),len(m),[c for c in b])
num=[c for c in b if c in a and b[c].dtype=='float64']
for c in num:
    d=(m[c]-m[c+'_b']).abs(); print(c,'differ',int((d>0).sum()),'>1e-9',int((d>1e-9).sum()),'max',d.max())
m['d']=(m.estimate-m.estimate_b).abs()
m['e']=m.estimate_cell.str.split('__').str[0].str.replace(f'{fits[0]}-{name}-','')
print(m[m.d>1e-9].groupby('e').d.agg(['size','max']).to_string()); print('draws',m[m.d>1e-9].replicate.nunique())
