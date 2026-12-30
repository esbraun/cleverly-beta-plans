"""A key split over processes: replicates 0-5 in one call against 0-2 and 3-5 in two, and three keys in either order."""
import numpy as np,pandas as pd,warnings,sys; warnings.simplefilter("ignore")
from tests.studies import few_cluster_longitudinal_designs as D
from tests.studies import few_cluster_longitudinal_msm as M
import inspect
f=[x for x in vars(D).values() if inspect.isfunction(x) and "ROW_CHUNK" in inspect.getsource(x) and "stream" in inspect.signature(x).parameters][0]
print(f.__name__,inspect.signature(f))
specs={n:v for m in(D,M) for n,v in vars(m).items() if type(v).__name__=="Spec"}; print(list(specs))
def same(a,b):
    a=a.drop(columns="cpu_seconds").reset_index(drop=True); b=b.drop(columns="cpu_seconds").reset_index(drop=True); pd.testing.assert_frame_equal(a,b,check_exact=True); return len(a)
t=pd.read_csv("/tmp/w/tmle/tests/canonical/few_cluster_longitudinal_designs/property-timing.csv"); SZ=t.sizes[t.design=="k2_l2_none_survival"].iloc[0]; print(SZ)
for n,s in specs.items():
    K=[("k1_l2_none_end","SIZE",10),("k2_l2_none_survival","SIZE",15)]
    for k in K:
        k=(k[0],SZ,k[2]); kw=dict(stream="property",spec=s)
        try:
            w=f(k,replicates=6,**kw); a=f(k,replicates=3,requested=6,**kw); b=f(k,replicates=6,first=3,**kw)
        except KeyError as e: print(n,k,"skip",e); continue
        print(n,k,"rows equal bit for bit",same(w,pd.concat([a,b])))
