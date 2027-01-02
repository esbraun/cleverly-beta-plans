"""Independent grid check with saturated treated-arm fits, omitting optional W adjustment.
Fixed-size clusters, known B probabilities. Simulate only treated sites since the
unadjusted estimate and its residuals there determine the entire sandwich.
"""
import numpy as np
from scipy.special import expit
from scipy.stats import t,norm
import time
start=time.process_time()
target=.6037117811449364
def critical(k):
    return t.ppf(.975,k-2) if k<40 else norm.ppf(.975)
def batch(j,k,batch_id):
    r=np.random.default_rng([44426271,73,j,k,batch_id])
    # Marginalise binary W exactly. L independent of site effect.
    u=r.normal(0,.7,(100,k,1))
    l=r.binomial(1,(expit(.3)+expit(.6))/2,(100,k,30))
    p=expit(-.4+.8*l)
    b=r.binomial(1,p)
    y=r.binomial(1,expit(-.3+.5*l+.7*b+u))
    code=2*l+b
    m=[]
    for a in range(4):
        seen=code==a
        n=seen.sum((1,2))
        assert n.min()>0
        m.append((seen*y).sum((1,2))/n)
    m=np.array(m).T
    i=np.arange(100)[:,None,None]
    v=((1-p)*m[i,2*l]+2*p*m[i,2*l+1])/(1+p)
    psi=v.mean((1,2))
    z=(v-psi[:,None,None]+(1+b)/(1+p)*(y-m[i,code])).mean(2)
    # Other J-K sites have zero residuals. Cluster mean IC is J/K times z.
    assert abs(z.sum(1)).max()<1e-10
    se=np.sqrt(j/(j-1)*(z*z).sum(1))/k
    return np.stack((psi,se))
for j,k in [(24,8)]+[(j,k) for j in (24,60,240) for k in (j//6,j//2,5*j//6)]:
    theta,se=np.hstack([batch(j,k,i) for i in range(30)])
    hits=[(abs(theta-target)<=critical(u)*se).sum() for u in (j,k)]
    print(j,k,len(theta),*hits,"width ratio %.4f"%(critical(k)/critical(j)),
          "mean sd se %.5f %.5f %.5f"%(theta.mean(),theta.std(ddof=1),se.mean()),
          "CPU cumulative %.3f"%(time.process_time()-start),flush=True)
