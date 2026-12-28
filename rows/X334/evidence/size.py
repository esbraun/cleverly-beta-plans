import sys;sys.path.insert(0,".")
import numpy as np
from grid import one
from scipy import stats
R=4000
def low(k,n): return stats.beta.ppf(.005,k,n-k+1) if k>0 else 0.
def high(k,n): return stats.beta.ppf(.995,k+1,n-k) if k<n else 1.
ks=np.arange(R+1);cl=np.array([low(k,R) for k in ks]);ch=np.array([high(k,R) for k in ks])
okc=(cl>=.92)&(ch<=.98)          # two-sided coverage leg on all 4,000
okt=np.array([low(k,R)<=.04 for k in ks])
print("coverage counts pass",ks[okc].min()/R,ks[okc].max()/R,"tail max",ks[okt].max()/R)
def chances(lo,hi):
    c=1-lo-hi;pc=stats.binom.pmf(ks,R,c)[okc].sum();pt=[stats.binom.cdf(ks[okt].max(),R,x) for x in(lo,hi)]
    return c,pc,1-(1-pc)-(1-pt[0])-(1-pt[1]),1-min(pt)
if __name__=="__main__":
    for nm,a in {"E1 n4000 x2 rare":("tilt",4000,.5,.045,.0045,2.),"E1b n20000 x2 rare":("tilt",20000,.5,.0091,.00091,2.),"E1c n20000 x.5 rare":("tilt",20000,.5,.0091,.00091,.5),"E1d n4000 g.5 x.5":("tilt",4000,.5,.045,.0045,.5),"E2 n1000 x1.05":("tilt",1000,.5,.4,.3,1.05),"E2b n1000 x1.25":("tilt",1000,.5,.4,.3,1.25)}.items():
        d=one((*a,200000,77))
        for k in("skew_t","mover","wald"):
            c,pc,p,tf=chances(d[k+"_lo"],d[k+"_hi"]);print(nm,k,"r %.3f cov %.4f lo %.4f hi %.4f len %.3f pow %.3f | P(coverage leg) %.4f P(cell) >= %.4f P(tail fails) %.4f"%(d["r"],c,d[k+"_lo"],d[k+"_hi"],d[k+"_len"],d[k+"_pow"],pc,p,tf))
