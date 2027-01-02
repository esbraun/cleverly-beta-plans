"""How often is the interval withheld in each coverage cell, on a root no study uses?"""
import os,sys
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
sys.path[:0]=["/home/user/x387","/home/user/x387/src"]
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from tests.canonical.level_means import study as s
def separated(i):
    g=np.random.default_rng([38770001,i])
    while True:
        f=s.data(g)
        if s.flat(f,.02): break
    u=f[(f.W>.98)&(f.A==0)]; t=f.Y[(f.W>.98)&(f.A==1)].iloc[0]
    return len(u)==0 or (u.Y==1-t).all()
if __name__=="__main__":
    with Pool(4) as p: x=np.array(p.map(separated,range(100000),500)); print(x.sum(),"of",len(x),"rate",x.mean())
