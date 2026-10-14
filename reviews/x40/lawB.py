"""Plan law B / B' shares: P2 binding share, P4 overlap mass, P5 preimage mass, atom ratio."""
import numpy as np
from scipy.stats import norm
rng = np.random.default_rng(5)
N = 1_000_000
def expit(x): return 1/(1+np.exp(-x))
def tn(mu, sd, hi, u):
    lo_c, hi_c = norm.cdf((0-mu)/sd), norm.cdf((hi-mu)/sd)
    return mu + sd*norm.ppf(lo_c + u*(hi_c-lo_c))
for sd_name, sd in (("SD 1.2", 1.2), ("variance 1.2", np.sqrt(1.2))):
    w1 = rng.standard_normal(N); w2 = (rng.random(N) < 0.5).astype(float)
    u = 6 + 2*w2
    a1 = tn(3 + 0.6*w1 + 0.5*w2, sd, u, rng.random(N))
    l2 = (rng.random(N) < expit(-0.8 + 0.3*a1 - 0.5*w1)).astype(float)
    a2 = tn(1.5 + 0.45*a1 + 0.6*l2 - 0.3*w1, sd, u, rng.random(N))
    p = expit(-1.5 + 0.4*l2 + 0.3*w1)
    py = expit(-2 + 0.2*a1 + 0.4*a2 - 0.03*a2**2 + 0.5*l2 + 0.3*w1)
    print(sd_name)
    print(f"  P2 binding share (A >= u-1): node1 {np.mean(a1 >= u-1):.3f}, node2 {np.mean(a2 >= u-1):.3f}")
    # P4 images [1,4) and [1.5, u-1.5]; mass of observed doses in the overlap [1.5, 4)
    print(f"  P4 natural mass in overlap [1.5,4): node1 {np.mean((a1>=1.5)&(a1<4)):.3f}, node2 {np.mean((a2>=1.5)&(a2<4)):.3f}")
    # P4 policy-law mass landing in overlap
    d1 = np.where(a1 < 3, a1 + 1, a1 - 1.5)
    print(f"  P4 assigned mass in overlap: node1 {np.mean((d1>=1.5)&(d1<4)):.3f}")
    print(f"  P5 atom p(h) range [{p.min():.3f}, {p.max():.3f}], mean {p.mean():.3f}; share of p outside [0.1,0.4] {np.mean((p<0.1)|(p>0.4)):.3f}")
    pre = np.mean(a2 < 1/0.95)
    print(f"  P5 continuous mass of A2 in preimage [0, 1/0.95): {pre:.3f}")
    print(f"  outcome probability range [{py.min():.3f}, {py.max():.3f}]; share outside [0.05,0.95] {np.mean((py<0.05)|(py>0.95)):.4f}")
