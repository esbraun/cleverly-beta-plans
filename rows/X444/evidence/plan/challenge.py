"""Paired early diagnostic, not a registration. Seeds [root, stage, J, K, i]."""
from frequency import *
from scipy.stats import t, norm
from numpy.polynomial.hermite import hermgauss
from functools import cache
@cache
def critical(k):
    return t.ppf(.975,k-2) if k<40 else norm.ppf(.975)
def law(m):
    z,w=hermgauss(m)
    mu=np.array([[w@X(-.3+.5*l+.7*b+.7*np.sqrt(2)*z)/np.sqrt(np.pi)
                  for b in range(2)] for l in range(2)])
    p=X(-.4+.8*np.arange(2))
    q=2*p/(1+p)
    v=mu[:,0]+q*np.diff(mu).ravel()
    h=v[0]+X(.3+.3*np.arange(2))*(v[1]-v[0])
    return mu,p,v,h
mu,p,v,h=law(64)
target=h.mean()
assert abs(target-law(96)[-1].mean())<1e-12
def oracle(d,j,k,estimated):
    a,l,b,y,w=[d[c].to_numpy() for c in "ALBYW"]
    resid=(1+b)/(1+p[l])*(y-mu[l,b])
    if estimated:
        resid+=2/(1+p[l])**2*(b-p[l])*(mu[l,1]-mu[l,0])
    level=h[w]+a*(j/k)*(v[l]-h[w]+resid)
    means=level.reshape(j,30).mean(1)
    return means.mean(),means.std(ddof=1)/np.sqrt(j)
def show(label,j,k,rows,start):
    theta,se=np.array(rows).T
    hit=[(abs(theta-target)<=critical(u)*se).sum() for u in (j,k)]
    print(label,j,k,len(theta),*hit,"width ratio %.4f"%(critical(k)/critical(j)),
          "mean sd se %.5f %.5f %.5f"%(theta.mean(),theta.std(ddof=1),se.mean()),
          "CPU cumulative %.3f"%(time.process_time()-start),flush=True)
if __name__=="__main__":
    start=time.process_time()
    print("target",target,"columns method J K draws old_hits new_hits")
    for j,k in [(24,8)]+[(j,k) for j in (24,60,240) for k in (j//6,j//2,5*j//6)]:
        out={name:[] for name in ("oracle_IPSI","oracle_known")}
        for i in range(3000):
            d=draw(np.random.default_rng([seed,72,j,k,i]),j,k)
            for n in out: out[n].append(oracle(d,j,k,n=="oracle_IPSI"))
        for n,r in out.items(): show(n,j,k,r,start)
    out={"IPSI":[],"LTMLE":[]}
    for i in range(3000):
        d=draw(np.random.default_rng([seed,72,24,8,i]),24,8)
        for cls in (IPSI,LTMLE):
            e,_=fit(cls,d)
            assert e.supplies_inference and e.reference_df==22
            assert np.allclose(e.ci,e.psi+np.array([-1,1])*critical(24)*e.std_error)
            out[cls.__name__].append((e.psi,e.std_error))
        if i in (9,99,999,2999):
            for n,r in out.items(): show(n,24,8,r,start)
