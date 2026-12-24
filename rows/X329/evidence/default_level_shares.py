"""Refit every draw of one cell of ovb-limit-default-level with a sparse_arm_plugin status; print its in-scope shares over
reported draws, stored and new. Run on the X329 branch or later: `default_level_shares.py S5`."""
import os,sys,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); sys.path[:0]=[os.getcwd()]
import numpy as np,pandas as pd
from multiprocessing import Pool
from tests.studies import ovb_limit_default_level as d, ovb_limit_default_level_properties as dp
CELL=sys.argv[1]
def one(i):
    key=(CELL,i,dp.PROPERTY_REPLICATES[CELL]); return dp._replicate(key,dp._draw(key))
if __name__=="__main__":
    p=pd.read_parquet("tests/canonical/ovb_limit_default_level/property-replicates.parquet"); p=p[p.cell.str.startswith(CELL)]
    ids=sorted(p[p.status=="sparse_arm_plugin"].replicate.unique().tolist()); print(len(ids),"draws")
    with Pool(4) as q: new=pd.DataFrame([r for o in q.imap_unordered(one,ids,chunksize=4) for r in o])
    m=p.merge(new,on=["cell","replicate"],suffixes=("","_n"),how="left")
    c=m.dropna(subset=["in_scope_n"]); print("status after",c.status_n.value_counts().to_dict())
    num=[k for k in ("estimate","std_error","limit","reported_limit","truth","covered") if k in p.columns and k+"_n" in m]; print({k:float((c[k].astype(float)-c[k+"_n"].astype(float)).abs().max()) for k in num})
    m["ins"]=m.in_scope_n.fillna(m.in_scope).astype(float); print(p.columns.tolist())
    m=m[m.withheld==0]
    for cell,g in m.groupby("cell"):
        cov=g.covered.astype(float); print(cell,"share",round(g.in_scope.astype(float).mean(),4),"->",round(g.ins.mean(),4),"in-scope cov",round(cov[g.in_scope>.5].mean(),4),"->",round(cov[g.ins>.5].mean(),4))
