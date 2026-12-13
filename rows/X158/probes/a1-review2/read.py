import json,glob,numpy as np,sys
from cleverly.dose_response import equivalent_kernel
S=(0.5,4.5); x,wh=np.polynomial.hermite_e.hermegauss(60); wh=wh/wh.sum()
def Q(a,w1,w2): return 1/(1+np.exp(-(-0.5+0.6*np.sin(a)+0.5*w1-0.4*w2)))
def truth(h,a0):
    pts=sorted({max(a0-h,S[0]),a0,min(a0+h,S[1])}); g,wq=np.polynomial.legendre.leggauss(64); A=[];D=[]
    for lo,hi in zip(pts[:-1],pts[1:]): A.append(0.5*(hi-lo)*g+0.5*(hi+lo)); D.append(0.5*(hi-lo)*wq)
    a=np.concatenate(A); da=np.concatenate(D); w=equivalent_kernel(a,a0,h,S)
    return sum(pw*np.sum(wh[:,None]*Q(a[None,:],x[:,None],w2)*w*da) for w2,pw in ((0,.6),(1,.4)))
if __name__=="__main__":
    for arm in "ab":
      recs=[json.loads(l) for f in glob.glob(f"armA_{arm}_*.jsonl") for l in open(f)]
      errs=sum("err" in r for r in recs); recs=[r for r in recs if "rows" in r]
      print("arm",arm,"fits",len(recs),"errors",errs)
      for h in (0.8,1.2):
        for a0 in (2.5,4.0):
          T=truth(h,a0); z=np.array([(q["psi"],q["se"],q["lo"],q["hi"],q["kish"],q["sup"]=="supported") for r in recs for q in r["rows"] if q["h"]==h and q["a0"]==a0])
          cov=(z[:,2]<=T)&(T<=z[:,3]); sup=z[:,5]==1
          print("  ",h,a0,"cov %.3f cov|sup %.3f (n %d) bias/sd %.2f SEratio %.2f meanKish %.0f"%(cov.mean(),cov[sup].mean(),sup.sum(),(z[:,0].mean()-T)/z[:,0].std(),z[:,1].mean()/z[:,0].std(),z[:,4].mean()))
