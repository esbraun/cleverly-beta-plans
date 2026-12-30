"""Known g, wrong Q, unit 1: spread the log-calibration interval reports over its true sampling spread.
The reported curve divides by a Jacobian at the targeted Q; D_t + D_r in its place is consistent."""
import numpy as np, units_rule as r
from scipy.special import expit
rng=np.random.default_rng(381); out=[]
for i in range(150):
    r.S=np.sort(rng.normal(size=6)); r.G=rng.uniform(.15,.85,6); r.Q=rng.uniform(.03,.9,(6,2))
    r.WRONG_Q=np.repeat(rng.uniform(.05,.9,(1,2)),6,0)
    r.P=np.stack([(1-r.G)[:,None]*np.stack([1-r.Q[:,0],r.Q[:,0]],1), r.G[:,None]*np.stack([1-r.Q[:,1],r.Q[:,1]],1)],1)/6
    sd=lambda c:np.sqrt((r.P.ravel()*c*c).sum()-(r.P.ravel()*c).sum()**2)
    try: c=r.curve(1.,"wrong","known")
    except Exception as e: continue
    phi=np.column_stack([np.ones(6),r.S]); b=r.newton(phi,r.Q.sum(1),r.Q[:,1]/r.Q.sum(1),0.); e=expit(phi@b)
    # targeted regressions at the truth
    keep={}
    old=np.linalg.svd
    q=targ=None
    g=np.column_stack([1-r.G,r.G]); R,T=r.numerators(1.,b)
    U,d,V=old(np.concatenate([R,T]),full_matrices=False); M=V[d>1e-10*d[0]].T/d[d>1e-10*d[0]]
    X=np.concatenate([(R@M)/g[:,:1],(T@M)/g[:,1:]]); m=np.concatenate([g[:,0],g[:,1]])/6; off=r.logit(r.WRONG_Q.T.ravel())
    q=expit(off+X@r.newton(X,m,r.Q.T.ravel(),off)).reshape(2,6).T
    J=lambda z: phi.T@((z.sum(1)*e*(1-e))[:,None]*phi)/6
    a=np.column_stack([e,e-1])
    true=lambda z:(lambda h:h[:,None,None]*((q*a).sum(1)[:,None,None]+a[:,:,None]*(np.arange(2)-q[:,:,None])/g[:,:,None]))(-np.linalg.solve(J(z),phi.T)[1])
    if abs(sd(true(r.Q).ravel())/sd(c)-1)>1e-3: continue
    out.append(sd(true(q).ravel())/sd(c))
out=np.array(out); print(len(out),"laws; reported/true spread quantiles 0,.05,.5,.95,1:",np.quantile(out,[0,.05,.5,.95,1]).round(3),"; share off by >5%:",np.mean(abs(out-1)>.05).round(3))
