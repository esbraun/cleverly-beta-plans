"""How often withholding a contrast with a constant or empty side would take away a sound interval: laws in which they differ one way, both ways, or against the natural course.

Three strata: shared rows, S1 (policy one treats, policy two does not) and S2 (the reverse). In the third kind policy two is the
natural course. A group is a treatment level and a sign of the weight gap. Its hidden variance, when its outcomes are constant or it has no
row, is weighed by G, the sum over units of (pi1 - pi0)^2 / g at that level. The plan's rule itself is searched in reach.py.
"""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from cand import candidates
from multiprocessing import get_context
LIM=(0.,.02,.05,.1,.15,.2,.3,.5)
def draw(kind,n,w,g,q,R,seed):
    """w: shares of the strata; q[k]=(risk untreated, risk treated)."""
    rng=np.random.default_rng(seed);Nk=rng.multinomial(n,w,R).astype(float).T
    pol={"one":([1,1,1],[1,0,1]),"two":([1,1,0],[1,0,1]),"natural":([1,0,1],[g,g,g])}[kind]
    use=range(3) if kind!="one" else (0,1)
    c=[];I1=[];I0=[];psi1=psi0=tr=0;G={};M={};Yv={};var_ok=True
    for k in range(3):
        N=Nk[k];A=rng.binomial(N.astype(int),g).astype(float);B=rng.binomial(A.astype(int),q[k][1]).astype(float);U=rng.binomial((N-A).astype(int),q[k][0]).astype(float)
        with np.errstate(all="ignore"):
            # an empty cell borrows the other arm's risk, as an outcome model without the interaction would
            h1=np.where(A>0,B/A,np.where(N-A>0,U/(N-A),.5));h0=np.where(N-A>0,U/(N-A),h1)
        p1,p0=pol[0][k],pol[1][k];tr+=w[k]*(p1-p0)*(q[k][1]-q[k][0])
        m1=p1*h1+(1-p1)*h0;m0=p0*h1+(1-p0)*h0;psi1=psi1+N/n*m1;psi0=psi0+N/n*m0
        for cnt,a,y in((B,1,1),(A-B,1,0),(U,0,1),(N-A-U,0,0)):
            Q=h1 if a else h0;f1=(p1/g if a else (1-p1)/(1-g));f0=(p0/g if a else (1-p0)/(1-g));c.append(cnt);I1.append(f1*(y-Q)+m1);I0.append(f0*(y-Q)+m0)
        for a,rows,ev in((1,A,B),(0,N-A,U)):
            gap=(p1-p0) if a else (p0-p1)
            if gap==0: continue
            key=(a,gap>0);G[key]=G.get(key,0)+N*gap**2/(g if a else 1-g);M[key]=M.get(key,0)+rows;Yv[key]=Yv.get(key,0)+ev
    def mom(f):
        mu=sum(x*y for x,y in zip(c,f))/n;f=[x-mu for x in f];s2,s3,s4=[sum(x*y**e for x,y in zip(c,f)) for e in(2,3,4)]
        return s2/n/n,s3/(6*np.maximum(s2,1e-300)**1.5),s2,s4
    v1=mom(I1)[0];v0=mom(I0)[0];vd,acc,s2,s4=mom([x-y for x,y in zip(I1,I0)]);ok=(v1>0)&(v0>0)&(vd>1e-12*v1)&(psi1>0)&(psi1<1)&(psi0>0)&(psi0<1)
    with np.errstate(all="ignore"):
        nu=2/np.maximum(s4/s2**2-1/n,1e-12);r=np.clip((v1+v0-vd)/2/np.sqrt(v1*v0),-1,1)
        C=candidates(psi1-psi0,np.sqrt(vd),psi1,np.sqrt(v1),psi0,np.sqrt(v0),r,acc,nu)
        hid=np.zeros(R);sq=np.zeros(R);allsq=sum(G.values());const=np.zeros(R,bool);empty=np.zeros(R,bool)
        for key in G:
            m=M[key];z=(Yv[key]==0)|(Yv[key]==m);p=2/(m+4);hid+=np.where(z,G[key]*p*(1-p),0);sq+=np.where(z,G[key],0);const|=z&(m>0);empty|=m==0
        share=hid/(hid+vd*n*n);wshare=sq/np.maximum(allsq,1e-300)
        W={}
        for nm,f in(("exact",lambda m:np.where(m>0,1-.025**(1/np.maximum(m,1)),1.)),("e1",lambda m:np.where(m>0,1-.025**(1/np.maximum(m,1)),2.)),("w3",lambda m:3/(m+3))):
            h=np.zeros(R)
            for key in G:
                m=M[key];z=(Yv[key]==0)|(Yv[key]==m);p=f(m);v=np.where(p>1,1.,np.minimum(p,.5)*(1-np.minimum(p,.5)));h+=np.where(z,G[key]*v,0)
            sd=np.sqrt(vd+h/n/n);C2=candidates(psi1-psi0,sd,psi1,np.sqrt(v1),psi0,np.sqrt(v0),r,acc,nu)["skew_t"];W[nm]=~((C2[0]<=tr)&(tr<=C2[1]));W[nm+"_len"]=sd/np.sqrt(vd)
    miss=np.where(r>.3,~((C["skew_t"][0]<=tr)&(tr<=C["skew_t"][1])),~((C["mover"][0]<=tr)&(tr<=C["mover"][1])))
    return pd.DataFrame(dict(r=r,miss=miss,share=share,wshare=wshare,const=const,empty=empty,vd0=vd<=1e-12*v1,**W)).loc[ok&(r>.3)]
def one(a):
    kind,n,w,g,q,R,seed=a;D=draw(*a);T=len(D)
    if T<R*.5: return None
    o=dict(kind=kind,n=n,w=str(np.round(w,3)),g=g,q=str(np.round(q,3).tolist()),r=D.r.median(),cov=1-D.miss.mean(),empty=D["empty"].mean(),const=D.const.mean())
    for nm in("exact","e1","w3"):o[nm]=1-D[nm].mean();o[nm+"_z"]=1-D[nm][D.const|D["empty"]].mean();o[nm+"_len"]=D[nm+"_len"].median()
    for nm in("share","wshare"):
        for t in LIM:
            u=D[nm]<=t;o[f"w_{nm}_{t}"]=1-u.mean();o[f"bad_{nm}_{t}"]=(D.miss&u).mean();o[f"c_{nm}_{t}"]=1-D.miss[u].mean() if u.mean()>.05 else np.nan;o[f"h_{nm}_{t}"]=D.miss[~u].mean() if (~u).mean()>.01 else np.nan
    return o
if __name__=="__main__":
    rng=np.random.default_rng(int(sys.argv[2]) if len(sys.argv)>2 else 1);J=[]
    for s in range(int(sys.argv[1])):
        kind=["one","two","natural"][s%3];n=int(rng.choice([1000,3000,8000,20000]));w1=10**rng.uniform(-2.3,-.4);w2=0 if kind!="two" else 10**rng.uniform(-2.3,-.5)
        g=rng.choice([.05,.1,.2,.3,.5,.7,.9]);risk=lambda:float(1/(1+np.exp(-rng.uniform(-5,3))));q=[(risk(),risk()) for _ in range(3)]
        J.append((kind,n,(1-w1-w2,w1,w2),g,q,4000,1000+s))
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame([x for x in P.map(one,J,chunksize=16) if x])
    D.to_csv("hidden.csv",index=False);print(len(D),"laws with r>.3 in most samples",D.kind.value_counts().to_dict());print("no withholding: under .93 at",(D["cov"]<.93).sum(),"lowest %.3f"%D["cov"].min(),"| laws with an empty group in over 1%% of samples: %d"%(D["empty"]>.01).sum())
    for nm in("exact","e1","w3"):
        print("added variance",nm,"lowest %.3f"%D[nm].min(),"under .93: %d, .92: %d"%((D[nm]<.93).sum(),(D[nm]<.92).sum()),"median length factor at laws with a constant group in over 20%% of samples %.2f, 95%% point %.2f"%(D[nm+"_len"][D.const>.2].median(),D[nm+"_len"][D.const>.2].quantile(.95)))
    for nm in("share","wshare"):
        for t in LIM:
            c=D[f"c_{nm}_{t}"];w=D[f"w_{nm}_{t}"];b=D[f"bad_{nm}_{t}"];good=(D["cov"]>=.93)
            H=D[f"h_{nm}_{t}"];tot=(H*w).sum()/w[H.notna()].sum()
            print("%-7s > %.2f | shown: lowest %.3f, laws under .93: %3d, .92: %3d | missing and shown, largest share %.3f | sound laws with over 10%% withheld %4d, over 50%% %4d of %d | miss rate of the withheld samples %.3f"%(nm,t,c.min(),(c<.93).sum(),(c<.92).sum(),b.max(),(w[good]>.1).sum(),(w[good]>.5).sum(),good.sum(),tot))
