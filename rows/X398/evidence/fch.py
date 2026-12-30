"""Fit committed property draws again with this tree. argv: spec(designs|msm) out first last keys.json"""
import sys,json,os,warnings; warnings.filterwarnings("ignore")
import pandas as pd
from joblib import Parallel,delayed
from tests.studies import few_cluster_longitudinal_designs as D
def spec(w):
    if w=="designs": return D.S_L2
    from tests.studies import few_cluster_longitudinal_msm as M; return M.S_L3
def one(w,out,key,a,b):
    import warnings; warnings.filterwarnings("ignore")
    p=f"{out}/{'-'.join(map(str,key))}-{a}-{b}.parquet"
    if os.path.exists(p): return
    x=D.key_rows(tuple(key),stream="property",replicates=b,first=a,requested=b,spec=spec(w))
    json.dump(x.attrs["lost"],open(p[:-8]+".lost.json","w"),default=str); x.attrs={}
    if "cell" not in x: x=pd.DataFrame({"cell":pd.Series(dtype=str),"replicate":pd.Series(dtype=int)})  # every draw lost
    x=x[x.cell.str.endswith("__t_reference")]; keep=[c for c in("cell","replicate","n","estimate","std_error","covered","reference_df","withheld","half_width","kind","package_kind","truth","cpu_seconds") if c in x]
    x[keep].to_parquet(p+".tmp"); os.replace(p+".tmp",p)
if __name__=="__main__":
    w,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(out,exist_ok=True)
    ks=json.load(open(sys.argv[5])); J=int(sys.argv[6]) if len(sys.argv)>6 else 4
    Parallel(J,batch_size=1)(delayed(one)(w,out,k,i,min(i+25,b)) for i in range(a,b,25) for k in ks)
