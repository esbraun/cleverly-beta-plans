# Independent Monte Carlo of the laws' truths, written from the law definitions (not the module code).
import numpy as np
from scipy.stats import truncnorm
from scipy.special import expit
rng = np.random.default_rng(987654321)
def tw1(n):  # standard normal truncated to [-2.5, 2.5]
    return truncnorm.rvs(-2.5, 2.5, size=n, random_state=rng)
def tn(mean, lo, hi, sd):
    return truncnorm.rvs((lo-mean)/sd, (hi-mean)/sd, loc=mean, scale=sd, random_state=rng)

def lawP(n, tau, plan):
    w1 = tw1(n); gap = np.zeros(n); lprev = np.zeros(n); lag = np.zeros(n)
    for t in range(1, tau+1):
        pl = expit(0.3+0.6*w1-0.35*gap+0.8*lprev)
        l = (rng.random(n) < pl).astype(float)
        lo, hi, c = 4+2*l, 8+2*l, 6+2*l
        a = tn(c+0.3*gap+0.3*w1, lo, hi, 1.5)
        if plan == 'down':
            a = np.where(a >= lo/0.85, 0.85*a, a)
        if t < tau: lag = lag + (a-c)
        gap, lprev = a-c, l
    return expit(0.5-0.45*gap+0.9*lprev+0.3*w1-0.1*lag)

def lawB(n, plan, atom=False):
    w1 = tw1(n); w2 = rng.integers(0,2,n).astype(float); u = 6+2*w2
    a1 = tn(u-1.6+0.4*w1, 0, u, 1.2)
    if plan == 'p4': a1 = np.where(a1 < 3, a1+1, a1-1.5)
    l2 = (rng.random(n) < expit(-0.8+0.3*a1-0.5*w1)).astype(float)
    a2 = tn(u-1.9+0.3*(a1-u+1.6)+0.6*l2-0.3*w1, 0, u, 1.2)
    if atom: a2 = np.where(rng.random(n) < expit(-1.4+0.4*l2+0.2*w1), 3.0, a2)
    if plan == 'p4': a2 = np.where(a2 < 3, a2+1, a2-1.5)
    if plan == 'p5': a2 = np.where(a2 < 3/0.65, 3.0, 0.65*a2)
    return expit(-2+0.2*a1+0.4*a2-0.03*a2**2+0.5*l2+0.3*w1)

N = 2_000_000
def mc(f, *args, reps=4):
    v = np.concatenate([f(N, *args) for _ in range(reps)]); return v.mean(), v.std()/np.sqrt(v.size)
for tau in (2, 5):
    nat, se1 = mc(lawP, tau, 'nat'); dn, se2 = mc(lawP, tau, 'down')
    print(f'law P tau{tau}: ey[down]={dn:.5f}±{se2:.5f}  ey[nat]={nat:.5f}  ate~{dn-nat:.5f}')
nat,_ = mc(lawB, 'nat'); p4, s = mc(lawB, 'p4')
print(f'law B: ey[p4]={p4:.5f}±{s:.5f} ey[nat]={nat:.5f} ate~{p4-nat:.5f}')
natA,_ = mc(lawB, 'nat', True); p5, s = mc(lawB, 'p5', True)
print(f"law B': ey[p5]={p5:.5f}±{s:.5f} ey[nat]={natA:.5f} ate~{p5-natA:.5f}")
