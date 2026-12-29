# RUN1 and RUN2 are the folders with the unpacked outputs of the two reruns (W0..W7, V0..V7).
"""probe.py DRAWS OUT PROCS: refit the first DRAWS draws of every rerun configuration on the checkout and save them."""
import sys,os,tempfile,glob,re
for v in ("OMP","OPENBLAS","MKL"): os.environ[v+"_NUM_THREADS"]="1"
sys.path.insert(0,'.')
import warnings; warnings.simplefilter('ignore')
import pandas as pd
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from tests.studies import few_cluster_longitudinal_looks as looks, few_cluster_longitudinal_msm as m, few_cluster_longitudinal_designs as designs
D=Path('./tests/canonical/few_cluster_longitudinal_msm'); N=int(sys.argv[1]); OUT=Path(sys.argv[2]); OUT.mkdir(exist_ok=True,parents=True); gates=None
def one(a):
    global gates
    key,fits=a; f=OUT/(designs.key_label(key)+'.parquet')
    if f.exists(): return key
    if gates is None: gates=looks.gates_of(pd.read_csv(D/'pilot-gates.csv.gz'),m.S_L3)
    with tempfile.TemporaryDirectory() as t:
        r=designs.key_rows(key,stream=looks.stream_of(key),first=0,replicates=N,fits=tuple(fits),requested=N,spec=m.S_L3,exclude=looks.excluded(key,m.S_L3,gates),checkpoint=Path(t)/'c')
    lost=pd.DataFrame(r.attrs.get('lost',[])); r.attrs={}
    s=r.cell.str.rsplit('__',n=1); r=r.assign(estimate_cell=s.str[0],arm=s.str[1]); r[r.arm=='t_reference'].drop(columns=['cell','arm']).to_parquet(f)
    lost.to_csv(f.with_suffix('.lost.csv'),index=False); return key
if __name__=='__main__':
    keys={}
    for f in glob.glob('RUN1/W*/*/key.csv')+glob.glob('RUN2/V*/*/key.csv'):
        k=pd.read_csv(f)
        for x in k.itertuples(): keys.setdefault((x.design,x.sizes,int(x.clusters)),set()).add(x.fit)
    print(len(keys),sum(map(len,keys.values())),flush=True)
    todo=sorted(((k,sorted(v)) for k,v in keys.items()),key=lambda a:-len(a[1])*a[0][2])
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for i,_ in enumerate(as_completed([ex.submit(one,a) for a in todo])):
            _.result()
            if i%50==0: print(i,flush=True)
    print('finished')
