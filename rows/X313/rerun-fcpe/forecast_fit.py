"""Refit audit draws 0..29 of every key with an over-wide red control, at the head commit."""
import os, sys, warnings
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
warnings.simplefilter("ignore")
import pandas as pd
from tests.studies import few_cluster_point_estimands as s
import cleverly; assert cleverly.__file__.startswith("/tmp/fc/"), cleverly.__file__
k=pd.read_pickle("/tmp/fcpe_keys.pkl").sort_values("s",ascending=False).reset_index(drop=True)
i,n=int(sys.argv[1]),int(sys.argv[2])
from pathlib import Path
order=range(len(k)) if i==0 else reversed(range(len(k)))
for j in order:
    r=k.iloc[j]; out=Path(f"/tmp/fc/out/{r.law}-{r.opt}-{r.J}.parquet"); mark=out.with_suffix(".lock")
    try: mark.touch(exist_ok=False)
    except FileExistsError: continue
    f=s.key_rows((r.law,r.opt,int(r.J)),stream="property",replicates=30)
    f=f.drop(columns=[c for c in f if f[c].map(type).nunique()>1 and f[c].dtype==object and c!="cell"],errors="ignore")
    f.to_parquet(out); print(r.law,r.opt,r.J,len(f),flush=True)
