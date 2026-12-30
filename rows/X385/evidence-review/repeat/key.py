import csv,gzip,numpy as np,pandas as pd,pyarrow.parquet as pq,pyarrow.compute as pc
from pathlib import Path
from tests.studies import few_cluster_longitudinal_designs as D,few_cluster_longitudinal_looks as L,few_cluster_moments as M
p=Path('tmle/tests/canonical/few_cluster_longitudinal_designs')
key=('k2_l2_none_survival','equal40',8)
def match(r):return (r["design"],r["sizes"],int(r["clusters"]))==key
gates={L.stem_of(r['fit'],key[0],r['estimand'],*key[1:]):L.Gate(*(r[j].lower()=='true' for j in ('gated','licensed','heavy','deferred'))) for r in csv.DictReader(gzip.open(p/'pilot-gates.csv.gz','rt')) if match(r)}
def read(file,col):
 chunks=[]
 for f in p.glob('property-'+file+'*.parquet'):
  for b in pq.ParquetFile(f).iter_batches(batch_size=4096,use_threads=False):
   x=b.column(col)
   ids=pc.and_(pc.match_substring(x,'-'+key[0]+'-'),pc.ends_with(x,'__equal40__j8'))
   if pc.any(ids).as_py(): chunks.append(b.filter(ids).to_pandas(use_threads=False))
 return pd.concat(chunks,ignore_index=True)
m=read('moments','cell'); looks=read('looks','cell')
timing=pd.read_csv(p/'property-timing.csv')
lost=pd.read_parquet(p/'property-lost.parquet')
def select(df):return df[(df.design==key[0])&(df.sizes==key[1])&(df.clusters==8)]
files=L.KeyFiles(looks=looks,moments=m,lost=select(lost),timing=select(timing))
print(len(m),len(looks),len(files.lost),L.key_differences(key,files,spec=D.S_L2,gates=gates.__getitem__),flush=True)
cell="ltmle_cross_fitted_known-k2_l2_none_survival-risk_regimen[rule @ t=2]__equal40__j8"
audit=read("audit-rows","estimate_cell")
a=audit[audit.estimate_cell==cell]
b=m[(m.cell==cell)&(m.block==0)].iloc[0]
def moments(a):
 rows=D.rebuild_rows(a)
 return L.reshift(M.moments(M.wide(rows,arms=L.ARM_NAMES),arms=L.ARM_NAMES,audit=100),pd.Series({cell:b['shift']})).iloc[0]
before=moments(a)
print(len(a),before['np'],b['np'],max(abs(b[k]-before[k]) for k in M.SET_COLUMNS),flush=True)
law=D.law; des=law.DESIGNS_BY_NAME[key[0]]
rule=next(r for r in law.regimens(des) if r.name=='rule')
flag=[]
for i in range(100):
 f=law.draw(des,8,key[1],D.draw_seed(*key,i,'property'),latent='scaled')
 if not i:print(f.columns,flush=True)
 keep=np.isfinite(f.Y2)
 for j in (1,2):
  keep &= f[f'A{j}']==law.rule_level(rule,des,j,f.W1.to_numpy(),f.W2.to_numpy(),np.zeros(len(f)) if j==1 else f.L2.to_numpy())
 if any(f.Y2[keep&(f[k]==v)].nunique()==1 for k in ('A1','A2') for v in [0,1]):flag.append(i)
mask=a.replicate.isin(flag)
old=moments(a[mask]);new=moments(a[mask].assign(trigger='other'))
after=moments(a.assign(trigger=a.trigger.where(~mask,'other')))
print(len(flag),[(j,b[j],after[j]) for j in ['np','nq','hits__t_reference','hits__iid_t_control','scmin','scmax','sitmax']])
print(max(abs(after[k]-(b[k]+(new[k]-old[k]))) for k in [*M.SET_COLUMNS,'pd1','pd2','pd3','pd4']))
