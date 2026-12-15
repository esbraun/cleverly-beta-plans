"""Rev 5.1, no fits: control 4 weight law re-tuned for the rev 5 correction (review finding 10).

True-g draws of the control 4 design (K = 100 clusters of 20, 30 high clusters at g = 0.9, lo
elsewhere, log-normal weights times a factor on the low clusters). Reports vs on w/g against vs on
1/g and the ratio of the b = 2 half-width multipliers, which mutation (5), weights ignored, changes.
Seed default_rng(20261213), 2000 draws per law. Output: out/r51_c4.txt.
"""
import numpy as np
from scipy import stats
Z=1.959963984540054
rng=np.random.default_rng(20261213)
J,M=100,20; cl=np.repeat(np.arange(J),M); n=J*M
def m(c,b=2): return np.sqrt(1+(2+b)/c)*stats.t.ppf(.975,c-1)/Z
for lo in (0.03,0.05,0.08):
  for sig,fac in ((0.7,3.0),(1.0,3.0)):
    r=[]
    for _ in range(2000):
        h=np.zeros(J,bool); h[rng.permutation(J)[:30]]=True; hv=h[cl]
        g=np.where(hv,.9,lo); A=rng.binomial(1,g)==1
        w=np.exp(sig*rng.normal(size=n))*np.where(hv,1.0,fac); w=w/w.mean()
        def vs(x): return (x**2).sum()**2/(x**4).sum()
        a=vs(w[A]/g[A]); b_=vs(1/g[A]); r.append((a,b_,m(a)/m(b_)))
    r=np.array(r)
    print(f"lo {lo} sig {sig} fac {fac}: vs(w/g) med {np.median(r[:,0]):.1f} p10 {np.quantile(r[:,0],.1):.1f}; vs(1/g) med {np.median(r[:,1]):.1f}; mult ratio med {np.median(r[:,2]):.3f} p1 {np.quantile(r[:,2],.01):.3f}; share ratio>1.05 {(r[:,2]>1.05).mean():.3f}")
