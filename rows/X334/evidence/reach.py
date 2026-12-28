"""The added variance of plan section 2 on random laws in which two policies differ, by equal or unequal amounts.

Four strata with their own size, treatment chance and risks. A policy is its chance to treat in each stratum. Kinds: one way (all against all
but S), two ways, natural course, graded (a stochastic policy against treat all), tilt (odds against the natural course). In "one2" and "two2"
the differing rows of one direction are two strata. The mechanism is known and the outcome model saturated. For each level and sign the units
are ordered by the weight |gap| / g. At each cut above which the outcomes seen at that level take one value, or there are none, the reach is
q sum |gap| / n, q = 1 - .025^(1/m). The group adds the largest (reach / z)^2 less the variance V that the curve shows for the group.
Columns: none = nothing added, added = the chosen rule. Printed: laws under .93, under .92, lowest. Arguments: laws, seed.
"""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from cand import candidates
from multiprocessing import get_context
Z=1.959963984540054;K=4
def bound(m): return np.where(m>0,1-.025**(1/np.maximum(m,1)),1.)
def draw(n,w,g,q,p1,p0,R,seed,above=True):
    rng=np.random.default_rng(seed);Nk=rng.multinomial(n,w,R).astype(float).T;c=[];I1=[];I0=[];psi1=psi0=0.;tr=0.;rows={};ev={};see={}
    for k in range(K):
        N=Nk[k];A=rng.binomial(N.astype(int),g[k]).astype(float);B=rng.binomial(A.astype(int),q[k][1]).astype(float);U=rng.binomial((N-A).astype(int),q[k][0]).astype(float)
        h1=np.where(A>0,B/A,np.where(N-A>0,U/(N-A),.5));h0=np.where(N-A>0,U/(N-A),h1);tr+=w[k]*(p1[k]-p0[k])*(q[k][1]-q[k][0])
        m1=p1[k]*h1+(1-p1[k])*h0;m0=p0[k]*h1+(1-p0[k])*h0;psi1=psi1+N/n*m1;psi0=psi0+N/n*m0;rows[1,k]=A;rows[0,k]=N-A;ev[1,k]=B;ev[0,k]=U;d=(p1[k]-p0[k])**2;see[1,k]=d/g[k]**2*(B*(1-h1)**2+(A-B)*h1**2)/n**2;see[0,k]=d/(1-g[k])**2*(U*(1-h0)**2+(N-A-U)*h0**2)/n**2
        for cnt,a,y in((B,1,1),(A-B,1,0),(U,0,1),(N-A-U,0,0)):
            Q=h1 if a else h0;f=(1/g[k] if a else 1/(1-g[k]));c.append(cnt);I1.append(f*(p1[k] if a else 1-p1[k])*(y-Q)+m1);I0.append(f*(p0[k] if a else 1-p0[k])*(y-Q)+m0)
    def mom(f):
        mu=sum(x*y for x,y in zip(c,f))/n;f=[x-mu for x in f];s2,s3,s4=[sum(x*y**e for x,y in zip(c,f)) for e in(2,3,4)]
        return s2/n/n,s3/(6*np.maximum(s2,1e-300)**1.5),s2,s4
    v1=mom(I1)[0];v0=mom(I0)[0];vd,acc,s2,s4=mom([x-y for x,y in zip(I1,I0)]);ok=(v1>0)&(v0>0)&(vd>1e-12*v1)&(psi1>0)&(psi1<1)&(psi0>0)&(psi0<1)
    for a in(0,1): # the library withholds the interval when a whole arm shows one value
        t=sum(rows[a,k] for k in range(K));e=sum(ev[a,k] for k in range(K));ok&=(e>0)&(e<t)
    nu=2/np.maximum(s4/s2**2-1/n,1e-12);r=np.clip((v1+v0-vd)/2/np.sqrt(v1*v0),-1,1);add=np.zeros(R);tot=np.zeros(R);hid=np.zeros(R,bool)
    for a in(0,1):
        ga=[g[k] if a else 1-g[k] for k in range(K)];gap=[(p1[k]-p0[k])*(1 if a else -1) for k in range(K)]
        for s in(-1,1):
            ks=sorted([k for k in range(K) if gap[k]*s>1e-12],key=lambda k:-abs(gap[k])/ga[k])
            if not ks: continue
            m=y=S=0.;best=np.zeros(R);
            for j,k in enumerate(ks):
                m=m+rows[a,k];y=y+ev[a,k];S=S+Nk[k]*abs(gap[k])
                if j+1<len(ks) and np.isclose(abs(gap[k])/ga[k],abs(gap[ks[j+1]])/ga[ks[j+1]]): continue
                z=(y==0)|(y==m);x=np.where(z,bound(m)*S/n,0);best=np.maximum(best,x)
            for v in(0,1): # the order by predicted outcome: with a saturated model the strata that show only v come first
                only=[(rows[a,k]>0)&(ev[a,k]==v*rows[a,k]) for k in ks];m=sum(np.where(o,rows[a,k],0) for o,k in zip(only,ks));S=sum(np.where(o,Nk[k]*abs(gap[k]),0) for o,k in zip(only,ks));best=np.maximum(best,np.where(m>0,bound(m)*S/n,0))
            V=sum(see[a,k] for k in ks);tot+=np.maximum((best/Z)**2-V,0)
    def miss(v): 
        l,h=candidates(psi1-psi0,np.sqrt(v),psi1,np.sqrt(v1),psi0,np.sqrt(v0),r,acc,nu)["skew_t"];return ~((l<=tr)&(tr<=h))
    M=candidates(psi1-psi0,np.sqrt(vd),psi1,np.sqrt(v1),psi0,np.sqrt(v0),r,acc,nu)["mover"]
    return pd.DataFrame(dict(r=r,none=miss(vd),added=miss(vd+tot),mover=~((M[0]<=tr)&(tr<=M[1])),len=np.sqrt(1+tot/vd),mlen=(M[1]-M[0])/(2*Z*np.sqrt(vd)),hid=tot>0)).loc[ok&((r>.3)|(not above))]

def law(s,R,seed0):
    rng=np.random.default_rng([seed0,s]);kind=["one","two","natural","graded","tilt","one2","two2"][s%7];n=int(rng.choice([1000,3000,8000,20000]))
    w=10**rng.uniform(-2.3,-.4,K);w[0]=1.;w=w/w.sum();G=[.05,.1,.2,.3,.5,.7,.9,.95];g=np.full(K,rng.choice(G)) if rng.random()<.4 else rng.choice(G,K)
    e=lambda x:1/(1+np.exp(-x));q=[(e(rng.uniform(-5,3)),e(rng.uniform(-5,3))) for _ in range(K)];one=np.ones(K)
    if kind=="one": p1,p0=one,np.array([1,0,1,1.])
    elif kind=="one2": p1,p0=one,np.array([1,0,0,1.])
    elif kind=="two": p1,p0=np.array([1,1,0,1.]),np.array([1,0,1,1.])
    elif kind=="two2": p1,p0=np.array([1,1,1,0.]),np.array([1,0,0,1.])
    elif kind=="natural": p1,p0=np.array([1,0,1,1.]),g.copy()
    elif kind=="graded": p1,p0=one,rng.choice([1,.99,.95,.8,.5,0.],K)
    else: od=rng.choice([.2,.5,.8,1.05,1.25,2,5]);p1,p0=od*g/(od*g+1-g),g.copy()
    return kind,n,w,g,q,p1,p0,R,int(s+10**6*seed0)
C=["mover","none","added"]
def one(a):
    kind,*b=a;D=draw(*b,False)
    if len(D)<b[-2]*.5: return None
    return dict(kind=kind,s=b[-1]%10**6,r=D.r.median(),**{k:1-D[k].mean() for k in C},len=D.len.mean(),mlen=D.mlen.mean(),law=str([np.round(x,3).tolist() if not isinstance(x,int) else x for x in b[:6]]))
if __name__=="__main__":
    N,seed=int(sys.argv[1]),int(sys.argv[2])
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame([x for x in P.map(one,[law(s,4000,seed) for s in range(N)],chunksize=16) if x])
    D.to_csv(f"/tmp/reach{seed}.csv",index=False)
    for t,E in(("r at most .3",D[D.r<=.3]),("r above .3",D[D.r>.3]),("all",D)):
        for k,g in [("all",E)]+(list(E.groupby("kind")) if t!="all" else []):
            print("%-13s %-8s %5d"%(t,k,len(g))," | ".join("%s: %d, %d, %.3f"%(c,(g[c]<.93).sum(),(g[c]<.92).sum(),g[c].min()) for c in C),"| mean SE factor: median law %.3f, 75%% %.3f, 95%% %.2f"%tuple(g.len.quantile([.5,.75,.95])),"| MOVER length over nothing added, median %.3f"%g.mlen.median())
