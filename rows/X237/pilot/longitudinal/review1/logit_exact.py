"""Linearized logistic targeting on followers: exact SE/SD of the residual part given the design, against d/m and d/Kish(v). One plan, share F follows, known mechanism."""
import numpy as np
from scipy.special import expit
rng=np.random.default_rng(8)
for b,sd in ((0,1.),(-2.4,.7),(-3.5,1.5),(-5,2.5)):
    n,F,d=6000,.25,30; o=[];kk=[]
    for _ in range(8):
        W=rng.normal(size=(n,d));p=expit(b+sd*W.sum(1)/np.sqrt(d));v=p*(1-p);f=np.zeros(n,bool);f[rng.permutation(n)[:int(n*F)]]=True
        X=np.column_stack([np.ones(n),W]);Xf=X[f];vf=v[f];m=f.sum();S=np.linalg.inv((Xf*vf[:,None]).T@Xf)
        H=1/F; R=np.eye(m)-(vf[:,None]*Xf)@S@Xf.T            # residuals = R e
        a=H/n*R.sum(0)+(v@X/n)@S@Xf.T                          # estimate = a'e
        IC=np.zeros((n,m)); IC[f]=H*R; IC+=(v[:,None]*X)@S@Xf.T; IC-=IC.mean(0)
        o.append(((IC**2)@vf).sum()/n**2); o.append((a**2)@vf); kk.append(vf.sum()**2/(vf**2).sum()/m)
    r=d/m;k=np.mean(kk);print(f"b={b} sd={sd} d/m={r:.3f} SE/SD={np.sqrt(np.mean(o[::2])/np.mean(o[1::2])):.3f} 1-(1-F)d/m={1-.75*r:.3f} plan bound 1-d/m={1-r:.3f} 1-(1-F)d/Kish(v)={1-.75*r/k:.3f} Kish(v)/m={k:.2f}")
