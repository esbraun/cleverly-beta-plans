from schema import *
from tests.studies import few_cluster_point_estimands as study
import numpy as np,pyarrow as pa,pyarrow.compute as pc
pa.set_cpu_count(1);pa.set_io_thread_count(1)
o="projection_log_ratio"
seed=study.draw_seed("unequal_share",o,6,3874,"property")
frame=study.draw("unequal_share",6,o,seed)
print(seed,frame.groupby("A").Y.agg(['size','sum']),flush=True)
f=read(d,'property-failures')
lost={}
for r in f[f.scenarios.str.contains(o)].itertuples():
    for cell in r.scenarios.split(';'):
        if cell.endswith('__t_reference'):
            lost.setdefault(cell.split('/')[1].rsplit('__',1)[0],set()).add(r.replicates)
m=pd.read_parquet(d/'property-moments.parquet',use_threads=False)
m=m[m.cell.str.contains(o)]
for cell,g in m.groupby('cell'):
    ids=set(range(8000))-lost.get(cell,set())
    assert (g.present.sum(),g.rid1.sum(),g.rid2.sum())==(len(ids),sum(ids),sum(i*i for i in ids))
def block(z):
    rows=[]
    for t in pq.ParquetFile(z/'property-audit-rows.parquet').iter_batches(batch_size=16384,use_threads=False):
        w=t.filter(pc.match_substring(t.column(0),o))
        if len(w):rows.append(w)
    return pa.Table.from_batches(rows).to_pandas(use_threads=False).sort_values(['estimate_cell','replicate'])
a=block(d)
u=block(b)
print(a.trigger.value_counts(dropna=False),a.reference_df.value_counts(),flush=True)
for name,g in a.groupby('estimate_cell'):
    assert g.replicate.tolist()==sorted(set(range(100))-lost.get(name,set()))
print('changed',[(k,sum(~(a[k].eq(u[k])|(a[k].isna()&u[k].isna())))) for k in a],flush=True)
for law,g in a.groupby(a.estimate_cell.str.split('__').str[1]):
    r=study.key_moments(study.rebuild_rows(g),audit=100)
    l=r[r.block==0].set_index('cell')
    h=m[m.block==0].set_index('cell').loc[l.index]
    for k in l:
        assert np.allclose(l[k],h[k],equal_nan=True,rtol=1e-10,atol=1e-12*max(1,h[k].abs().max())),(law,k)
    print(law,len(l),flush=True)
