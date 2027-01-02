"""Second reading: every study cell on draws 50000+ of the timing root (none registered).
Run it from a copy of rows/X387/probes, which holds study.py."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import time
from multiprocessing import Pool
from study import *
def go(t):
    try: return one(*t,True)
    except Exception as e: return [t[0],t[1],"ERR",type(e).__name__+str(e)[:80]]
if __name__=="__main__":
    n={1:500,2:500,3:500,4:400,5:500,6:500,7:400,8:200,0:16}
    t0=time.time()
    with Pool(4) as p: r=p.map(go,[(j,50000+i) for j in n for i in range(n[j])],chunksize=10)
    err=[x for x in r if x[2]=="ERR"]; print("errors",len(err),err[:5])
    print("cell n | new cov width | ordinary | P omitted | median m, share value one side")
    for j in range(1,9):
        x=np.array([y for y in r if y[0]==j and y[2]!="ERR"],float)
        print(j,len(x),x[:,2:8].mean(0).round(4),np.median(x[:,8]))
    print("cell 0 ok",sum(y[0]==0 and y[2]=="influence_curve" for y in r),round(time.time()-t0))
