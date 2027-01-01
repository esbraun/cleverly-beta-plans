"""Independent check of B: dense bound vs code, and random recodings never beat it. Then a shift/scale sweep base vs guarded."""
from guard import *
import sys
def tap(d,**kw):
    got=[]
    def g(state,inputs,horizons,comb,score,scale,tol):
        b=Bound(); b._combination=comb
        B=b._statistic(state,inputs,horizons,score.ravel())
        raw=h.relative_score(score.ravel(),scale.ravel())
        x=comb.covariate(state,inputs,horizons)(np.arange(inputs.n))
        m=np.repeat(inputs.weights/inputs.n,x.shape[1]); x=x.reshape(-1,x.shape[-1])
        r=np.sqrt(m)[:,None]*x; piv=np.linalg.pinv(r.T@r,rcond=1e-13,hermitian=True)
        L2=np.einsum('ij,jk,ik->i',x,piv,x)[m>0].max()
        dense=np.sqrt(max(L2*(score.ravel()@piv@score.ravel()),0))
        rg=np.random.default_rng(1); A=rg.normal(size=(4000,x.shape[1]))/np.sqrt(np.diag(r.T@r)+1e-300)
        # adversarial too: directions near G+ s
        A=np.vstack([A,piv@score.ravel()+0.3*A[:500]*np.linalg.norm(piv@score.ravel())])
        worst=np.max(np.abs(A@score.ravel())/np.maximum((m@np.abs(x@A.T)),1e-300))
        got.append((raw,worst,B,dense)); return raw
    src2=dict(vars(h),guard=g); exec("from __future__ import annotations\n"+src,src2)
    with patch.object(h,'walk_curve',src2['walk_curve']): run(d,0,**kw)
    return got
if __name__=='__main__':
    rng=np.random.default_rng(3)
    cases={'plain':(L.frame(150,1),{}),'two causes':(L.frame(150,2,causes=2),{}),
      'weights, zeros':(L.frame(150,3,causes=2).assign(wt=np.where(np.arange(150)<20,0,rng.uniform(.01,5,150))),{}),
      'trim':(L.frame(150,4),dict(g_bounds=(.3,1.))),'rare':(cell(),dict(alpha=.9999995))}
    for k,(d,kw) in cases.items():
        g=np.array(tap(d,step_size=.05,max_iter=12,**kw))
        print(k,len(g),'B>=raw',(g[:,2]>=g[:,0]*(1-1e-9)).all(),'B>=worst recoding',(g[:,2]>=g[:,1]*(1-1e-9)).all(),'B/dense %.6f-%.6f'%((g[:,2]/g[:,3]).min(),(g[:,2]/g[:,3]).max()),'B/worst median %.1f B/raw %.1f'%(np.median(g[:,2]/g[:,1]),np.median(g[:,2]/g[:,0])))
