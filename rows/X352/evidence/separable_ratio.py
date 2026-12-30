"""The ratio of two plans with separable effects: the laws, draws and groups of X334's evidence/separable.py on the log scale. The slopes multiply
the two plans' numerators before the gap is taken, so a group is a factor, a level and a sign of N1 / psi1 - N0 / psi0. One treatment decision, so the
part is added to every fit. Printed: laws under .93 and .92 and the lowest coverage.
Arguments: laws, draws, seed, first law."""
import sys,warnings;warnings.filterwarnings("ignore")
from pathlib import Path
E=Path(__file__).resolve().parents[2]/"X334/evidence";sys.path[:0]=[str(E)]
import numpy as np,pandas as pd
from multiprocessing import get_context
from scipy import stats
import separable as X
from hidden_variance import added
N0=X.numerators;SL={}
def scaled(d,h,plan,cause,t): a,b,c=N0(d,h,plan,cause,t);k=SL.get(plan,1.);return a*k,b*k,c*k
X.numerators=scaled
def limits(e,v,a,nu,z=1.959963984540054):
    t=stats.t.ppf(.975,max(nu,5));C=2*z*z+1;s=np.sqrt(v);return e-s*max(t,t-a*C),e+s*max(t,t+a*C)
def one(a):
    s,R,seed=a;rng=np.random.default_rng([seed,s]);n=int(rng.choice([1000,3000]));ps=rng.choice([.03,.08,.2],3);p=np.r_[1-ps.sum(),ps];g=np.r_[.5,rng.choice([.05,.1,.3,.6],3)];T=3
    lam=10**rng.uniform(-3,-.7,(4,1,2,2))*np.ones((1,T,1,1))
    if s%2: lam[0]=1e-5
    tru=lambda P,c:p@N0(lam[...,0],lam[...,1],P,c,T)[2];out={(i,c):[] for i in range(3) for c in "DY"}
    for _ in range(R):
        S=rng.choice(4,n,p=p);A=(rng.random(n)<g[S]).astype(int);hz=lam[S,:,A];U=rng.random((n,T,2));dD=(U[...,0]<hz[...,0]).astype(float);dY=((U[...,1]<hz[...,1])&(dD==0)).astype(float);cens=rng.random((n,T))<.1;cens[:,0]=False
        ok=np.cumprod(~cens,1)>0;risk=ok&(X.before(1-np.maximum(dD,dY))>0);dD=dD*risk;dY=dY*risk;cell=S*2+A;est=np.zeros((4,T,2,2))
        for k in range(T):
            for j,(N,r) in enumerate(((dD,risk[:,k]),(dY,risk[:,k]&(dD[:,k]==0)))):
                m=np.bincount(cell,r,8).reshape(4,2);x=np.bincount(cell,r*N[:,k],8).reshape(4,2);est[:,k,:,j]=np.where(m>0,x/np.maximum(m,1),x.sum(0)/np.maximum(m.sum(0),1))
        est=np.clip(est,1e-9,1-1e-9);d,h=est[S,...,0],est[S,...,1];ch=np.stack([1-g[S],g[S]],1)[:,None,:]*(.9**np.arange(T))[None,:,None]
        for i,(P,Z0) in enumerate(X.PAIRS):
            for c in "DY":
                r1,r0=N0(d,h,P,c,T)[2],N0(d,h,Z0,c,T)[2];q1,q0=r1.mean(),r0.mean();SL.clear();SL.update({P:1/q1,Z0:1/q0})
                G,gap=X.parts(d,h,P,Z0,c,T,A,risk,dD,dY,ch);x=sum(q["sign"]*q["e"] for q in G)+gap;x=x-x.mean();s2=(x**2).sum();v=s2/n/n
                if not v>1e-16 or min(q1,q0)*n<.5: out[i,c].append((np.nan,)*3);continue
                e=np.log(q1/q0);tr=np.log(tru(P,c)/tru(Z0,c));acc=(x**3).sum()/(6*s2**1.5);nu=2/max((x**4).sum()/s2**2-1/n,1e-12);ad=added(G,n);w=abs(e-tr)<=1.96*np.sqrt(v)
                out[i,c].append((w,*[(lambda q:q[0]<=tr<=q[1])(limits(e,v+u,acc,nu)) for u in(0,ad)],np.sqrt(1+ad/v)))
    f=[]
    for (i,c),o in out.items():
        o=[x for x in o if len(x)==4];f.append((s,n,i,c,len(o)/R,*(np.array(o,float).mean(0) if o else [np.nan]*4),n*min(tru(X.PAIRS[i][0],c),tru(X.PAIRS[i][1],c)),np.median([x[3] for x in o]) if o else np.nan))
    return f
if __name__=="__main__":
    L,R,seed,first=map(int,sys.argv[1:5]);nm=("D0Y1 v D1Y0","D0Y1 v static 0","D1Y0 v static 0")
    with get_context("spawn").Pool(4) as p: D=pd.DataFrame(sum(p.map(one,[(s,R,seed) for s in range(first,first+L)],chunksize=1),[]),columns=["law","n","pair","cause","ok","wald","none","rule","factor","events","median"])
    D=D[D.ok>.8]
    for lab,D0 in(("all",D),("both risks expect 10 events",D[D.events>=10])):
        print(lab)
        for (i,c),x in D0.groupby(["pair","cause"]): print("  %-16s cause %s, %d laws |"%(nm[i],c,len(x))," | ".join("%s %d, %d, %.3f"%(k,(x[k]<.93).sum(),(x[k]<.92).sum(),x[k].min()) for k in("wald","none","rule")),"| SE factor %.2f, %.2f"%(x.factor.median(),x.factor.quantile(.95)))
    print(D.sort_values("rule").head(8).round(3).to_string())
