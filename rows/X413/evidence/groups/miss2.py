"""As miss.py, with the outcome of the group's followers random: Y~Bern(q), model says qh. d1 = share/SE0 (outcome range 1)."""
import numpy as np
from scipy.stats import norm, poisson
c = norm.ppf(.975)
def ks(m): return np.arange(0, int(m+8*np.sqrt(m)+12))
def miss2(m, d1, q, qh, rho=1.):
    m=max(m,1e-9); A=ks(m*q)[:,None]; B=ks(m*(1-q))[None,:]
    p=poisson.pmf(A,m*q)*poisson.pmf(B,m*(1-q))
    mu=d1*((q-qh)-rho*(A*(1-qh)-B*qh)/m); s=np.sqrt(1+(d1*rho/m)**2*(A*(1-qh)**2+B*qh**2))
    return float((p*(norm.cdf(mu-c*s)+norm.cdf(-mu-c*s))).sum())
def worst(m,d1,qh,rho=1.,grid=np.linspace(0,1,21)):
    v=[miss2(m,d1,q,qh,rho) for q in grid]; i=int(np.argmax(v)); return v[i],grid[i]
if __name__=="__main__":
    # laws n,s,p,b,d : qh roughly b
    for n,s,p,b,d,cov in [(4000,.021,.015,.05,.8,.717),(4000,.01,.02,.05,.8,.83),(2000,.05,.03,.1,.4,.83),(1200,.08,.01,.1,.55,.65)]:
        se0=np.sqrt(2*b*(1-b)/n); m=n*s*p; d1=s/se0
        print(n,s,p,"m",round(m,2),"d1",round(d1,2),"pred cover",round(1-miss2(m,d1,b+d,b),3),"seen",cov,"worst",worst(m,d1,b))
    print("worst miss by m (rows), d1 (cols), at qh=.05,.2,.5")
    ds=[.5,.75,1,1.5,2,3,5,10,30]
    for qh in (.05,.2,.5):
        print(qh,ds)
        for m in (.25,.5,1,2,3,5,7,10,15,20,30,50): print(m,[round(worst(m,x,qh)[0],3) for x in ds],[round(float(worst(m,x,qh)[1]),2) for x in ds])
