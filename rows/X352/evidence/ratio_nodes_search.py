"""Coverage for the log ratio of two policies on K binary nodes, over random laws. The laws, draws and path counts are those of
X334's evidence-review/nodes_search.py (known mechanism, no covariates).

Rules: wald = today, none = skew-widened t with nothing added, plan = the groups' parts summed as variances, credit = V counts at most what the
unit's combined residual shows, nodes = that, and the totals of different nodes add as SEs. Shared rows with no gap at the last node are one
group, counted with the last node, read over the whole follow-up and per level of the last node. flag = X334's flag at 1.3 (chosen). Arguments: K, laws, draws, seed, any|same|cancel|part|static."""
import sys,warnings,itertools;warnings.filterwarnings("ignore")
from pathlib import Path
sys.path[:0]=[str(Path(__file__).parents[2]/"X334/evidence-review")]
import importlib.util as iu
import numpy as np,pandas as pd
from multiprocessing import get_context
from scipy import stats
spec=iu.spec_from_file_location("x334_nodes",Path(__file__).parents[2]/"X334/evidence-review/nodes_search.py");X=iu.module_from_spec(spec);spec.loader.exec_module(X)
reach,setup,Z=X.reach,X.setup,X.Z;C=2*Z*Z+1
def parts(n,g,p1,p0,N,E,l1,l0,check=False):
    """Added variances on the log scale. l1, l0: the slopes of each draw."""
    K,P,pr,prod=setup(g,p1,p0);R=len(N);G=prod(g,0,K);D=l1[:,None]*prod(p1,0,K)/G-l0[:,None]*prod(p0,0,K)/G;F=N-E;yb=np.divide(E,N,out=np.zeros_like(E),where=N>0);r2=E*(1-yb)**2+F*yb**2;gr=[];tot=np.zeros((R,len(P)))
    def add(k,order,mass,use,H,pred):
        fol=H>0;o1,o0=E*fol,F*fol;M=N*mass;B=lambda o,u:np.where(u,o,-np.inf)*np.ones((R,1));r=np.zeros(R)
        if order is not None: r=np.maximum.reduce([reach(B(order,use),M,o1,o0,n),reach(B(-pred,use),M,o1,o0,n,0),reach(B(pred,use),M,o1,o0,n,1)])
        if order is None or k<K-1: r=np.maximum.reduce([r,reach(B(H,fol),N*H,o1,o0,n),reach(B(-yb,fol&(N>0)),N*H,o1,o0,n,0),reach(B(yb,fol&(N>0)),N*H,o1,o0,n,1)])
        gr.append((k,r,H))
    for k in range(K):
        s=np.array([np.prod([min(pr(p1,j,x[j]),pr(p0,j,x[j]))/pr(g,j,x[j]) for j in range(k)]) if k else 1. for x in P])
        for lev in(0,1):
            a1,a0=pr(p1,k,lev),pr(p0,k,lev);gap=a1-a0
            if abs(gap)<1e-12: continue
            f=p1 if gap>0 else p0;at=P[:,k]==lev;fut=prod(f,k+1,K)/prod(g,k+1,K)
            signed=s*((l1*a1-l0*a0)[:,None] if k==K-1 else ((l1 if gap>0 else l0)*gap)[:,None]);mass=abs(signed);use=mass>1e-12;H=np.where(at,mass/pr(g,k,lev)*fut,0);tot+=np.where(at,signed/pr(g,k,lev)*fut,0)
            pred=np.zeros((R,len(P)))
            for i,x in enumerate(P):
                for z,zz in enumerate(P):
                    if (zz[:k]==x[:k]).all() and zz[k]==lev: pred[:,i]+=prod(f,k+1,K)[z]*yb[:,z]
            add(k,mass/pr(g,k,lev),mass,use,H,pred)
    both=np.array([np.prod([min(pr(p1,j,x[j]),pr(p0,j,x[j]))/pr(g,j,x[j]) for j in range(K)]) for x in P]);flat=np.array([abs(pr(p1,K-1,x[-1])-pr(p0,K-1,x[-1]))<1e-12 for x in P]);w=(l1-l0)[:,None]*both*flat
    if (both*flat>0).any(): add(K-1,None,abs(w),None,abs(w),None);tot+=w;view=[]
    else: view=None
    if view is not None:  # the second reading of the shared rows: each level of the last node, by the chance of the level
        s=np.array([np.prod([min(pr(p1,j,x[j]),pr(p0,j,x[j]))/pr(g,j,x[j]) for j in range(K-1)]) for x in P])
        for lev in(0,1):
            a=pr(p1,K-1,lev)
            if a<=1e-12: continue
            mass=s*a*abs(l1-l0)[:,None];use=mass>1e-300;at=P[:,K-1]==lev;pred=np.zeros((R,len(P)))
            for i,x in enumerate(P):
                for z,zz in enumerate(P):
                    if (zz[:K-1]==x[:K-1]).all() and zz[K-1]==lev: pred[:,i]=yb[:,z]
            fol=at&use;o1,o0=E*fol,F*fol;M=N*mass;B=lambda o,u:np.where(u,o,-np.inf)*np.ones((R,1));view.append((np.maximum.reduce([reach(B(mass/pr(g,K-1,lev),use),M,o1,o0,n),reach(B(-pred,use),M,o1,o0,n,0),reach(B(pred,use),M,o1,o0,n,1)]),fol))
    if check: return np.abs(tot-D).max()/np.abs(D).max()
    S=sum(H**2 for *_,H in gr);fac=np.minimum(1,np.divide(D**2,S,out=np.ones_like(S),where=S>0));plan=np.zeros(R);cr=np.zeros(R);nd=np.zeros((K,R))
    for i,(k,r,H) in enumerate(gr):
        plan+=np.maximum(0,(r/Z)**2-(H**2*r2).sum(1)/n**2);u=np.maximum(0,(r/Z)**2-(H**2*fac*r2).sum(1)/n**2);
        if view and i==len(gr)-1: u=np.maximum(u,sum(np.maximum(0,(q/Z)**2-(H**2*fac*r2*m).sum(1)/n**2) for q,m in view))  # the larger reading counts
        cr+=u;nd[k]+=u
    return plan,cr,np.sqrt(nd).sum(0)**2
def draw(n,g,p1,p0,q,R,rng):
    K,P,pr,prod=setup(g,p1,p0);G=prod(g,0,K);W1,W0=prod(p1,0,K),prod(p0,0,K);tr=np.log((W1*q).sum()/(W0*q).sum())
    N=rng.multinomial(n,G,R).astype(float);need=(W1+W0)>0;N=N[(N[:,need]>0).all(1)];R0=R;R=len(N);E=rng.binomial(N.astype(int),q).astype(float);F=N-E;yb=np.divide(E,N,out=np.zeros_like(E),where=N>0)
    psi1,psi0=(W1*yb).sum(1),(W0*yb).sum(1);ok=(psi1>0)&(psi1<1)&(psi0>0)&(psi0<1);N,E,F,yb,psi1,psi0=(x[ok] for x in(N,E,F,yb,psi1,psi0))
    if len(N)<.8*R0: return dict(ok=0.)
    l1,l0=1/psi1,1/psi0;D=(l1[:,None]*W1-l0[:,None]*W0)/G;s2,s3,s4=[(D**j*(E*(1-yb)**j+F*(-yb)**j)).sum(1) for j in(2,3,4)];x=np.maximum(s2,1e-300);v=s2/n/n;a=s3/(6*x**1.5);t=stats.t.ppf(.975,np.maximum(2/np.maximum(s4/x**2-1/n,1e-12),5));e=np.log(psi1/psi0)-tr
    zero=v<1e-14;a=np.where(zero,0,a);t=np.where(zero,Z,t);out=dict(ok=len(N)/R0,wald=(abs(e)<=Z*np.sqrt(v)).mean())
    for nm,h in zip(("none","plan","credit","nodes"),(0*v,*parts(n,g,p1,p0,N,E,l1,l0))):
        s=np.sqrt(v+h);out[nm]=((e-s*np.maximum(t,t-a*C)<=0)&(e+s*np.maximum(t,t+a*C)>=0));out[nm],cov=out[nm].mean(),out[nm];out["se_"+nm]=np.sqrt(1+h/np.maximum(v,1e-300))[~zero].mean()
        if nm=="none": bare=cov
        if nm=="nodes":  # X334's flag: added only over 1.3 SE. cov is the rule on every fit
            fl=np.sqrt(1+h/np.maximum(v,1e-300))>1.3;out["flag"]=np.where(fl,cov,bare).mean();out["flagged"]=fl.mean();out["unfl"]=bare[~fl].mean() if (~fl).mean()>=.1 else np.nan;out["harm"]=(~bare&~fl).mean()
    return out
def law(K,s,seed,kind):
    if kind in("any","same","cancel"): return X.law(K,s,seed,kind)
    rng=np.random.default_rng([seed,K,s,7]);n=int(rng.choice([1000,3000,8000]));g=rng.choice([.1,.2,.3,.5,.7],K);q=10**rng.uniform(-3,-.1,2**K)
    p1=np.ones(K);p0=np.ones(K)
    if kind=="part": p0[int(rng.integers(K))]=rng.choice([0.,.2,.5,.8,.9])  # one policy treats less at one node: shared rows with no gap at the last node
    if kind=="static": p0=rng.integers(0,2,K).astype(float);p0[int(rng.integers(K))]=0.;p1=np.where(p0==0,1.,p1)
    return n,g,p1,p0,q
def one(a):
    K,s,R,seed,kind=a;n,g,p1,p0,q=law(K,s,seed,kind)
    if (abs(p1-p0)<1e-9).all(): return None
    K,P,pr,prod=setup(g,p1,p0);G=prod(g,0,K)  # few: the rarer outcome's expected number among the rows that follow a policy, for the smaller of the two
    d=draw(n,g,p1,p0,q,R,np.random.default_rng([seed,K,s,1]))
    return None if not d["ok"]>.8 else dict(s=s,n=n,few=min(n*min((G*q)[w>0].sum(),(G*(1-q))[w>0].sum()) for w in(prod(p1,0,K),prod(p0,0,K))),g=g.round(2).tolist(),p1=p1.round(2).tolist(),p0=p0.round(2).tolist(),q=q.round(4).tolist(),**d)
if __name__=="__main__":
    K,L,R,seed=map(int,sys.argv[1:5]);kind=sys.argv[5];rng=np.random.default_rng(0);bad=0.
    for s in range(200):  # the groups' signed weights add up to the contrast's weight on every path
        n,g,p1,p0,q=law(K,s,seed,kind);bad=max(bad,parts(n,g,p1,p0,np.ones((2,2**K)),np.ones((2,2**K)),rng.uniform(1,50,2),rng.uniform(1,50,2),True))
    with get_context("spawn").Pool(4) as p:T=pd.DataFrame([x for x in p.map(one,[(K,s,R,seed,kind) for s in range(L)],chunksize=8) if x])
    M=T[T.few>=10]
    print("K",K,kind,len(T),"laws, weights add up to",("%.0e"%bad),"|"," | ".join("%s: %d, %.3f"%(c,(T[c]<.93).sum(),T[c].min()) for c in("wald","none","plan","credit","nodes","flag")),"| mean SE factor, median and 95%% point over laws: plan %.3f %.2f, nodes %.3f %.2f"%(T.se_plan.median(),T.se_plan.quantile(.95),T.se_nodes.median(),T.se_nodes.quantile(.95)))
    print("   both means expect 10 outcomes of each kind:",len(M),"laws |"," | ".join("%s: %d, %.3f"%(c,(M[c]<.93).sum(),M[c].min()) for c in("wald","none","plan","credit","nodes","flag")))
    U=T.dropna(subset=["unfl"]);U5=U[U.flagged<=.5];print("   flag at 1.3: %.3f of the fits flagged, mean over laws | unflagged fits, laws with 10%% or more: %d, under .93: %d, under .92: %d, lowest %.3f | with half or more: %d, under .92: %d, lowest %.3f | largest share of all fits that miss without a flag %.3f"%(T.flagged.mean(),len(U),(U.unfl<.93).sum(),(U.unfl<.92).sum(),U.unfl.min(),len(U5),(U5.unfl<.92).sum(),U5.unfl.min(),T.harm.max()))
    pd.set_option("display.width",330,"display.max_colwidth",90);W=T[(T.nodes<.93)|(T.plan<.93)].sort_values("nodes").head(5);print(W.round(3).to_string(index=False) if len(W) else "   none under .93")
