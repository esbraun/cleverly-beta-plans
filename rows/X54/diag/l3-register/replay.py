import sys,os,shutil,tempfile
for v in ("OMP","OPENBLAS","MKL"): os.environ[v+"_NUM_THREADS"]="1"
sys.path.insert(0,'.')  # run from a cleverly-tmle checkout
import warnings; warnings.simplefilter('ignore')
import pandas as pd, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tests.studies import few_cluster_longitudinal_designs as designs, few_cluster_longitudinal_looks as looks, few_cluster_longitudinal_msm as m
D=Path('tests/canonical/few_cluster_longitudinal_msm')
gates=None
def one(a):
    global gates
    key,fits=a
    if gates is None: gates=looks.gates_of(pd.read_csv(D/'pilot-gates.csv.gz'),m.S_L3)
    with tempfile.TemporaryDirectory() as t:
        r=designs.key_rows(key,stream=looks.stream_of(key),first=0,replicates=2,fits=tuple(fits),requested=2,spec=m.S_L3,exclude=looks.excluded(key,m.S_L3,gates),checkpoint=Path(t)/'c')
    r.attrs={}
    if not len(r): return key,None
    s=r.cell.str.rsplit('__',n=1); r=r.assign(estimate_cell=s.str[0],arm=s.str[1])
    p=r[r.arm=='t_reference'].set_index(['estimate_cell','replicate']); c=r[r.arm=='iid_t_control'].set_index(['estimate_cell','replicate'])
    p['iid_std_error']=c.std_error
    return key,p[['estimate','truth','std_error','iid_std_error','reference_df','trigger','kind','package_kind']].reset_index()
if __name__=='__main__':
    a=pd.read_parquet(D/'property-audit-rows.parquet',filters=[('replicate','<',2)])
    x=a.estimate_cell.str.extract(r'^(?P<fit>[^-]+)-(?P<design>[^-]+)-.*__(?P<sizes>[^_]+(?:_step)?)__j(?P<j>\d+)$'); a=a.join(x)
    keys={}
    for (d,s,j,f),_ in a.groupby(['design','sizes','j','fit']): keys.setdefault((d,s,int(j)),[]).append(f)
    print(len(keys),'keys',len(a),'rows',flush=True)
    out=[]
    with ProcessPoolExecutor(4) as ex:
        for i,(k,r) in enumerate(ex.map(one,sorted(keys.items()))):
            if r is not None: out.append(r)
            if i%100==0: print(i,flush=True)
    n=pd.concat(out); n.to_parquet('replay-new.parquet')
    j=a.merge(n,on=['estimate_cell','replicate'],how='outer',suffixes=('','_n'),indicator=True)
    print(j._merge.value_counts())
    for c in ('estimate','truth','std_error','iid_std_error','reference_df'):
        print(c,int((~((j[c]==j[c+'_n'])|(j[c].isna()&j[c+'_n'].isna()))).sum()), (j[c]-j[c+'_n']).abs().max())
    for c in ('trigger','kind'): print(c,int((j[c].fillna('')!=j[c+'_n'].fillna('')).sum()))
    j['none']=j.package_kind_n.isna(); j['one']=1
    q=j.drop_duplicates(['fit','design','sizes','j','replicate']); print(q.groupby('design').none.mean())
