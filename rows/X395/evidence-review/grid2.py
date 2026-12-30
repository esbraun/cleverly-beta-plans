# exact conditional sums without covariates or leverage: compare rules. shown = both arms have a non-event and an event
import numpy as np
from scipy.stats import binom,norm
z=1.96;Kf=2*z*z+1
def parts(m,N,p1,p0):
    x=np.arange(1,m);y=np.arange(1,N);px=binom.pmf(x,m,p1);py=binom.pmf(y,N,p0)
    i=px>1e-10;j=py>1e-10;x,px,y,py=x[i],px[i],y[j],py[j]
    a=(x/m)[:,None];b=(y/N)[None]
    v1=(1-a)/a/m;v0=(1-b)/b/N
    s=np.sqrt(v1+v0);e=np.log(a/b)
    m3=(1-a)*(1-2*a)/a**2/m**2-(1-b)*(1-2*b)/b**2/N**2
    acc=m3/6/s**3
    return e,s,acc,v1,v0,px[:,None]*py
def rules(s,acc,v1,v0):
    k=(v1-v0)/(2*s); c=acc*Kf-k*z*z
    zero=np.zeros_like(s+acc)
    A=acc*Kf
    return dict(old=(zero,zero),full=(np.maximum(0,-A),np.maximum(0,A)),
      plan=(np.where(2*abs(acc)>s,np.maximum(0,-A),0),np.where(2*abs(acc)>s,np.maximum(0,A),0)),
      smooth=(np.maximum(0,-c),np.maximum(0,c)),
      shift=(-c,c))
if __name__=="__main__":
    out=[]
    for m,N in [(25,475),(50,450),(50,3950),(100,900),(100,7900),(80,7920),(200,200),(100,100),(250,750)]:
        for p1 in (.03,.05,.1,.2,.3,.5,.6,.7,.75,.8,.85,.9,.92,.936,.95,.96):
            for p0 in (.05,.1,.2,.5,.7,.8,.9,.95,.98,.99):
                if min(m*p1,m*(1-p1),N*p0,N*(1-p0))<3: continue
                e,s,acc,v1,v0,w=parts(m,N,p1,p0);T=np.log(p1/p0);w=w/w.sum()
                for r,(l,h) in rules(s,acc,v1,v0).items():
                    lo=e-s*(z+l);hi=e+s*(z+h)
                    out.append((m,N,p1,p0,r,(w*((lo<=T)&(hi>=T))).sum(),(w*(lo>T)).sum(),(w*(hi<T)).sum(),(w*(hi-lo)/(2*z*s)).sum()))
    import pandas as pd
    d=pd.DataFrame(out,columns="m N p1 p0 rule cov above below len".split())
    d["zone"]=np.where(np.maximum(d.p1,d.p0)<=.8,"ord<=.8","high")
    print(d.groupby(["zone","rule"]).agg(n=("cov","size"),mincov=("cov","min"),q05=("cov",lambda x:x.quantile(.05)),mean=("cov","mean"),under94=("cov",lambda x:(x<.94).mean()),above=("above","max"),below=("below","max"),len=("len","mean"),maxlen=("len","max")).round(4).to_string())
    for r in("plan","smooth"): print(r);print(d[d.rule==r].nsmallest(6,"cov").round(4).to_string())
    d.to_csv("grid2.csv",index=False)
