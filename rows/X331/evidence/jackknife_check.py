"""X331: s^2 = sum_v (b_v - b)^2 against the true variance of one fold blip, 60 samples."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np, regret_pilot as r
from scipy.stats import norm
def fold_fits(x,a,y,f):
    b=r.basis(x,"main"); d=np.column_stack([b,a[:,None]*b]); k=b.shape[1]
    t=[r.fit(d[f!=v],y[f!=v]) for v in range(10)]
    return t,np.column_stack([r.expit(b@c[:k]+b@c[k:])-r.expit(b@c[:k]) for c in t]),k
n,p,law=2000,20,"non_exceptional"
T=r.basis(r.covariates(np.random.default_rng(1),4000,p),"main"); tb=r.q0(1.,T[:,1:],law)-r.q0(0.,T[:,1:],law)
B=[];S=[];H=[];I=[]
for s in range(60):
    rng=np.random.default_rng([9,s]); x=r.covariates(rng,n,p); a=rng.binomial(1,r.g1(x)).astype(float); y=rng.binomial(1,r.q0(a,x,law)).astype(float)
    f=rng.permutation(n)%10
    b,blip,k=fold_fits(x,a,y,f)
    t=np.column_stack([r.expit(T@c[:k]+T@c[k:])-r.expit(T@c[:k]) for c in b]); B.append(t[:,0]); m=t.mean(1); v=((t-m[:,None])**2).sum(1); S.append(v)
    H.append([np.mean(abs(m)*norm.cdf(-abs(m)/np.sqrt(v))), np.mean(abs(tb)*norm.cdf(-abs(tb)/np.sqrt(v))), np.mean(abs(tb)*((t[:,0]>0)!=(tb>0)))])
    m=blip.mean(1); v=((blip-m[:,None])**2).sum(1); I.append(np.mean(abs(m)*norm.cdf(-abs(m)/np.sqrt(v))))
B=np.array(B); print("var fold blip",B.var(0).mean(),"jackknife",np.mean(S)); print("hat, hat at true b, true regret",np.mean(H,0),"on rows",np.mean(I)); print("bias b",np.abs(B.mean(0)-tb).mean())
