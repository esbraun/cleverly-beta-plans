"""Self-selecting solver on fits every gate of main passes: does any solve Gram fail raw, and by how much would the result move?"""
import warnings; warnings.simplefilter('ignore')
import numpy as np, cleverly.msm as M, scipy.linalg as sl
assert hasattr(M,'_refined')
r=np.random.default_rng(5); base=M._refined
hits=0;tot=0;worst=0
for m in (0,100,250,300,305,310,315):
  for wt in ('none','lognormal','half zero'):
    for _ in range(200):
        n=300; z=r.normal(size=n); w=dict(none=np.ones(n),lognormal=np.exp(1.0*r.normal(size=n)))
        w=w.get(wt); w=(np.where(z>0,1.,0.) if w is None else w); w=w/w.mean()
        x=np.column_stack([np.ones(n),m+z]); phi=np.stack([np.column_stack([np.ones(n),np.full(n,a),m+z]) for a in (0,1)],1)
        g=np.einsum('ijp,ijq->pq',phi,phi)/n
        if M._rcond(g)<1e-10: continue
        tot+=1
        q=np.stack([.3*z,.2+.5*z],1); h=np.ones((n,2))
        gw=np.einsum('ijp,ijq,i->pq',phi,phi,w)/n
        if not M._far(gw): continue
        hits+=1
        a=M.solve_projection(phi,h,q,w).beta
        M._far=lambda g:False; b=M.solve_projection(phi,h,q,w).beta; M._far=lambda g:M._rcond(g)<1e-10
        T=np.array([[1,0,m],[0,1,0],[0,0,1.]]); worst=max(worst,np.max(abs(T@(a-b))))
print('passing designs',tot,'whose solve Gram alone fails',hits,'largest move of a coefficient at z=0 / slope',worst)
