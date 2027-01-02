import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,"/home/user/x387")
from multiprocessing import Pool
from tests.canonical.level_means.study import *
def go(t):
    try: return one(*t,38765555)
    except BaseException as e: return [t[0],t[1],"ERR",repr(e)[:150]]
if __name__=="__main__":
    with Pool(4) as p: r=p.map(go,[(j,i) for j in range(1,9) for i in range(150)],chunksize=5)
    print([x for x in r if x[2]=="ERR"][:5],sum(x[2]=="ERR" for x in r))
    for j in range(1,9):
        x=np.array([y for y in r if y[0]==j and y[2]!="ERR"],float); print(j,len(x),x[:,2:8].mean(0).round(3))
