# Independent exact-law quadrature of law B p4 EIF moments (own primitives).
import sys, numpy as np
from scipy.stats import norm
from scipy.special import expit
SD=1.2; WB=2.5
def tnpdf(a,m,u):
    a=np.asarray(a,float); ins=(a>=0)&(a<=u)
    return np.where(ins, norm.pdf((a-m)/SD)/(SD*(norm.cdf((u-m)/SD)-norm.cdf(-m/SD))),0.0)
def mu1(w1,w2): return 6+2*w2-1.6+0.4*w1
def pl(w1,a1): return expit(-0.8+0.3*a1-0.5*w1)
def mu2(w1,w2,a1,l): u=6+2*w2; return u-1.9+0.3*(a1-u+1.6)+0.6*l-0.3*w1
def q(w1,a1,l,a2): return expit(-2+0.2*a1+0.4*a2-0.03*a2**2+0.5*l+0.3*w1)
def d(a): return np.where(a<3,a+1,a-1.5)
def ratio(a,m,u):
    g=tnpdf(a,m,u); ind=tnpdf(a-1,m,u)*(a-1<3)+tnpdf(a+1.5,m,u)*(a+1.5>=3)
    return np.where(g>0, ind/np.where(g>0,g,1),0)
def gl(breaks,k):
    x,w=np.polynomial.legendre.leggauss(k); X=[];W=[]
    for lo,hi in zip(breaks[:-1],breaks[1:]):
        X.append((hi-lo)/2*x+(hi+lo)/2); W.append((hi-lo)/2*w)
    return np.concatenate(X),np.concatenate(W)
def dosegrid(u,k,grade):
    br=sorted({0,1,1.5,3,4,u-1.5,u-1,u})
    # graded first segments: split [0,1] finer
    br=sorted(set(br)|{0.25,0.5,0.75,0.1,2.0,2.5})
    return gl(np.array(br),k)
k=int(sys.argv[1])
kw=int(sys.argv[2]) if len(sys.argv)>2 else k
w1,ww=gl(np.linspace(-WB,WB,7),kw); ww=ww*norm.pdf(w1)/(norm.cdf(WB)-norm.cdf(-WB))
def m1(W1,w2,A,u,a2,wa2):
    # W1 shape (nw,1), A shape (nw,na) ; integrate over L2, A2 with policy d at node 2
    out=0
    for l in (0,1):
        p=pl(W1,A) if l else 1-pl(W1,A)
        dens=tnpdf(a2[None,None,:],mu2(W1,w2,A,l)[...,None],u)
        out=out+p*np.sum(wa2*dens*q(W1[...,None],A[...,None],l,d(a2)[None,None,:]),axis=-1)
    return out
mom=np.zeros(5); momey=np.zeros(5); psi4=0; psin=0
parts=[]
for w2 in (0,1):
    u=6+2*w2; a,wa=dosegrid(u,k,True)
    W1=w1[:,None]; A1=np.broadcast_to(a[None,:],(len(w1),len(a)))
    g1=tnpdf(A1,mu1(W1,w2),u)
    m1o=m1(W1,w2,A1,u,a,wa); m1p=m1(W1,w2,d(A1),u,a,wa)
    r1=ratio(A1,mu1(W1,w2),u)
    parts.append((w2,u,a,wa,W1,A1,g1,m1o,m1p,r1))
    psi4+=0.5*np.sum(ww[:,None]*wa[None,:]*g1*m1p)
    # natural truth E[Y]
    for l in (0,1):
        p=pl(W1,A1) if l else 1-pl(W1,A1)
        dens=tnpdf(a[None,None,:],mu2(W1,w2,A1,l)[...,None],u)
        psin+=0.5*np.sum(ww[:,None,None]*wa[None,:,None]*wa[None,None,:]*g1[...,None]*p[...,None]*dens*q(W1[...,None],A1[...,None],l,a[None,None,:]))
print("psi4",psi4,"psin",psin,"contrast",psi4-psin)
mass=0
for (w2,u,a,wa,W1,A1,g1,m1o,m1p,r1) in parts:
    for l in (0,1):
        p=pl(W1,A1) if l else 1-pl(W1,A1)
        A2=a[None,None,:]; m2=mu2(W1,w2,A1,l)[...,None]
        dens=tnpdf(A2,m2,u); r2=ratio(np.broadcast_to(A2,dens.shape),m2,u)
        qo=q(W1[...,None],A1[...,None],l,A2); qp=q(W1[...,None],A1[...,None],l,d(A2))
        R1=r1[...,None]
        base=m1p[...,None]-psi4+R1*(qp-m1o[...,None])
        # contrast: D4 - (Y-psin) ; Y coefficient r1r2-1
        c=base-R1*r2*qo+psin; b=R1*r2-1
        ce=base-R1*r2*qo; be=R1*r2
        wt=0.5*ww[:,None,None]*wa[None,:,None]*wa[None,None,:]*g1[...,None]*p[...,None]*dens
        mass+=np.sum(wt)
        for j in range(5):
            mom[j]+=np.sum(wt*((1-qo)*c**j+qo*(c+b)**j))
            momey[j]+=np.sum(wt*((1-qo)*ce**j+qo*(ce+be)**j))
for name,M in (("ate",mom),("ey",momey)):
    v=M[2]-M[1]**2; sk=(M[3]-3*M[1]*M[2]+2*M[1]**3)/v**1.5
    kap=M[4]/M[2]**2  # D mean-zero
    print(name,"mean",M[1],"sd",np.sqrt(M[2]),"skew",sk,"kappa",kap,"n_kappa",int(np.ceil((kap-1)/0.0625)),"mass",mass)
