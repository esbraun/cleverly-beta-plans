from schema import *
import warnings, numpy as np, pyarrow as pa,pyarrow.compute as pc
from tests.studies import few_cluster_point_estimands as study
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
pa.set_cpu_count(1);pa.set_io_thread_count(1)
o='projection_log_ratio'
parts=[]
for t in pq.ParquetFile(d/'property-audit-rows.parquet').iter_batches(columns=['estimate_cell','replicate','n','requested_replicates'],batch_size=16384,use_threads=False):
    w=t.filter(pc.match_substring(t.column(0),o))
    if len(w):parts.append(w)
a=pa.Table.from_batches(parts).to_pandas(use_threads=False)
a['law']=a.estimate_cell.str.split('__').str[1]
a['j']=a.estimate_cell.str.split('__j').str[1].astype(int)
assert a.requested_replicates.eq(8000).all()
g=a.groupby(['law','j','replicate']).n
assert g.nunique().eq(1).all()
n=g.first()
assert len(n)==6300
for (law,j,r),k in n.items():
    seed=study.draw_seed(law,o,j,r,'property')
    expected=10*j if law.startswith('equal') else np.random.default_rng(seed).integers(2,19,size=j).sum()
    assert k==expected,(law,j,r,k,expected)
print(len(a),len(n),n.min(),n.max())
dispositions=study.CLAUSE_ONE_DISPOSITIONS
print('step',len(dispositions))
groups=read(d,'pilot-clause-one')
assert groups.licensed.eq(groups.worst_ratio<=.7).all()
lic=groups[(groups.kind=='log_crr_projection')&groups.licensed]
print(lic.groupby('family').law.agg(list).to_dict())
fp=read(d,'property-failures')
fr=fp[fp['class']=='NotReported']
assert fr.scenarios.str.contains('-plain-paf__').all() and fr.scenarios.str.count(';').eq(4).all()
print('whole failure',len(fp)-len(fr),'partial',len(fr))
q=read(d,'property-failure-accounting')
bad=q[~q.gate_passed].drop_duplicates('cell')
print('bad',bad.groupby('role').size(),bad.groupby(bad.cell.str.rsplit('__',n=1).str[0]).size().value_counts())
for z in (b,d):
    t=read(z,'property-timing')
    a=t[t.option==o]
    assert a.replicates.eq(8000).all()
    print('replacement timing',a.cpu_seconds.sum(),a.lost.sum(),len(a),t.lost.sum())

