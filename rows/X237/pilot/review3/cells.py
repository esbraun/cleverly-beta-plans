import numpy as np
from scipy.stats import binom
x=np.arange(4001)
def arm(n,p,d):
    k=np.arange(n+1); pm=binom.pmf(k,n,p); return pm[np.minimum(k,n-k)>=50*d-1e-9].sum()
for d in(21,22,23): print("cell12",d,binom.sf(50*d-1,2000,.6).round(5))
for d in(18,19): print("cell13",d,arm(2000,.5,d).round(5))
for d in(7,8): print("cell14",d,arm(4000,.1,d).round(5))
print("cell10 pooled 44/4000",44/4000,"within 35, P(min arm>=1750)",arm(4000,.5,35), "36:",arm(4000,.5,36),"38:",arm(4000,.5,38),"39:",arm(4000,.5,39))
rng=np.random.default_rng(1)
# weights with Kish size .8n: gamma shape 4 (CV^2=.25), lognormal same CV
for nm,f in(("gamma4",lambda:rng.gamma(4,1,2000)),("lognormal",lambda:rng.lognormal(0,np.sqrt(np.log(1.25)),2000))):
    m=np.array([ (w:=f()).sum()**2/(w**2).sum() for _ in range(20000)]); print("cell11",nm,"mean m",m.mean().round(1),{d:(m>=50*d).mean() for d in(30,31,32)})
from sklearn.preprocessing import PolynomialFeatures
q=PolynomialFeatures(2,include_bias=False).fit(np.zeros((2,8))); P=q.powers_; print("cell10 columns",len(P),"with a W power (vary within arm)",(P[:,1:].sum(1)>0).sum(), "distinct within an arm:",len({tuple(r) for r in P[P[:,1:].sum(1)>0][:,1:]}))
print("cells at limit:",{c:(d/m) for c,(d,m) in {"1":(20,1000),"2":(80,4000),"6,8":(160,8000),"15":(4,200),"19":(3,40),"17":(3,1000)}.items()})
print("formula loss at .0218",)
from scipy.stats import norm
for r in(.0218,.0219): print(r, 2*norm.cdf(norm.ppf(.975)*(1-r))-1)
z=2.5758;R=8000
for r in(.98,.97,.998,1.024): 
    s=r/np.sqrt(2*R); print("SE/SD",r,"P(band)", (norm.cdf((1.07-z*s-r)/s)-norm.cdf((.93+z*s-r)/s)))
for p in (.964,.955,.947): 
    from scipy.stats import beta
    k=np.arange(R+1); lo=beta.ppf(.005,k,R-k+1); hi=beta.ppf(.995,k+1,R-k); lo[0]=0;hi[-1]=1
    print("cover",p,"P(cov gate)",binom.pmf(k,R,p)[(lo>=.92)&(hi<=.98)].sum())
cells=[(17+2)]; n=19*R+ (2+2+1+1+1)*R+2*R
print("fits 19 gated+7 controls+2 ridge at 8000:",n)
