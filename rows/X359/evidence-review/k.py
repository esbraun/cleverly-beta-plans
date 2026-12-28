import sys;sys.path.insert(0,"../evidence")
import numpy as np, warnings, measure as M, fixed as F
from multiprocessing import Pool
from scipy.stats import norm
def go(s):
    warnings.simplefilter("ignore"); f,_=M.draw("two","continuous",4000,np.random.default_rng([s,4000])); A,y,span,phi,q,g0,T=F.prep(f,"two","continuous")
    o=F.fits(A,y,span,phi,q,g0,T,"cubic",("tmle","shift")); return [np.r_[o[k][0],o[k][1].std(0,ddof=1)/np.sqrt(4000)] for k in("tmle","shift")]
with Pool(2) as p: R=np.array(p.map(go,range(200000,206000),chunksize=16))
t=np.array([1,1,.5]); r=np.random.default_rng(1); b,se=R[:,1,:3],R[:,1,3:]; rho=se.mean(0)/b.std(0); st=R[:,0,3:].mean(0)/b.std(0); n=len(b)
B=np.array([(lambda i:se[i].mean(0)/b[i].std(0))(r.integers(0,n,n)) for _ in range(1000)]); k=B.std(0)*np.sqrt(n)/rho
print("6000 fresh draws: ratio",rho.round(4),"MC SD",B.std(0).round(4),"spread constant",k.round(3)); print("control, TMLE SE over shift spread",st.round(3))
for nm,x in(("this run",rho),("pooled with 8,000 draws",(6*rho+8*np.array([.990,.970,.976]))/14),("plan .985",np.full(3,.985))):
    s=k*x/np.sqrt(5600); pr=norm.cdf((x-.93)/s-2.5758)*1.; print(nm,x.round(4),"pass at R=5600",pr.round(3),"product",pr.prod().round(3))
