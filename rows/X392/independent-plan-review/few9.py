"""Paired replay of registered draws of few_cluster_point_estimands, known fits, main vs plan."""
import sys;sys.path.insert(0,"../cleverly-tmle")
from h import *
from joblib import Parallel,delayed
from collections import defaultdict
from tests.studies import few_cluster_point_estimands as few
O="projection_log_ratio"
def one(name,J,j,M=("base","blend","shrink")):
    import h;S=h.S
    d=few.draw(name,J,O,few.draw_seed(name,O,J,j,"property"))
    S["y"]=d.Y.to_numpy(float);S["ginv"]=1/np.where(d.A==1,d.g1,d.g0);S["c"]=d.cluster.to_numpy(int);out=[]
    for f in("tmle_in_sample_known","tmle_stacked_known"):
        r={}
        for m in M:
            S["mode"]=m;r[m]={x["cell"]:x for x in few.fit_rows(f,O,name,J,j,d,requested=8000)}
        for c in r["base"]:
            if c.endswith("__t_reference"):
                out.append([f[5:-6],name,J,j,c.split("[")[1].split("]")[0]]+[z for m in M for z in(int(r[m][c]["covered"]),int(r[m][c].get("withheld",0)),r[m][c]["std_error"])])
    return out
if __name__=="__main__":
    import pickle,time
    a,b=int(sys.argv[1]),int(sys.argv[2]);laws=sorted({n for f,o,n,c in few.grid() if o==O});t=time.time()
    r=[y for x in Parallel(4,batch_size=8)(delayed(one)(n,J,j) for j in range(a,b) for n in laws for J in(9,10)) for y in x]
    df=pd.DataFrame(r,columns="fit law J j coef c0 w0 s0 c1 w1 s1 c2 w2 s2".split());df.to_pickle(f"few9_{a}_{b}.pkl");print(len(df),time.time()-t)
