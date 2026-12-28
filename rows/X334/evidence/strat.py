"""Contrasts with a covariate: W in two strata, saturated TMLE = stratified cell means, known or empirical g. ATE and tilts."""
import sys;sys.path.insert(0,".")
import numpy as np,pandas as pd,itertools
from cand import candidates
from multiprocessing import Pool
def one(a):
    kind,n,pw,g,Q,odds,R,seed=a   # Q[w][a]
    rng=np.random.default_rng(seed)
    nw=rng.binomial(n,pw,R);Ns=[n-nw,nw]
    ok=np.ones(R,bool);cells=[];est1=0;est0=0;tr=0;P=[1-pw,pw]
    m=odds*g/(odds*g+1-g) if kind=="tilt" else None
    dat=[]
    for w in (0,1):
        A=rng.binomial(Ns[w],g);B=rng.binomial(A,Q[w][1]);U=rng.binomial(Ns[w]-A,Q[w][0]);dat.append([x.astype(float) for x in (Ns[w],A,B,U)])
        ok&=(A>0)&(Ns[w]-A>0)
    ev1=dat[0][2]+dat[1][2];ev0=dat[0][3]+dat[1][3];ok&=(ev1>0)&(ev0>0)
    dat=[[x[ok] for x in d] for d in dat]
    qs=[(U/(N-A),B/A) for N,A,B,U in dat]
    fr=[N/n for N,*_ in dat]
    if kind=="ate":
        Q1=[q[1] for q in qs];Q0=[q[0] for q in qs]
        tr=sum(P[w]*(Q[w][1]-Q[w][0]) for w in (0,1))
    else:
        Q1=[m*q[1]+(1-m)*q[0] for q in qs];Q0=[None,None]
        tr=sum(P[w]*(m-g)*(Q[w][1]-Q[w][0]) for w in (0,1))
    e1=sum(f*q for f,q in zip(fr,Q1))
    if kind=="ate": e0=sum(f*q for f,q in zip(fr,Q0))
    else: e0=sum(f*(g*q[1]+(1-g)*q[0]) for f,q in zip(fr,qs))
    c=[];I1=[];I0=[]
    for w in (0,1):
        N,A,B,U=dat[w];q0,q1=qs[w];gh=A/N if kind=="ate" else g
        for cnt,aa,y in ((B,1,1),(A-B,1,0),(U,0,1),(N-A-U,0,0)):
            c.append(cnt);qa=q1 if aa else q0
            if kind=="ate":
                I1.append(aa/gh*(y-q1)+q1-e1);I0.append((1-aa)/(1-gh)*(y-q0)+q0-e0)
            else:
                I1.append((m/g if aa else (1-m)/(1-g))*(y-qa)+m*q1+(1-m)*q0-e1);I0.append((y-qa)+g*q1+(1-g)*q0-e0)
    def mom(f):
        mu=sum(ci*x for ci,x in zip(c,f))/n;f=[x-mu for x in f]
        s2=sum(ci*x**2 for ci,x in zip(c,f));s3=sum(ci*x**3 for ci,x in zip(c,f));s4=sum(ci*x**4 for ci,x in zip(c,f))
        return s2/n/n,s3/(6*s2**1.5),s2,s4
    v1=mom(I1)[0];v0=mom(I0)[0];vd,acc,s2,s4=mom([x-y for x,y in zip(I1,I0)]);nu=2/np.maximum(s4/s2**2-1/n,1e-12)
    r=np.clip((v1+v0-vd)/2/np.sqrt(v1*v0),-1,1)
    C=candidates(e1-e0,np.sqrt(vd),e1,np.sqrt(v1),e0,np.sqrt(v0),r,acc,nu)
    for th in (.3,.5,.7): C[f"sw{th}"]=tuple(np.where(r<=th,a,b) for a,b in zip(C["mover"],C["skew_t"]))
    o=dict(kind=kind,n=n,pw=pw,g=g,Q=str(Q),odds=odds,share=ok.mean(),r=np.median(r),r05=np.quantile(r,.05),r95=np.quantile(r,.95),acc=np.median(acc),events=n*sum(P[w]*(g*Q[w][1]+(1-g)*Q[w][0]) for w in (0,1)),emin=np.median(np.minimum(ev1,ev0)))
    W=np.mean(C["wald"][1]-C["wald"][0])
    for k,(l,h) in C.items():o[k+"_lo"]=np.mean(l>tr);o[k+"_hi"]=np.mean(h<tr);o[k+"_len"]=np.mean(h-l)/W;o[k+"_pow"]=np.mean((l>0)|(h<0))
    return o
if __name__=="__main__":
    J=[];s=10**6;R=6000
    for n,g,pw in itertools.product((500,2000,10000),(.2,.5,.8),(.05,.2,.5)):
        for hi,lo in ((.95,.02),(.8,.05),(.5,.01),(.5,.2),(.2,.01),(.05,.002)):
            for rr in (1.,.8,.4,1.3):
                hh=min(hi*rr,.98);Q=((lo,lo*rr),(hi,hh))
                if n*min(g,1-g)*pw<8 or n*min(g,1-g)*(pw*hi+(1-pw)*lo)<10: continue
                for kind,od in (("ate",0),("tilt",1.1),("tilt",2),("tilt",.5)):
                    s+=1;J.append((kind,n,pw,g,Q,od,R,s))
    print(len(J))
    with Pool(4) as P: D=pd.DataFrame(P.map(one,J,chunksize=8))
    D.to_csv("strat.csv",index=False)
    N=["wald","mover","skew_z","skew_t","sw0.3","sw0.5","sw0.7"]
    for k in N:D[k]=1-D[k+"_lo"]-D[k+"_hi"];D[k+"_tail"]=D[[k+"_lo",k+"_hi"]].max(axis=1)
    D["rb"]=pd.cut(D.r,[-1,.1,.3,.5,.7,.8,.9,.95,1])
    for key,g in D.groupby(["kind","rb"],observed=True):
        print(key,len(g));print(pd.DataFrame({k:dict(min=g[k].min(),q05=g[k].quantile(.05),med=g[k].median(),below93=(g[k]<.93).mean(),tail=g[k+"_tail"].max(),len=g[k+"_len"].median(),lenmax=g[k+"_len"].max(),pow=g[k+"_pow"].mean()) for k in N}).T.round(3).to_string())
