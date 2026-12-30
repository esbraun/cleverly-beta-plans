"""The choice comes from a cluster covariate that says nothing about the outcome error; the arms differ in value by gap.
Same formulas as ties.py: one N(0,1) mean per arm and cluster, five folds. python own_choice.py"""
import numpy as np
from scipy.stats import t
V=5
for J in (30,100,300):
  for gap in (0,.5):
    rng=np.random.default_rng([370,J,int(gap*100)]); m=J//V; f=np.arange(J)//m; rows=[]
    for _ in range(40):
        x=rng.normal(size=(100,J,2)); x[:,:,1]+=gap; c=rng.normal(size=(100,J))
        s=x.reshape(100,V,m,2).sum(2); z=c.reshape(100,V,m).sum(2)
        pick=lambda q,k: np.take_along_axis(q,k[...,None],2)[...,0]
        a=((z.sum(1,keepdims=True)-z)>0).astype(int)
        err=pick(s/m,a).mean(1)-gap*a.mean(1)
        ic=np.sqrt(pick(x.reshape(100,V,m,2).var(axis=2),a).sum(1)/m)/V*np.sqrt(J/(J-1))
        out=[[],[]]
        for g in range(J):
            u=s.copy(); u[:,f[g]]-=x[:,g]; n=np.full(V,m); n[f[g]]-=1
            y=z.copy(); y[:,f[g]]-=c[:,g]; k=((y.sum(1,keepdims=True)-y)>0).astype(int)
            for o,q in zip(out,(k,a)): o.append((pick(u,q)/n).mean(1))
        rows.append(np.column_stack([err,ic,*[np.std(o,axis=0)*np.sqrt(J-1) for o in out]]))
    r=np.concatenate(rows); q=t.ppf(.975,J-2) if J<40 else 1.96; sd=r[:,0].std()
    print(J,gap,f"SD {sd:.4f} | SE/SD, coverage: default, main, held |",*[f"{r[:,i].mean()/sd:.2f} {(abs(r[:,0])<q*r[:,i]).mean():.3f} |" for i in (1,2,3)],"main, largest over SD",round(r[:,2].max()/sd,2),flush=True)
