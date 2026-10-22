from scipy import stats
def cp_upper(k,N): return 1.0 if k==N else stats.beta.ppf(0.995,k+1,N-k)
def passp(N,p=0.05):
    lo,hi=0,N
    while lo<hi:
        mid=(lo+hi+1)//2
        if cp_upper(mid,N)<=0.07: lo=mid
        else: hi=mid-1
    return lo, stats.binom.cdf(lo,N,p)
for N in (2000,2500,3000,3500,4000,5000):
    k,pp=passp(N); print(f"N={N}: kmax={k}, P(pass|size .05)={pp:.4f}, P(pass|size .055)={passp(N,0.055)[1]:.4f}")
z=stats.norm.ppf(0.975)/20**0.5
for target in (0.85,0.90):
    e=z+stats.norm.ppf(target)
    print(f"placebo original-column mutation: power {target} needs |psi|/SE >= {e:.2f} (approx, one tail)")
