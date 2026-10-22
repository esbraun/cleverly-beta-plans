import itertools, numpy as np
from scipy import stats
rng=np.random.default_rng(1)
# 1. subset reference: exact enumeration, linear HT statistic with known g, and DiM
n,m=14,10; f=m/n
W=rng.normal(size=n); g=0.5; A=rng.binomial(1,g,size=n); Y=W+A+rng.normal(size=n)
D=A*Y/g-(1-A)*Y/(1-g)
ht=lambda idx: D[idx].mean()
dim=lambda idx: Y[idx][A[idx]==1].mean()-Y[idx][A[idx]==0].mean()
subs=[np.array(c) for c in itertools.combinations(range(n),m)]
def ok(c): return 0<A[c].sum()<len(c)
for name,fn in [("HT known g",ht),("DiM",dim)]:
    vals=np.array([fn(c) for c in subs if ok(c)])
    full=fn(np.arange(n))
    if name=="HT known g":
        se=D.std(ddof=0)/np.sqrt(n)
    else:
        se=np.sqrt(Y[A==1].var(ddof=0)/A.sum()+Y[A==0].var(ddof=0)/(n-A.sum()))
    print(f"{name}: exact SD over all C({n},{m}) subsets={vals.std(ddof=0):.6f}; SE*sqrt((1/f-1)n/(n-1))={se*np.sqrt((1/f-1)*n/(n-1)):.6f}; SE*sqrt(1/f-1)={se*np.sqrt(1/f-1):.6f}; shipped SE*sqrt(1/f)={se*np.sqrt(1/f):.6f}")
# 1b. Monte Carlo larger n, DiM, f=0.7, R=20 subsets: distribution of (R-1)rho^2
n=2000; f=0.7; m=int(f*n); R=20; reps=2000
stat=[];
for r in range(reps):
    W=rng.normal(size=n); A=rng.binomial(1,0.4,size=n); Y=W+A+rng.normal(size=n)
    se=np.sqrt(Y[A==1].var(ddof=1)/A.sum()+Y[A==0].var(ddof=1)/(n-A.sum()))
    v=[]
    for _ in range(R):
        c=rng.choice(n,m,replace=False); v.append(Y[c][A[c]==1].mean()-Y[c][A[c]==0].mean())
    rho=np.std(v,ddof=1)/(se*np.sqrt(1/f-1)); stat.append((R-1)*rho**2)
stat=np.array(stat)
lo,hi=stats.chi2.ppf([0.025,0.975],R-1)
print(f"DiM n={n} f={f} R={R}: mean (R-1)rho^2={stat.mean():.3f} (chi2 mean {R-1}); var={stat.var():.2f} (chi2 var {2*(R-1)}); two-sided 5% rejection={np.mean((stat<lo)|(stat>hi)):.4f}")
oldrho=np.sqrt(stat/(R-1))*np.sqrt(1/f-1)/np.sqrt(1/f)
print(f"shipped rule rejection rate (spread>3*SE*sqrt(1/f)) = {np.mean(oldrho>3):.4f}; shipped rule with halved SE (rho_old>1.5) = {np.mean(oldrho>1.5):.4f}")
