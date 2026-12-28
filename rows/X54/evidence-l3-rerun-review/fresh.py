"""Fresh-seed read of one exposed configuration on the reviewed code. No study draw is reused, and
nothing here enters the record. python fresh.py FIT DESIGN SIZES J FIRST LAST OUT"""
import os,sys,tempfile,warnings
for v in ("OMP","OPENBLAS","MKL"): os.environ[v+"_NUM_THREADS"]="1"
sys.path.insert(0,'.'); warnings.simplefilter('ignore')
from pathlib import Path
import pandas as pd
from tests.studies import few_cluster_longitudinal_designs as d, few_cluster_longitudinal_looks as lk, few_cluster_longitudinal_msm as m
fit,name,sizes,j,a,b,out=sys.argv[1:]; key=(name,sizes,int(j)); a,b=int(a),int(b)
g=lk.gates_of(pd.read_csv('tests/canonical/few_cluster_longitudinal_msm/pilot-gates.csv.gz'),m.S_L3)
r=d.key_rows(key,stream='x54-l3-review-check-fresh',first=a,replicates=b,fits=(fit,),requested=b,spec=m.S_L3,exclude=lk.excluded(key,m.S_L3,g))
lost=len(r.attrs.get('lost',[])) if hasattr(r,'attrs') else -1; r.attrs={}
r=r[r.cell.str.endswith('__t_reference')|r.cell.str.endswith('__iid_t_control')]
r.to_parquet(f'{out}/{fit}-{name}-{sizes}-{j}-{a}.parquet'); print(fit,key,a,b,'rows',len(r),'lost records',lost,flush=True)
