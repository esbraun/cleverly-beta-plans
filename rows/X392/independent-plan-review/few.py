"""Paired replay of registered draws of few_cluster_point_estimands, known fits, main vs plan."""
import sys;sys.path.insert(0,"../cleverly-tmle")
from h import *
from joblib import Parallel,delayed
from collections import defaultdict
from tests.studies import few_cluster_point_estimands as few
O="projection_log_ratio"
def one(name,J,j):
    import h;S=h.S  # the worker's own module state, not a pickled copy
    d=few.draw(name,J,O,few.draw_seed(name,O,J,j,"property"))
    pc=[c for c in d if c.startswith("p") or c.startswith("g")]
    S["y"]=d.Y.to_numpy(float);S["ginv"]=1/np.where(d.A==1,d.g1,d.g0);out=[]
    for f in("tmle_in_sample_known","tmle_stacked_known"):
        r={}
        for m in("base","blend"):
            S["mode"]=m;S["log"].clear()
            try:r[m]={x["cell"]:x for x in few.fit_rows(f,O,name,J,j,d,requested=8000)}
            except Exception as e:r[m]=repr(e)[:90]
        if any(isinstance(v,str) for v in r.values()):out.append((f,name,J,"err",r));continue
        for c,a in r["base"].items():
            if c.endswith("__t_reference"):
                b=r["blend"][c];out.append((f,name,J,c.split("[")[1].split("]")[0],int(a["covered"]),int(b["covered"]),int(a.get("withheld",0)),int(b.get("withheld",0)),a["std_error"],b["std_error"],S["log"][-1][1:] if S["log"] else None,a["estimate"]==b["estimate"]))
    return out

if __name__=="__main__":
    import pickle,time
    a,b=int(sys.argv[1]),int(sys.argv[2]);laws=sorted({n for f,o,n,c in few.grid() if o==O})
    keys=[(n,J,j) for j in range(a,b) for n in laws for J in(9,10,15,20,30,39)]
    t=time.time();r=[y for x in Parallel(int(sys.argv[3]),batch_size=8)(delayed(one)(*k) for k in keys) for y in x]
    pickle.dump(r,open(f"few_{a}_{b}.pkl","wb"));print(len(r),"errors",sum(x[3]=="err" for x in r),time.time()-t)
    df=pd.DataFrame([x for x in r if x[3]!="err"],columns="fit law J coef c0 c1 w0 w1 se0 se1 log same".split())
    df["net"]=df.c1-df.c0;df["ratio"]=df.se1/df.se0
    print("points equal",df.same.all(),"net",df.net.sum(),"flips",(df.net!=0).sum(),"of",len(df),"lost",(df.w1>df.w0).sum(),"gained",(df.w1<df.w0).sum())
    print(df.groupby(["fit","coef","J"]).agg(n=("net","size"),net=("net","sum"),flips=("net",lambda v:(v!=0).sum()),c0=("c0","mean"),c1=("c1","mean"),rmin=("ratio","min"),rmed=("ratio","median"),rmax=("ratio","max")).round(3).to_string())
