import numpy as np, sys
from scipy.stats import norm
from cleverly.dose_response import equivalent_kernel
S=(0.5,4.5)
pairs=[(0.8,3.5),(1.2,3.5),(0.8,4.0),(1.2,4.0),(0.8,4.25),(1.2,4.25),(0.8,2.5)]
def nodes(h,a0,k=48):
    pts=sorted({max(a0-h,S[0]),a0,min(a0+h,S[1])}); A=[];D=[]
    x,wq=np.polynomial.legendre.leggauss(k)
    for lo,hi in zip(pts[:-1],pts[1:]):
        A.append(0.5*(hi-lo)*x+0.5*(hi+lo)); D.append(0.5*(hi-lo)*wq)
    return np.concatenate(A),np.concatenate(D)
def Einvg(a):  # E_W 1/g(a|W), closed form
    out=0
    for w2,pw in ((0,0.6),(1,0.4)):
        c=a-2.5+0.5*w2
        out=out+pw*np.sqrt(2*np.pi)/np.sqrt(0.64)*np.exp(c**2/(2*0.64))
    return out
x,wh=np.polynomial.hermite_e.hermegauss(60); wh=wh/wh.sum()
def Q(a,w1,w2): return 1/(1+np.exp(-(-0.5+0.6*np.sin(a)+0.5*w1-0.4*w2)))
info={}
for h,a0 in pairs:
    a,da=nodes(h,a0); w=equivalent_kernel(a,a0,h,S)
    m1=np.sum(np.abs(w)*da); m2=np.sum(w**2*Einvg(a)*da)
    psi=sum(pw*np.sum(wh[:,None]*Q(a[None,:],x[:,None],w2)*w[None,:]*da[None,:]) for w2,pw in ((0,.6),(1,.4)))
    info[(h,a0)]=(a,da,w,m1*m1/m2,psi)
    print(h,a0,"popKish/n %.4f -> n1000 %.0f n2000 %.0f n4000 %.0f"%(m1*m1/m2,1000*m1*m1/m2,2000*m1*m1/m2,4000*m1*m1/m2))
n=int(sys.argv[1]); R=int(sys.argv[2]); rng=np.random.default_rng(7)
rec={p:[] for p in pairs}
for r in range(R):
    w1=rng.normal(size=n); w2=rng.binomial(1,.4,n); m=2.5+0.6*w1-0.5*w2; A=m+rng.normal(size=n)
    Y=rng.binomial(1,Q(A,w1,w2))
    for p in pairs:
        a,da,w,_,psi=info[p]; h,a0=p
        H=equivalent_kernel(A,a0,h,S)/norm.pdf(A,m,1)
        integ=(Q(a[None,:],w1[:,None],w2[:,None])*w[None,:]*da[None,:]).sum(1)
        D=H*(Y-Q(A,w1,w2))+integ; est=D.mean(); se=D.std()/np.sqrt(n)
        kish=np.abs(H).sum()**2/(H**2).sum()
        rec[p].append((est-psi,se,kish))
for p in pairs:
    z=np.array(rec[p]); cov=np.abs(z[:,0])<=1.96*z[:,1]; sup=z[:,2]>=50
    print(p,"n",n,"popKish %.0f"%(n*info[p][3]),"cov all %.3f  supported share %.2f cov|sup %.3f cov|low %.3f  SEratio %.2f"%(cov.mean(),sup.mean(),cov[sup].mean() if sup.any() else np.nan,cov[~sup].mean() if (~sup).any() else np.nan, z[:,1].mean()/z[:,0].std()))
