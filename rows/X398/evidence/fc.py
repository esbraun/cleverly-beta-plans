"""Paired reading of few-cluster-longitudinal-designs. argv: tree-label first last out"""
import sys,warnings; warnings.filterwarnings("ignore")
import pandas as pd
from joblib import Parallel,delayed
from tests.studies import few_cluster_longitudinal_designs as D, clustered_panel_laws as law
def one(key,a,b):
    import warnings; warnings.filterwarnings("ignore")
    x=D.key_rows(key,stream="property",replicates=b,first=a,requested=b)
    lost=pd.DataFrame(x.attrs["lost"]); x.attrs={}
    keep=[c for c in x.columns if c!="cpu_seconds"]
    return x[keep],lost
if __name__=="__main__":
    lab,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    ks=[k for k in D.keys() if k[2] in tuple(int(v) for v in sys.argv[5].split(","))]
    r=Parallel(4,batch_size=1)(delayed(one)(k,a,b) for k in ks)
    pd.concat([x for x,_ in r]).to_parquet(f"{out}/{lab}.parquet"); pd.concat([l for _,l in r]).to_csv(f"{out}/{lab}-lost.csv",index=False)
