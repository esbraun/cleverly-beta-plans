# the restated claim: one part of the shares holds the hidden risk; within a share hazard constant. Vary the part.
import numpy as np
A=.025; rng=np.random.default_rng(5); h=lambda m:1-A**(1/m) if m else 1.
def sim(p,q,g,d,N,B=200000):
    p,q,g,d=map(np.array,(p,q,g,d)); m=rng.binomial(1,1,1); 
    tr=rng.poisson(N*p*g,(B,len(p))); noev=(rng.binomial(tr,d)==0).all(1); err=(p*q*d).sum(); o=np.argsort(-q); tm=tr[noev]
    U,c=np.unique(tm,axis=0,return_counts=True); miss=mr=ml=0; W=[]
    for mm,k in zip(U,c):
        cm=np.cumsum(mm[o]); M=np.cumsum((p*q)[o]); a=np.cumsum((mm*q/g)[o])/N
        R=max(h(x)*max(y,z) for x,y,z in zip(cm,M,a)); 
        # contiguous ranges of shares
        Rr=0
        for i in range(len(p)):
            for j in range(i,len(p)):
                s=o[i:j+1]; Rr=max(Rr,h(mm[s].sum())*max((p*q)[s].sum(),(mm*q/g)[s].sum()/N))
        miss+=k*(err>R*(1+1e-9)); mr+=k*(err>Rr*(1+1e-9)); W.append((k,Rr/R))
    W=np.array(W); print(f"q={q} g={g} d={d} N={N}: P(no event) {noev.mean():.3f}  miss cuts {miss/B:.3f}  miss ranges {mr/B:.3f}  length ratio {np.average(W[:,1],weights=W[:,0]):.2f}  hidden error {err:.4f}")
sim([.5,.5],[.3,.003],[.004,.06],[.3,0],2000)
sim([.5,.5],[.5,.2],[.3,.003],[0,.3],2000)
sim([.5,.5],[.5,.3],[.3,.005],[0,.2],2000)
sim([.5,.5],[.9,.5],[.5,.003],[0,.4],2000)
sim([.5,.5],[.5,.2],[.3,.003],[.0005,.3],2000)
sim([.5,.5],[.31,.3],[.3,.003],[.001,.3],2000)
