"""Random laws: two known policies on K binary nodes, no covariates, known mechanism, at least one policy stochastic at some node.
The estimate is sum over paths of (P1 - P0) times the path mean. Vectorised over draws, by path counts.
Rules: mover = today, none = skew-widened t with nothing added, plan = plan section 2, credit = V counts at most what the unit's combined
residual shows, nodes = that, and the parts of different nodes add as SEs, not as variances.
Printed: laws, laws under .93, under .92, lowest; then the worst laws of the plan's rule. Arguments: K, laws, draws, seed, [same|any|cancel]."""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore")
H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence")]
import numpy as np,pandas as pd,itertools
from multiprocessing import get_context
from cand import candidates
Z=1.959963984540054
def reach(order,M,o1,o0,n,value=None):
    ix=np.argsort(-order,axis=1,kind="stable");t=lambda x:np.take_along_axis(x,ix,1)
    c=t(order);M=np.cumsum(t(M),1);a=np.cumsum(t(o1),1);b=np.cumsum(t(o0),1)
    end=np.ones(c.shape,bool);end[:,:-1]=~(np.isclose(c[:,1:],c[:,:-1],rtol=1e-9)|((c[:,1:]==-np.inf)&(c[:,:-1]==-np.inf)))
    k=end&((a==0)|(b==0) if value is None else (a if value==0 else b)==0)&(c>-np.inf);m=np.maximum(a,b)
    return np.max(np.where(k,np.where(m>0,1-.025**(1/np.maximum(m,1)),1.)*M,0),axis=1)/n
def setup(g,p1,p0):
    K=len(g);P=np.array(list(itertools.product((0,1),repeat=K)));pr=lambda p,k,l:p[k] if l else 1-p[k]
    prod=lambda p,a,b:np.array([np.prod([pr(p,j,x[j]) for j in range(a,b)]) if b>a else 1. for x in P]);return K,P,pr,prod
def parts(n,g,p1,p0,N,E):
    """Added variances of the plan, of credit and of nodes, for R draws of path counts N and events E."""
    K,P,pr,prod=setup(g,p1,p0);R=len(N);G=prod(g,0,K);D=(prod(p1,0,K)-prod(p0,0,K))/G;F=N-E;yb=np.divide(E,N,out=np.zeros_like(E),where=N>0);r2=E*(1-yb)**2+F*yb**2;gr=[]
    for k in range(K):
        s=np.array([np.prod([min(pr(p1,j,x[j]),pr(p0,j,x[j]))/pr(g,j,x[j]) for j in range(k)]) if k else 1. for x in P])
        for lev in(0,1):
            gap=pr(p1,k,lev)-pr(p0,k,lev)
            if abs(gap)<1e-12: continue
            f=p1 if gap>0 else p0;at=P[:,k]==lev;mass=s*abs(gap);use=mass>1e-12;c=np.where(use,mass/pr(g,k,lev),-np.inf);fut=prod(f,k+1,K)
            H=np.where(at&use,np.where(use,c,0)*fut/prod(g,k+1,K),0);fol=H>0;pred=np.zeros((R,len(P)))
            for i,x in enumerate(P):
                for z,zz in enumerate(P):
                    if (zz[:k]==x[:k]).all() and zz[k]==lev: pred[:,i]+=fut[z]*yb[:,z]
            o1,o0=E*fol,F*fol;M=N*mass;B=lambda o,u:np.where(u,o,-np.inf)*np.ones((R,1));r=np.maximum.reduce([reach(B(c,use),M,o1,o0,n),reach(B(-pred,use),M,o1,o0,n,0),reach(B(pred,use),M,o1,o0,n,1)])
            if k<K-1: r=np.maximum.reduce([r,reach(B(H,fol),N*H,o1,o0,n),reach(B(-yb,fol&(N>0)),N*H,o1,o0,n,0),reach(B(yb,fol&(N>0)),N*H,o1,o0,n,1)])
            gr.append((k,r,H))
    S=sum(H**2 for *_,H in gr);fac=np.minimum(1,np.divide(D**2,S,out=np.ones_like(S),where=S>0));plan=np.zeros(R);cr=np.zeros(R);nd=np.zeros((K,R))
    for k,r,H in gr:
        plan+=np.maximum(0,(r/Z)**2-(H**2*r2).sum(1)/n**2);u=np.maximum(0,(r/Z)**2-(H**2*fac*r2).sum(1)/n**2);cr+=u;nd[k]+=u
    return plan,cr,np.sqrt(nd).sum(0)**2
def draw(n,g,p1,p0,q,R,rng):
    K,P,pr,prod=setup(g,p1,p0)
    G=prod(g,0,K);W1,W0=prod(p1,0,K),prod(p0,0,K);L1,L0=W1/G,W0/G;D=L1-L0;tr=((W1-W0)*q).sum()
    N=rng.multinomial(n,G,R).astype(float);need=(W1+W0)>0;N=N[(N[:,need]>0).all(1)];R=len(N)
    E=rng.binomial(N.astype(int),q).astype(float);F=N-E;yb=np.divide(E,N,out=np.zeros_like(E),where=N>0)
    def mom(c):
        s2,s3,s4=[(c**j*(E*(1-yb)**j+F*(-yb)**j)).sum(1) for j in(2,3,4)];x=np.maximum(s2,1e-300)
        return s2/n/n,s3/(6*x**1.5),2/np.maximum(s4/x**2-1/n,1e-12)
    v,acc,nu=mom(D);v1=mom(L1)[0];v0=mom(L0)[0];psi1,psi0=(W1*yb).sum(1),(W0*yb).sum(1);plan,cr,nodes=parts(n,g,p1,p0,N,E)
    ok=(v1>0)&(v0>0)&(v>1e-12*np.maximum(v1,v0))&(psi1>0)&(psi1<1)&(psi0>0)&(psi0<1)
    r=np.clip((v1+v0-v)/2/np.sqrt(np.maximum(v1*v0,1e-300)),-1,1);ci=lambda vv:candidates(psi1-psi0,np.sqrt(vv),psi1,np.sqrt(v1),psi0,np.sqrt(v0),r,acc,nu);cov=lambda i:(i[0]<=tr)&(tr<=i[1])
    I=dict(mover=ci(v)["mover"],none=ci(v)["skew_t"],plan=ci(v+plan)["skew_t"],credit=ci(v+cr)["skew_t"],nodes=ci(v+nodes)["skew_t"])
    return {**{k:cov(i)[ok].mean() for k,i in I.items()},"ok":ok.mean(),"r":np.median(r[ok]) if ok.any() else np.nan,"se_plan":np.sqrt(1+plan/np.maximum(v,1e-300))[ok].mean(),"se_nodes":np.sqrt(1+nodes/np.maximum(v,1e-300))[ok].mean()}
def law(K,s,seed,kind):
    rng=np.random.default_rng([seed,K,s]);n=int(rng.choice([1000,3000,8000]));g=rng.choice([.2,.3,.5,.7],K);c=[.1,.2,.3,.4,.5,.6,.7,.8,.9]
    p1=rng.choice(c,K);p0=rng.choice(c,K)
    if kind=="same": p1,p0=np.maximum(p1,p0),np.minimum(p1,p0)
    if kind=="cancel": # path 1..1 has one chance under both policies
        a=rng.uniform(.5,.95);b=rng.uniform(.1,.6);d=rng.uniform(max(a*b+.02,.1),.95);p1=np.r_[a,b,np.full(K-2,.5)];p0=np.r_[d,a*b/d,np.full(K-2,.5)]
    q=10**rng.uniform(-3.3,-.1,2**K);
    if kind=="cancel": q[2**K-1 if K==2 else -1]=rng.uniform(.1,.6)
    return n,g,p1,p0,q
def one(a):
    K,s,R,seed,kind=a;n,g,p1,p0,q=law(K,s,seed,kind)
    if (abs(p1-p0)<1e-9).all(): return None
    d=draw(n,g,p1,p0,q,R,np.random.default_rng([seed,K,s,1]))
    return None if not d["ok"]>.8 else dict(s=s,n=n,g=g.round(2).tolist(),p1=p1.round(2).tolist(),p0=p0.round(2).tolist(),q=q.round(4).tolist(),**d)
if __name__=="__main__":
    K,L,R,seed=map(int,sys.argv[1:5]);kind=sys.argv[5]
    with get_context("spawn").Pool(4) as p:T=pd.DataFrame([x for x in p.map(one,[(K,s,R,seed,kind) for s in range(L)],chunksize=8) if x])
    print("K",K,kind,len(T),"|"," | ".join("%s: %d, %d, %.3f"%(c,(T[c]<.93).sum(),(T[c]<.92).sum(),T[c].min()) for c in("mover","none","plan","credit","nodes")),"| median SE factor plan %.3f nodes %.3f; 95%%: %.2f %.2f"%(*T[["se_plan","se_nodes"]].median(),*T[["se_plan","se_nodes"]].quantile(.95)))
    pd.set_option("display.width",330,"display.max_colwidth",90);print(T.sort_values("plan").head(6).round(3).to_string())
