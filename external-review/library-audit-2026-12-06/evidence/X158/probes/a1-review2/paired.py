import json,glob,numpy as np
from scipy.stats import norm
from cleverly.dose_response import equivalent_kernel
from read import truth, Q, S
recs={r["seed"]:r for f in glob.glob("armA_a_*.jsonl") for l in open(f) for r in [json.loads(l)]}
for h in (0.8,1.2):
    a0=4.0; T=truth(h,a0)
    pts=sorted({max(a0-h,S[0]),a0,min(a0+h,S[1])}); g,wq=np.polynomial.legendre.leggauss(48); A=[];D=[]
    for lo,hi in zip(pts[:-1],pts[1:]): A.append(0.5*(hi-lo)*g+0.5*(hi+lo)); D.append(0.5*(hi-lo)*wq)
    nodes=np.concatenate(A); da=np.concatenate(D); w=equivalent_kernel(nodes,a0,h,S)
    out=[]
    for seed,r in recs.items():
        n=2000; rng=np.random.default_rng(seed)
        w1=rng.normal(size=n); w2=rng.binomial(1,.4,n).astype(float); m=2.5+0.6*w1-0.5*w2; a=m+rng.normal(size=n)
        y=rng.binomial(1,Q(a,w1,w2)).astype(float)
        H=equivalent_kernel(a,a0,h,S)/norm.pdf(a,m,1)
        Dv=H*(y-Q(a,w1,w2))+(Q(nodes[None,:],w1[:,None],w2[:,None])*w*da).sum(1)
        q=[q for q in r["rows"] if q["h"]==h and q["a0"]==a0][0]
        out.append((Dv.mean(),Dv.std()/np.sqrt(n),q["psi"],q["se"],q["sup"]=="supported"))
    z=np.array(out)
    c1=np.abs(z[:,0]-T)<=1.96*z[:,1]; c2=np.abs(z[:,2]-T)<=1.96*z[:,3]; s=z[:,4]==1
    print(h,a0,"one-step cov %.3f (sup %.3f) | TMLE cov %.3f (sup %.3f) | sd(TMLE-onestep)/sd(onestep) %.2f  mean(TMLE-onestep)/meanSE %.2f  corr SE %.3f"%(c1.mean(),c1[s].mean(),c2.mean(),c2[s].mean(),np.std(z[:,2]-z[:,0])/np.std(z[:,0]),np.mean(z[:,2]-z[:,0])/z[:,1].mean(),np.corrcoef(z[:,1],z[:,3])[0,1]))
