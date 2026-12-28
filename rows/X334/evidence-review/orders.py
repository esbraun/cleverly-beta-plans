"""Finding 1 of the repeat: which order of the node weights, by the chance after the bound (rev 8), before it (rev 9), or both with the larger
reach. Treat all against a policy that treats less in up to three parts of S, one node, known mechanism with a bound, cell counts drawn directly.
Outcome model: cell = cell means; pooled = one risk per arm for all of S (correct where the parts share one risk). One-step estimate and curve
with the bounded chance. bias shows what the bound does to a wrong model. Arguments: example DRAWS | search LAWS DRAWS SEED cell|pooled
(search also splits the laws by the share of rows whose chance lies under the bound, and by the package's default bound or a larger one)"""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore")
H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence")]
import numpy as np,pandas as pd
from multiprocessing import get_context
from cand import candidates
from nodes_search import reach
Z=1.959963984540054;C=["mover","none","bounded","free","both"]
def draw(n,w,g,gap,q1,q0,b,model,R,rng):
    K=len(w);gap=np.asarray(gap,float);g=np.asarray(g);gb=np.clip(g,b,1-b);N=rng.multinomial(n,w,R);A=rng.binomial(N,g);B=N-A;E1=rng.binomial(A,q1).astype(float);E0=rng.binomial(B,q0).astype(float);A=A.astype(float);B=B.astype(float);U=gap>0
    def fit(E,M):
        Q=np.where(M>0,E/np.maximum(M,1),.5)
        if model=="pooled": Q[:,U]=((E[:,U].sum(1)+0)/np.maximum(M[:,U].sum(1),1))[:,None]
        return Q
    Q1,Q0=fit(E1,A),fit(E0,B);p=N/n;cells=[(E1,1/gb,1-Q1,1,0),(A-E1,1/gb,-Q1,1,0),(E0,1/(1-gb),1-Q0,0,1),(B-E0,1/(1-gb),-Q0,0,1)] # count, weight, residual, treated
    D=[];I1=[];I0=[];r=1-gap # policy 1 treats all, policy 0 with chance r
    for c,h,e,t,u in cells: I1.append(t*h*e+Q1);I0.append((r*t+gap*u)*h*e+r*Q1+gap*Q0)
    cn=[c for c,*_ in cells];m=lambda I:sum((c*x).sum(1) for c,x in zip(cn,I))/n
    psi1,psi0=m(I1),m(I0)
    def mom(I):
        mu=m(I)[:,None];s2,s3,s4=[sum((c*(x-mu)**j).sum(1) for c,x in zip(cn,I)) for j in(2,3,4)];s=np.maximum(s2,1e-300);return s2/n/n,s3/(6*s**1.5),2/np.maximum(s4/s**2-1/n,1e-12)
    v1=mom(I1)[0];v0=mom(I0)[0];v,acc,nu=mom([x-y for x,y in zip(I1,I0)]);tr=(w*gap*(q1-q0)).sum();ad={k:np.zeros(R) for k in C[2:]}
    for o1,o0,G,F,Q in((E1,A-E1,gb,g,Q1),(E0,B-E0,1-gb,1-g,Q0)):
        S=lambda o:np.where(U,o,-np.inf)*np.ones((R,1));M=N*gap;V=((gap/G)**2*(o1*(1-Q)**2+o0*Q**2)).sum(1)/n**2;z=np.maximum(reach(S(-Q),M,o1,o0,n,0),reach(S(Q),M,o1,o0,n,1));a,f=reach(S(gap/G),M,o1,o0,n),reach(S(gap/F),M,o1,o0,n)
        for k,x in(("bounded",a),("free",f),("both",np.maximum(a,f))): ad[k]+=np.maximum(0,(np.maximum(x,z)/Z)**2-V)
    ok=(v1>0)&(v0>0)&(v>1e-12*v1)&(psi1>0)&(psi1<1)&(psi0>0)&(psi0<1);rr=np.clip((v1+v0-v)/2/np.sqrt(np.maximum(v1*v0,1e-300)),-1,1);ci=lambda x:candidates(psi1-psi0,np.sqrt(x),psi1,np.sqrt(v1),psi0,np.sqrt(v0),rr,acc,nu);cov=lambda i:((i[0]<=tr)&(tr<=i[1]))[ok].mean()
    out=dict(mover=cov(ci(v)["mover"]),none=cov(ci(v)["skew_t"]),**{k:cov(ci(v+x)["skew_t"]) for k,x in ad.items()},ok=ok.mean(),bias=((psi1-psi0)[ok].mean()-tr)/(psi1-psi0)[ok].std(),lost=((ad["free"]<.5*ad["bounded"])&ok).mean(),gained=((ad["bounded"]<.5*ad["free"])&ok).mean())
    out.update({"se_"+k:np.sqrt(1+x/np.maximum(v,1e-300))[ok].mean() for k,x in ad.items()});return out
def law(s,seed,model):
    rng=np.random.default_rng([seed,s]);n=int(rng.choice([2000,6000,20000]));K=int(rng.integers(2,4));g=10**rng.uniform(-2.6,-.4,K);m=10**rng.uniform(0,2,K);w=m/g/n
    if w.sum()>.6: w*=.6/w.sum()
    gap=rng.choice([1,.8,.5,.2,.1,.05],K);q1=1/(1+np.exp(-rng.uniform(-4,2,K)));q0=1/(1+np.exp(-rng.uniform(-4,0,K)));b=float(rng.choice([.05,.025,5/(np.sqrt(n)*np.log(n))]))
    if model=="pooled": q1[:]=q1[0];q0[:]=q0[0]
    return n,np.r_[1-w.sum(),w],np.r_[.5,g],np.r_[0,gap],np.r_[.2,q1],np.r_[.2,q0],b
def one(a):
    s,R,seed,model=a;L=law(s,seed,model);d=draw(*L,model,R,np.random.default_rng([seed,s,1]));return dict(s=s,law=str([np.round(x,4).tolist() for x in L]),under=bool((L[2]<L[6]).any()),**d)
if __name__=="__main__":
    if sys.argv[1]=="example":
        for r1,r2 in((.04,.04),(.08,.08),(.04,.5),(.08,.5),(.12,.5),(.08,.3)):
            for model in("pooled","cell"):
                for b in(.05,.025,.0074):
                    d=draw(6000,np.array([4900,600,500])/6000,[.5,.04,.004],[0,1,.2],np.array([.2,r1,r2]),np.array([.2,.1,.1]),b,model,int(sys.argv[2]),np.random.default_rng(3));print("risks",r1,r2,model,"bound",b,{k:round(float(v),3) for k,v in d.items()})
    else:
        N,R,seed=map(int,sys.argv[2:5]);model=sys.argv[5]
        with get_context("spawn").Pool(4) as p:T=pd.DataFrame(p.map(one,[(s,R,seed,model) for s in range(N)],chunksize=16))
        T=T[T.ok>.5]
        for t,g in(("some chance under the bound",T[T.under]),("none under it",T[~T.under])):
            print(model,"seed",seed,t,len(g),"|"," | ".join("%s: %d, %d, %.3f"%(c,(g[c]<.93).sum(),(g[c]<.92).sum(),g[c].min()) for c in C),"| laws where free is lower than bounded by over .01: %d, the reverse %d; largest drop %.3f | mean SE factor, median law and 95%%:"%((g.free<g.bounded-.01).sum(),(g.bounded<g.free-.01).sum(),(g.bounded-g.free).max()),{k:g["se_"+k].quantile([.5,.95]).round(3).tolist() for k in C[2:]})
        L=[eval(x) for x in T.law];T["share"]=[sum(w for w,g in zip(l[1],l[2]) if g<l[6]) for l in L];T["default"]=[l[6] not in(.05,.025) for l in L]
        for lo,hi in((0,.05),(.05,.25),(.25,1)):
            for d in(True,False):
                g=T[(T.share>lo)&(T.share<=hi)&(T.default==d)]
                if len(g): print(model,"share",lo,hi,"default bound" if d else "bound .025 or .05",len(g)," | ".join("%s: %d, %d, %.3f"%(c,(g[c]<.93).sum(),(g[c]<.92).sum(),g[c].min()) for c in C),"| free lower by over .01: %d, higher: %d"%((g.free<g.bounded-.01).sum(),(g.bounded<g.free-.01).sum()))
        pd.set_option("display.width",300,"display.max_colwidth",190);print(T.assign(d=T.bounded-T.free).sort_values("d").tail(4)[["s","law","mover","none","bounded","free","both","bias","lost"]].round(3).to_string());print(T.sort_values("both").head(4)[["s","law","mover","none","bounded","free","both","bias"]].round(3).to_string())
