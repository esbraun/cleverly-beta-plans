"""Independent implementation of the corrected form of plan rev 4 (no code of the plan is used).
beta = M^-1 P_n w phi tau1 - M^-1 P_n w C, curve w M^-1 (D* - C); Q_r cubic (or linear) least squares of phi_j (Y - Q1) on g_a in arm a, weighted.
Reading of Q_r: raw; clamp = index clipped to the arm's training range (the plan); near = index moved to the nearest index value among the arm's training rows.
Laws (binary modifier V unless said; outcome regression omits interactions):
 end      sites .49/.50/.51/.80 at 32/33/34/1 %                      (the plan's own law)
 inside   sites .49/.50/.51/.80 at 30/30/30/9 % and .65 at 1 %        (small site inside the index range)
 inside2  sites .60/.62/.64/.20 at 30/30/30/9 % and .40 at 1 %
 weights  logistic g, lognormal weights (sigma 1.2), W normal, Y continuous
 clusters 60 clusters of unequal size (1 to 60), shared normal effects in W and in Y; fold = none
 cweights both
 pair     three arms, multinomial logit, pair (2,0)
 const    g = 1/2 for every row, three arms 1/3 in pair3c
python own4.py law n draws degree"""
import sys,numpy as np,warnings
from multiprocessing import Pool
warnings.simplefilter("ignore")
ex=lambda x:1/(1+np.exp(-np.clip(x,-40,40)))
def newton(y,off,X,w):
    s=np.sqrt((w[:,None]*X**2).mean(0));Z=X/s;e=np.zeros(X.shape[1])
    for _ in range(100):
        p=ex(off+Z@e);S=Z.T@(w*(y-p))
        if abs(S).max()/len(y)<1e-11: return e/s
        st=np.linalg.lstsq((Z*(w*p*(1-p))[:,None]).T@Z,S,rcond=None)[0];e=e+st*min(1,5/max(abs(st).max(),1e-300))
    return None
def wls(X,y,w): r=np.sqrt(w);return np.linalg.lstsq(X*r[:,None],y*(r if y.ndim==1 else r[:,None]),rcond=None)[0]
def draw(law,n,r):
    w=np.ones(n);cl=np.arange(n)
    if law in("end","inside","inside2"):
        v,p={"end":([.49,.50,.51,.80],[.32,.33,.34,.01]),"inside":([.49,.50,.51,.80,.65],[.30,.30,.30,.09,.01]),"inside2":([.60,.62,.64,.20,.40],[.30,.30,.30,.09,.01])}[law]
        g=r.choice(v,n,p=p);W=r.normal(size=n);V=(r.random(n)<.3)*1.;A=(r.random(n)<g)*1;Y=(r.random(n)<.5)*1.
        return A,Y,np.c_[1-g,g],np.c_[np.ones(n),V],np.c_[W,V],w,cl,(1,0),np.zeros(2),True
    if law in("clusters","cweights"):
        G=n//15;sz=r.choice([1,3,6,12,25,60],G,p=[.2,.2,.2,.2,.15,.05]);cl=np.repeat(np.arange(G),sz);n=len(cl);w=np.ones(n)
        b=r.normal(size=(G,2))[cl];V=.6*b[:,0]+.8*r.normal(size=n);W=r.normal(size=n);u=.7*b[:,1]
    else: V,W=r.normal(size=(2,n));u=0
    if law in("weights","cweights"): w=np.exp(1.2*r.normal(size=n));w=w/w.mean()
    if law in("pair","pair3c"):
        E=np.c_[np.zeros(n),.5*V-.3*W,-.4*V+.5*W]*(law=="pair");P=np.exp(E);P/=P.sum(1,keepdims=True);A=(r.random(n)[:,None]>P.cumsum(1)).sum(1);A=np.minimum(A,2);pr=(2,0)
    else: g=np.full(n,.5) if law=="const" else ex(.6*V-.4*W);P=np.c_[1-g,g];A=(r.random(n)<g)*1;pr=(1,0)
    Y=V+W+1.5*V*W+(A==pr[0])*(1+V+.5*W)+.3*(A==1)*(len(P[0])==3)+u+r.normal(size=n)
    return A,Y,P,np.c_[np.ones(n),V],np.c_[V,W],w,cl,pr,np.array([1.,1.]),False
def one(t):
    law,n,s,deg=t;r=np.random.default_rng([s,n,77]);A,Y,P,phi,X,w,cl,pr,tr,binary=draw(law,n,r);n=len(A);K=P.shape[1]
    lo,hi=(0,1) if binary else (Y.min()-.1*np.ptp(Y),Y.max()+.1*np.ptp(Y));sp=hi-lo;y=(Y-lo)/sp
    D=lambda a:np.column_stack([np.ones(n),X]+[(a==k)*np.ones(n) for k in range(1,K)])
    if binary:
        c=newton(y,np.zeros(n),D(A),w)
        if c is None: return None
        q=[D(k)@c for k in range(K)]
    else:
        c=wls(D(A),y,w);q=[np.clip(D(k)@c,1e-4,1-1e-4) for k in range(K)];q=[np.log(v/(1-v)) for v in q]
    sg={pr[0]:1,pr[1]:-1};h={k:sg.get(k,0)*phi/P[:,[k]] for k in range(K)}
    H=np.choose(A[:,None],[h[k] for k in range(K)]);off=np.choose(A,q);use=np.isin(A,pr)
    e=newton(y[use],off[use],H[use],w[use])
    if e is None: return None
    Q={k:ex(q[k]+h[k]@e) for k in pr};QA=np.where(A==pr[0],Q[pr[0]],Q[pr[1]]);res=np.where(use,y-QA,0)
    tau=Q[pr[0]]-Q[pr[1]];Mi=np.linalg.inv((w[:,None]*phi).T@phi/n);b0=Mi@(phi.T@(w*tau)/n)
    out={}
    for how in("tmle","raw","clamp","near"):
        C=np.zeros_like(phi)
        if how!="tmle":
            for a in pr:
                m=A==a;x=P[:,a];mu,sd=x[m].mean(),max(x[m].std(),1e-12);xr=x
                if how=="clamp": xr=x.clip(x[m].min(),x[m].max())
                if how=="near":
                    u=np.unique(x[m]);i=np.searchsorted(u,x).clip(1,max(len(u)-1,1));L,R=u[i-1],u[np.minimum(i,len(u)-1)];xr=np.where(abs(x-L)<=abs(R-x),L,R)
                B=lambda z:np.vander(((z-mu)/sd if x[m].std()>1e-12 else 0*z),deg+1)
                co=wls(B(x[m]),phi[m]*(y-Q[a])[m,None],w[m]);C+=sg[a]*(B(xr)@co)/x[:,None]*(m-x)[:,None]
        b=b0-Mi@((w[:,None]*C).mean(0));I=(w[:,None]*(phi*(tau-phi@b)[:,None]+H*res[:,None]-C))@Mi
        T=np.zeros((cl.max()+1,phi.shape[1]));np.add.at(T,cl,I);G=len(T)
        out[how]=(b*sp-tr,np.sqrt((T**2).sum(0)*G/(G-1))/n*sp,abs(I.mean(0)).max())
    absent=any(((A==a)&(P[:,a]==v)).sum()==0 for a in pr for v in np.unique(P[:,a])) if binary else False
    return out,absent
if __name__=="__main__":
    law,n,m,deg=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);f=lambda v:" ".join(f"{x:.3f}" for x in v)
    with Pool(3) as p: R=[x for x in p.imap_unordered(one,[(law,n,s,deg) for s in range(m)],8) if x]
    print(f"\n{law} n={n} degree {deg}: fits {len(R)}/{m}, a site lacks an arm in {np.mean([x[1] for x in R]):.3f}")
    for tag,XX in (("all",[x[0] for x in R]),("absent",[x[0] for x in R if x[1]])):
        if len(XX)<50: continue
        for k in("tmle","raw","clamp","near"):
            b=np.array([x[k][0] for x in XX]);se=np.array([x[k][1] for x in XX]);sd=b.std(0) if k=="tmle" else sd
            print(f"  {tag:6s} {k:5s} cover {f((abs(b)<1.96*se).mean(0))} | bias/sd {f(b.mean(0)/b.std(0))} | spread/tmle {f(b.std(0)/sd)} | SE/spread {f(se.mean(0)/b.std(0))} | max|b|/tmle sd {f(abs(b).max(0)/sd)} | curve mean {max(x[k][2] for x in XX):.0e}")
