"""Grid: known mechanism, tilt vs natural course (correlated) and treat-all vs treat-none (r=0). Cell-count simulation."""
import sys;sys.path.insert(0,".")
import numpy as np,pandas as pd,itertools
from cand import candidates
from multiprocessing import Pool
def one(a):
    kind,n,g,p1,p0,odds,R,seed=a
    rng=np.random.default_rng(seed)
    N1=rng.binomial(n,g,R).astype(float);b=rng.binomial(N1.astype(int),p1).astype(float);u=rng.binomial((n-N1).astype(int),p0).astype(float)
    # package withholds constant arm cells for static arms; for tilts it needs events overall
    ok=(b+u>0)&(b>0)&(u>0)&(b<N1)&(u<n-N1);share=ok.mean();N1,b,u=N1[ok],b[ok],u[ok]
    q1=b/N1;q0=u/(n-N1)
    if kind=="tilt":
        m=odds*g/(odds*g+1-g);tr=(m-g)*(p1-p0);e0=g*q1+(1-g)*q0;e1=m*q1+(1-m)*q0;w1=m/g;w0=(1-m)/(1-g)
        I0=(1-q1,-q1,1-q0,-q0);I1=(w1*(1-q1),-w1*q1,w0*(1-q0),-w0*q0)
    else:
        tr=p1-p0;e1=q1;e0=q0;z=np.zeros_like(q1)
        ge=N1/n
        I1=((1-q1)/ge,-q1/ge,z,z);I0=(z,z,(1-q0)/(1-ge),-q0/(1-ge))
    c=(b,N1-b,u,n-N1-u)
    def mom(f):
        mu=sum(ci*x for ci,x in zip(c,f))/n;f=[x-mu for x in f]
        s2=sum(ci*x**2 for ci,x in zip(c,f));s3=sum(ci*x**3 for ci,x in zip(c,f));s4=sum(ci*x**4 for ci,x in zip(c,f))
        return s2/n/n,s3/(6*s2**1.5),s2,s4
    v1,_,_,_=mom(I1);v0,_,_,_=mom(I0);vd,acc,s2,s4=mom([x-y for x,y in zip(I1,I0)])
    nu=2/np.maximum(s4/s2**2-1/n,1e-12)   # moment df 2/(kurt-1)*n
    r=np.clip((v1+v0-vd)/2/np.sqrt(v1*v0),-1,1)
    C=candidates(e1-e0,np.sqrt(vd),e1,np.sqrt(v1),e0,np.sqrt(v0),r,acc,nu)
    o=dict(kind=kind,n=n,g=g,p1=p1,p0=p0,odds=odds,share=share,r=np.median(r),acc=np.median(acc),nu=np.median(nu),ev1=n*g*p1,ev0=n*(1-g)*p0)
    W=np.mean(C["wald"][1]-C["wald"][0])
    for k,(l,h) in C.items():o[k+"_lo"]=np.mean(l>tr);o[k+"_hi"]=np.mean(h<tr);o[k+"_len"]=np.mean(h-l)/W;o[k+"_pow"]=np.mean((l>0)|(h<0))
    return o
if __name__=="__main__":
    J=[];s=0;R=8000
    for n,g in itertools.product((300,1000,4000,20000),(.1,.3,.5,.8)):
        for ev1 in (8,20,60,200):
            p1=ev1/n/g
            if p1>.5: continue
            for rr in (.5,1,1.3,3,10,1000):
                for flip in (0,):
                    for kind,od in (("ate",0),("tilt",1.05),("tilt",1.25),("tilt",2),("tilt",.5),("tilt",4)):
                        p0=p1/rr
                        if p0>.6 or (kind=="ate" and n*(1-g)*p0<5): continue
                        s+=1;J.append((kind,n,g,p1,p0,od,R,s))
        for p1,p0 in ((.2,.2),(.4,.3),(.5,.5),(.7,.4),(.9,.8),(.95,.95)):
            for kind,od in (("ate",0),("tilt",1.05),("tilt",1.25),("tilt",2),("tilt",.5)):
                s+=1;J.append((kind,n,g,p1,p0,od,R,s))
    with Pool(4) as P: D=pd.DataFrame(P.map(one,J,chunksize=8))
    D.to_csv("grid.csv",index=False)
