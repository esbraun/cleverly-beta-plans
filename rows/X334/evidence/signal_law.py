"""Two policies that differ on a small subset S: coverage of the new rule by signals a fit can read."""
import sys;sys.path.insert(0,".");sys.path.insert(0,".")
import numpy as np,pandas as pd
from cand import candidates
def draw(n,pw,g,qo,q1,q0,R,seed):
    rng=np.random.default_rng(seed);ns=rng.binomial(n,pw,R);no=n-ns
    As=rng.binomial(ns,g);Bs=rng.binomial(As,q1);Us=rng.binomial(ns-As,q0);Ao=rng.binomial(no,g);Bo=rng.binomial(Ao,qo)
    ns,no,As,Bs,Us,Ao,Bo=[x.astype(float) for x in(ns,no,As,Bs,Us,Ao,Bo)];ok=(As>0)&(ns-As>0)&(Bs+Us>0)
    ns,no,As,Bs,Us,Ao,Bo=[x[ok] for x in(ns,no,As,Bs,Us,Ao,Bo)]
    h1=Bs/As;h0=Us/(ns-As);ho=Bo/Ao;e1=no/n*ho+ns/n*h1;e0=no/n*ho+ns/n*h0
    cnt=[Bs,As-Bs,Us,ns-As-Us,Bo,Ao-Bo,no-Ao];o=[(1-ho)/g+ho,-ho/g+ho,ho]
    I1=[(1-h1)/g+h1,-h1/g+h1,h1,h1]+o;I0=[h0,h0,(1-h0)/(1-g)+h0,-h0/(1-g)+h0]+o
    def mom(f):
        mu=sum(c*x for c,x in zip(cnt,f))/n;f=[x-mu for x in f];s2,s3,s4=[sum(c*x**k for c,x in zip(cnt,f)) for k in(2,3,4)]
        return s2/n/n,s3/(6*s2**1.5),s2,s4,sum(c*(x!=0) for c,x in zip(cnt,f)),max
    v1=mom(I1)[0];v0=mom(I0)[0];d=[x-y for x,y in zip(I1,I0)];vd,acc,s2,s4,_,_=mom(d);nu=2/np.maximum(s4/s2**2-1/n,1e-12)
    r=np.clip((v1+v0-vd)/2/np.sqrt(v1*v0),-1,1);C=candidates(e1-e0,np.sqrt(vd),e1,np.sqrt(v1),e0,np.sqrt(v0),r,acc,nu);tr=pw*(q1-q0)
    m={k:~((C[k][0]<=tr)&(tr<=C[k][1])) for k in("wald","mover","skew_t")}
    return pd.DataFrame(dict(nu=nu,r=r,b=Bs,u=Us,mn=np.minimum(Bs,Us),**m))
if __name__=="__main__":
    for nm,a in {"A":(1000,.05,.3,.2,.1,.05),"D":(1000,.05,.5,.2,.05,.1),"3ev":(1000,.1,.3,.2,.1,.05),"5ev":(1000,.1,.5,.2,.1,.1),"10ev":(2000,.1,.5,.2,.1,.1)}.items():
        D=draw(*a,40000,3);print(nm,a,"cover",(1-D[["wald","mover","skew_t"]].mean()).round(3).to_dict(),"nu q",D.nu.quantile([.1,.5,.9]).round(1).tolist(),"zero cell",(D.mn==0).mean().round(3),"cover w/o zero",round(1-D.skew_t[D.mn>0].mean(),3))
        print(D.groupby(pd.cut(D.nu,[0,6,10,15,20,30,50,1e9]),observed=True).agg(share=("nu",lambda x:len(x)/len(D)),miss=("skew_t","mean")).round(3).T.to_string())
        print(D.groupby(D.mn.clip(upper=5)).agg(share=("nu",lambda x:len(x)/len(D)),miss=("skew_t","mean"),mv=("mover","mean")).round(3).T.to_string())
