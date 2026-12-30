"""Own vectorised cell-count version of the saturated in-sample laws (C1,S1,N1,C4,S4,C5,E1) and Mix."""
import numpy as np
sig=lambda x:1/(1+np.exp(-x))
W=np.array([-1,0,1.])
def probs(a0,d):
    p=np.zeros((2,3,2,2,2,2))
    for s in(0,1):
     for i,w in enumerate(W):
      g1=sig(a0+d*s+.6*w)
      for a in(0,1):
       pl=sig(-.2+.6*w+.8*a)
       for l in(0,1):
        g2=sig(a0+d*s+.6*w+.6*l)
        for b in(0,1):
         q=sig(-.5+.7*w+.4*a+.5*b+.6*l+.3*s)
         for y in(0,1):
          p[s,i,a,l,b,y]=(.2 if s else .8)/3*(g1 if a else 1-g1)*(pl if l else 1-pl)*(g2 if b else 1-g2)*(q if y else 1-q)
    return p
def fitF(c,design,plans,bound,N):
    """c counts (R,2,3,2,2,2,2) as s,w,a,l,b,y. design(plan)->(2,p) by stratum s. returns psi,se,R,H arrays (R,p)"""
    c=c.astype(float); B=len(c)
    n5=c.sum(-1); n4=n5.sum(-1); n3=n4.sum(-1); n2=n3.sum(-1)   # sw a l b ; sw a l ; sw a ; sw
    Q2=c[...,1]/n5; pl=n4/n3[...,None]
    X=np.array([design(p) for p in plans]) # c,s,p
    P=X.shape[2]; ps=n2.sum(-1)/N # B,s
    gram=np.einsum('bs,csj,csk->bjk',ps,X,X)
    G=np.linalg.inv(gram)
    Q1=[];
    for a,b in plans: Q1.append((pl[:,:,:,a]*Q2[:,:,:,a,:,b]).sum(-1))
    Q1=np.stack(Q1,1) # B,c,s,w
    rhs=np.einsum('bcsw,csj->bj',Q1*(n2/N)[:,None],X)
    beta=np.einsum('bjk,bk->bj',G,rhs)
    L=np.einsum('bjk,csk->bcsj',G,X)
    L[np.abs(L)<1e-9*np.abs(L).max((1,2),keepdims=True)]=0
    D=np.zeros((B,2,3,2,2,2,2,P)); O=np.zeros_like(D); E=np.zeros((B,P))
    fit=np.einsum('csj,bj->bcs',X,beta)
    g1all=n3/n2[...,None]; g2all=n5/n4[...,None]
    for k,(a,b) in enumerate(plans):
        l=L[:,k] # B,s,p
        D+=(Q1[:,k]-fit[:,k][:,:,None])[:,:,:,None,None,None,None,None]*l[:,:,None,None,None,None,None,:]
        g1=g1all[:,:,:,a]; h1=1/np.maximum(g1,bound); r1=np.maximum(g1,bound)/g1
        e1=Q2[:,:,:,a,:,b]-Q1[:,k][...,None] # B s w l
        t=(h1[...,None]*e1)
        D[:,:,:,a]+=t[:,:,:,:,None,None,None]*l[:,:,None,None,None,None,:]
        O[:,:,:,a]+=(t*(r1-1)[...,None])[:,:,:,:,None,None,None]*l[:,:,None,None,None,None,:]
        g=g1[...,None]*g2all[:,:,:,a,:,b]; bb=np.maximum(g,bound); 
        yv=np.array([0,1.]); e2=yv-Q2[:,:,:,a,:,b][...,None]
        t=e2/bb[...,None]
        D[:,:,:,a,:,b]+=t[...,None]*l[:,:,None,None,None,:]
        O[:,:,:,a,:,b]+=(t*(bb/g-1)[...,None])[...,None]*l[:,:,None,None,None,:]
        nf=c[:,:,:,a,:,b] # B s w l y
        al=np.abs(l)[:,:,None,None,:]
        # sizes (sum over y), residual squared
        v2=(nf*e2**2).sum(-1); nn=nf.sum(-1)
        def rms(m):
            den=(nn*m)[...,None]*al; num=(v2*m)[...,None]*al
            den=den.sum((1,2,3)); num=num.sum((1,2,3)); return np.where(den>0,np.sqrt(num/np.where(den>0,den,1)),0)
        clip=g<bound
        size2=np.max([rms(1/bb),rms(np.where(clip,1/bb*(bb/g-1),0)),rms(np.where(clip,1.,0))],0)
        clip1=g1<bound; assert not clip1.any()
        n_risk=n4[:,:,:,a]
        E+=size2*((n_risk*h1[...,None]*np.maximum(0,1-g/bb))[...,None]*al).sum((1,2,3))/N
    cc=c[...,None]; ax=(1,2,3,4,5,6)
    def var(z): m=(cc*z).sum(ax)/N; return ((cc*z*z).sum(ax)/N-m*m)*N/(N-1)/N, m
    vD,_=var(D); vO,_=var(D+O); mO=(cc*O).sum(ax)/N
    return beta,np.sqrt(vD),np.sqrt(vD/(vO+mO**2)),E/np.sqrt(vD)
strat=lambda p:np.array([[1-s,s,p[0]*(1-s),p[0]*s] for s in(0,1)],float)
plans4=[(0,0),(1,0),(0,1),(1,1)]
dose=lambda p:np.array([[1.,sum(p)]]*2)
def four(p): z=np.zeros((2,4)); z[:,plans4.index(p)]=1; return z
def mix(frames=None,rng=None,B=1,n=5000,b=.4):
    """returns psi,se,R,H,refpsi,refse of 'always'"""
    p=np.array([.987,.001,.012]); g=np.array([.6,.396,.2]); mu=np.array([0,0,2.])
    pc=np.r_[p*g,p*(1-g)]; C=rng.multinomial(n,pc,B).astype(float); nt=C[:,:3]; ns=nt+C[:,3:]
    m=np.where(nt>0,mu+rng.standard_normal((B,3))/np.sqrt(np.maximum(nt,1)),0)
    ss=np.where(nt>1,rng.chisquare(np.maximum(nt-1,1)),0)
    return mixfit(nt,ns,m,ss,n,b)+mixfit(nt,ns,m,ss,n,1e-6)[:2]
def mixfit(nt,ns,m,ss,n,b):
    gh=np.where(ns>0,nt/np.maximum(ns,1),1.); ggb=np.maximum(gh,b); h=1/ggb
    q=(nt*h*m).sum(1)/(nt*h).sum(1)
    s2=ss+nt*(m-q[:,None])**2 # sum sq resid by group
    vD=(h*h*s2).sum(1)/n*1/(n-1); 
    with np.errstate(divide='ignore',invalid='ignore'):
        k=np.where(nt>0,1/gh,0)
    md=(k*nt*(m-q[:,None])).sum(1)/n
    vO=((k*k*s2).sum(1)/n-md**2)/(n-1); 
    mO=((k-h*(nt>0))*nt*(m-q[:,None])).sum(1)/n
    R=np.sqrt(vD/(vO+mO**2))
    clip=(gh<b)
    def rms(w): d=(nt*w).sum(1); return np.where(d>0,np.sqrt((s2*w).sum(1)/np.where(d>0,d,1)),0)
    size=np.max([rms(h),rms(np.where(clip&(gh>0),h*(ggb/np.where(gh>0,gh,1)-1),0)),rms(np.where(clip,1.,0))],0)
    E=(ns*np.maximum(0,1-gh/ggb)).sum(1)/n*size
    return q,np.sqrt(vD),R,E/np.sqrt(vD)
