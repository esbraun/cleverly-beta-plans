"""Does the allowance vanish with n? Half treated (law 4) and a tenth treated; means over constant levels."""
from own import *
def big(t):
    n,q,p,o,i=t
    f=data(np.random.default_rng([3874,n,i]),n,q,p,o)
    if not flat(f,q): return None
    s=limit(fit(f,q).estimates["ey_regimen[rule]"])
    T=q*p+(1-q)*o
    return (n,q,*(v for x in s[:3] for v in (x.ci[0]<=T<=x.ci[1],np.ptp(x.ci)))) if s else None
if __name__=="__main__":
    jobs=[(n,.5,p,.2,i) for n,p in ((400,.01),(2000,.002),(10000,.0004)) for i in range(150)]
    with Pool(4) as p: r=np.array([x for x in p.imap_unordered(big,jobs,5) if x])
    for n in np.unique(r[:,0]):
        a=r[r[:,0]==n]; print(int(n),len(a),a[:,2:].mean(0).round(4))
