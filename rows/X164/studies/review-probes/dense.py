import numpy as np
ex=lambda x:1/(1+np.exp(-x))
rng=np.random.default_rng(3); n=1_000_000
for b0 in (1.8,2.2):
    w=rng.standard_normal(n); yp=np.zeros(n); ap=np.zeros(n); fol=np.ones(n,bool); wt=np.ones(n); gmin=1; gmax=0
    for t in range(1,6):
        l=rng.binomial(1,ex(0.3*w+0.6*yp-0.4*ap-0.2))
        g=ex(b0+0.5*l+0.4*ap-0.3*w); gmin=min(gmin,g.min()); gmax=max(gmax,g.max())
        a=rng.binomial(1,g); ret=1-ex(-3+0.5*l); keep=rng.binomial(1,ret).astype(bool)
        fol&=(a==1)&keep; wt/= g*ret
        yp=rng.binomial(1,ex(-0.5+0.8*a+0.5*l+0.9*yp+0.3*w)); ap=a
    ww=wt[fol]; k=ww.sum()**2/(ww**2).sum()/n
    print(f"b0={b0}: always follow share {fol.mean():.3f}, weight-Kish share {k:.3f} -> n=2000 Kish {k*2000:.0f}; g range [{gmin:.4f},{gmax:.4f}], P(g>0.98)={(g>0.98).mean():.4f}")
