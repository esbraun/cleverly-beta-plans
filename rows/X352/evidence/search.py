"""Coverage of intervals for the ratio of two policies, over random laws. Numpy draws of the influence curve, saturated outcome model.

Three strata: shared rows, S1 and S2, with one treatment chance (half of the laws) or a chance each. Kinds: the policies differ one way ("one"), both ways ("two"), one is the natural course
("natural"), one tilts every row's odds of treatment against the natural course ("tilt"), or both are static ("static").
Rules for log(psi1/psi0), and for the log odds ratio with the suffix _or:
  wald  the interval of today;  skew  the skew-widened t of the log curve;  skewh  the same with the added variance
  waldh the interval of today with the added variance;  skew2h  skewh without the term of the shared rows
  mover the difference's interval of today;  dif, difh  the skew-widened t of the difference
  fie   the skew-widened t of I1 - theta I0 at each theta (Fieller);  fieh  the same with the added variance
"""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from scipy import stats
from scipy.special import expit
from multiprocessing import get_context
Z=stats.norm.ppf(.975);K=2*Z*Z+1
def top(m): return np.where(m>0,1-.025**(1/np.maximum(m,1)),1.)  # the largest risk that m rows without the outcome leave possible
def draw(kind,n,w,g,q,odds,R,seed):
    rng=np.random.default_rng(seed);Nk=rng.multinomial(n,w,R).astype(float).T;g=np.asarray(g);ti=odds*g/(1-g+odds*g)
    pol={"one":([1,1,1],[1,0,1]),"two":([1,1,0],[1,0,1]),"natural":([1,0,1],g),"tilt":(ti,g),"static":([1]*3,[0]*3)}[kind]
    c=[];I1=[];I0=[];p1h=p0h=0;t1=t0=0;G={};M={};Yv={};arm={0:[0,0],1:[0,0]}
    for k in range(3):
        N=Nk[k];gk=g[k];A=rng.binomial(N.astype(int),gk).astype(float);B=rng.binomial(A.astype(int),q[k][1]).astype(float);U=rng.binomial((N-A).astype(int),q[k][0]).astype(float)
        h1=np.where(A>0,B/np.maximum(A,1),np.where(N-A>0,U/np.maximum(N-A,1),.5));h0=np.where(N-A>0,U/np.maximum(N-A,1),h1)
        a1,a0=pol[0][k],pol[1][k];t1+=w[k]*(a1*q[k][1]+(1-a1)*q[k][0]);t0+=w[k]*(a0*q[k][1]+(1-a0)*q[k][0])
        m1=a1*h1+(1-a1)*h0;m0=a0*h1+(1-a0)*h0;p1h=p1h+N/n*m1;p0h=p0h+N/n*m0
        for cnt,a,y in((B,1,1),(A-B,1,0),(U,0,1),(N-A-U,0,0)):
            Q=h1 if a else h0;f1=a1/gk if a else (1-a1)/(1-gk);f0=a0/gk if a else (1-a0)/(1-gk);c.append(cnt);I1.append(f1*(y-Q)+m1);I0.append(f0*(y-Q)+m0)
        for a,rows,ev in((1,A,B),(0,N-A,U)):
            ga=gk if a else 1-gk;H1=(a1 if a else 1-a1)/ga;H0=(a0 if a else 1-a0)/ga
            if H1 or H0: arm[a][0]=arm[a][0]+rows;arm[a][1]=arm[a][1]+ev
            if H1==H0==0: continue
            # a group is a level and the sign of the difference's gap, 0 for shared rows; x * |loading| is its mass on the scale read
            key=(a,np.sign(np.round(H1-H0,12)));G.setdefault(key,[]).append((N*ga,H1,H0,rows,ev,ev*(rows-ev)/np.maximum(rows,1),h1 if a else h0));M[key]=M.get(key,0)+rows;Yv[key]=Yv.get(key,0)+ev
    I1=[x-p1h for x in I1];I0=[x-p0h for x in I0]
    ok=(p1h>1e-9)&(p1h<1-1e-9)&(p0h>1e-9)&(p0h<1-1e-9)
    for a in(0,1):
        if np.ndim(arm[a][0]): ok&=(arm[a][1]>0)&(arm[a][1]<arm[a][0])
    def mom(f):
        s2,s3,s4=[sum(x*y**e for x,y in zip(c,f)) for e in(2,3,4)];s2=np.maximum(s2,1e-300)
        return s2/n/n,s3/(6*s2**1.5),np.maximum(2/np.maximum(s4/s2**2-1/n,1e-12),5)
    def hid(l1,l0,shared=True):
        o=0.
        for key,L in G.items():
            if key[1]==0 and not shared: continue
            # cuts by weight: at each stratum's weight, the rows at or above it. A cut whose outcomes take one value can hide its whole mass
            C=[abs(l1*H1-l0*H0)*np.ones(R) for _,H1,H0,*_ in L];reach=0.
            for cj in C:
                on=[ci>=cj*(1-1e-9) for ci in C];m=sum(u*l[3] for u,l in zip(on,L));y=sum(u*l[4] for u,l in zip(on,L))
                reach=np.maximum(reach,np.where((y==0)|(y==m),top(m)*sum(u*l[0]*ci for u,l,ci in zip(on,L,C)),0))
            # cuts by the outcome model's prediction: the strata at or below one with no event, and those at or above one with only events
            for lj in L:
                for value,sg in((0,1),(1,-1)):
                    on=[sg*l[6]<=sg*lj[6]+1e-9 for l in L];m=sum(u*l[3] for u,l in zip(on,L));y=sum(u*l[4] for u,l in zip(on,L))
                    reach=np.maximum(reach,np.where(y==value*m,top(m)*sum(u*l[0]*ci for u,l,ci in zip(on,L,C)),0))
            o=o+np.maximum((reach/Z)**2-sum(ci**2*l[5] for ci,l in zip(C,L)),0)
        return o/n/n
    P1=np.where(ok,p1h,.5);P0=np.where(ok,p0h,.5);v1=mom(I1)[0];v0=mom(I0)[0];vd=mom([x-y for x,y in zip(I1,I0)])[0];zero=vd<=1e-12*np.maximum(v1,v0);ok&=(v1>0)&(v0>0)
    r=np.clip((v1+v0-vd)/2/np.sqrt(np.maximum(v1*v0,1e-300)),-1,1);const=np.zeros(R,bool)
    for key in G:
        if key[1]: const|=(Yv[key]==0)|(Yv[key]==M[key])
    out=dict(ok=ok,r=r,const=const,zero=zero)
    def put(name,est,v,a,nu,h):
        # a contrast whose curve is 0 up to rounding has no skewness or df to read: the added variance stands alone, with the normal
        v=np.where(zero,0,v);a=np.where(zero,0,a);sd=np.sqrt(v);t=np.where(zero,Z,stats.t.ppf(.975,nu))
        base,_,sx=name.partition("_")
        for nm,s in((name,sd),(base+"h"+(_+sx),np.sqrt(v+h))):
            out[nm+"_lo"]=est-s*np.maximum(t,t-a*K)>0;out[nm+"_hi"]=est+s*np.maximum(t,t+a*K)<0
        return v,a,sd,t
    for sx,l1,l0,e in(("",1/P1,1/P0,np.log(P1/P0)-np.log(t1/t0)),("_or",1/(P1*(1-P1)),1/(P0*(1-P0)),np.log(P1/(1-P1)/P0*(1-P0))-np.log(t1/(1-t1)/t0*(1-t0)))):
        v,a,nu=mom([x*l1-y*l0 for x,y in zip(I1,I0)]);h=hid(l1,l0);v,a,sd,t=put("skew"+sx,e,v,a,nu,h);put("skew2"+sx,e,v,a,nu,hid(l1,l0,False))
        for nm,s in(("wald",sd),("waldh",np.sqrt(v+h))): out[nm+sx+"_lo"]=e-Z*s>0;out[nm+sx+"_hi"]=e+Z*s<0
        if not sx:
            e0=np.log(P1/P0);s=np.sqrt(v+h);out["rejW"]=abs(e0)>Z*sd;out["rejS"]=(e0-s*np.maximum(t,t-a*K)>0)|(e0+s*np.maximum(t,t+a*K)<0)
        out["len"+sx]=np.sqrt(1+h/np.maximum(v,1e-300))*(np.maximum(t,t-a*K)+np.maximum(t,t+a*K))/2/Z
    th=t1/t0;v,a,nu=mom([x-th*y for x,y in zip(I1,I0)]);put("fie",P1-th*P0,v,a,nu,hid(1.,th))
    v,a,nu=mom([x-y for x,y in zip(I1,I0)]);h=hid(1.,1.);put("dif",P1-P0-(t1-t0),v,a,nu,h)
    lim=[(p-expit(np.log(p/(1-p))-Z*np.sqrt(x)/(p*(1-p))),expit(np.log(p/(1-p))+Z*np.sqrt(x)/(p*(1-p)))-p) for p,x in((P1,v1),(P0,v0))]
    (d1,u1),(d0,u0)=lim;e=P1-P0-(t1-t0);out["mover_lo"]=e>np.sqrt(np.maximum(d1**2+u0**2-2*r*d1*u0,0));out["mover_hi"]=-e>np.sqrt(np.maximum(u1**2+d0**2-2*r*u1*d0,0))
    return pd.DataFrame(out)[ok]
RULES="wald waldh skew skew2h skewh fie fieh dif difh mover wald_or waldh_or skewh_or".split()
def one(j):
    kind,n,w,g,q,odds,R,seed=j;D=draw(*j);T=len(D)
    if T<R*.5: return None
    g=np.asarray(g);o=dict(kind=kind,n=n,w=str(np.round(w,4).tolist()),g=str(g.tolist()),tied=len(set(g))==1,small=n*min(np.dot(w,g),1-np.dot(w,g)),q=str(np.round(q,4).tolist()),odds=odds,ok=T/R,r=D.r.median(),const=D.const.mean(),zero=D.zero.mean(),len=D.len.median(),rejW=D.rejW.mean(),rejS=D.rejS.mean(),len_or=D.len_or.median(),
        events=n*sum(w[k]*(g[k]*q[k][1]+(1-g[k])*q[k][0]) for k in range(3)),nonev=n*sum(w[k]*(g[k]*(1-q[k][1])+(1-g[k])*(1-q[k][0])) for k in range(3)))
    seen=~D.const
    for s in RULES:
        lo,hi=D[s+"_lo"],D[s+"_hi"];o[s]=1-lo.mean()-hi.mean();o[s+"_side"]=max(lo.mean(),hi.mean());o[s+"_seen"]=1-(lo|hi)[seen].mean() if seen.mean()>.05 else np.nan
    return o
def laws(m,seed,R):
    rng=np.random.default_rng(seed);J=[];kinds=["one","two","natural","tilt","static"]
    for s in range(m):
        kind=kinds[s%5];n=int(rng.choice([1000,3000,8000,20000]));w1=10**rng.uniform(-2.3,-.4);w2=0 if kind not in("two","tilt","static") else 10**rng.uniform(-2.3,-.5);g=tuple(rng.choice([.05,.1,.2,.3,.5,.7,.9],3).tolist()) if s//5%2 else (float(rng.choice([.05,.1,.2,.3,.5,.7,.9])),)*3
        q=[tuple(float(1/(1+np.exp(-rng.uniform(-5,3)))) for _ in range(2)) for _ in range(3)];J.append((kind,n,(1-w1-w2,w1,w2),g,q,float(rng.choice([.5,.8,1.05,1.25,2.,4.])),R,seed*100000+s))
    return J
def report(D):
    S=D.kind=="static"
    for nm,E in(("policies, r over .3",D[(D.r>.3)&~S]),("policies, r at most .3",D[(D.r<=.3)&~S]),("static",D[S])):
        print("==",nm,len(E),E.kind.value_counts().to_dict(),"length over Wald, median %.3f 95%% %.2f"%(E.len.median(),E.len.quantile(.95)),"rejects a ratio of 1: today %.3f, skewh %.3f"%(E.rejW.mean(),E.rejS.mean()))
        print(pd.DataFrame({s:dict(lowest=E[s].min(),p1=E[s].quantile(.01),under93=(E[s]<.93).sum(),under92=(E[s]<.92).sum(),side=E[s+"_side"].max(),seen_low=E[s+"_seen"].min(),mean=E[s].mean()) for s in RULES}).T.round(4).to_string())
if __name__=="__main__":
    m,seed,R=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame([x for x in P.map(one,laws(m,seed,R),chunksize=8) if x])
    D.to_csv(f"/tmp/x352/search-{seed}.csv",index=False);report(D)
