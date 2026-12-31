"""Exact coverage of the plain log-Wald risk ratio, and of the risk difference, of two arms, in samples where every arm has at least k events and k non-events."""
import numpy as np; from scipy.stats import binom,norm
z=norm.ppf(.975)
def cov(n1,p1,n0,p0,k,kind):
    a=np.arange(n1+1)[:,None]; b=np.arange(n0+1)[None,:]; w=binom.pmf(a,n1,p1)*binom.pmf(b,n0,p0)
    ok=(a>=k)&(n1-a>=k)&(b>=k)&(n0-b>=k)&(a>0)&(b>0); x,y=a/n1,b/n0
    with np.errstate(all="ignore"):
        if kind=="rr": e=np.log(x/y)-np.log(p1/p0); v=(1-x)/(n1*x)+(1-y)/(n0*y)
        else: e=x-y-(p1-p0); v=x*(1-x)/n1+y*(1-y)/n0
    c=np.abs(e)<=z*np.sqrt(v); W=w[ok].sum(); return (w*c*ok).sum()/W if W>1e-3 else np.nan,W
for kind in("rr","rd"):
    print(kind,"law | silent coverage and share silent at k=1,5,10,15")
    worst={k:(1,None) for k in(1,5,10,15)}
    for n1 in(30,50,100,200,400):
        for n0 in(100,400,3000):
            for p1 in(.01,.02,.05,.1,.3,.7,.9,.95,.98,.99):
                for p0 in(.02,.05,.2,.5,.8,.95,.99):
                    for k in worst:
                        c,W=cov(n1,p1,n0,p0,k,kind)
                        if W>.05 and c<worst[k][0]: worst[k]=(c,(n1,p1,n0,p0,round(W,3)))
    print(kind,{k:(round(float(v[0]),3),v[1]) for k,v in worst.items()})
for law in [(50,.936,3950,.99),(100,.95,7900,.99),(80,.93,7920,.98),(200,.97,800,.99),(200,.95,3800,.99),(300,.95,3700,.99)]:
    print(law,[(k,)+tuple(np.round(cov(*law,k,"rr"),3)) for k in(1,5,10)])
