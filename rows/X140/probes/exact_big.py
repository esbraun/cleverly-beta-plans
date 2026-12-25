"""One trial at a large size: time of the shipped and the exact cut score. usage: exact_big.py n w h nterms T"""
import sys; n,w,h,k,T=map(int,sys.argv[1:6]); sys.argv=['x']
from exact_common import *
d=make(n,w,T,h,1)
def path(self,plan,horizon,branch,train,visit=None):
    m=self.mechanisms; cov=m.covariates; W=self.data.weights; tt=(cov[:3],(C.TREATMENT_TERM,)+cov[:k]); m.treatment(branch,train,tt[0]); m._fit_retention(branch,train,(C.TREATMENT_TERM,))
    f=m._fit_retention(branch,train,(C.TREATMENT_TERM,)+cov[:2]); wd=len(f.parts[0][3])
    parts=tuple((p,ac,C._Logistic(np.r_[q.coef[:wd+1],np.full(k,.01)],np.ones(wd+1+k,bool),True),fi) for p,ac,q,fi in f.parts); m._g2[(branch,tt[1])]=replace(f,parts=parts)
    exact(self,plan,branch,train,tt,self.start,horizon,W); a=[];b=[]
    for i in range(3):
        memo.clear(); gm.clear(); t=time.perf_counter(); r=orig(self,plan,branch,train,tt,None,self.start,horizon,W,0); a.append(time.perf_counter()-t)
        t=time.perf_counter(); q=exact(self,plan,branch,train,tt,self.start,horizon,W); b.append(time.perf_counter()-t)
        t=time.perf_counter(); q2=exact(self,plan,branch,train,tt,self.start,horizon,W); g=time.perf_counter()-t
    print("n",n,"T",T,"h",h,"terms",k+1,"shipped %.2f exact, censoring move %.2f, treatment move %.2f"%(min(a),min(b),g),"same bits",q[0]==r.risk==q2[0],"iters",q[2],flush=True); raise SystemExit
C._HazardSelector.path=path; C._HazardSelector.cross_validate=lambda s,p,h:s.path(p,h,"full",None); fit(d,h)
