import numpy as np
from scipy.stats import t as T
r=np.random.default_rng(7)
def hill(x):
    k=int(np.ceil(np.sqrt(len(x)))); s=np.sort(x)[::-1]; return 1.0/np.mean(np.log(s[:k]/s[k]))
def std(x): return (x-x.mean())/x.std()
for sc in (1.2,1.3,1.5):
  for n in (250,1000):
    R=2000; rej=0; fire=0; both=0
    for _ in range(R):
        W=r.standard_normal((n,3)); mu=0.5*W[:,0]; A=mu+r.standard_normal(n); d=sc*A
        ratio=np.exp(-0.5*(A/sc-mu)**2+0.5*(A-mu)**2)/sc
        m0,s0=A.mean(),A.std(); ta=np.tanh((A-m0)/s0); td=np.tanh((d-m0)/s0)
        X=np.tanh(np.column_stack([std(W[:,j]) for j in range(3)]))
        H=lambda t: np.column_stack([np.ones(n),t,t*t,X,t[:,None]*X])
        phi=ratio[:,None]*H(ta)-H(td); m=phi.shape[1]
        z=phi.mean(0)/(phi.std(0,ddof=1)/np.sqrt(n)); rj=np.abs(z).max()>T.ppf(1-0.025/m,n-1)
        f=hill(ratio)<2.5; rej+=rj; fire+=f; both+=rj and f
    print(f"Scale({sc}) alpha={sc*sc/(sc*sc-1):.2f} n={n} balance_rej={rej/R:.4f} hill_fire={fire/R:.4f} rej_and_fire={both/R:.4f}",flush=True)
