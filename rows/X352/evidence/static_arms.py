"""Two static arms, no covariate: exact coverage of the log Wald interval of a ratio and of the skew-widened t of its curve.

Sums over both binomial counts, at a fixed number treated. Samples where an arm holds one outcome value are left out, as the package withholds them."""
import numpy as np,itertools
from scipy import stats
Z=stats.norm.ppf(.975);K=2*Z*Z+1
def one(n1,n0,p1,p0,odds):
    b1=np.arange(1,n1);b0=np.arange(1,n0);w1=stats.binom.pmf(b1,n1,p1);w0=stats.binom.pmf(b0,n0,p0)
    k1=w1>1e-10;k0=w0>1e-10;b1,w1,b0,w0=b1[k1],w1[k1],b0[k0],w0[k0];h1=(b1/n1)[:,None];h0=(b0/n0)[None];W=w1[:,None]*w0[None];N=n1+n0
    d1=1/(h1*(1-h1)) if odds else 1/h1;d0=1/(h0*(1-h0)) if odds else 1/h0
    s=lambda e:n1*(N/n1*d1)**e*(h1*(1-h1)**e+(1-h1)*(-h1)**e)+n0*(-N/n0*d0)**e*(h0*(1-h0)**e+(1-h0)*(-h0)**e)
    s2,s3,s4=s(2),s(3),s(4);sd=np.sqrt(s2)/N;a=s3/(6*s2**1.5);t=stats.t.ppf(.975,np.maximum(2/np.maximum(s4/s2**2-1/N,1e-12),5))
    f=(lambda p:np.log(p/(1-p))) if odds else np.log;est=f(h1)-f(h0);e=est-(f(p1)-f(p0));c=lambda m:(W*m).sum()/W.sum()
    lo,hi=sd*np.maximum(t,t-a*K),sd*np.maximum(t,t+a*K)
    return c(abs(e)<=Z*sd),c((e<=lo)&(-e<=hi)),c(e>Z*sd),c(-e>Z*sd),c(abs(est)>Z*sd),c((est>lo)|(-est>hi)),c((lo+hi)/2/Z/sd)
if __name__=="__main__":
    R=[]
    for n,g,p1,p0,odds in itertools.product((300,1000,4000),(.0125,.05,.1,.3,.5),(.01,.02,.05,.1,.2,.5,.9,.95,.98,.99),(.01,.02,.05,.1,.2,.5,.9,.95,.98,.99),(0,1)):
        n1=int(n*g);n0=n-n1;ev=min(n1*min(p1,1-p1),n0*min(p0,1-p0))
        if ev<5: continue
        R.append((n,g,p1,p0,odds,ev)+one(n1,n0,p1,p0,odds))
    R=np.array(R);c="wald skew below above rejW rejS length".split()
    M=np.maximum(R[:,2],R[:,3])
    for lab,A in(("both risks at most .5",M<=.5),("a risk of .9 or more",M>=.9)):
      print(lab)
      for lo,hi in((5,10),(10,30),(30,1e9)):
          for o in(0,1):
              E=R[A&(R[:,5]>=lo)&(R[:,5]<hi)&(R[:,4]==o)];print("events %g to %g"%(lo,hi),("RR","OR")[o],len(E),"laws | lowest wald %.4f skew %.4f | wald under .93: %d | wald side %.4f | rejects 1: %.3f %.3f | length %.3f, largest %.3f"%(E[:,6].min(),E[:,7].min(),(E[:,6]<.93).sum(),E[:,8:10].max(),E[:,10].mean(),E[:,11].mean(),np.median(E[:,12]),E[:,12].max()))
    B=R[R[:,6].argsort()][:8];print("lowest wald: rows, share treated, risks, odds, events, wald, skew, wald's misses below and above");print(B[:,:10].round(4))
