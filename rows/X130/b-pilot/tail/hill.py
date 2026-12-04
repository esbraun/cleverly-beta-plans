import numpy as np
r=np.random.default_rng(20261202)
def hill(x):
    k=int(np.ceil(np.sqrt(len(x)))); s=np.sort(x)[::-1]
    return 1.0/np.mean(np.log(s[:k]/s[k]))
def draw(law,n):
    W=r.standard_normal((n,4)); B=r.integers(0,2,n)
    if law=="scale":
        mu=0.5*W[:,0]; A=mu+r.standard_normal(n)
        return np.exp(-0.5*(A/1.5-mu)**2+0.5*(A-mu)**2)/1.5
    mu=0.6*W[:,0]-0.5*W[:,1]+0.4*B+0.5*W[:,2]*B; A=mu+r.standard_normal(n)
    return np.exp(0.5*(A-mu)-0.125)
R=4000
for law in ("scale","d1"):
    for n in (250,1000,4000):
        h=np.array([hill(draw(law,n)) for _ in range(R)])
        print(law,n,"median %.2f"%np.median(h)," ".join("P(<%.1f)=%.4f"%(c,(h<c).mean()) for c in (2.0,2.5,3.0)),flush=True)
