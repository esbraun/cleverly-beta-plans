"""The added variance of two plans with separable effects, plan section 2. A plan is (a_D, a_Y): the treatment level that sets the hazard of
the first cause D, and the level that sets the hazard of the second cause Y among those free of D. One unit at one visit is one trial of one
factor. A group is a factor, the level that it is read at, and a sign of the gap between the two plans' weights at that level.
`parts` builds the groups for `hidden_variance.added`; the simulation covers "D0 Y1" against "D1 Y0", and each against level 0 for both, on
laws with four strata and three visits, saturated hazards and known treatment chances. Printed per target: laws under .93 and .92, the lowest
coverage, without and with the added part, and the median and 95% point of the mean SE factor. Arguments: laws, draws, seed.
With the one argument "check" it prints the two reference numbers of T11."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from multiprocessing import get_context
from cand import candidates
from hidden_variance import added
def before(x): return np.concatenate([np.ones_like(x[:,:1]),np.cumprod(x,1)[:,:-1]],1)
def numerators(d,h,plan,cause,t):
    """(n, T) weight of each factor's hazard in the plan's risk of `cause` ("D" or "Y") by visit t, and the (n,) risk. d, h: (n, T, L)."""
    D,H=d[:,:,plan[0]],h[:,:,plan[1]];S=np.cumprod((1-D)*(1-H),1);b=before((1-D)*(1-H));F=np.cumsum(b*(D if cause=="D" else (1-D)*H),1)
    rem=np.divide(F[:,[t-1]]-F,S,out=np.zeros_like(S),where=S>0);cD,cY=(cause=="D")-rem,(cause=="Y")-rem;ND,NY=b*(cD-H*cY),b*(1-D)*cY;ND[:,t:]=0;NY[:,t:]=0;return ND,NY,F[:,t-1]
def parts(d,h,one,zero,cause,t,A,risk,dD,dY,chance,free=None,w=None,Q=None):
    """d, h: hazards of the curve. chance: (n, T, L) bounded chance of the level and of staying uncensored; free: before the bound. risk: at
    risk; dD, dY: events. Q: the initial hazards (d, h), for the cuts by prediction. Returns the groups and each unit's gap in the risk."""
    n,T,L=d.shape;w=np.ones(n) if w is None else w/w.mean();Q=(d,h) if Q is None else Q;a,b=numerators(d,h,one,cause,t),numerators(d,h,zero,cause,t);G=[]
    for j in(0,1):
        for l in sorted({one[j],zero[j]}):
            p,q=a[j]*(one[j]==l),b[j]*(zero[j]==l);gap=np.where(np.abs(p-q)<=1e-12*np.maximum(abs(p),abs(q)),0,p-q);s=before((1-d[:,:,l])*(1-h[:,:,l]))
            if j: s=s*(1-d[:,:,l])
            at=(A==l)[:,None]&risk
            if j: at=at&(dD==0)
            N,haz=(dY,h) if j else (dD,d)
            for sign in(1,-1):
                M=w[:,None]*np.maximum(sign*gap,0)
                if not(M>0).any(): continue
                g=chance[:,:,l]*s;e=np.where(at,M/g*(N-haz[:,:,l]),0).sum(1);k=dict(mass=M.ravel(),g=g.ravel(),y=np.where(at,N,np.nan).ravel(),Q=Q[j][:,:,l].ravel())
                if free is not None: k["free"]=(free[:,:,l]*s).ravel()
                G.append(dict(node=j,sign=sign,e=e,**k))
    return G,a[2]-b[2]
PAIRS=(((0,1),(1,0)),((0,1),(0,0)),((1,0),(0,0)))
def one(a):
    s,R,seed=a;rng=np.random.default_rng([seed,s]);n=int(rng.choice([1000,3000]));ps=rng.choice([.03,.08,.2],3);p=np.r_[1-ps.sum(),ps];g=np.r_[.5,rng.choice([.05,.1,.3,.6],3)];T=3
    lam=10**rng.uniform(-3,-.7,(4,1,2,2))*np.ones((1,T,1,1))
    # half of the laws: the main stratum has no event of note, so the contrast rests on the three small ones
    if s%2: lam[0]=1e-5
    tru=lambda P,c:p@numerators(lam[...,0],lam[...,1],P,c,T)[2];out={(i,c):[] for i in range(3) for c in "DY"}
    for _ in range(R):
        S=rng.choice(4,n,p=p);A=(rng.random(n)<g[S]).astype(int);hz=lam[S,:,A];U=rng.random((n,T,2));dD=(U[...,0]<hz[...,0]).astype(float);dY=((U[...,1]<hz[...,1])&(dD==0)).astype(float);cens=rng.random((n,T))<.1;cens[:,0]=False
        ok=np.cumprod(~cens,1)>0;risk=ok&(before(1-np.maximum(dD,dY))>0);dD=dD*risk;dY=dY*risk;cell=S*2+A;est=np.zeros((4,T,2,2))
        for k in range(T):
            for j,(N,r) in enumerate(((dD,risk[:,k]),(dY,risk[:,k]&(dD[:,k]==0)))):
                m=np.bincount(cell,r,8).reshape(4,2);x=np.bincount(cell,r*N[:,k],8).reshape(4,2);est[:,k,:,j]=np.where(m>0,x/np.maximum(m,1),x.sum(0)/np.maximum(m.sum(0),1))
        est=np.clip(est,1e-9,1-1e-9)
        d,h=est[S,...,0],est[S,...,1];ch=np.stack([1-g[S],g[S]],1)[:,None,:]*(.9**np.arange(T))[None,:,None]
        for i,(P,Z0) in enumerate(PAIRS):
            for c in "DY":
                G,gap=parts(d,h,P,Z0,c,T,A,risk,dD,dY,ch);psi=gap.mean();x=sum(q["sign"]*q["e"] for q in G)+gap-psi;s2=(x**2).sum();v=s2/n/n
                if not v>1e-16: out[i,c].append((np.nan,)*3);continue
                acc=(x**3).sum()/(6*s2**1.5);nu=2/max((x**4).sum()/s2**2-1/n,1e-12);ad=added(G,n);tr=tru(P,c)-tru(Z0,c)
                hit=[(lambda q:q[0]<=tr<=q[1])(candidates(psi,np.sqrt(v+z),.5,.1,.5,.1,0,acc,nu)["skew_t"]) for z in(0,ad)];out[i,c].append((*hit,np.sqrt(1+ad/v)))
    return [(s,n,i,c,np.isfinite(np.array(o,float)[:,0]).mean(),*np.nanmean(np.array(o,float),0)) for (i,c),o in out.items()]
def check():
    """400 rows, no covariate, two visits, half treated, nobody censored. Counts per visit: deaths, then relapses."""
    n,T=400,2;A=np.repeat([1,0],200);dD=np.zeros((n,T));dY=np.zeros((n,T));risk=np.ones((n,T),bool)
    dD[:10,0]=1;risk[:10,1]=False;dD[10:20,1]=1 # treated: 10 deaths at each visit, no relapse
    dD[200:220,0]=1;dY[220:238,0]=1;risk[200:238,1]=False;dD[238:250,1]=1;dY[250:265,1]=1 # untreated: 20 deaths and 18 relapses, then 12 and 15
    at=lambda N,r:np.stack([(N*r*(A==l)[:,None]).sum(0)/(r&(A==l)[:,None]).sum(0) for l in(0,1)],1)
    d=np.tile(at(dD,risk),(n,1,1));h=np.tile(at(dY,risk&(dD==0)),(n,1,1));ch=np.full((n,T,2),.5)
    for nm,Z0 in(("D0 Y1 against D1 Y0",(1,0)),("D0 Y1 against level 0",(0,0))):
        G,gap=parts(d,h,(0,1),Z0,"Y",T,A,risk,dD,dY,ch);x=sum(q["sign"]*q["e"] for q in G)
        print("%s, risk of Y by visit 2: difference %.8f, variance of its curve %.8e, added variance %.8e"%(nm,gap.mean(),(x**2).sum()/n**2,added(G,n)));[print("  factor %s, sign %+d: mass %.6f, trials %d, events %d"%("DY"[q["node"]],q["sign"],q["mass"].sum()/n,(~np.isnan(q["y"])).sum(),np.nansum(q["y"]))) for q in G]
if __name__=="__main__":
    if sys.argv[1]=="check": check();sys.exit()
    L,R,seed=map(int,sys.argv[1:4]);nm=("D0Y1 v D1Y0","D0Y1 v static 0","D1Y0 v static 0")
    with get_context("spawn").Pool(4) as p: D=pd.DataFrame(sum(p.map(one,[(s,R,seed) for s in range(L)],chunksize=1),[]),columns=["law","n","pair","cause","ok","none","rule","factor"])
    for (i,c),x in D.groupby(["pair","cause"]): print("%-16s cause %s, %d laws | none %d, %d, %.3f | rule %d, %d, %.3f | SE factor %.2f, %.2f"%(nm[i],c,len(x),*sum([[(x[k]<.93).sum(),(x[k]<.92).sum(),x[k].min()] for k in("none","rule")],[]),x.factor.median(),x.factor.quantile(.95)))
    print(D.sort_values("rule").head(8).round(3).to_string())
