import numpy as np
from cleverly.validation import _density_checks as d
al=np.asarray(d.ALPHAS)
def run(x,flags,label,user=None):
    pr,form,_=d._design_projection(x,flags,user,'u')
    n=x.shape[0]
    # orthonormality of Q_full
    w=pr.coefficients(np.ones((n,1)))[:,0]          # Q_full' 1
    G=np.zeros((pr.columns,pr.columns))
    for b,(s,e) in enumerate(pr.bounds):
        Qb=pr.q[s:e]@pr.weights[b]; G+=Qb.T@Qb
    r=0.0
    for b,(s,e) in enumerate(pr.bounds): r+=np.sum((1-pr.q[s:e]@(pr.weights[b]@w))**2)
    worst1=worst2=0
    for seed in range(5):
        u=np.random.default_rng(seed).random(n); E=(u[:,None]<al).astype(float); z=pr.coefficients(E)
        base=sum(np.sum((pr.block_fitted(b,z)-al)**2,axis=0) for b in range(len(pr.bounds)))
        plan=(z**2).sum(0)-2*al*(w@z)+n*al**2
        alt=((z-al*w[:,None])**2).sum(0)+al**2*r
        worst1=max(worst1,np.max(abs(plan-base)/base)); worst2=max(worst2,np.max(abs(alt-base)/base))
        bs=base.sum(); 
        worst1g=abs(plan.sum()-bs)/bs
    print(label,form,'blocks',len(pr.bounds),'cols',pr.columns,'orth err',np.abs(G-np.eye(pr.columns)).max(),'resid1',r,
          'plan relerr',f'{worst1:.1e}','alt relerr',f'{worst2:.1e}')
rng=np.random.default_rng(0)
x=rng.standard_normal((5000,5)); run(x,[False]*5,'single block')
x=rng.standard_normal((100000,10)); run(x,[False]*10,'multi')
x=rng.standard_normal((40000,10)); x=np.c_[x,x[:,0]]; run(x,[False]*11,'dup col')
x=rng.standard_normal((30000,4)); run(x,[False]*4,'user no intercept',user=lambda m:m[:,:3]) 
x=rng.standard_normal((300000,3)); run(x,[False]*3,'300k')
