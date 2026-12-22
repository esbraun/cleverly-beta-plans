"""Smallest effective arm over the first registered property draws of the in-sample T49/T50 groups, against 18 columns. arms.py DRAWS"""
import os,sys
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
sys.path.insert(0,"/home/user/cleverly-tmle")
import numpy as np,time
from scipy import stats
from tests.studies import projection_compositions as m, projection_compositions_properties as p
for k in (sys.argv[2:] or ("insample_2k","insample_crr_2k","mtreat_4k","mtreat_both_4k")):
    t=time.time(); g=m.GROUP_BY_LABEL[k]; r=[]
    for i in range(int(sys.argv[1])):
        fr=m.sample(g.law,g.n,np.random.default_rng(p.sample_seed(k,i)),slope=g.slope); A=fr.A.to_numpy(float); o=np.isfinite(fr.Y.to_numpy(float))
        if "DeltaA" in fr: o&=fr.DeltaA.to_numpy(float)==1
        r.append([int((o&(A==v)).sum()) for v in (0,1)])
    r=np.array(r); q=r.mean(0)/g.n; e=sum(stats.binom.cdf(899,g.n,x) for x in q)*g.replicates
    print(k,"draws",len(r),"arm means",r.mean(0).round(),"smallest",r.min(),"largest 18/arm %.4f"%(18/r.min()),"past .02:",int((r.min(1)<900).sum()),"expected in all %d registered draws: %.2g"%(g.replicates,e),"%.0fs"%(time.time()-t),flush=True)
