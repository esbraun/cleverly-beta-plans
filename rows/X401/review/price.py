"""Exposed panels only. K-visit working model (1,a,t): share of panels hit, and what each rule keeps.
args: n K ha hb panels maxfits   (K=2, design (1,a), horizon 2 when K==0 -> the plan's ordinary law)"""
from rival import *
n,K,ha,hb,N,M=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
warnings.simplefilter("ignore")
def ex(d):
    if K==0: m=d.Y1==0; return not all(d.Y2[m&(d.A==k)].any() for k in (0,1))
    prev=np.zeros(n)
    for t in range(1,K+1):
        y=d[f"Y{t}"]
        for k in (0,1):
            if not y[(prev==0)&(d.A==k)].any(): return True
        prev=y
    return False
mk=(lambda i:draw("ord",i)[0]) if K==0 else (lambda i:multi.draw5(i,n,K,ha,hb))
E=[i for i in range(N) if ex(mk(i))]
if K==0: tr=draw("ord",0)[1]; fitr=lambda d:fit(d,SDR)
else:
    X=np.array([[1,g,t] for g in (1,0) for t in range(1,K+1)],float); mu=np.array([1-(1-h)**t for h in (ha,hb) for t in range(1,K+1)])
    tr={f"msm_regimen[{k}]":v for k,v in zip(("intercept","a","t"),np.linalg.lstsq(X,mu,rcond=None)[0])}; fitr=lambda d:multi.fitk(d,K)
run((mk,fitr),tr,E[:M],f"{sys.argv[1:]} exposed {len(E)}/{N}")
