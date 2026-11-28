import numpy as np
from scipy.stats import norm, binom, t as tdist
z=norm.ppf(0.995)
def p(R,c):
    s=c/R**0.5; return 2*norm.cdf((0.07-z*s)/s)-1
N=26
for R in (3200,3600,4000):
    a,b=p(R,0.726),p(R,0.756)
    print(R, round(a,5), round(a**N,4), round(b,5), round(b**N,4))
R=4000
lo=np.ceil(0.92*R); hi=np.floor(0.98*R)
cov=binom.cdf(hi,R,.95)-binom.cdf(lo-1,R,.95)
se=1/np.sqrt(R); tq=tdist.ppf(0.995,R-1)
def bpass(b): return norm.cdf((0.25-b)/se - tq) - norm.cdf((-0.25-b)/se + tq)
print("bias .15 26 rows", round(bpass(0.15)**N,4))
for c in (0.726,0.756):
    print("total",c,round(p(R,c)**N*cov**N*bpass(0)**N,4))
# inflated control: SE ratio ~1.5 sd .017: interval leaves band
print("infl fail", norm.cdf((1.07+z*0.017-1.5)/0.017))
