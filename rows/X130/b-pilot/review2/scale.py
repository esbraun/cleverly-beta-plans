import numpy as np
from scipy.stats import t as T
r=np.random.default_rng(3); n=1000; rej=0; R=2000
def std(x): return (x-x.mean())/x.std()
for _ in range(R):
    W=r.standard_normal((n,3)); mu=0.5*W[:,0]; e=r.standard_normal(n); A=mu+e
    # Scale(1.5) of the dose around 0: d(a)=1.5a ; true ratio g(a/1.5|w)/(1.5 g(a|w))
    d=1.5*A
    ratio=np.exp(-0.5*(A/1.5-mu)**2+0.5*(A-mu)**2)/1.5
    m0,s0=A.mean(),A.std(); ta=np.tanh((A-m0)/s0); td=np.tanh((d-m0)/s0)
    X=np.tanh(np.column_stack([std(W[:,j]) for j in range(3)]))
    H=lambda t: np.column_stack([np.ones(n),t,t*t,X,t[:,None]*X])
    phi=ratio[:,None]*H(ta)-H(td); m=phi.shape[1]
    z=phi.mean(0)/(phi.std(0,ddof=1)/np.sqrt(n))
    rej+=np.abs(z).max()>T.ppf(1-0.025/m,n-1)
print("Scale(1.5) true ratio, bounded H, rejection", rej/R)
