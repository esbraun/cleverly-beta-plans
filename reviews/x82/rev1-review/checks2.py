import numpy as np
from scipy import stats
# 2. size criterion: 99% Clopper-Pearson upper limit <= alpha+0.02 with N trials
def cp_upper(k,N,level=0.99,two_sided=True):
    q = (1-level)/2 if two_sided else 1-level
    return 1.0 if k==N else stats.beta.ppf(1-q,k+1,N-k)
for N in (2000,):
  for two in (True,False):
    ks=[k for k in range(N+1) if cp_upper(k,N,two_sided=two)<=0.07]
    kmax=max(ks)
    for p in (0.05,0.055,0.06):
        print(f"N={N} two_sided_CP={two}: kmax={kmax} (rate {kmax/N:.4f}); P(pass | true size {p}) = {stats.binom.cdf(kmax,N,p):.4f}")
    print(f"  CP upper at k=100 (rate .05): {cp_upper(100,N,two_sided=two):.4f}")
# joint pass prob over k null cells at true size .05
p1=stats.binom.cdf(max(k for k in range(2001) if cp_upper(k,2000)<=0.07),2000,0.05)
for k in (6,12,24,40): print(f"  {k} independent null cells at size 0.05 all pass: {p1**k:.4f}")
# power cell: lower 99% CP >= 0.80 at N trials, true power p
def cp_lower(k,N,level=0.99): return 0.0 if k==0 else stats.beta.ppf((1-level)/2,k,N-k+1)
for N in (400,800):
    kmin=min(k for k in range(N+1) if cp_lower(k,N)>=0.80)
    for p in (0.85,0.9):
        print(f"power N={N}: kmin={kmin}; P(pass | true power {p}) = {1-stats.binom.cdf(kmin-1,N,p):.4f}")
# 3. placebo mutation 'refit with original treatment': refits identical (same seed, same data) so sqrt(R) zbar = sqrt(R) z0
R=20; c=stats.norm.ppf(0.975)
for eff in (0.0,0.25,0.5,1.0):
    # z0 ~ N(eff,1) over trials; reject if |sqrt(R) z0|>c
    t=c/np.sqrt(R)
    pw=stats.norm.sf(t-eff)+stats.norm.cdf(-t-eff)
    print(f"placebo mutation power at true psi/SE={eff}: {pw:.3f}")
# 4. generated-outcome conditional OC: level target, outcome f(W)+eps, W held; estimator = arm mean via OLS g-comp
rng=np.random.default_rng(3); n=1000
W=rng.normal(size=n); A=rng.binomial(1,1/(1+np.exp(-W)))
X=np.column_stack([np.ones(n),A,W])
ests=[];ses=[];cov=[]
T1=np.mean(W)+0.5  # f(W)=W, tau=0.5, level under a=1 given held W
for r in range(4000):
    Y=W+0.5*A+rng.normal(size=n)
    b=np.linalg.lstsq(X,Y,rcond=None)[0]
    Q1=b[0]+b[1]+b[2]*W; Q0=b[0]+b[2]*W; QA=X@b
    g=1/(1+np.exp(-W))  # true g (known-mechanism AIPW)
    ic1=A/g*(Y-QA)+Q1-Q1.mean(); psi=Q1.mean()+np.mean(A/g*(Y-QA))
    se=ic1.std()/np.sqrt(n); ests.append(psi); ses.append(se); cov.append(abs(psi-T1)<1.96*se)
    if r==0: pass
ests=np.array(ests); ses=np.array(ses)
print(f"level E[Y^1], W and A held: SD of estimates over outcome draws={ests.std():.5f}; mean reported IC SE={ses.mean():.5f}; SE ratio={ses.mean()/ests.std():.3f}; coverage of conditional truth={np.mean(cov):.4f}")
